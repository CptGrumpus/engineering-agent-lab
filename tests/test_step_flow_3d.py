"""Study 19 part 3: the 3D step writer (models/cfd/step3d_openfoam.py) keeps the 2D x-y mesh exactly, maps every 3D
cell to its 2D cell, and writes the side wall as a wall or a symmetry plane."""

import importlib.util
import re
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("step3d_model", ROOT / "models" / "cfd" / "step3d_openfoam.py")
W3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W3)

P = {"step_height_m": 0.0127, "inlet_height_ratio": 8.0, "reynolds_number_h": 37500.0, "inlet_velocity_m_per_s": 41.95,
     "reference_velocity_m_per_s": 44.2, "upstream_length_m": 1.153, "downstream_length_over_h": 50.0,
     "inlet_turbulence_intensity": 0.01, "inlet_viscosity_ratio": 10.0, "mesh_level": 0.25, "turbulence_model": "kOmegaSST",
     "half_span_m": 0.0755, "side_wall": 1, "spanwise_level": 0.5, "side_wall_start_m": -1.153}
NUM = {"residual_p": 1e-6, "residual_U": 2e-7, "residual_turb": 2e-6, "max_iterations": 10, "stage1_iterations": 5}


def test_spanwise_grading_fills_the_half_span():
    g = W3.geometry(P)
    gz, n, y1 = g["growth_z"], g["nz"], g["y1z_m"]
    assert y1 * (gz ** n - 1) / (gz - 1) == pytest.approx(P["half_span_m"], rel=1e-9)
    assert g["cells"] == g["cells_2d"] * n


def test_too_few_spanwise_cells_are_refused():
    with pytest.raises(ValueError, match="cannot fill"):
        W3.geometry(P | {"spanwise_level": 0.25})


def test_no_split_when_the_side_wall_starts_at_the_inlet():
    assert W3.geometry(P)["split"] is None


def test_split_keeps_block_a_faces():
    g = W3.geometry(P | {"side_wall_start_m": -0.5})
    sp = g["split"]
    gu, ms, n = sp["growth_up"], sp["m_s"], g["nx_up"]
    # the split face is one of the 2D grading's faces, and the two blocks' cells continue its progression
    assert sp["x_s_m"] == pytest.approx(-g["dx_lip_m"] * (gu ** ms - 1) / (gu - 1), rel=1e-12)
    assert abs(sp["x_s_m"] + 0.5) < g["dx_lip_m"] * gu ** ms
    assert 0 < ms < n


@pytest.mark.parametrize("start", [-1.153, -0.5])
def test_extrude_index_covers_every_2d_cell_once_per_layer(start):
    g = W3.geometry(P | {"side_wall_start_m": start})
    idx = W3.extrude_index(g)
    assert len(idx) == g["cells"]
    counts = np.bincount(idx, minlength=g["cells_2d"])
    assert np.all(counts == g["nz"])


def test_extrude_index_with_a_split_follows_block_a_in_x():
    g = W3.geometry(P | {"side_wall_start_m": -0.5})
    ms, nxu, ny = g["split"]["m_s"], g["nx_up"], g["ny_duct"]
    idx = W3.extrude_index(g)
    n1 = (nxu - ms) * ny * g["nz"]
    # first layer of block A2 starts at 2D column nxu - ms of block A's first row
    assert idx[n1] == nxu - ms
    assert idx[(nxu - ms) * ny] == 0  # block A1's second layer repeats its first


@pytest.mark.parametrize("side_wall,start", [(1, -1.153), (0, -1.153), (1, -0.5)])
def test_written_case(tmp_path, side_wall, start):
    p = P | {"side_wall": side_wall, "side_wall_start_m": start}
    g = W3.write_case(p, NUM, tmp_path)
    bm = (tmp_path / "system/blockMeshDict").read_text(encoding="utf-8")
    assert "empty" not in bm
    assert re.search(r"sideWall\s+\{ type " + ("wall" if side_wall else "symmetry"), bm)
    assert ("sideWallSlip" in bm) == (start > -1.153)
    for f in ("U", "p", "k", "omega", "nut"):
        txt = (tmp_path / "0" / f).read_text(encoding="utf-8")
        assert "frontAndBack" not in txt and "midPlane" in txt and "sideWall" in txt
    nblocks = bm.count("hex (")
    assert nblocks == (4 if g["split"] else 3)
    assert f"numberOfSubdomains 1;" in (tmp_path / "system/decomposeParDict").read_text(encoding="utf-8")


def test_initial_field_is_copied_to_every_layer(tmp_path):
    g = W3.geometry(P)
    n2 = g["cells_2d"]
    init = {"U": np.column_stack([np.arange(n2, dtype=float), np.zeros(n2), np.zeros(n2)]),
            "p": np.arange(n2, dtype=float), "k": np.ones(n2), "omega": np.ones(n2), "nut": np.zeros(n2)}
    W3.write_case(P, NUM, tmp_path, initial=init)
    txt = (tmp_path / "0/p").read_text(encoding="utf-8")
    body = txt.split("(", 1)[1].split(")", 1)[0].split()
    vals = np.array(body, dtype=float)
    assert len(vals) == g["cells"]
    np.testing.assert_array_equal(vals, np.arange(n2, dtype=float)[W3.extrude_index(g)])


def test_stall_diagnostics_are_off_by_default(tmp_path):
    W3.write_case(P, NUM, tmp_path)
    cd2 = (tmp_path / "system/controlDict.stage2").read_text(encoding="utf-8")
    assert "writeObjects" not in cd2 and "stallProbe" not in cd2
    assert not (tmp_path / "system/snapshotTimes").exists()


def test_stall_diagnostics_written_to_stage_2_only(tmp_path):
    num = NUM | {"max_iterations": 3000, "stage1_iterations": 300, "snapshot_start": 2800, "snapshot_interval": 100,
                 "stall_probes_m": [[0.00096, 0.01229, 0.05695], [0.00096, 0.01229, 0.00855]]}
    W3.write_case(P, num, tmp_path)
    cd1 = (tmp_path / "system/controlDict").read_text(encoding="utf-8")
    cd2 = (tmp_path / "system/controlDict.stage2").read_text(encoding="utf-8")
    assert "writeObjects" not in cd1 and "stallProbe" not in cd1
    assert re.search(r"snapshots\s+\{ type writeObjects;.*objects \(U p\);.*writeInterval 100; startTime 2800;", cd2)
    assert re.search(r"stallProbe \{ type probes;.*writeInterval 1;.*\(0\.00096 0\.01229 0\.05695\) "
                     r"\(0\.00096 0\.01229 0\.00855\)", cd2)
    assert cd2.count("{") == cd2.count("}")
    assert (tmp_path / "system/snapshotTimes").read_text(encoding="utf-8").strip() == "2800,2900,3000"


@pytest.mark.parametrize("start,dt", [(300, 100), (2850, 100), (2800, 0), (3000, 100)])
def test_snapshots_must_fit_stage_2(tmp_path, start, dt):
    num = NUM | {"max_iterations": 3000, "stage1_iterations": 300, "snapshot_start": start, "snapshot_interval": dt}
    with pytest.raises(ValueError, match="snapshots"):
        W3.write_case(P, num, tmp_path)


def test_stall_diagnostics_locate_a_local_mode():
    from studies.step_flow_3d import stall_diagnostics

    rng = np.random.default_rng(1)
    n, H, W = 20000, 0.0127, 0.0755
    C = np.column_stack([rng.uniform(-0.05, 0.6, n), rng.uniform(0, 0.114, n), rng.uniform(0, W, n)])
    C[:200] = [0.001, 0.0123, 0.057] + rng.uniform(-1, 1, (200, 3)) * [0.002, 0.001, 0.002]  # cells behind the lip
    V = rng.uniform(0.5, 1.5, n) * 1e-9
    blob = np.linalg.norm((C - [0.001, 0.0123, 0.057]) / [0.004, 0.002, 0.004], axis=1) < 1
    nb = int(blob.sum())
    assert 200 <= nb < 210
    div = np.where(blob, 1e-2, 1e-6) / V * 1e-9           # the blob carries almost all of the flux imbalance
    U1 = np.tile([40.0, 0.0, 0.0], (n, 1))
    drift = np.column_stack([np.zeros(n), np.zeros(n), 1e-7 * np.ones(n)])
    osc = np.zeros((n, 3))
    osc[blob, 2] = 1e-3
    U2, U3 = U1 + drift + osc, U1 + 2 * drift  # the blob's Uz swings out and back: a reversal; the rest drifts
    p = np.zeros(n)
    res, rows = stall_diagnostics(C, V, div, [(2800, U1, p), (2900, U2, p), (3000, U3, p)], H, W, 44.2, 977.0, top=50)
    c = res["continuity"]
    assert c["cells_50pct"] <= nb and c["cells_90pct"] <= nb
    x50, d50 = c["top_50pct"]["x_over_h"][1], c["top_50pct"]["side_wall_dist_mm"][1]
    assert abs(x50 - 0.001 / H) < 0.4 and abs(d50 - (W - 0.057) * 1e3) < 4
    ch = res["change"]
    assert ch["u_cells_50pct"] <= nb
    assert ch["u_sign_flip_frac_top"] == 1.0
    assert ch["u_ratio_last_over_previous_top"] == pytest.approx(1.0, rel=1e-3)
    assert abs(ch["u_top_50pct"]["side_wall_dist_mm"][1] - (W - 0.057) * 1e3) < 4
    assert len(rows) >= 50 and {"x_mm", "continuity_err_m3_per_s", "du_over_uref", "u_sign_flip"} <= set(rows[0])


def _cells_from_grading(spec: str, length: float, n: int):
    """Cell sizes along one block edge from a blockMesh multi-grading ((len_frac cell_frac ratio) ...) or a single
    ratio (last / first)."""
    import re as _re
    import numpy as _np
    segs = _re.findall(r"\(([-0-9.eE+]+) ([-0-9.eE+]+) ([-0-9.eE+]+)\)", spec)
    if not segs:
        segs = [("1", "1", spec)]
    fr = _np.array([[float(a), float(b), float(c)] for a, b, c in segs])
    fr[:, 0] /= fr[:, 0].sum()
    fr[:, 1] /= fr[:, 1].sum()
    sizes = []
    for lf, cf, r in fr:
        m = int(round(cf * n))
        g = r ** (1 / (m - 1)) if m > 1 else 1.0
        w = g ** _np.arange(m)
        sizes += list(lf * length * w / w.sum())
    assert len(sizes) == n
    return _np.array(sizes)


def test_step_face_layer_resolves_the_step_face_like_the_other_walls():
    """step_face_layer = 1: the first cell either side of x = 0 is y1, the layer grows at most 1.2 and hands over to
    the old segments smoothly (next cell / last layer cell = the layer's growth); absent or 0: no layer."""
    import pytest as _pytest
    from models.cfd import step_openfoam as S2
    from models.cfd import step3d_openfoam as S3
    import tomllib
    from pathlib import Path as _Path
    case = _Path(__file__).resolve().parent.parent / "cases/step3d_sidewalls.toml"
    p = tomllib.loads(case.read_text(encoding="utf-8"))["parameters"]
    assert S2.geometry({**p, "step_face_layer": 0.0})["face_layer"] is None
    g = S2.geometry({**p, "step_face_layer": 1.0})
    lay = g["face_layer"]
    assert lay["growth"] <= S2.FACE_LAYER_GROWTH_MAX + 1e-12
    assert g["y1_m"] * lay["growth"] ** lay["n"] == _pytest.approx(g["dx_lip_m"], rel=1e-12)
    up, down = S2.x_gradings(g)
    dx_down = _cells_from_grading(down, g["Ldown_m"], g["nx_near"] + g["nx_far"])
    dx_up = _cells_from_grading(up, g["Lup_m"], g["nx_up"])[::-1]         # from x = 0 upstream
    for dx in (dx_down, dx_up):
        assert dx[0] == _pytest.approx(g["y1_m"], rel=1e-9)
        ratios = dx[1:] / dx[:-1]
        assert ratios.max() <= S2.FACE_LAYER_GROWTH_MAX + 1e-9
        k = lay["n"]
        assert dx[k] == _pytest.approx(g["dx_lip_m"], rel=1e-9)            # the old segments' first cell
        assert dx[k] / dx[k - 1] == _pytest.approx(lay["growth"], rel=1e-9)
    assert dx_down.sum() == _pytest.approx(g["Ldown_m"], rel=1e-12)
    xn = S2.X_NEAR_OVER_H * g["H_m"]
    assert dx_down[:g["nx_near"]].sum() == _pytest.approx(xn, rel=1e-9)   # the segment boundary stays at 15 H
    g3 = S3.geometry({**p, "step_face_layer": 1.0})
    assert g3["cells"] == g3["cells_2d"] * g3["nz"]
    # the 3D backend's 2D stage gets the layer too (studies/step_flow_3d.py: PARAMS plus OPTIONAL_PARAMS)
    assert "step_face_layer" in S2.OPTIONAL_PARAMS
    p3 = {**p, "step_face_layer": 1.0}
    p2 = {k: p3[k] for k in S2.PARAMS} | {k: p3[k] for k in S2.OPTIONAL_PARAMS if k in p3}
    assert S2.geometry(p2)["cells"] == g3["cells_2d"] and S2.x_gradings(S2.geometry(p2)) == S2.x_gradings(g3)
    assert len(S3.extrude_index(g3)) == g3["cells"]
    with _pytest.raises(ValueError):
        S3.geometry({**p, "step_face_layer": 1.0, "side_wall_start_m": -0.5})
