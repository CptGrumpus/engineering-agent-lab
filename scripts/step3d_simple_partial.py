"""Study 19 part 3: what the stopped SIMPLE run (step3d_sidewalls_simple, stopped at 17:32 on 2026-11-28 to free the
machine) shows, from its saved logs and probes only, beside step3d_sidewalls (SIMPLEC, same mesh and settings).

For each spanwise level: the iterations reached; every 1,000 iterations the initial residuals of p and Uz and the
continuity error (sum local); the probe recovery Cp(30 H) - Cp(-4 H) at mid-span (the harness's probe history: wall
probes at x = -4 H and 30 H, q from the SIMPLEC run's measured edge velocity at -4 H, the same inflow) against the
SIMPLEC run's at the same iteration; and the jitter under the step lip over the last 1,000 iterations (the stall
probes, as scripts/step3d_stall_summary.py: range and linearly detrended standard deviation of Uz / U_ref at the
probe 18 mm from the side wall, against mid-span's).

    python scripts/step3d_simple_partial.py [run dir]

With a run dir (the overnight rerun, run 20261128-221831, finished), the same tables for that run; a finished run
keeps the thinned log (log.foamRun.every50: every 50th iteration and the last ones), which this reads when the full
log is not there. Also used on step3d_face_layer (run 20261129-101658, stopped by its stop rule): the same inflow and
probe positions, so the same comparison against SIMPLEC holds. And on step3d_p_tol (run 20261129-155921, one
level). The probes read the cell that contains each station: compare probe recoveries on one x mesh only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SIMPLE = ROOT / "runs/20261128-141346_step3d_sidewalls_simple"
SIMPLEC = ROOT / "runs/20261127-223049_step3d_sidewalls"
U_REF = 44.2
LABELS = ("p00_spanwise_level-1", "p01_spanwise_level-1.4142")


def residuals(log: Path) -> dict:
    out, t = {}, None
    for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("Time = "):
            t = int(float(ln.split()[2].rstrip("s")))
            out.setdefault(t, {})
        elif t is not None and "Solving for p," in ln:
            out[t].setdefault("p", float(re.search(r"Initial residual = ([^,]+)", ln).group(1)))
        elif t is not None and "Solving for Uz," in ln:
            out[t]["Uz"] = float(re.search(r"Initial residual = ([^,]+)", ln).group(1))
        elif t is not None and "continuity errors" in ln:
            out[t]["cont"] = float(re.search(r"sum local = ([^,]+)", ln).group(1))
    return out


def probe_recovery(case: Path, u_ref: float) -> tuple[np.ndarray, np.ndarray]:
    d = sorted((case / "postProcessing/probes").iterdir(), key=lambda p: float(p.name))[-1]
    rows = np.array([[float(v) for v in ln.split()] for ln in (d / "p").read_text().splitlines()
                     if ln.strip() and not ln.startswith("#")])
    return rows[:, 0], (rows[:, 2] - rows[:, 1]) / (0.5 * u_ref ** 2)


def lip_jitter(case: Path) -> tuple[float, float, float, float]:
    f = sorted((case / "postProcessing/stallProbe").iterdir(), key=lambda p: float(p.name))[-1] / "U"
    it, uz = [], []
    for ln in f.read_text(encoding="utf-8").splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        vecs = re.findall(r"\(([^)]*)\)", ln)
        if len(vecs) < 3:                      # the last line can be cut off where the run was stopped
            continue
        it.append(float(ln.split()[0]))
        uz.append([float(v.split()[2]) for v in vecs])
    it, uz = np.array(it), np.array(uz) / U_REF
    m = it > it[-1] - 1000
    t = it[m] - it[m][0]
    stats = []
    for k in (0, 1):
        s = uz[m, k]
        res = s - np.polyval(np.polyfit(t, s, 1), t)
        stats.append((float(np.ptp(s)), float(res.std())))
    return stats[0][0], stats[0][1], stats[0][0] / stats[1][0], stats[0][1] / stats[1][1]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    run = Path(argv[0]).resolve() if argv else SIMPLE
    ref = json.loads((SIMPLEC / "manifest.json").read_text(encoding="utf-8"))
    for i, label in enumerate(LABELS):
        case = run / "points" / label / "solver/case3d"
        if not case.exists():                  # a one-level run (step3d_p_tol)
            continue
        log = case / "log.foamRun"
        r = residuals(log if log.exists() else case / "log.foamRun.every50")
        last = max(t for t in r if {"p", "Uz", "cont"} <= set(r[t]))     # the last complete iteration
        so = ref["points"][i]["solver_outputs"]
        u_ref = float(so["u_ref_m_per_s"])
        h = so["recovery_probe_history"]
        ref_it, ref_rec = np.array(h["iteration"]), np.array(h["recovery"])
        it, rec = probe_recovery(case, u_ref)
        print(f"== {label}: last iteration {last} (stage 2); SIMPLEC's final recovery {so['cp_recovery_30h']:.5f} (fields; the columns below are probes)")
        print("   iter      p0         Uz0        continuity   recovery(this run)  recovery(SIMPLEC)")
        for k in sorted({t for t in r if t % 1000 == 0} | {last}):
            j = int(np.argmin(np.abs(it - k)))
            jr = int(np.argmin(np.abs(ref_it - k)))
            v = r[k]
            print(f"   {k:5d}  {v.get('p', float('nan')):.3e}  {v.get('Uz', float('nan')):.3e}  "
                  f"{v.get('cont', float('nan')):.3e}    {rec[j]:.5f} (it {it[j]:.0f})   {ref_rec[jr]:.5f} (it {ref_it[jr]:.0f})")
        rng, sd, rr, sr = lip_jitter(case)
        print(f"   lip probe, last 1,000 iterations: Uz / U_ref range {rng:.2e}, detrended std {sd:.2e}; "
              f"against mid-span: range {rr:.1f} x, std {sr:.1f} x (SIMPLEC at 3,000, step3d_stall_locate: 10.8 x, 10.4 x)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
