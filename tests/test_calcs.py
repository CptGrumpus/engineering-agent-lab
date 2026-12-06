"""calcs/: the quick-sizing calculators.

Two kinds of test. Identities and limits need no source: a result substituted back into its own equation, a
closed-form inverse, a limiting case, agreement with this repo's already-tested code. Tables and worked examples are
checked against pages that were fetched and read (each test names its source); values quoted from memory are not
used.
"""

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from calcs import machine_elements as me
from calcs import materials as mt
from calcs import stackup as st
from calcs import thermal_fluids as tf
from models.cfd.pipe_openfoam import friction_prandtl
from validation import shaft_fatigue

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- machine elements: identities


def test_bolt_factors_follow_their_definitions():
    r = me.bolt_tension("M12", "8.8", 20000.0, C=0.25, preload_frac=0.75, n_bolts=2, fatigue=True)
    v = r["values"]
    At, Sp, Sut, Se, Fi, P = v["At_mm2"], v["Sp_MPa"], v["Sut_MPa"], v["Se_MPa"], v["Fi_N"], v["P_per_bolt_N"]
    assert P == 10000.0
    assert Fi == pytest.approx(0.75 * At * Sp)
    n_L, n_0, n_f = (c["value"] for c in r["checks"])
    assert n_L == pytest.approx(0.25 * At * Sp / (0.25 * P))
    assert n_0 == pytest.approx(Fi / (0.75 * P))
    sa, si = 0.25 * P / (2 * At), Fi / At
    assert n_f * (Sut * sa + Se * sa) == pytest.approx(Se * (Sut - si))  # Goodman line through (0, Se) and (Sut, 0)
    assert all(c["status"] == "PASS" for c in r["checks"])


def test_bolt_needs_a_stated_joint_constant():
    with pytest.raises(TypeError):
        me.bolt_tension("M10", "8.8", 1000.0)  # no silent C or preload fraction
    with pytest.raises(ValueError):
        me.bolt_tension("M10", "8.8", 1000.0, C=1.2, preload_frac=0.75)


def test_grade_8_8_strength_depends_on_size():
    assert me.bolt_grade("8.8", 12)["Sp"] < me.bolt_grade("8.8", 20)["Sp"]
    assert me.bolt_grade("10.9", 12) == me.bolt_grade("10.9", 20)


def test_bearing_life_and_rating_are_inverses():
    C = me.bearing_required_rating(3000.0, 900.0, 20000.0, kind="roller", reliability=0.95, a_f=1.2)
    life = me.bearing_life(C["values"]["C_required_N"], 3000.0, 900.0, kind="roller", reliability=0.95, a_f=1.2,
                           target_hours=20000.0)
    assert life["values"]["life_h"] == pytest.approx(20000.0)
    assert life["values"]["life_exponent"] == pytest.approx(10 / 3)
    with pytest.raises(KeyError):
        me.bearing_life(1e4, 1e3, 100.0, reliability=0.93)  # only ISO 281's tabulated reliabilities


def test_spring_rate_deflection_and_yield_load_are_consistent():
    r = me.compression_spring(2.0, 16.0, 8.0, 50.0, material="oil-tempered", ssy_frac=0.5)
    v = r["values"]
    assert v["C"] == 8.0
    assert v["deflection_mm"] * v["k_N_per_mm"] == pytest.approx(50.0)
    tau_yield = v["KB"] * 8 * v["F_at_yield_N"] * 16.0 / (math.pi * 2.0 ** 3)
    assert tau_yield == pytest.approx(v["Ssy_MPa"])
    assert r["checks"][2]["value"] == pytest.approx(v["F_at_yield_N"] / 50.0)


def test_weld_combines_primary_and_bending_shear():
    r = me.fillet_weld(10000.0, 6.0, 100.0, M_Nmm=2e5, Iu_mm3=5e4, c_mm=25.0)
    v = r["values"]
    assert v["tau_primary_MPa"] == pytest.approx(10000.0 / (0.707 * 6 * 100))
    assert v["tau_bending_MPa"] == pytest.approx(2e5 * 25 / (0.707 * 6 * 5e4))
    assert v["tau_combined_MPa"] == pytest.approx(math.hypot(v["tau_primary_MPa"], v["tau_bending_MPa"]))
    with pytest.raises(ValueError):
        me.fillet_weld(1.0, 6.0, 100.0, M_Nmm=1.0)


def test_lewis_interpolates_and_refuses_outside_its_table():
    assert me.lewis_form_factor(24) == 0.337
    assert me.lewis_form_factor(25) == pytest.approx((0.337 + 0.346) / 2)
    for n in (11, 401):
        with pytest.raises(ValueError):
            me.lewis_form_factor(n)
    r = me.lewis_gear(3.0, 24, 30.0, 60e3, 1200.0, 300.0)
    v = r["values"]
    assert v["sigma_MPa"] == pytest.approx(v["Kv"] * v["Wt_N"] / (30.0 * 3.0 * 0.337))


def test_shaft_diameter_meets_its_own_goodman_equation():
    r = me.shaft_diameter(690.0, 580.0, 1.5, Ma_Nmm=70e3, Tm_Nmm=45e3, Kf=1.7, Kfs=1.5)
    d = r["values"]["d_required_mm"]
    Se = shaft_fatigue.endurance_limit(690.0, d)["Se"]
    sa = 32 * 1.7 * 70e3 / (math.pi * d ** 3)
    sm = math.sqrt(3) * 16 * 1.5 * 45e3 / (math.pi * d ** 3)
    assert 1 / (sa / Se + sm / 690.0) == pytest.approx(1.5, rel=1e-6)
    assert r["values"]["Se"] == pytest.approx(Se)


# ---------------------------------------------------------------- thermal-fluids: identities and limits


@pytest.mark.parametrize("re_", [1e4, 1e5, 1e6, 1e7])
def test_smooth_colebrook_is_prandtls_law(re_):
    """With zero roughness Colebrook is 1/sqrt(f) = 2 log10(Re sqrt(f)) - 2 log10(2.51), and 2 log10(2.51) = 0.799:
    Prandtl's law (0.8) as study 19's pipe model uses it."""
    assert tf.colebrook(re_, 0.0) == pytest.approx(friction_prandtl(re_), rel=5e-4)


def test_colebrook_satisfies_its_equation_and_stays_near_haaland():
    for re_, rr in ((5e3, 1e-3), (1e5, 1e-4), (1e6, 1e-2)):
        f = tf.colebrook(re_, rr)
        assert 1 / math.sqrt(f) == pytest.approx(-2 * math.log10(rr / 3.7 + 2.51 / (re_ * math.sqrt(f))), rel=1e-10)
        assert tf.haaland(re_, rr) == pytest.approx(f, rel=0.03)


def test_friction_regimes():
    assert tf.friction_factor(1000.0, 0.01) == (0.064, "laminar")
    with pytest.raises(ValueError):
        tf.friction_factor(3000.0, 0.0)
    assert tf.friction_factor(3000.0, 0.0, allow_transitional=True)[1].startswith("transitional")


def test_pipe_pressure_drop_adds_its_parts():
    r = tf.pipe_pressure_drop(0.05, 30.0, 998.0, 1.0e-3, Q_m3_s=0.004, roughness_m="commercial-steel", K_minor=2.5,
                              dz_m=2.0)
    v = r["values"]
    q = 0.5 * 998.0 * v["V_m_s"] ** 2
    assert v["dp_major_Pa"] == pytest.approx(v["f"] * 30.0 / 0.05 * q)
    assert v["dp_total_Pa"] == pytest.approx(v["f"] * 600 * q + 2.5 * q + 998.0 * 9.81 * 2.0)
    same = tf.pipe_pressure_drop(0.05, 30.0, 998.0, 1.0e-3, mdot_kg_s=0.004 * 998.0, roughness_m=4.57e-5,
                                 K_minor=2.5, dz_m=2.0)
    assert same["values"]["dp_total_Pa"] == pytest.approx(v["dp_total_Pa"])


@pytest.mark.parametrize("arr", tf.ARRANGEMENTS)
def test_effectiveness_limits(arr):
    assert tf.effectiveness(1.3, 0.0, arr) == pytest.approx(1 - math.exp(-1.3))  # one stream changing phase
    eps = [tf.effectiveness(n, 0.6, arr) for n in (0.5, 1.0, 2.0, 4.0)]
    assert eps == sorted(eps) and eps[-1] < 1.0


def test_counterflow_inverse_matches_the_closed_form():
    """Counterflow NTU = ln((1 - eps Cr) / (1 - eps)) / (1 - Cr): the bisection reproduces it."""
    for eps, cr in ((0.5, 0.3), (0.8, 0.75), (0.6, 1.0)):
        closed = eps / (1 - eps) if cr == 1.0 else math.log((1 - eps * cr) / (1 - eps)) / (1 - cr)
        assert tf.ntu_from_effectiveness(eps, cr, "counterflow") == pytest.approx(closed, rel=1e-9)
    assert tf.effectiveness(200.0, 0.5, "parallel") == pytest.approx(1 / 1.5)
    assert tf.ntu_from_effectiveness(0.7, 0.5, "parallel") == math.inf  # past parallel flow's 1 / (1 + Cr)


def test_heat_exchanger_balances_and_round_trips():
    rated = tf.heat_exchanger(1.0, 4180.0, 1.5, 4180.0, 90.0, 20.0, UA_W_K=5000.0)
    v = rated["values"]
    assert 4180.0 * (90.0 - v["Th_out"]) == pytest.approx(v["q_W"])
    assert 6270.0 * (v["Tc_out"] - 20.0) == pytest.approx(v["q_W"])
    assert 5000.0 * v["LMTD_K"] == pytest.approx(v["q_W"], rel=1e-9)  # counterflow: e-NTU and LMTD agree
    sized = tf.heat_exchanger(1.0, 4180.0, 1.5, 4180.0, 90.0, 20.0, q_W=v["q_W"], U_W_m2K=1000.0)
    assert sized["values"]["UA_required_W_K"] == pytest.approx(5000.0, rel=1e-9)
    assert sized["values"]["area_required_m2"] == pytest.approx(5.0, rel=1e-9)
    beyond = tf.heat_exchanger(1.0, 4180.0, 1.5, 4180.0, 90.0, 20.0, q_W=0.99 * v["qmax_W"], arrangement="parallel")
    assert beyond["checks"][0]["status"] == "FAIL"


# ---------------------------------------------------------------- stack-up


def _chain(dist="normal", cpk=1.0):
    return [{"name": "housing", "nominal": 50.0, "plus": 0.1, "minus": 0.1, "direction": 1, "dist": dist, "cpk": cpk},
            {"name": "bearing", "nominal": 15.0, "plus": 0.0, "minus": 0.12, "direction": -1, "dist": dist,
             "cpk": cpk},
            {"name": "spacer", "nominal": 20.0, "plus": 0.05, "minus": 0.05, "direction": -1, "dist": dist,
             "cpk": cpk},
            {"name": "hub", "nominal": 14.5, "plus": 0.08, "minus": 0.08, "direction": -1, "dist": dist, "cpk": cpk}]


def test_stackup_worst_case_rss_and_mean_shift():
    r = st.stackup(_chain())
    assert r["nominal_gap"] == pytest.approx(0.5)
    assert r["mean_gap"] == pytest.approx(0.5 + 0.06)  # the bearing's -0.12/0 band centres 0.06 under nominal
    halves = (0.1, 0.06, 0.05, 0.08)
    assert r["worst_case"]["half_range"] == pytest.approx(sum(halves))
    assert r["rss"]["half_range"] == pytest.approx(math.sqrt(sum(h * h for h in halves)))
    assert sum(c["pct_rss"] for c in r["contributors"]) == pytest.approx(100.0)


def test_monte_carlo_matches_rss_for_normal_links_at_cpk_1():
    """Each link's half tolerance is 3 sigma, so the gap's sigma is RSS / 3 and +/-RSS rejects 0.27 %."""
    r = st.stackup(_chain(), lsl=None, usl=None, n=400_000)
    assert r["monte_carlo"]["std"] == pytest.approx(r["rss"]["half_range"] / 3, rel=0.01)
    lo, hi = r["rss"]["min"], r["rss"]["max"]
    r = st.stackup(_chain(), lsl=lo, usl=hi, n=400_000)
    assert r["monte_carlo"]["reject_fraction"] == pytest.approx(0.0027, rel=0.1)
    assert [c["status"] for c in r["checks"]] == ["FAIL", "PASS"]


def test_stackup_rejects_bad_links_and_reads_csv(tmp_path):
    bad = _chain()
    bad[0]["direction"] = 2
    with pytest.raises(ValueError):
        st.stackup(bad)
    p = tmp_path / "chain.csv"
    p.write_text("name,nominal,plus,minus,direction,dist,cpk\nA,10,0.1,0.1,1,uniform,\nB,9.5,0.05,0.05,-1,,\n",
                 encoding="utf-8")
    r = st.stackup(st.load_csv(p), n=10_000)
    assert r["nominal_gap"] == pytest.approx(0.5)


# ---------------------------------------------------------------- materials


def test_material_ranking_and_constraints():
    r = mt.rank("stiff-tie")
    top = r["ranked"][0]
    assert top["relative"] == 1.0
    assert all(a["index"] >= b["index"] for a, b in zip(r["ranked"], r["ranked"][1:]))
    hot = mt.rank("strong-beam", T_service_C=500.0, exclude_families=("ceramic",))
    assert all(m["family"] != "ceramic" for m in hot["ranked"])
    assert any("Tmax" in why for rej in hot["rejected"] for why in rej["reasons"])
    stab = mt.rank("thermal-stability")
    assert "CFRP UD (fiber dir)" in {rej["name"] for rej in stab["rejected"]}  # alpha 0 in the table: no k/alpha


# ---------------------------------------------------------------- CLI


def test_cli_prints_json():
    out = subprocess.run([sys.executable, "-m", "calcs", "machine_elements.bearing_life", "C_N=16500", "P_N=2000",
                          "rpm=1725"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert json.loads(out)["values"]["life_h"] == pytest.approx(16500 ** 3 / 2000 ** 3 * 1e6 / (60 * 1725))


# ---------------------------------------------------------------- against fetched tables and worked examples
# Sources fetched 2026-12-05; see the module docstrings of calcs/machine_elements.py and calcs/thermal_fluids.py.

ISO898_TABLE4_AS = {"M3": 5.03, "M4": 8.78, "M5": 14.2, "M6": 20.1, "M8": 36.6, "M10": 58.0, "M12": 84.3,
                    "M14": 115.0, "M16": 157.0, "M20": 245.0, "M24": 353.0, "M30": 561.0, "M36": 817.0}


@pytest.mark.parametrize("size", sorted(ISO898_TABLE4_AS))
def test_stress_area_against_iso_898_1_table_4(size):
    """The computed area rounds to Table 4's nominal stress area (three significant figures)."""
    assert float(f"{me.tensile_stress_area(size):.3g}") == ISO898_TABLE4_AS[size]


def test_property_classes_against_iso_898_1_table_3():
    assert me.bolt_grade("8.8", 16) == {"Sp": 580.0, "Sut": 800.0, "Sy": 640.0, "Se": 129.0}
    assert me.bolt_grade("8.8", 20) == {"Sp": 600.0, "Sut": 830.0, "Sy": 660.0, "Se": 129.0}
    assert me.bolt_grade("9.8", 12)["Sp"] == 650.0
    with pytest.raises(ValueError):
        me.bolt_grade("9.8", 20)
    assert (me.bolt_grade("10.9", 30)["Sut"], me.bolt_grade("12.9", 30)["Sy"]) == (1040.0, 1100.0)


def test_bolt_against_shigley_11th_solutions_problem_8_33():
    """M12 class 9.8, C = 0.263, Fi = 0.75 At Sp = 41.1 kN, P = 4.712 kN per bolt: n_L = 11.1, n_0 = 11.8."""
    r = me.bolt_tension("M12", "9.8", 4712.0, C=0.263, preload_frac=0.75)
    assert r["values"]["Fi_N"] == pytest.approx(41.1e3, rel=0.002)
    n_L, n_0 = (c["value"] for c in r["checks"])
    assert n_L == pytest.approx(11.1, abs=0.06)  # 11.05 with the manual's own At and Fi; it prints 11.1
    assert n_0 == pytest.approx(11.8, abs=0.05)


def test_bearing_against_shigley_10th_solutions_problems_11_8_and_11_10():
    """11-8: 2 kN for 1e9 rev at 90 %: C10 = 20 kN. 11-10: 4 kN, 8000 h at 500 rev/min: C10 = 24.9 kN."""
    assert me.bearing_required_rating(2000.0, 1e9 / 60.0, 1.0)["values"]["C_required_N"] == pytest.approx(20e3)
    r = me.bearing_required_rating(4000.0, 500.0, 8000.0)
    assert r["values"]["C_required_N"] == pytest.approx(24.9e3, abs=50)


def test_spring_against_shigley_example_10_1():
    """No. 16 music wire (d 0.037 in), OD 7/16 in, 12.5 turns squared ends (Na 10.5), G 11.85 Mpsi (Table 10-5):
    Sut 324 kpsi, Ssy 146 kpsi, load at yield 6.46 lbf, rate 4.13 lbf/in. In SI through Table 10-4's metric A."""
    inch, lbf, kpsi = 25.4, 4.448222, 6.894757
    d = 0.037 * inch
    D = 0.400 * inch  # OD minus d is 0.4005 in; the example carries 0.400 into the load and the rate
    r = me.compression_spring(d, D, 10.5, 1.0, material="music-wire", G_MPa=11.85e3 * kpsi)
    v = r["values"]
    assert v["Sut_MPa"] / kpsi == pytest.approx(324, rel=0.005)   # A 2211 MPa mm^m against 201 kpsi in^m: rounding
    assert v["Ssy_MPa"] / kpsi == pytest.approx(146, rel=0.005)
    assert v["C"] == pytest.approx(10.8, abs=0.05)
    assert v["KB"] == pytest.approx(1.124, abs=1e-3)
    assert v["F_at_yield_N"] / lbf == pytest.approx(6.46, rel=0.005)
    assert v["k_N_per_mm"] / lbf * inch == pytest.approx(4.13, rel=0.003)


def test_weld_and_gear_tables_against_shigley():
    assert me.ELECTRODE_SUT == {"E60": 427.0, "E70": 482.0, "E80": 551.0, "E90": 620.0, "E100": 689.0, "E120": 827.0}
    d = 100.0  # Table 9-2 case 2, two parallel vertical lines of length d in bending: Iu = d^3 / 6
    r = me.fillet_weld(0.0 + 1e-9, 5.0, 2 * d, M_Nmm=1e6, Iu_mm3=d ** 3 / 6, c_mm=d / 2)
    assert r["values"]["tau_bending_MPa"] == pytest.approx(1e6 * (d / 2) / (0.707 * 5.0 * d ** 3 / 6))
    assert me.lewis_form_factor(12) == 0.245 and me.lewis_form_factor(400) == 0.480
    assert me.barth_kv(4.0, "cast") == pytest.approx(7.05 / 3.05)
    assert me.barth_kv(4.0, "cut") == pytest.approx(10.1 / 6.1)
    assert me.barth_kv(4.0, "hobbed") == pytest.approx(5.56 / 3.56)
    assert me.barth_kv(4.0, "ground") == pytest.approx(math.sqrt(7.56 / 5.56))


@pytest.mark.parametrize("rr,re_,f", [(0.001, 1e6, 0.0199), (0.005, 1e6, 0.0304), (0.05, 1.5e4, 0.0730635),
                                      (0.05, 1e6, 0.0715738), (0.05, 1e8, 0.0715509)])
def test_colebrook_against_lesters_solutions(rr, re_, f):
    """Lester's values: 0.0199 '(three significant digits)', 0.0304 '(approximately)', the 0.05 row to 6 digits."""
    digits = len(str(f).split(".")[1])
    tol = 0.6 * 10 ** -digits if digits > 4 else 0.005 * f  # the short values are 'approximately' (0.5 %)
    assert tf.colebrook(re_, rr) == pytest.approx(f, abs=tol)


def test_bearing_reliability_factor_is_iso_281_2007():
    """NSK's ISO 281:2007 table (and JIS B 1518:2013 via JTEKT): 0.64 at 95 %, 0.25 at 99 %, 0.077 at 99.95 %."""
    assert [me.ISO281_A1[r] for r in (0.95, 0.96, 0.97, 0.98, 0.99, 0.9995)] == [0.64, 0.55, 0.47, 0.37, 0.25, 0.077]
    base = me.bearing_life(20e3, 2e3, 1000.0)["values"]["life_h"]
    assert me.bearing_life(20e3, 2e3, 1000.0, reliability=0.99)["values"]["life_h"] == pytest.approx(0.25 * base)


def test_parallel_flow_against_the_textbook_example():
    """The textbook page in the Mustansiriyah lecture copy: water 225 kg/h x 4.18 kJ/kgK, oil 270 kg/h x 1.88 kJ/kgK (Cmin 141 W/K), NTU 0.36
    in parallel flow: effectiveness 28 %. Cr is the ratio of the two printed rates."""
    cr = (270 * 1.88) / (225 * 4.18)
    assert tf.effectiveness(0.36, cr, "parallel") == pytest.approx(0.28, abs=0.005)
