"""Study 19 part 3: the revised iterative-convergence criterion (validation/step_driver_seegmiller/part3/
CONVERGENCE.md) applied to the committed 3D step runs gives the result that file and page 19 state."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_every_finished_3d_step_point_meets_the_revised_criterion(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("step3d_convergence", ROOT / "scripts/step3d_convergence.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "OUT", tmp_path / "convergence.json")
    assert mod.main() == 0
    points = json.loads((tmp_path / "convergence.json").read_text(encoding="utf-8"))["points"]
    assert len(points) == 7
    assert all(p["converged"] for p in points)
    main = [p for p in points if p["case"] == "step3d_sidewalls"]
    assert all(p["settled_range"] < 1e-6 and p["C4"] for p in main)
    assert abs(main[0]["refinement_change"] - 3.72e-4) < 1e-6
    committed = json.loads((ROOT / "validation/step_driver_seegmiller/part3/convergence.json").read_text(encoding="utf-8"))
    assert [p["converged"] for p in committed["points"]] == [p["converged"] for p in points]
