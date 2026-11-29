"""Every case file still matches the inputs its latest committed run saved (repo audit 2026-11-25, phase 0).

A case's header comments (predictions, Results) may grow after its run; its settings may not. If a setting changes,
the case no longer describes its evidence: start a new run, or undo the edit. Runs that are not committed (scratch
attempts, a run still going) do not count, and a case with no committed run is skipped.
"""

import subprocess
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _latest_committed_inputs() -> dict[str, tuple[str, dict]]:
    try:
        listed = subprocess.run(["git", "ls-files", "runs/*/inputs/case.toml"], cwd=ROOT, capture_output=True,
                                text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git is not available")
    latest = {}
    for rel in sorted(listed):  # run folders start with their timestamp, so this is run order
        data = tomllib.loads((ROOT / rel).read_text(encoding="utf-8"))
        latest[data["case"]["name"]] = (rel, data)
    return latest


def _differences(a: dict, b: dict, path: str = "") -> list[str]:
    out = []
    for key in sorted(set(a) | set(b)):
        where = f"{path}.{key}" if path else key
        if key not in a or key not in b:
            out.append(f"{where}: only in the {'case file' if key in a else 'run'}")
        elif isinstance(a[key], dict) and isinstance(b[key], dict):
            out += _differences(a[key], b[key], where)
        elif a[key] != b[key]:
            out.append(f"{where}: case {a[key]!r}, run {b[key]!r}")
    return out


def test_every_case_matches_its_latest_committed_run():
    latest = _latest_committed_inputs()
    assert latest, "no committed run inputs found"
    stale = []
    for case_file in sorted((ROOT / "cases").glob("*.toml")):
        case = tomllib.loads(case_file.read_text(encoding="utf-8"))
        name = case["case"]["name"]
        if name not in latest:
            continue
        rel, saved = latest[name]
        diff = _differences(case, saved)
        if diff:
            stale.append(f"{case_file.name} against {rel}: " + "; ".join(diff[:4]))
    assert not stale, "case files changed since their latest committed run:\n" + "\n".join(stale)
