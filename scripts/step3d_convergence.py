"""Study 19 part 3: apply the revised iterative-convergence criterion (validation/step_driver_seegmiller/part3/
CONVERGENCE.md, committed before this script ran) to every 3D step run that finished with fields.

Reads only the committed run evidence (manifest.json and the 3D stage-1 logs); writes
validation/step_driver_seegmiller/part3/convergence.json and prints a table.

    python scripts/step3d_convergence.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "validation/step_driver_seegmiller/part3/convergence.json"
RUNS = {
    "step3d_symmetry": "20261127-200510_step3d_symmetry",
    "step3d_sidewalls": "20261127-223049_step3d_sidewalls",
    "step3d_sidewall_start": "20261128-054328_step3d_sidewall_start",
    "step3d_sidewalls_simple": "20261128-221831_step3d_sidewalls_simple",
    "step3d_p_tol": "20261129-155921_step3d_p_tol",
}
REFERENCE_PAIR = "step3d_sidewalls"          # C2's refinement change for one-point runs (same x-y mesh level 0.5)
SETTLED_TOL = 2e-4                           # recovery_settled_tol in every one of these cases
MASS_TOL = 1e-6
C2_FRACTION = 0.1
C4_REL = 1e-3


def first_residuals(log: Path) -> dict[str, float]:
    out: dict[str, float] = {}
    for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r"Solving for (\w+), Initial residual = ([0-9.eE+-]+)", ln)
        if m and m.group(1) not in out:
            out[m.group(1)] = float(m.group(2))
        if ln.startswith("Time = 2"):
            break
    return out


def load(name: str) -> list[dict]:
    run = ROOT / "runs" / RUNS[name]
    man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    pts = []
    for p in man["points"]:
        so = p["solver_outputs"]
        first = first_residuals(run / "points" / p["label"] / "solver/case3d/log.foamRun.stage1")
        final = so["final_initial_residuals"]
        pts.append({"run": RUNS[name], "label": p["label"], "iterations": so["iterations"],
                    "recovery": so["cp_recovery_30h"], "xr_over_h": so["xr_over_h"], "cf_x20h": so["cf_x20h"],
                    "settled_range": so["recovery_probe_last10pct_range"], "mass_balance": so["mass_balance_rel"],
                    "continuity_sum_local": so["continuity_sum_local"], "final_residuals": final,
                    "orders_fallen": {k: round(float(__import__("math").log10(first[k] / v)), 2)
                                      for k, v in final.items() if k in first and v > 0}})
    return pts


def main() -> int:
    data = {n: load(n) for n in RUNS}
    ref = data[REFERENCE_PAIR]
    ref_change = abs(ref[1]["recovery"] - ref[0]["recovery"])
    results = []
    for name, pts in data.items():
        change = abs(pts[1]["recovery"] - pts[0]["recovery"]) if len(pts) == 2 else ref_change
        for i, p in enumerate(pts):
            c1 = p["settled_range"] <= SETTLED_TOL
            c2 = p["settled_range"] <= C2_FRACTION * change
            c3 = p["mass_balance"] <= MASS_TOL
            c4 = None
            if name in ("step3d_sidewalls", "step3d_sidewalls_simple"):
                other = data["step3d_sidewalls_simple" if name == "step3d_sidewalls" else "step3d_sidewalls"][i]
                c4 = (abs(p["recovery"] - other["recovery"]) <= C2_FRACTION * change
                      and abs(p["xr_over_h"] / other["xr_over_h"] - 1) <= C4_REL
                      and abs(p["cf_x20h"] / other["cf_x20h"] - 1) <= C4_REL)
                p["c4_other"] = {"recovery": other["recovery"], "xr_over_h": other["xr_over_h"],
                                 "cf_x20h": other["cf_x20h"]}
            p.update({"case": name, "refinement_change": change,
                      "refinement_change_from": "this run" if len(pts) == 2 else REFERENCE_PAIR,
                      "C1": c1, "C2": c2, "C3": c3, "C4": c4,
                      "converged": c1 and c2 and c3 and c4 is not False})
            results.append(p)
    OUT.write_text(json.dumps({"criterion": "validation/step_driver_seegmiller/part3/CONVERGENCE.md",
                               "points": results}, indent=1), encoding="utf-8")
    print(f"{'case / point':44s} {'its':>6s} {'settled':>9s} {'0.1 x ref':>9s} {'mass':>8s}  C1 C2 C3 C4  "
          f"{'p fell':>6s}  converged")
    for p in results:
        tag = f"{p['case']} {p['label'][4:]}"
        c4 = "-" if p["C4"] is None else ("y" if p["C4"] else "n")
        print(f"{tag:44s} {p['iterations']:6d} {p['settled_range']:9.1e} {C2_FRACTION * p['refinement_change']:9.1e} "
              f"{p['mass_balance']:8.1e}  {'y' if p['C1'] else 'n':>2s} {'y' if p['C2'] else 'n':>2s} "
              f"{'y' if p['C3'] else 'n':>2s} {c4:>2s}  {p['orders_fallen'].get('p', float('nan')):6.2f}  "
              f"{p['converged']}")
    print(f"refinement change (step3d_sidewalls, field recovery): {ref_change:.2e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
