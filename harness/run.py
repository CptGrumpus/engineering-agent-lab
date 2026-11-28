"""Execute a case: one simulation per sweep point, saving all evidence to runs/."""

from __future__ import annotations

import shutil
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from harness.backend_base import REPO, sha256_file
from harness.case import expand_points, load_case
from harness.registry import resolve
from harness.runio import close_logger, environment, get_logger, write_json, write_series


def _new_run_dir(runs_root: Path, case_name: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = runs_root / f"{stamp}_{case_name}"
    n = 1
    while run_dir.exists():
        run_dir = runs_root / f"{stamp}-{n}_{case_name}"
        n += 1
    return run_dir


LOG_PATTERNS = ("log.*", "*.log", "*.sta", "*.out", "*.err", "*.msg")
TAIL_LINES, TAIL_BYTES = 400, 200_000


def keep_failure_tails(work: Path, copied: set[Path], dest: Path) -> list[str]:
    """Before a failed point's work dir is deleted, save the last TAIL_LINES lines of every solver log in it that
    was not copied in full (too large for the study's keep list, or not on it) as dest/<relative path>.tail.
    Without this a crash after hours leaves no error message (FSI2 mesh c, 2026-11-23: a 53 MB fluid log)."""
    kept = []
    work = Path(work)
    if not work.is_dir():
        return kept
    copied = {Path(p).resolve() for p in copied}
    for pattern in LOG_PATTERNS:
        for f in sorted(work.rglob(pattern)):
            if (not f.is_file() or f.suffix == ".tail" or f.resolve() in copied
                    or f.with_name(f.name + ".tail").resolve() in copied):   # the study kept its own tail
                continue
            size = f.stat().st_size
            with f.open("rb") as fh:
                fh.seek(max(0, size - TAIL_BYTES))
                lines = fh.read().decode("utf-8", "replace").splitlines()[-TAIL_LINES:]
            rel = f.relative_to(work).as_posix()
            out = dest / (rel + ".tail")
            if out.exists():
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(f"# last {len(lines)} lines of {rel} ({size} bytes), kept because the point failed\n"
                           + "\n".join(lines) + "\n", encoding="utf-8")
            kept.append(rel)
    return kept


def _fmt_metrics(m: dict) -> str:
    return ", ".join(f"{k} {v:.4g}" for k, v in m.items())


def execute_point(study, backend, case: dict, label: str, params: dict, run_dir: Path, log,
                  prepared: bool = True) -> dict:
    """Run one point and save its evidence under run_dir/points/<label>. Returns the manifest
    entry. Failures are recorded, not raised (shared by run_case and the optimisation loop)."""
    pdir = run_dir / "points" / label
    pdir.mkdir(parents=True)
    entry = {"label": label, "parameters": params, "status": "failed"}
    try:
        if not prepared:
            raise RuntimeError("backend preparation failed; see prepare_error")
        entry["derived"] = study.derive(params)
        res = backend.solve(params, case["numerics"])
        entry["solver"] = {k: res[k] for k in ("success", "message", "nfev")}
        if res.get("outputs"):
            entry["solver_outputs"] = res["outputs"]
        if res.get("files"):  # solver decks, logs, native model files
            (pdir / "solver").mkdir()
            for name, src in res["files"].items():  # name may contain subfolders
                (pdir / "solver" / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, pdir / "solver" / name)
        if res.get("cleanup"):
            if not res["success"]:
                tails = keep_failure_tails(Path(res["cleanup"]), set((res.get("files") or {}).values()),
                                           pdir / "solver" / "failure_tails")
                if tails:
                    entry["failure_tails"] = tails
                    log.error("%s: kept the tails of %d logs from the work dir: %s", label, len(tails),
                              ", ".join(tails[:6]))
            shutil.rmtree(res["cleanup"], ignore_errors=True)
        if not res["success"]:
            log.error("%s: solver failed: %s", label, res["message"])
        else:
            write_series(pdir / study.series_file, res["series"])
            entry["metrics"] = study.compute_metrics(res["series"], params, case,
                                                     res.get("outputs") or {})
            entry["status"] = "completed"
            log.info("%s: %s", label, _fmt_metrics(entry["metrics"]))
    except Exception as e:  # keep going; the failure is evidence
        entry["error"] = f"{type(e).__name__}: {e}"
        log.error("%s: exception\n%s", label, traceback.format_exc())
    write_json(pdir / "point.json", entry)
    return entry


def run_case(case_path: str | Path, runs_root: str | Path = "runs", rerun_of: str | None = None,
             model_source_dir: Path | None = None) -> Path:
    """Run every point of a case. Returns the new run directory.

    model_source_dir: read model sources from here instead of the repo (used by
    rerun so a reproduction uses the exact saved model files).

    Failed points are kept (status 'failed' with the error recorded) rather than
    aborting the run, so failures remain available as diagnostic evidence.
    """
    case, raw, digest = load_case(case_path)
    run_dir = _new_run_dir(Path(runs_root), case["case"]["name"])
    inputs = run_dir / "inputs"
    inputs.mkdir(parents=True)
    (inputs / "case.toml").write_bytes(raw)

    log = get_logger(run_dir, "run")
    started = datetime.now(timezone.utc)
    log.info("run %s: case %s (sha256 %s)", run_dir.name, case_path, digest[:12])

    manifest = {
        "run_id": run_dir.name,
        "case_name": case["case"]["name"],
        "model": case["case"]["model"],
        "case_source": Path(case_path).as_posix(),
        "case_sha256": digest,
        "model_sources_sha256": {},
        "rerun_of": rerun_of,
        "started_utc": started.isoformat(timespec="seconds"),
        "environment": environment(),
        "numerics": case["numerics"],
        "points": [],
    }

    prepared = False
    study = backend = None
    try:
        study, backend = resolve(case["case"]["model"])
        manifest["study"] = study.name
        for rel in backend.sources:
            src = backend.source_path(rel, model_source_dir)
            if model_source_dir and src.parent != Path(model_source_dir).resolve():
                log.warning("no saved copy of %s in %s; using repository version", rel,
                            model_source_dir)
            dst = inputs / Path(rel).name
            shutil.copyfile(src, dst)
            manifest["model_sources_sha256"][rel] = sha256_file(dst)
        backend.prepare(source_dir=inputs, log_dir=run_dir / "build")
        manifest["environment"]["tools"] = backend.tool_versions()
        prepared = True
    except Exception as e:
        log.error("backend prepare failed\n%s", traceback.format_exc())
        manifest["prepare_error"] = f"{type(e).__name__}: {e}"

    points = expand_points(case)
    workers = min(max(1, int(case["numerics"].get("parallel_points", 1))), len(points))
    if workers > 1:
        # numerics.parallel_points: run up to that many points at once (each solve works in its own temporary
        # folder); the manifest keeps the case's point order
        log.info("running up to %d points at once (numerics.parallel_points)", workers)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(execute_point, study, backend, case, label, params, run_dir, log, prepared)
                       for label, params in points]
            manifest["points"] = [f.result() for f in futures]
    else:
        for label, params in points:
            manifest["points"].append(execute_point(study, backend, case, label, params, run_dir, log,
                                                    prepared))
    if backend is not None:
        backend.close()

    n_ok = sum(pt["status"] == "completed" for pt in manifest["points"])
    manifest["status"] = "completed" if n_ok == len(manifest["points"]) else (
        "partial" if n_ok else "failed")
    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write_json(run_dir / "manifest.json", manifest)
    log.info("run %s: %s (%d/%d points completed)", run_dir.name, manifest["status"], n_ok,
             len(manifest["points"]))
    close_logger(log)
    return run_dir
