"""Study 4 part 2: the bracket arm bolted flat on a mounting pad under a clamp plate, CalculiX, half model.

Geometry (mm), as models/cad/bracket_arm.py: x along the arm from the pad's edge (x = 0, part 1's clamp line) to the
tip (x = free length); y across the width, the half model y >= 0 with the symmetry plane y = 0 (flapwise bending and
the other symmetric modes; part 1's in-plane and torsion modes are 3.5 x and more above the first); z up, the pad's top
(mounting) face at z = 0. Three parts, each a structured box of 8-node bricks with incompatible modes (C3D8I): the bar
(x from -clamped length to the free length), the clamp plate on it over the clamped length, the pad below (fixed on
its bottom face: it stands for the customer's structure). Bolt holes are not cut (stated: they sit inside the clamp,
where the bar is held on both faces).

Bolts (two, on y = 0): each a two-node axial spring (SPRINGA, half the bolt's stiffness E A_t / L_b, L_b from under
the head to the middle of the thread engagement) between two rigid bodies: the head's bearing footprint (clamp-plate
top nodes inside the washer's outer radius) and the engaged thread (pad nodes inside the screw's radius, from one
thread pitch below the mounting face to the engagement depth). The preload is a force pair on the two rigid bodies'
reference nodes; the spring takes its share, so the backend scales the pair to the target clamp force. (T3D2 trusses
shrunk thermally were tried first: CalculiX expands them into solid elements tied by rotation constraints, and with
the rigid bodies and contact the Newton iterations stalled, 2026-11-28 scratch tests.)

Variants:
  ideal    part 1's model on this mesh: the overhang alone, its root face x = 0 fixed;
  bonded   the joint with both interfaces tied (*TIE): the stiffest a real joint can be (upper bound);
  contact  surface-to-surface penalty contact with Coulomb friction on both interfaces, preloaded, then modes about
           the preloaded state (*FREQUENCY, PERTURBATION: the contact springs linearised where closed). Run twice by
           the backend: "slip" at the friction coefficient (the points the preload left at the friction limit are
           linearised with CalculiX's slip tangent: unsymmetric, a joint that keeps sliding: the lower bound) and
           "stick" at stick_friction_coefficient, high enough that no point slips (a joint whose interface sticks
           when the vibration reverses: symmetric). Found in the smoke run (2026-11-28): with mu 0.2, 84 % of the
           points sat at the limit after the preload and the root's compliance broke reciprocity by 99 %.
Contact steps: 1 preload, the bar's and the clamp plate's end nodes held in x (nothing else holds them before the
contact grips); 2 the same load with those holds released (friction now holds them); 3 modes (perturbation); 4 a
small tip force and 5 a tip couple, both perturbation steps about the preloaded state (the root's 2 x 2 compliance
for the beam check, linearised as the modes are). The bonded variant: 1 preload, 2 modes, 3 tip force, 4 couple. The bar and the clamp plate start overlapping their
neighbours by initial_overlap_mm, so the contact is closed from the first iteration.

Units: N, mm, tonne, s. Every float in the deck is a Python float (numpy 2 prints np.float64(...)).
"""

from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

PARAMS = ("free_length_mm", "width_mm", "thickness_mm", "bolt_edge_mm", "bolt_pitch_mm", "clamp_thickness_mm",
          "pad_depth_mm", "pad_width_mm", "pad_behind_mm", "bolt_diameter_mm", "bolt_stress_area_mm2",
          "washer_od_mm", "washer_thickness_mm", "thread_pitch_mm", "screw_length_mm", "preload_N",
          "youngs_modulus_MPa", "poisson_ratio", "density_t_per_mm3", "friction_coefficient",
          "stick_friction_coefficient", "penalty_factor", "initial_overlap_mm", "mesh_scale", "n_modes", "tip_load_N")

TOL = 1e-9


def g(v) -> str:
    """A deck number: 14 significant digits, so a field is at most 20 characters (CalculiX rejects a longer one:
    repr's '-1.812609019796174e-15' stopped the first smoke run's couple step)."""
    s = f"{float(v):.14g}"
    return s if any(c in s for c in ".en") else s + "."      # a decimal point, as *SPRING needs


def geometry(p: dict) -> dict:
    f = {k: float(p[k]) for k in PARAMS if k not in ("n_modes",)}
    lc = 2 * f["bolt_edge_mm"] + f["bolt_pitch_mm"]
    t, tc = f["thickness_mm"], f["clamp_thickness_mm"]
    eng = f["screw_length_mm"] - f["washer_thickness_mm"] - tc - t
    if eng <= f["thread_pitch_mm"]:
        raise ValueError(f"thread engagement {eng:.2f} mm is not more than one pitch")
    bolts = (-f["bolt_edge_mm"], -f["bolt_edge_mm"] - f["bolt_pitch_mm"])
    lb = f["washer_thickness_mm"] + tc + t + eng / 2
    return {**f, "lc": lc, "engagement": eng, "bolts_x": bolts, "bolt_length": lb,
            "k_bolt": f["youngs_modulus_MPa"] * f["bolt_stress_area_mm2"] / lb}


def _axis(segments) -> np.ndarray:
    out: list[float] = []
    for a, b, n in segments:
        pts = np.linspace(a, b, max(1, int(math.ceil(n - 1e-9))) + 1)
        out.extend(pts if not out else pts[1:])
    return np.array([float(v) for v in out])


class Mesh:
    def __init__(self):
        self.nodes: dict[int, tuple[float, float, float]] = {}
        self.part: dict[int, str] = {}
        self.elems: dict[int, tuple[str, list[int]]] = {}
        self.nn, self.ne = 1, 1

    def box(self, name, xs, ys, zs):
        idx = np.zeros((len(xs), len(ys), len(zs)), dtype=int)
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                for k, z in enumerate(zs):
                    idx[i, j, k] = self.nn
                    self.nodes[self.nn] = (float(x), float(y), float(z))
                    self.part[self.nn] = name
                    self.nn += 1
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                for k in range(len(zs) - 1):
                    self.elems[self.ne] = (name, [int(v) for v in (
                        idx[i, j, k], idx[i + 1, j, k], idx[i + 1, j + 1, k], idx[i, j + 1, k],
                        idx[i, j, k + 1], idx[i + 1, j, k + 1], idx[i + 1, j + 1, k + 1], idx[i, j + 1, k + 1])])
                    self.ne += 1

    def add_node(self, xyz, part="REF") -> int:
        n = self.nn
        self.nodes[n] = tuple(float(v) for v in xyz)
        self.part[n] = part
        self.nn += 1
        return n

    def faces(self, part, face, pred) -> list[str]:
        out = []
        for e, (p, c) in self.elems.items():
            if p == part:
                xs = [self.nodes[n][0] for n in c]
                zs = [self.nodes[n][2] for n in c]
                if pred(float(np.mean(xs)), min(zs), max(zs)):
                    out.append(f"{e}, {face}")
        return out


def element_sizes(p: dict) -> dict:
    """Target element sizes (mm) at mesh_scale 1, divided by the scale."""
    s = float(p["mesh_scale"])
    return {"clamp_x": 1.5 / s, "free_x": 2.5 / s, "y": 2.5 / s, "z_bar": float(p["thickness_mm"]) / (4 * s),
            "pad_z": 2.5 / s, "clamp_z": float(p["clamp_thickness_mm"]) / (3 * s)}


def penalty_stiffness(p: dict) -> float:
    """The contact's normal penalty stiffness (N/mm^3); the stick slope is a tenth of it. penalty_N_per_mm3 when the
    case sets it above 0: held fixed across meshes, so a mesh study changes only the discretisation. Otherwise
    penalty_factor x E / h at the clamp's element size (10 E / h doubles from mesh_scale 1 to 2: the interface
    stiffens with the mesh; bracket_bolted's stock bar then looked divergent, 2026-11-28)."""
    k = float(p.get("penalty_N_per_mm3", 0.0) or 0.0)
    if k > 0:
        return k
    return float(p["penalty_factor"]) * float(p["youngs_modulus_MPa"]) / element_sizes(p)["clamp_x"]


def build_mesh(p: dict, variant: str) -> tuple[Mesh, dict]:
    G, h = geometry(p), element_sizes(p)
    L, w2, t, lc, tc = G["free_length_mm"], G["width_mm"] / 2, G["thickness_mm"], G["lc"], G["clamp_thickness_mm"]
    m = Mesh()
    ov = G["initial_overlap_mm"] if variant == "contact" else 0.0
    ys = _axis([(0.0, w2, w2 / h["y"])])
    zs = _axis([(0.0, t, t / h["z_bar"])]) - ov
    if variant == "ideal":
        m.box("BAR", _axis([(0.0, L, L / h["free_x"])]), ys, zs)
        return m, {"overlap": 0.0}
    m.box("BAR", _axis([(-lc, 0.0, lc / h["clamp_x"]), (0.0, L, L / h["free_x"])]), ys, zs)
    # the pad and the clamp plate on their own grids (not matching the bar's: the contact and the tie map them)
    hp = 1.12 * h["clamp_x"]
    m.box("PAD", _axis([(-lc - G["pad_behind_mm"], -lc, G["pad_behind_mm"] / hp), (-lc, 0.0, lc / hp)]),
          _axis([(0.0, G["pad_width_mm"] / 2, G["pad_width_mm"] / 2 / h["y"])]),
          _axis([(-G["pad_depth_mm"], 0.0, G["pad_depth_mm"] / h["pad_z"])]))
    m.box("CLAMP", _axis([(-lc, 0.0, lc / (1.25 * h["clamp_x"]))]), _axis([(0.0, w2, w2 / (1.25 * h["y"]))]),
          _axis([(t, t + tc, tc / h["clamp_z"])]) - 2 * ov)
    return m, {"overlap": ov}


def write_deck(p: dict, variant: str, deck: Path, applied_preload_N: float | None = None,
               friction: float | None = None) -> dict:
    """Write the CalculiX deck for one variant (contact: friction overrides friction_coefficient); return the node
    sets the post-processing reads."""
    G = geometry(p)
    m, info = build_mesh(p, variant)
    L, w2, t, tc = G["free_length_mm"], G["width_mm"] / 2, G["thickness_mm"], G["clamp_thickness_mm"]
    E, nu, rho = G["youngs_modulus_MPa"], G["poisson_ratio"], G["density_t_per_mm3"]
    nmodes = int(p["n_modes"])
    ov = info["overlap"]
    bar = [n for n in m.nodes if m.part[n] == "BAR"]
    root = sorted(n for n in bar if abs(m.nodes[n][0]) < TOL)
    tip = sorted(n for n in bar if abs(m.nodes[n][0] - L) < TOL)
    lines = ["*HEADING", f"bracket arm bolted, {variant}"]
    dep: set[int] = set()
    extra, sets, pins = {}, {}, []
    if variant != "ideal":
        for b, xb in enumerate(G["bolts_x"]):
            zt = t + tc - 2 * ov
            head = [n for n in m.nodes if m.part[n] == "CLAMP" and abs(m.nodes[n][2] - zt) < 1e-6
                    and (m.nodes[n][0] - xb) ** 2 + m.nodes[n][1] ** 2 <= (G["washer_od_mm"] / 2) ** 2 + 1e-9]
            z0, z1 = -G["engagement"], -G["thread_pitch_mm"]
            thr = [n for n in m.nodes if m.part[n] == "PAD" and z0 - 1e-9 <= m.nodes[n][2] <= z1 + 1e-9
                   and (m.nodes[n][0] - xb) ** 2 + m.nodes[n][1] ** 2 <= (G["bolt_diameter_mm"] / 2) ** 2 + 1e-9]
            if len(head) < 3 or len(thr) < 2:
                raise ValueError(f"bolt {b}: {len(head)} head and {len(thr)} thread nodes; refine the mesh")
            extra[f"H{b}"] = m.add_node((xb, 0.0, zt))
            extra[f"R{b}"] = m.add_node((xb, 0.0, 0.5 * (z0 + z1)))
            for key in ("HR", "HQ", "RR", "RQ"):          # reference and rotation nodes of the two rigid bodies
                extra[f"{key}{b}"] = m.add_node((xb, 0.0, zt + 1.0 if key[0] == "H" else z0 - 1.0))
            sets[f"HEAD{b}"] = head + [extra[f"H{b}"]]
            sets[f"THR{b}"] = thr + [extra[f"R{b}"]]
            dep.update(sets[f"HEAD{b}"] + sets[f"THR{b}"])
    lines.append("*NODE")
    lines += [f"{n}, {g(x)}, {g(y)}, {g(z)}" for n, (x, y, z) in m.nodes.items()]
    for part in ("BAR", "PAD", "CLAMP"):
        ids = [e for e, v in m.elems.items() if v[0] == part]
        if ids:
            lines.append(f"*ELEMENT, TYPE=C3D8I, ELSET={part}")
            lines += [f"{e}, " + ", ".join(str(c) for c in m.elems[e][1]) for e in ids]
    lines += ["*MATERIAL, NAME=STEEL", "*ELASTIC", f"{g(E)}, {g(nu)}", "*DENSITY", g(rho)]
    for part in ("BAR", "PAD", "CLAMP"):
        if any(v[0] == part for v in m.elems.values()):
            lines.append(f"*SOLID SECTION, ELSET={part}, MATERIAL=STEEL")

    def nset(name, ids):
        ids = list(ids)
        lines.append(f"*NSET, NSET={name}")
        lines.extend(", ".join(str(v) for v in ids[i:i + 12]) for i in range(0, len(ids), 12))

    nset("ROOT", root)
    nset("TIP", tip)
    if variant != "ideal":
        ne = m.ne
        lines.append("*ELEMENT, TYPE=SPRINGA, ELSET=BOLTS")
        for b in range(2):
            lines.append(f"{ne + b}, {extra[f'H{b}']}, {extra[f'R{b}']}")
        lines += ["*SPRING, ELSET=BOLTS", "", g(G["k_bolt"] / 2)]       # half model: half the bolt
        for b in range(2):
            nset(f"HEAD{b}", sets[f"HEAD{b}"])
            nset(f"THR{b}", sets[f"THR{b}"])
            lines += [f"*RIGID BODY, NSET=HEAD{b}, REF NODE={extra[f'HR{b}']}, ROT NODE={extra[f'HQ{b}']}",
                      f"*RIGID BODY, NSET=THR{b}, REF NODE={extra[f'RR{b}']}, ROT NODE={extra[f'RQ{b}']}"]
        nset("BOLTN", [extra[f"{k}{b}"] for b in range(2) for k in ("H", "R")])
        nset("ROTN", [extra[f"{k}{b}"] for b in range(2) for k in ("HQ", "RQ")])
        lc = G["lc"]
        surf = {"PADTOP": m.faces("PAD", "S2", lambda cx, z0, z1: abs(z1) < 1e-6),
                "BARBOT": m.faces("BAR", "S1", lambda cx, z0, z1: abs(z0 + ov) < 1e-6 and cx < 0),
                "BARTOP": m.faces("BAR", "S2", lambda cx, z0, z1: abs(z1 - t + ov) < 1e-6 and cx < 0),
                "CLBOT": m.faces("CLAMP", "S1", lambda cx, z0, z1: abs(z0 - t + 2 * ov) < 1e-6)}
        for k, v in surf.items():
            lines += [f"*SURFACE, NAME={k}, TYPE=ELEMENT"] + v
        if variant == "bonded":
            for k in ("BARBOT", "CLBOT"):
                for row in surf[k]:
                    dep.update(m.elems[int(row.split(",")[0])][1])
            lines += ["*TIE, NAME=T1, ADJUST=NO, POSITION TOLERANCE=0.01", "BARBOT, PADTOP",
                      "*TIE, NAME=T2, ADJUST=NO, POSITION TOLERANCE=0.01", "CLBOT, BARTOP"]
        else:
            K = penalty_stiffness(p)
            lines += ["*SURFACE INTERACTION, NAME=SI", "*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR", g(K),
                      "*FRICTION", f"{g(G['friction_coefficient'] if friction is None else friction)}, {g(K / 10)}",
                      "*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE", "BARBOT, PADTOP",
                      "*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE", "CLBOT, BARTOP"]
            info["penalty_N_per_mm3"] = K
        base = [n for n in m.nodes if m.part[n] == "PAD" and abs(m.nodes[n][2] + G["pad_depth_mm"]) < 1e-9]
        nset("BASE", base)
        # x holds for the preload step: the bar's and the clamp plate's end nodes on y = 0 at their far ends
        pins = [min((n for n in m.nodes if m.part[n] == part and abs(m.nodes[n][1]) < 1e-9),
                    key=lambda n: (m.nodes[n][0], abs(m.nodes[n][2] - zc))) for part, zc in (("BAR", 0.0),
                                                                                          ("CLAMP", t + tc))]
        nset("PINS", pins)
    sym = [n for n, (x, y, z) in m.nodes.items() if abs(y) < 1e-9 and n not in dep]
    nset("SYM", sym)
    tipload = float(p["tip_load_N"]) / 2 / len(tip)      # half model: half the load, spread over the tip face nodes
    tip_lines = ["*CLOAD"] + [f"{n}, 3, {g(tipload)}" for n in tip]
    # the tip couple M = tip load x free length (half model: half), as axial forces linear through the thickness,
    # bottom fibres pulled out: it bends the arm the same way as the tip load (root rotation positive)
    zt = np.array([m.nodes[n][2] for n in tip])
    zc = float(zt.mean())
    den = float(((zt - zc) ** 2).sum())
    Mh = float(p["tip_load_N"]) * L / 2
    couple_lines = ["*CLOAD"] + [f"{n}, 3, 0.0" for n in tip] + \
        [f"{n}, 1, {g(-Mh * (m.nodes[n][2] - zc) / den)}" for n in tip]
    outs = ["*NODE PRINT, NSET=ROOT", "U", "*NODE PRINT, NSET=TIP", "U"]
    if variant == "ideal":
        lines += ["*BOUNDARY", "ROOT, 1, 3", "SYM, 2, 2",
                  "*STEP", "*FREQUENCY", str(nmodes), "*END STEP",
                  "*STEP", "*STATIC"] + tip_lines + outs + ["*END STEP",
                  "*STEP", "*STATIC"] + couple_lines + outs + ["*END STEP"]
        info.update(steps={"freq": 1, "tip": 2, "couple": 3})
    else:
        F = float(applied_preload_N if applied_preload_N is not None else p["preload_N"]) / 2   # half model
        pre = ["*CLOAD"] + [f"{extra[f'HR{b}']}, 3, {g(-F)}" for b in range(2)] + \
              [f"{extra[f'RR{b}']}, 3, {g(F)}" for b in range(2)]
        bcs = ["*BOUNDARY, OP=NEW", "BASE, 1, 3", "SYM, 2, 2", "ROTN, 1, 1", "ROTN, 3, 3"]
        pre_out = ["*NODE PRINT, NSET=BOLTN", "U"] + outs
        # the root's compliance about the preloaded state, linearised as the modes are (perturbation steps print the
        # increment): the tip force (the preload stays as it was), then the tip couple (the tip force set to zero)
        perturb = ["*STEP, PERTURBATION", "*STATIC"] + tip_lines + outs + ["*END STEP",
                   "*STEP, PERTURBATION", "*STATIC"] + couple_lines + outs + ["*END STEP"]
        if variant == "bonded":
            lines += ["*STEP", "*STATIC"] + bcs + pre + pre_out + ["*END STEP",
                      "*STEP, PERTURBATION", "*FREQUENCY", str(nmodes), "*END STEP"] + perturb
            info.update(steps={"pre": 1, "freq": 2, "tip": 3, "couple": 4})
        else:
            lines += ["*STEP, INC=300", "*STATIC", "0.2, 1.0"] + bcs + ["PINS, 1, 1"] + pre + ["*END STEP",
                      "*STEP, INC=100", "*STATIC", "1.0, 1.0"] + bcs + pre_out + ["*CONTACT PRINT", "CSTR",
                                                                               "*END STEP",
                      "*STEP, PERTURBATION", "*FREQUENCY", str(nmodes), "*END STEP"] + perturb
            info.update(steps={"pre": 2, "freq": 3, "tip": 4, "couple": 5})
    deck.write_text("\n".join(lines) + "\n", encoding="utf-8")
    info.update(nodes=len(m.nodes), elements=len(m.elems), root=root, tip=tip,
                root_xyz={n: m.nodes[n] for n in root}, tip_xyz={n: m.nodes[n] for n in tip},
                k_bolt=G["k_bolt"], pins=pins,
                bolt_nodes=[extra[f"{k}{b}"] for b in range(2) for k in ("H", "R")] if extra else [])
    return info


# --------------------------------------------------------------------------- reading the .dat file
_HDR = re.compile(r"^\s*(displacements \(vx,vy,vz\)|contact stress \(slave element\+face,press,tang1,tang2\))"
                  r" for (?:set (\S+)|all contact elements) and time\s+(\S+)")


def read_blocks(dat: Path) -> list[dict]:
    lines = Path(dat).read_text(encoding="latin-1").splitlines()
    out, k = [], 0
    while k < len(lines):
        mt = _HDR.match(lines[k])
        if not mt:
            k += 1
            continue
        rows = []
        k += 1
        while k < len(lines) and not lines[k].strip():
            k += 1
        while k < len(lines) and lines[k].strip() and not _HDR.match(lines[k]):
            try:
                rows.append([float(v) for v in lines[k].split()])
            except ValueError:
                break
            k += 1
        out.append({"kind": mt.group(1).split()[0], "set": mt.group(2), "time": float(mt.group(3)),
                    "rows": np.array(rows)})
    return out


def read_frequencies(dat: Path) -> list[float]:
    """First block of eigenvalue output: the cycles/time column (a perturbation step prints no eigenvalue column)."""
    text = Path(dat).read_text(encoding="latin-1")
    i = text.find("E I G E N V A L U E   O U T P U T")
    if i < 0:
        return []
    blk = text[i:].split("P A R T I C I P A T I O N")[0]
    out = []
    for ln in blk.splitlines():
        parts = ln.split()
        if len(parts) in (4, 5) and parts[0].isdigit():
            vals = [float(v) for v in parts[1:]]
            out.append(vals[2] if len(parts) == 5 else vals[1])
    return out


def displacements(blocks, nset: str) -> list[dict[int, np.ndarray]]:
    """Every displacement block printed for a node set, in file order. The preload step prints first; the modal
    step repeats the last print request once per mode (mode shapes); the tip-load step prints last."""
    return [{int(r[0]): r[1:4] for r in b["rows"]} for b in blocks
            if b["kind"] == "displacements" and b["set"] == nset.upper()]


def contact_state(blocks, mu: float) -> dict:
    """The contact stresses at the end of the preload (the first contact print)."""
    rows = [b["rows"] for b in blocks if b["kind"] == "contact"]
    if not rows or len(rows[0]) == 0:
        return {"points": 0, "closed": 0, "slipping": 0}
    r = rows[0]
    p, tau = r[:, 2], np.hypot(r[:, 3], r[:, 4])
    closed = p > 1e-6
    slip = closed & (tau >= 0.99 * mu * p)
    return {"points": int(len(p)), "closed": int(closed.sum()), "slipping": int(slip.sum()),
            "slip_fraction": float(slip.sum() / max(1, closed.sum())), "p_max_MPa": float(p.max()),
            "p_mean_closed_MPa": float(p[closed].mean()) if closed.any() else 0.0}


def root_compliance(root_xyz: dict, du: dict[int, np.ndarray]) -> tuple[float, float]:
    """Mean deflection w and rotation theta of a cross-section (the root x = 0, or the tip): theta from the
    least-squares slope of u_x through the thickness (theta = -du_x/dz, positive when the arm tips up). At the tip
    these are work-conjugate to the tip force and the tip couple (Maxwell holds for them); at the root under contact
    the section deforms locally at the loaded corner and they are not (the smoke run, 2026-11-28)."""
    ids = list(root_xyz)
    z = np.array([root_xyz[n][2] for n in ids])
    ux = np.array([du[n][0] for n in ids])
    uz = np.array([du[n][2] for n in ids])
    slope = np.polyfit(z, ux, 1)[0]
    return float(uz.mean()), float(-slope)
