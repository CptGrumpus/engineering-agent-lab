"""Quick thermal-fluids calculations: pipe friction factor and pressure drop, heat-exchanger effectiveness (e-NTU).

Adapted from CMU BaratiLab's mechanical-engineering-skills (MIT licence, skills/thermal-fluids-calc/scripts/
thermo_fluids.py at commit 119b1a9; see THIRD_PARTY_NOTICES.md). What changed, and why:

- Fluid properties are inputs with a stated source (the script looked them up with CoolProp, which this repo does not
  install); a contractor quotes the property table they used.
- The transitional range (Re 2300-4000) raises unless asked for: no correlation is reliable there.
- The heat-exchanger result reports the LMTD only for counter- and parallel flow, where it applies uncorrected.
- The fin calculator is not ported: ``validation.fin_conduction`` already covers straight fins.

Units: SI (m, kg, s, Pa, W, K or deg C). Checked (tests/test_calcs.py) against Lester's Colebrook solutions (Auburn
University course page "Solving the Colebrook Equation for Friction Factors") and the closed-form e-NTU relations
and counterflow inverse as tabulated in a heat-transfer textbook's Tables 10-3 and 10-4 (University of Mustansiriyah
lecture copy); all fetched 2026-12-05.
"""

from __future__ import annotations

import math

# Absolute roughness (m): the Hydraulic Institute's table after Moody (1944), datatool.pumps.org "fluid-flow-III",
# fetched 2026-12-05 (the script's values were these, rounded). For a real job's pipe, quote the source used.
ROUGHNESS_M = {"drawn-tubing": 1.52e-6, "commercial-steel": 4.57e-5, "galvanized-iron": 1.52e-4,
               "cast-iron": 2.6e-4}

ARRANGEMENTS = ("counterflow", "parallel", "shell-tube-1", "crossflow-unmixed")


def haaland(Re: float, rel_rough: float) -> float:
    """Haaland's explicit approximation to Colebrook (within about 2 %)."""
    return (-1.8 * math.log10((rel_rough / 3.7) ** 1.11 + 6.9 / Re)) ** -2


def colebrook(Re: float, rel_rough: float) -> float:
    """Darcy friction factor from the Colebrook-White equation, iterated from Haaland's value."""
    f = haaland(Re, rel_rough)
    for _ in range(100):
        f_new = (-2.0 * math.log10(rel_rough / 3.7 + 2.51 / (Re * math.sqrt(f)))) ** -2
        if abs(f_new - f) < 1e-12:
            return f_new
        f = f_new
    raise RuntimeError("Colebrook iteration did not settle")


def friction_factor(Re: float, rel_rough: float, *, allow_transitional: bool = False) -> tuple[float, str]:
    """(Darcy f, regime): 64 / Re below 2300, Colebrook above 4000; between them only if allow_transitional."""
    if Re <= 0:
        raise ValueError("Re must be positive")
    if Re < 2300.0:
        return 64.0 / Re, "laminar"
    if Re < 4000.0:
        if not allow_transitional:
            raise ValueError(f"Re {Re:.0f} is transitional (2300-4000): no correlation holds; pass "
                             "allow_transitional=True to take Colebrook as an estimate")
        return colebrook(Re, rel_rough), "transitional (Colebrook as an estimate)"
    return colebrook(Re, rel_rough), "turbulent"


def pipe_pressure_drop(D_m: float, L_m: float, rho: float, mu: float, *, roughness_m: float | str,
                       Q_m3_s: float | None = None, mdot_kg_s: float | None = None, K_minor: float = 0.0,
                       dz_m: float = 0.0, allow_transitional: bool = False) -> dict:
    """Darcy-Weisbach pressure drop of a full round pipe, with minor losses (sum of K) and an elevation rise.

    rho (kg/m^3) and mu (Pa s) are inputs: quote their source. roughness_m: a number in m or a ROUGHNESS_M key.
    """
    if (Q_m3_s is None) == (mdot_kg_s is None):
        raise ValueError("give exactly one of Q_m3_s and mdot_kg_s")
    eps = ROUGHNESS_M[roughness_m] if isinstance(roughness_m, str) else float(roughness_m)
    A = math.pi * D_m ** 2 / 4.0
    Q = Q_m3_s if Q_m3_s is not None else mdot_kg_s / rho
    V = Q / A
    Re = rho * V * D_m / mu
    f, regime = friction_factor(Re, eps / D_m, allow_transitional=allow_transitional)
    q = 0.5 * rho * V ** 2
    dp_major = f * L_m / D_m * q
    dp_minor = K_minor * q
    dp_elev = rho * 9.81 * dz_m
    dp = dp_major + dp_minor + dp_elev
    return {"inputs": {"D_m": D_m, "L_m": L_m, "rho": rho, "mu": mu, "roughness_m": eps, "Q_m3_s": Q,
                       "K_minor": K_minor, "dz_m": dz_m},
            "values": {"V_m_s": V, "Re": Re, "regime": regime, "rel_rough": eps / D_m, "f": f,
                       "dp_major_Pa": dp_major, "dp_minor_Pa": dp_minor, "dp_elevation_Pa": dp_elev,
                       "dp_total_Pa": dp, "head_m": dp / (rho * 9.81), "hydraulic_power_W": dp * Q},
            "checks": [], "method": "Darcy-Weisbach with Colebrook-White (64/Re laminar)"}


def effectiveness(NTU: float, Cr: float, arrangement: str) -> float:
    """Heat-exchanger effectiveness from NTU and Cr = Cmin / Cmax (Incropera Table 11.3)."""
    if Cr < 1e-12:
        return 1.0 - math.exp(-NTU)
    if arrangement == "counterflow":
        if abs(Cr - 1.0) < 1e-9:
            return NTU / (1.0 + NTU)
        e = math.exp(-NTU * (1.0 - Cr))
        return (1.0 - e) / (1.0 - Cr * e)
    if arrangement == "parallel":
        return (1.0 - math.exp(-NTU * (1.0 + Cr))) / (1.0 + Cr)
    if arrangement == "shell-tube-1":
        s = math.sqrt(1.0 + Cr ** 2)
        e = math.exp(-NTU * s)
        return 2.0 / (1.0 + Cr + s * (1.0 + e) / (1.0 - e))
    if arrangement == "crossflow-unmixed":
        return 1.0 - math.exp((1.0 / Cr) * NTU ** 0.22 * (math.exp(-Cr * NTU ** 0.78) - 1.0))
    raise ValueError(f"arrangement must be one of {ARRANGEMENTS}")


def ntu_from_effectiveness(eps: float, Cr: float, arrangement: str) -> float:
    """NTU for a required effectiveness (bisection on effectiveness(); inf when the duty is out of reach)."""
    lo, hi = 0.0, 50.0
    if eps >= effectiveness(hi, Cr, arrangement):
        return math.inf
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if effectiveness(mid, Cr, arrangement) < eps:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _outlets(Ch, Cc, Thi, Tci, q, arrangement):
    Tho, Tco = Thi - q / Ch, Tci + q / Cc
    lmtd = None
    if arrangement in ("counterflow", "parallel"):
        d1, d2 = (Thi - Tco, Tho - Tci) if arrangement == "counterflow" else (Thi - Tci, Tho - Tco)
        lmtd = d1 if abs(d1 - d2) < 1e-9 else (d1 - d2) / math.log(d1 / d2)
    return Tho, Tco, lmtd


def heat_exchanger(mh_kg_s: float, cph: float, mc_kg_s: float, cpc: float, Thi: float, Tci: float, *,
                   arrangement: str = "counterflow", UA_W_K: float | None = None, q_W: float | None = None,
                   U_W_m2K: float | None = None) -> dict:
    """Rate a heat exchanger (give UA) or size one for a duty (give q; with U, the area too)."""
    if (UA_W_K is None) == (q_W is None):
        raise ValueError("give exactly one of UA_W_K (rating) and q_W (sizing)")
    Ch, Cc = mh_kg_s * cph, mc_kg_s * cpc
    Cmin, Cmax = min(Ch, Cc), max(Ch, Cc)
    Cr = Cmin / Cmax
    qmax = Cmin * (Thi - Tci)
    values = {"Ch_W_K": Ch, "Cc_W_K": Cc, "Cr": Cr, "qmax_W": qmax}
    if UA_W_K is not None:
        NTU = UA_W_K / Cmin
        eps = effectiveness(NTU, Cr, arrangement)
        q = eps * qmax
    else:
        q = q_W
        eps = q / qmax
        NTU = ntu_from_effectiveness(eps, Cr, arrangement)
        values["UA_required_W_K"] = NTU * Cmin
        if U_W_m2K:
            values["area_required_m2"] = NTU * Cmin / U_W_m2K
    reachable = eps < 1.0 and math.isfinite(NTU)
    Tho, Tco, lmtd = _outlets(Ch, Cc, Thi, Tci, q, arrangement) if reachable else (math.nan, math.nan, None)
    values |= {"NTU": NTU, "effectiveness": eps, "q_W": q, "Th_out": Tho, "Tc_out": Tco}
    if lmtd is not None:
        values["LMTD_K"] = lmtd
    return {"inputs": {"mh_kg_s": mh_kg_s, "cph": cph, "mc_kg_s": mc_kg_s, "cpc": cpc, "Thi": Thi, "Tci": Tci,
                       "arrangement": arrangement, "UA_W_K": UA_W_K, "q_W": q_W, "U_W_m2K": U_W_m2K},
            "values": values,
            "checks": [{"check": "duty reachable for this arrangement", "value": eps, "target": 1.0,
                        "status": "PASS" if reachable else "FAIL"}],
            "method": "e-NTU (Incropera Table 11.3, 11.4)"}
