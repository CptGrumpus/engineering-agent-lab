"""Study 4 part 2: the bolted bracket arm (models/fea/bracket_bolted.py, studies/bracket_bolted.py) and the beam with
root springs it is checked against (validation/beam_vibration.py). No CalculiX needed."""
import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

from validation import beam_vibration as bv

INCH = 25.4
P = dict(free_length_mm=150.0, width_mm=25.0, thickness_mm=7.0, bolt_edge_mm=0.5 * INCH, bolt_pitch_mm=0.75 * INCH,
         clamp_thickness_mm=0.25 * INCH, pad_depth_mm=0.75 * INCH, pad_width_mm=1.75 * INCH, pad_behind_mm=0.375 * INCH,
         bolt_diameter_mm=0.25 * INCH, bolt_stress_area_mm2=0.0318 * INCH ** 2, washer_od_mm=0.5 * INCH,
         washer_thickness_mm=0.063 * INCH, thread_pitch_mm=INCH / 20, screw_length_mm=1.0 * INCH, preload_N=12680.0,
         youngs_modulus_MPa=210000.0, poisson_ratio=0.3, density_t_per_mm3=7.85e-9, friction_coefficient=0.2, stick_friction_coefficient=5.0,
         penalty_factor=10.0, initial_overlap_mm=1e-4, mesh_scale=1.0, n_modes=4, tip_load_N=10.0)
L, B, H, E, NU, RHO = 150.0, 25.0, 7.0, 210000.0, 0.3, 7.85e-9
I, A = B * H ** 3 / 12, B * H


def _w():
    path = Path(__file__).resolve().parent.parent / "models/fea/bracket_bolted.py"
    spec = importlib.util.spec_from_file_location("bracket_bolted_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


W = _w()


def test_spring_root_limits():
    eb = bv.euler_bernoulli(1, L, E, I, RHO, A)
    assert bv.spring_root_eb(L, E, I, RHO, A, 1e15, 1e15) == pytest.approx(eb, rel=1e-8)    # stiff springs: clamp
    f_pf = bv.spring_root_eb(L, E, I, RHO, A, 1e15, 1e-9)                                   # free rotation: pinned
    assert math.sqrt(f_pf * 2 * math.pi * L ** 2 / math.sqrt(E * I / (RHO * A))) == pytest.approx(3.926602, rel=1e-6)


@pytest.mark.parametrize("coupling", [0.3, -0.3])
def test_coupled_root_springs_against_exact_euler_bernoulli(coupling):
    EI = E * I
    kw, kt = 600 * EI / L ** 3, 30 * EI / L
    kwt = coupling * math.sqrt(kw * kt)
    exact = bv.spring_root_eb(L, E, I, RHO, A, kw, kt, k_wt=kwt)
    f, _, _ = bv.timoshenko_modes(L, E, NU, I, A, RHO, n_modes=1, n_el=400, kappa=1e4,
                                  root_springs=[[kw, kwt], [kwt, kt]])
    assert f[0] == pytest.approx(exact, rel=1e-3)
    assert exact != pytest.approx(bv.spring_root_eb(L, E, I, RHO, A, kw, kt), rel=1e-3)   # the coupling matters


@pytest.mark.parametrize("kt_ratio,kw_ratio", [(100.0, 1e5), (20.0, 600.0), (5.0, 1e5)])
def test_timoshenko_with_root_springs_against_exact_euler_bernoulli(kt_ratio, kw_ratio):
    EI = E * I
    kw, kt = kw_ratio * EI / L ** 3, kt_ratio * EI / L
    exact = bv.spring_root_eb(L, E, I, RHO, A, kw, kt)
    f, _, _ = bv.timoshenko_modes(L, E, NU, I, A, RHO, n_modes=1, n_el=400, kappa=1e4, root_springs=(kw, kt))
    assert f[0] == pytest.approx(exact, rel=1e-3)         # stiff shear: only rotary inertia and the mesh differ


def test_root_springs_converge_to_the_clamp_and_huge_ones_are_refused():
    f0, _, _ = bv.timoshenko_modes(L, E, NU, I, A, RHO, n_modes=1, n_el=400)
    EI = E * I
    f1, _, _ = bv.timoshenko_modes(L, E, NU, I, A, RHO, n_modes=1, n_el=400, root_springs=(1e4 * EI / L ** 3, 1e4 * EI / L))
    assert f1[0] == pytest.approx(f0[0], rel=1e-3) and f1[0] < f0[0]   # 1e4 x EI/L^3 and EI/L: 0.06 % soft
    with pytest.raises(ValueError):
        bv.timoshenko_modes(L, E, NU, I, A, RHO, n_modes=1, n_el=400, root_springs=(1e14, 1e16))


def test_geometry_engagement_and_bolt_stiffness():
    G = W.geometry(P)
    assert G["lc"] == pytest.approx(1.75 * INCH)
    assert G["engagement"] == pytest.approx((1.0 - 0.063 - 0.25) * INCH - 7.0)
    assert G["bolts_x"] == pytest.approx((-0.5 * INCH, -1.25 * INCH))
    lb = (0.063 + 0.25) * INCH + 7.0 + G["engagement"] / 2
    assert G["k_bolt"] == pytest.approx(E * 0.0318 * INCH ** 2 / lb)


@pytest.mark.parametrize("variant", ["ideal", "bonded", "contact"])
def test_deck_writes_with_python_floats_and_valid_sets(tmp_path, variant):
    info = W.write_deck(P, variant, tmp_path / "job.inp", applied_preload_N=14000.0)
    text = (tmp_path / "job.inp").read_text(encoding="utf-8")
    assert "np.float" not in text and "nan" not in text.lower()
    longest = max(len(f.strip()) for ln in text.splitlines() if ln and ln[0] != "*" for f in ln.split(","))
    assert longest <= 20                                                # CalculiX's field limit
    assert len(info["root"]) == 6 * 5                                   # half width 5 + 1, thickness 4 + 1
    if variant == "ideal":
        assert "*CONTACT PAIR" not in text and "*TIE" not in text and "ROOT, 1, 3" in text
        return
    assert text.count("*RIGID BODY") == 4 and "*SPRING, ELSET=BOLTS" in text
    assert text.count("*STEP, PERTURBATION") == 3                      # modes, tip force, tip couple
    assert ("*TIE" in text) == (variant == "bonded") and ("*CONTACT PAIR" in text) == (variant == "contact")
    # the preload pair: -F/2 on each head, +F/2 on each thread (half model)
    assert text.count("3, -7000.") == 2 and text.count("3, 7000.") == 2
    sym = text.split("*NSET, NSET=SYM")[1].split("*")[0]
    sym_ids = {int(v) for v in sym.replace("\n", ",").split(",") if v.strip()}
    for name in ("HEAD0", "THR0", "HEAD1", "THR1"):
        block = text.split(f"*NSET, NSET={name}\n")[1].split("*")[0]
        ids = {int(v) for v in block.replace("\n", ",").split(",") if v.strip()}
        assert not ids & sym_ids, name                                   # rigid-body members are not on the SPC
        assert len(ids) >= 3


def test_read_frequencies_both_table_layouts(tmp_path):
    std = ("     E I G E N V A L U E   O U T P U T\n\n MODE NO    EIGENVALUE      FREQUENCY\n\n"
           "      1   0.2707689E+07   0.1645506E+04   0.2618904E+03   0.0000000E+00\n"
           "      2   0.3290639E+08   0.5736409E+04   0.9129778E+03   0.0000000E+00\n\n"
           "     P A R T I C I P A T I O N   F A C T O R S\n")
    pert = ("     E I G E N V A L U E   O U T P U T\n\n MODE NO     FREQUENCY\n\n"
            "      1   0.1565578E+04   0.2491694E+03   0.0000000E+00\n"
            "      2   0.9723125E+04   0.1547483E+04   0.0000000E+00\n\n"
            "     P A R T I C I P A T I O N   F A C T O R S\n")
    for text, f1 in ((std, 261.8904), (pert, 249.1694)):
        (tmp_path / "j.dat").write_text(text, encoding="utf-8")
        assert W.read_frequencies(tmp_path / "j.dat")[0] == pytest.approx(f1)


def test_root_compliance_of_a_rigid_rotation():
    xyz = {i: (0.0, y, z) for i, (y, z) in enumerate((y, z) for y in (0.0, 5.0) for z in np.linspace(0, 7, 5))}
    w0, th = 0.002, 1e-4
    du = {i: np.array([-th * (z - 3.5), 0.0, w0]) for i, (_, _, z) in xyz.items()}
    w, t = W.root_compliance(xyz, du)
    assert w == pytest.approx(w0) and t == pytest.approx(th)


def test_root_flexibility_from_the_tip_under_a_force_and_a_couple():
    """A cantilever's tip flexibility C_ideal (clamped) plus a known symmetric root flexibility Cr: the joint's tip
    flexibility is C_ideal + T Cr T^T, T = [[1, L], [0, 1]]. From the tip under the force F and the couple F L the
    backend recovers Cr, reciprocity 0, and the root stiffness Cr^-1."""
    from studies.bracket_bolted import CalculiXBracketBolted

    F, Lf = 10.0, 150.0
    C_ideal = np.array([[7.4e-3, 7.43e-5], [7.43e-5, 1.0e-6]])
    Cr = np.array([[1.4e-6, 1.2e-8], [1.2e-8, 2.0e-8]])
    T = np.array([[1.0, Lf], [0.0, 1.0]])
    C = C_ideal + T @ Cr @ T.T
    xyz = {i: (Lf, y, z) for i, (y, z) in enumerate((y, z) for y in (0.0, 5.0) for z in np.linspace(0, 7, 5))}

    def block(u):
        return {i: np.array([-u[1] * (z - 3.5), 0.0, u[0]]) for i, (_, _, z) in xyz.items()}

    tips = [block([0, 0]), block(C @ [F, 0.0]), block(C @ [0.0, F * Lf])]
    fake = type("Fake", (), {"W": W})()
    fake._tip_flexibility = lambda p, info, blocks: CalculiXBracketBolted._tip_flexibility(fake, p, info, blocks)
    W_disp = W.displacements
    try:
        W.displacements = lambda blocks, nset: tips
        out = CalculiXBracketBolted._springs(fake, {"tip_load_N": F, "free_length_mm": Lf}, {"tip_xyz": xyz}, None,
                                             C_ideal)
    finally:
        W.displacements = W_disp
    assert np.allclose(out["tip_flexibility"], C, rtol=1e-9)
    assert np.allclose(out["root_flexibility"], Cr, rtol=1e-6, atol=1e-15)
    assert abs(out["reciprocity"]) < 1e-9
    assert np.allclose(np.array(out["root_stiffness"]) @ Cr, np.eye(2), atol=1e-6)


def test_contact_state_counts_closed_and_slipping_points():
    rows = np.array([[1, 1, 10.0, 2.0, 0.0], [2, 1, 10.0, 0.5, 0.0], [3, 1, 0.0, 0.0, 0.0], [4, 1, 5.0, 0.0, 1.0]])
    s = W.contact_state([{"kind": "contact", "set": None, "time": 2.0, "rows": rows}], mu=0.2)
    assert (s["points"], s["closed"], s["slipping"]) == (4, 3, 2)


def test_fixed_penalty_overrides_the_mesh_scaled_one(tmp_path):
    """penalty_N_per_mm3 > 0 holds the interface stiffness across meshes; 0 (or absent) keeps 10 E / h, unchanged."""
    h1 = W.element_sizes(P)["clamp_x"]
    assert W.penalty_stiffness(P) == 10.0 * 210000.0 / h1 == 1.4e6           # mesh_scale 1: exactly 1.4e6 N/mm^3
    assert W.penalty_stiffness({**P, "penalty_N_per_mm3": 0.0}) == W.penalty_stiffness(P)
    assert W.penalty_stiffness({**P, "mesh_scale": 2.0}) == pytest.approx(2.8e6, rel=1e-12)
    fixed = {**P, "mesh_scale": 2.0, "penalty_N_per_mm3": 1.4e6}
    assert W.penalty_stiffness(fixed) == 1.4e6
    info = W.write_deck(fixed, "contact", tmp_path / "job.inp", applied_preload_N=14000.0)
    text = (tmp_path / "job.inp").read_text(encoding="utf-8")
    assert info["penalty_N_per_mm3"] == 1.4e6
    assert "PRESSURE-OVERCLOSURE=LINEAR\n1400000.\n*FRICTION\n0.2, 140000.\n" in text   # normal K, stick slope K / 10
    W.write_deck(P, "contact", tmp_path / "same.inp", applied_preload_N=14000.0)
    W.write_deck({**P, "penalty_N_per_mm3": 1.4e6}, "contact", tmp_path / "fixed1.inp", applied_preload_N=14000.0)
    assert (tmp_path / "same.inp").read_bytes() == (tmp_path / "fixed1.inp").read_bytes()   # the same deck at scale 1


def test_run_level_groups_by_a_fixed_penalty():
    """Points sharing a fixed penalty form a mesh study; a different fixed penalty at one mesh is a sensitivity point
    (skipped); the mesh-following penalty (0) keeps the first run's grouping and check names."""
    from studies.bracket_bolted import CalculiXBracketBolted, BracketBoltedStudy  # noqa: F401

    def pt(s, K, f):
        return {"status": "completed", "label": f"s{s}_K{K}",
                "parameters": {**P, "mesh_scale": s, "penalty_N_per_mm3": K},
                "metrics": {"first_frequency_Hz": f, "first_frequency_stick_Hz": f + 1.0,
                            "first_frequency_bonded_Hz": f + 3.0}}

    pts = [pt(1.0, 0.0, 250.0), pt(1.4142, 0.0, 249.6), pt(2.0, 0.0, 249.4),
           pt(1.0, 1.4e6, 250.0), pt(1.4142, 1.4e6, 249.5), pt(2.0, 1.4e6, 249.3),
           pt(1.0, 7e5, 248.0), pt(1.0, 2.8e6, 251.0)]
    case = {"verification": {"mesh_noise_rel": 1e-4, "gci_max": 0.01}}
    checks, detail = BracketBoltedStudy().verify_run_level(case, {"points": pts}, None)
    names = sorted(c["id"] for c in checks)
    assert len(names) == 6
    assert sum(n.startswith("discretization_t7_w25_mu0.2_first") for n in names) == 3       # unchanged names (K 0)
    assert sum(n.startswith("discretization_t7_w25_mu0.2_K1.4e+06_first") for n in names) == 3
    assert not any("K700000" in n or "K2.8e+06" in n or n.startswith("mesh_convergence") for n in names)
