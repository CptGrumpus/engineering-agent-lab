"""Quick machine-element sizing: preloaded bolts in tension, rolling-bearing life, helical compression springs,
fillet welds, the Lewis screen for spur gears, and a first shaft diameter by DE-Goodman.

Adapted from CMU BaratiLab's mechanical-engineering-skills (MIT licence, skills/machine-element-sizing/scripts/
me_sizing.py at commit 119b1a9; see THIRD_PARTY_NOTICES.md). What changed from that script, and why:

- Grade 8.8 strengths depend on the size (ISO 898-1 lists lower values up to 16 mm); the script used the M16-M36 row
  for every size, about 3 % high below M16.
- No silent defaults for the joint constant C or the preload fraction: the caller states both. C can be computed
  with ``validation.bolted_joint`` (VDI 2230 compliances) rather than assumed (the script's 0.25).
- The shaft endurance limit comes from ``validation.shaft_fatigue`` (Shigley 11th ed. Marin factors, tested against
  the solutions manual); the script cited the 11th edition but used the 10th's surface factor.
- The Lewis form factor raises outside its table (12-400 teeth) instead of clamping to the end value.
- The fillet-weld result says the base metal still needs its own check.

Every function returns a dict: the inputs, the intermediate values, and ``checks``, each with a PASS/FAIL status
against its stated target. Units: N, mm, MPa, N mm, rev/min, hours.

Sources (all fetched and read, 2026-12-05; none quoted from memory; ``tests/test_calcs.py`` checks each):

- ISO 898-1:2013 Table 3 (property classes; 8.8 split at d = 16 mm; 9.8 for d <= 16 mm only) and Table 4 (nominal
  stress areas), from the standard's preview (cdn.standards.iteh.ai, ISO-898-1-2013.pdf); Fastenal's "Mechanical
  Properties of Metric Fasteners" for the coarse pitches and As = 0.7854 ((d2 + d3)/2)^2.
- Shigley (Budynas, Nisbett), McGraw-Hill lecture slides (c) 2012 as hosted by ITU and Philadelphia University:
  Table 8-17 (bolt endurance strengths), Tables 9-2/9-3/9-4 (weld groups, electrodes, allowables), Tables 10-4/10-5
  (spring wire), Example 10-1; eqs 8-28 to 8-30. Table 14-2 (Lewis Y) and eqs 14-6a-d (Barth Kv) from McGraw-Hill's
  free sample of Budynas chapter 14 (10th ed., SI).
- Worked results: Shigley's 11th-ed. chapter-8 and 10th-ed. chapter-11 solutions manuals (Oakland University
  copies), problems 8-33, 11-8 and 11-10.
- ISO 281:2007 a1: see ISO281_A1.
"""

from __future__ import annotations

import math

from validation import shaft_fatigue

# ISO 898-1 property classes: proof strength Sp, minimum tensile Sut, yield Sy (MPa); 8.8 by size range.
# Fully corrected endurance strength Se for rolled threads, Shigley Table 8-17 (MPa).
ISO_BOLT_GRADES = {
    "8.8": {"small": {"Sp": 580.0, "Sut": 800.0, "Sy": 640.0}, "large": {"Sp": 600.0, "Sut": 830.0, "Sy": 660.0},
            "Se": 129.0},
    "9.8": {"small": {"Sp": 650.0, "Sut": 900.0, "Sy": 720.0}, "Se": 140.0},  # ISO 898-1: d <= 16 mm only
    "10.9": {"all": {"Sp": 830.0, "Sut": 1040.0, "Sy": 940.0}, "Se": 162.0},
    "12.9": {"all": {"Sp": 970.0, "Sut": 1220.0, "Sy": 1100.0}, "Se": 190.0},
}
# ISO metric coarse threads: nominal diameter and pitch (mm). The tensile stress area is computed from them
# (ISO 898-1: As = pi/4 ((d2 + d3)/2)^2 = pi/4 (d - 0.9382 P)^2), not tabulated.
METRIC_COARSE = {"M3": (3, 0.5), "M4": (4, 0.7), "M5": (5, 0.8), "M6": (6, 1.0), "M8": (8, 1.25), "M10": (10, 1.5),
                 "M12": (12, 1.75), "M14": (14, 2.0), "M16": (16, 2.0), "M20": (20, 2.5), "M24": (24, 3.0),
                 "M30": (30, 3.5), "M36": (36, 4.0)}
# ISO 281:2007 life-modification factor for reliability (the basic rating life is at 90 %), as NSK's "Explanation of
# ISO 281: 2007" prints it (nsk.com knowledge base, bearing life calculation tool) and JTEKT quotes from JIS B 1518:2013;
# fetched 2026-12-05. The 1990 edition (Amd. 2:2000) had lower values, 0.62 / 0.53 / 0.44 / 0.33 / 0.21 at 95-99 %:
# quote the edition a client's specification names.
ISO281_A1 = {0.90: 1.0, 0.95: 0.64, 0.96: 0.55, 0.97: 0.47, 0.98: 0.37, 0.99: 0.25, 0.992: 0.22, 0.994: 0.19,
             0.996: 0.16, 0.998: 0.12, 0.999: 0.093, 0.9992: 0.087, 0.9994: 0.08, 0.9995: 0.077}
# Spring wire, Shigley Table 10-4 (Sut = A / d^m, d mm, A MPa mm^m) and Table 10-5 shear modulus G (MPa).
SPRING_WIRE = {
    "music-wire": {"A": 2211.0, "m": 0.145, "G": 81700.0},
    "oil-tempered": {"A": 1855.0, "m": 0.187, "G": 77200.0},
    "hard-drawn": {"A": 1783.0, "m": 0.190, "G": 80000.0},
    "chrome-vanadium": {"A": 2005.0, "m": 0.168, "G": 77200.0},
    "chrome-silicon": {"A": 1974.0, "m": 0.108, "G": 77200.0},
}
# Weld metal minimum tensile strength by AWS electrode, Shigley Table 9-3 (MPa).
ELECTRODE_SUT = {"E60": 427.0, "E70": 482.0, "E80": 551.0, "E90": 620.0, "E100": 689.0, "E120": 827.0}
# Lewis form factor, 20 deg full-depth spur teeth, Shigley Table 14-2.
LEWIS_Y_20DEG = ((12, .245), (13, .261), (14, .277), (15, .290), (16, .296), (17, .303), (18, .309), (19, .314),
                 (20, .322), (21, .328), (22, .331), (24, .337), (26, .346), (28, .353), (30, .359), (34, .371),
                 (38, .384), (43, .397), (50, .409), (60, .422), (75, .435), (100, .447), (150, .460), (300, .472),
                 (400, .480))


def check(name: str, value: float, target: float, higher_is_better: bool = True) -> dict:
    ok = (value >= target if higher_is_better else value <= target) and not math.isnan(value)
    return {"check": name, "value": value, "target": target, "status": "PASS" if ok else "FAIL"}


def tensile_stress_area(size: str) -> float:
    d, p = METRIC_COARSE[size]
    return math.pi / 4.0 * (d - 0.9382 * p) ** 2


def bolt_grade(grade: str, d_mm: float) -> dict:
    g = ISO_BOLT_GRADES[grade]
    if "all" in g:
        row = g["all"]
    elif d_mm <= 16.0:
        row = g["small"]
    elif "large" in g:
        row = g["large"]
    else:
        raise ValueError(f"ISO 898-1 defines class {grade} for d <= 16 mm only")
    return {**row, "Se": g["Se"]}


def bolt_tension(size: str, grade: str, load_N: float, C: float, preload_frac: float, *, n_bolts: int = 1,
                 fatigue: bool = False, target: float = 1.5) -> dict:
    """Preloaded bolts sharing an external tensile load (Shigley ch. 8).

    C: joint constant kb / (kb + km), stated (0.15-0.25 is typical of steel on steel without a gasket; compute it
    with validation.bolted_joint where the geometry is known). preload_frac: Fi / (At Sp), Shigley's 0.75 for
    reusable joints, 0.90 for permanent ones. fatigue: the load cycles between 0 and P (Goodman, eq 8-38 form).
    """
    if not 0.0 < C < 1.0:
        raise ValueError("C must lie between 0 and 1")
    d, _ = METRIC_COARSE[size]
    g = bolt_grade(grade, d)
    At = tensile_stress_area(size)
    Fi = preload_frac * At * g["Sp"]
    P = load_N / n_bolts
    n_L = (g["Sp"] * At - Fi) / (C * P) if P > 0 else math.inf
    n_0 = Fi / (P * (1.0 - C)) if P > 0 else math.inf
    values = {"At_mm2": At, **{f"{k}_MPa": v for k, v in g.items()}, "Fi_N": Fi, "P_per_bolt_N": P,
              "bolt_stress_max_MPa": (C * P + Fi) / At}
    checks = [check("load factor against proof, n_L = (Sp At - Fi) / (C P)", n_L, target),
              check("separation factor, n_0 = Fi / (P (1 - C))", n_0, target)]
    if fatigue:
        sa = C * P / (2.0 * At)
        si = Fi / At
        sm = sa + si
        n_f = g["Se"] * (g["Sut"] - si) / (g["Sut"] * sa + g["Se"] * (sm - si))
        values |= {"sigma_a_MPa": sa, "sigma_i_MPa": si}
        checks.append(check("Goodman fatigue factor n_f", n_f, target))
    return {"inputs": {"size": size, "grade": grade, "load_N": load_N, "n_bolts": n_bolts, "C": C,
                       "preload_frac": preload_frac, "fatigue": fatigue, "target": target},
            "values": values, "checks": checks,
            "method": "Shigley ch. 8: Fi = k At Sp; n_L, n_0; Goodman with Se from Table 8-17 (rolled threads)"}


def _life_exponent(kind: str) -> float:
    return {"ball": 3.0, "roller": 10.0 / 3.0}[kind]


def bearing_life(C_N: float, P_N: float, rpm: float, *, kind: str = "ball", reliability: float = 0.90,
                 a_f: float = 1.0, target_hours: float | None = None) -> dict:
    """ISO 281 basic rating life L = a1 (C / (a_f P))^p 1e6 rev; a_f is the application (load) factor."""
    p = _life_exponent(kind)
    a1 = ISO281_A1[reliability]
    P = a_f * P_N
    revs = a1 * (C_N / P) ** p * 1e6
    hours = revs / (60.0 * rpm)
    out = {"inputs": {"C_N": C_N, "P_N": P_N, "rpm": rpm, "kind": kind, "reliability": reliability, "a_f": a_f},
           "values": {"a1": a1, "life_exponent": p, "P_design_N": P, "life_rev": revs, "life_h": hours},
           "checks": [], "method": "ISO 281 basic rating life with the a1 reliability factor"}
    if target_hours is not None:
        out["checks"].append(check("life against target hours", hours, target_hours))
    return out


def bearing_required_rating(P_N: float, rpm: float, hours: float, *, kind: str = "ball", reliability: float = 0.90,
                            a_f: float = 1.0) -> dict:
    """Catalog dynamic rating C (rated at 1e6 rev) needed for `hours` at `rpm`."""
    p = _life_exponent(kind)
    a1 = ISO281_A1[reliability]
    revs = hours * 60.0 * rpm
    C = a_f * P_N * (revs / (a1 * 1e6)) ** (1.0 / p)
    return {"inputs": {"P_N": P_N, "rpm": rpm, "hours": hours, "kind": kind, "reliability": reliability, "a_f": a_f},
            "values": {"a1": a1, "life_exponent": p, "life_rev": revs, "C_required_N": C}, "checks": [],
            "method": "ISO 281 basic rating life, solved for C"}


def compression_spring(d_mm: float, D_mm: float, Na: float, F_N: float, *, material: str = "music-wire",
                       ssy_frac: float = 0.45, G_MPa: float | None = None, F_solid_N: float | None = None,
                       target: float = 1.2) -> dict:
    """Helical compression spring, static (Shigley ch. 10): Bergstrasser factor, Sut = A / d^m, Ssy = ssy_frac Sut.

    ssy_frac 0.45 is Shigley's (Joerres) value for cold-drawn carbon steel and music wire without set removal; use
    0.50 for hardened and tempered carbon and low-alloy steels. G defaults to Table 10-5's value for the material,
    which varies a little with wire size: pass it to use the size-specific one.
    """
    w = SPRING_WIRE[material]
    G = w["G"] if G_MPa is None else G_MPa
    C = D_mm / d_mm
    KB = (4.0 * C + 2.0) / (4.0 * C - 3.0)
    Sut = w["A"] / d_mm ** w["m"]
    Ssy = ssy_frac * Sut
    k = d_mm ** 4 * G / (8.0 * D_mm ** 3 * Na)
    tau = KB * 8.0 * F_N * D_mm / (math.pi * d_mm ** 3)
    F_yield = Ssy * math.pi * d_mm ** 3 / (8.0 * KB * D_mm)
    checks = [check("spring index C >= 4", C, 4.0), check("spring index C <= 12", C, 12.0, higher_is_better=False),
              check("static shear safety Ssy / tau", Ssy / tau, target)]
    if F_solid_N is not None:
        tau_s = KB * 8.0 * F_solid_N * D_mm / (math.pi * d_mm ** 3)
        checks.append(check("safety at solid height Ssy / tau_s", Ssy / tau_s, 1.2))
    return {"inputs": {"d_mm": d_mm, "D_mm": D_mm, "Na": Na, "F_N": F_N, "material": material, "ssy_frac": ssy_frac,
                       "G_MPa": G, "F_solid_N": F_solid_N, "target": target},
            "values": {"C": C, "KB": KB, "Sut_MPa": Sut, "Ssy_MPa": Ssy, "k_N_per_mm": k, "tau_MPa": tau,
                       "deflection_mm": F_N / k, "F_at_yield_N": F_yield},
            "checks": checks, "method": "Shigley ch. 10: Bergstrasser KB, Sut = A / d^m (Table 10-4)"}


def fillet_weld(F_N: float, h_mm: float, L_mm: float, *, electrode: str = "E70", M_Nmm: float = 0.0,
                Iu_mm3: float | None = None, c_mm: float | None = None, target: float = 1.0) -> dict:
    """Fillet weld treated as a line: primary shear F / (0.707 h L), plus bending M c / (0.707 h Iu) if M is given.

    Allowable shear on the throat 0.30 Sut of the electrode (AISC, as in Shigley Table 9-4). The adjacent base metal
    has its own allowable (0.40 Sy in shear, AISC) and is not checked here.
    """
    allow = 0.30 * ELECTRODE_SUT[electrode]
    throat = 0.707 * h_mm
    tau1 = F_N / (throat * L_mm)
    values = {"throat_mm": throat, "tau_primary_MPa": tau1, "allowable_MPa": allow}
    tau = tau1
    if M_Nmm:
        if Iu_mm3 is None or c_mm is None:
            raise ValueError("bending needs the weld group's unit second moment Iu (mm^3) and c (mm)")
        tau2 = M_Nmm * c_mm / (throat * Iu_mm3)
        tau = math.hypot(tau1, tau2)
        values["tau_bending_MPa"] = tau2
    values["tau_combined_MPa"] = tau
    return {"inputs": {"F_N": F_N, "h_mm": h_mm, "L_mm": L_mm, "electrode": electrode, "M_Nmm": M_Nmm,
                       "Iu_mm3": Iu_mm3, "c_mm": c_mm, "target": target},
            "values": values, "checks": [check("weld metal safety allowable / tau", allow / tau, target)],
            "method": "Shigley ch. 9 weld-as-a-line; AISC allowable 0.30 Sut on the throat; base metal not checked"}


def lewis_form_factor(N: int) -> float:
    if not LEWIS_Y_20DEG[0][0] <= N <= LEWIS_Y_20DEG[-1][0]:
        raise ValueError("Lewis table covers 12-400 teeth")
    for (n0, y0), (n1, y1) in zip(LEWIS_Y_20DEG, LEWIS_Y_20DEG[1:]):
        if n0 <= N <= n1:
            return y0 + (y1 - y0) * (N - n0) / (n1 - n0)
    raise AssertionError


def barth_kv(V_m_s: float, profile: str) -> float:
    return {"cast": (3.05 + V_m_s) / 3.05, "cut": (6.1 + V_m_s) / 6.1,
            "hobbed": (3.56 + math.sqrt(V_m_s)) / 3.56,
            "ground": math.sqrt((5.56 + math.sqrt(V_m_s)) / 5.56)}[profile]


def lewis_gear(module_mm: float, N: int, face_mm: float, T_Nmm: float, rpm: float, Sy_MPa: float, *,
               profile: str = "cut", target: float = 2.0) -> dict:
    """Spur-gear tooth bending by the Lewis equation with Barth's velocity factor: a screen only.

    A final design uses AGMA 2001 or ISO 6336 (both paid standards; not used here).
    """
    d = module_mm * N
    Wt = 2.0 * T_Nmm / d
    V = math.pi * d * rpm / 60000.0
    Kv = barth_kv(V, profile)
    Y = lewis_form_factor(N)
    sigma = Kv * Wt / (face_mm * module_mm * Y)
    p = math.pi * module_mm
    return {"inputs": {"module_mm": module_mm, "N": N, "face_mm": face_mm, "T_Nmm": T_Nmm, "rpm": rpm,
                       "Sy_MPa": Sy_MPa, "profile": profile, "target": target},
            "values": {"pitch_diameter_mm": d, "Wt_N": Wt, "V_m_s": V, "Kv": Kv, "Y": Y, "sigma_MPa": sigma},
            "checks": [check("Lewis bending safety Sy / sigma", Sy_MPa / sigma, target),
                       check("face width >= 3 p", face_mm, 3.0 * p),
                       check("face width <= 5 p", face_mm, 5.0 * p, higher_is_better=False)],
            "method": "Lewis sigma = Kv Wt / (F m Y), Barth Kv (Shigley ch. 14); screening only"}


def shaft_diameter(Sut_MPa: float, Sy_MPa: float, n: float, *, Ma_Nmm: float = 0.0, Mm_Nmm: float = 0.0,
                   Ta_Nmm: float = 0.0, Tm_Nmm: float = 0.0, Kf: float = 1.0, Kfs: float = 1.0,
                   d_guess_mm: float = 25.0, edition: str = "shigley11", ke: float = 1.0) -> dict:
    """Smallest diameter meeting a DE-Goodman factor n (Shigley eq 7-8), the size factor iterated on d.

    Machined surface (validation.shaft_fatigue.endurance_limit); kc = kd = 1. Kf, Kfs are stated (first pass:
    Kf = Kt). Round up to a stock size, then re-check the notch at the real fillet with validation.shaft_fatigue.
    """
    A = math.sqrt(4.0 * (Kf * Ma_Nmm) ** 2 + 3.0 * (Kfs * Ta_Nmm) ** 2)
    B = math.sqrt(4.0 * (Kf * Mm_Nmm) ** 2 + 3.0 * (Kfs * Tm_Nmm) ** 2)
    d = d_guess_mm
    for _ in range(100):
        se = shaft_fatigue.endurance_limit(Sut_MPa, d, edition, ke)
        d_new = (16.0 * n / math.pi * (A / se["Se"] + B / Sut_MPa)) ** (1.0 / 3.0)
        if abs(d_new - d) < 1e-6:
            break
        d = d_new
    else:
        raise RuntimeError("shaft diameter iteration did not settle")
    d = d_new
    se = shaft_fatigue.endurance_limit(Sut_MPa, d, edition, ke)
    s_vm_max = math.sqrt((32.0 * Kf * (Mm_Nmm + Ma_Nmm) / (math.pi * d ** 3)) ** 2
                         + 3.0 * (16.0 * Kfs * (Tm_Nmm + Ta_Nmm) / (math.pi * d ** 3)) ** 2)
    return {"inputs": {"Sut_MPa": Sut_MPa, "Sy_MPa": Sy_MPa, "n": n, "Ma_Nmm": Ma_Nmm, "Mm_Nmm": Mm_Nmm,
                       "Ta_Nmm": Ta_Nmm, "Tm_Nmm": Tm_Nmm, "Kf": Kf, "Kfs": Kfs, "edition": edition, "ke": ke},
            "values": {"d_required_mm": d, **{f"{k}": v for k, v in se.items()}, "sigma_vm_max_MPa": s_vm_max},
            "checks": [check("first-cycle yield n_y = Sy / sigma'max", Sy_MPa / s_vm_max, 1.0)],
            "method": "DE-Goodman (Shigley eq 7-8), kb iterated on d; first-cycle yield (eq 7-15, 7-16)"}
