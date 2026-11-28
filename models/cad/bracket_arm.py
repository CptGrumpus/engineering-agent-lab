"""Study 4's bracket arm as a detailed assembly in CadQuery, as it would be built in the US (study 4 part 2): a flat
steel bar bolted flat on a machined mounting pad under a clamp plate, two 1/4-20 hex cap screws with hardened plain
washers threaded into the pad.

Axes (mm): x along the arm, from the pad's edge (x = 0, the analysed model's clamp line) to the tip (x = 150); y
across the width, centred; z up, the pad's top face (the mounting face) at z = 0.

From the study: the free length (150 mm from the clamp line) and, per design, the bar's section: "mm7x25" is part 1's
7 x 25 mm (machined from 5/16 in plate: 7 mm is not a US stock thickness), "in516x78" the stock 5/16 x 7/8 in A36
flat bar (frequency about t / L^2, independent of the width). The joint (US practice for a vibration-critical bolted
root, page 4 part 2): two bolts in line, 1/2 in from the pad edge and from the bar's end, 3/4 in apart (AISC J3.3's
3 d preferred spacing); a 1/4 in clamp plate over the whole clamped length, so the pad edge is the clamp line.
Standard parts, from secondary sources (the ASME standards themselves were not read): 1/4-20 UNC hex cap screw, 1 in
long, head 7/16 in across flats and 5/32 in high (ASME B18.2.1, McMaster-Carr's table); normal-fit clearance hole
0.281 in (ASME B18.2.8, as quoted); narrow plain washer 0.281 / 0.500 in, 0.063 in thick (ASME B18.21.1, McMaster-
Carr: 0.056-0.071 in). [synthetic]: the pad (3/4 in deep, 1 3/4 in wide, 3/8 in beyond the bar's end: it stands for
the customer's structure), the tapped holes' depth (5/8 in). The threads and chamfers are not drawn (the hand volumes
stay exact); the tapped holes are drawn at the screw's 1/4 in, so screw and pad touch without overlap.
"""

from __future__ import annotations

import math
from pathlib import Path

INCH = 25.4
FREE_LENGTH = 150.0

JOINT = {
    "edge": 0.5 * INCH,          # first bolt from the pad edge, and the bar's end from the second bolt
    "pitch": 0.75 * INCH,        # bolt spacing
    "clamp_t": 0.25 * INCH,      # clamp plate thickness
    "hole_d": 0.281 * INCH,      # normal-fit clearance hole, 1/4 in screw
    "d": 0.25 * INCH,            # screw nominal diameter
    "s": 0.4375 * INCH,          # head across flats
    "head_k": 0.15625 * INCH,    # head height
    "screw_l": 1.0 * INCH,       # under-head length
    "washer_id": 0.281 * INCH, "washer_od": 0.5 * INCH, "washer_t": 0.063 * INCH,
    "pad_depth": 0.75 * INCH, "pad_width": 1.75 * INCH, "pad_behind": 0.375 * INCH,
    "tap_depth": 0.625 * INCH,
}

DESIGNS = {
    "mm7x25": {"t": 7.0, "w": 25.0},
    "in516x78": {"t": 0.3125 * INCH, "w": 0.875 * INCH},
}


def clamped_length() -> float:
    return 2 * JOINT["edge"] + JOINT["pitch"]


def bolt_x() -> tuple[float, float]:
    return (-JOINT["edge"], -JOINT["edge"] - JOINT["pitch"])


def engagement(design: str) -> float:
    """Thread engagement in the pad (mm): the screw's length less the washer, clamp plate and bar."""
    j, t = JOINT, DESIGNS[design]["t"]
    return j["screw_l"] - j["washer_t"] - j["clamp_t"] - t


def hex_area(s: float) -> float:
    return math.sqrt(3) / 2 * s * s


def build(design: str = "in516x78") -> dict:
    import cadquery as cq

    j, p = JOINT, DESIGNS[design]
    t, w, lc = p["t"], p["w"], clamped_length()
    tc = j["clamp_t"]
    bar = cq.Workplane("XY").box(FREE_LENGTH + lc, w, t, centered=(False, True, False)).translate((-lc, 0, 0))
    clamp = cq.Workplane("XY").box(lc, w, tc, centered=(False, True, False)).translate((-lc, 0, t))
    pad = cq.Workplane("XY").box(lc + j["pad_behind"], j["pad_width"], j["pad_depth"],
                                 centered=(False, True, False)).translate((-lc - j["pad_behind"], 0, -j["pad_depth"]))
    parts = {}
    for i, xb in enumerate(bolt_x()):
        hole = cq.Workplane("XY").circle(j["hole_d"] / 2).extrude(t + tc + 2).translate((xb, 0, -1))
        tap = cq.Workplane("XY").circle(j["d"] / 2).extrude(j["tap_depth"] + 1).translate((xb, 0, -j["tap_depth"]))
        bar, clamp, pad = bar.cut(hole), clamp.cut(hole), pad.cut(tap)
        z_w = t + tc
        washer = cq.Workplane("XY").circle(j["washer_od"] / 2).circle(j["washer_id"] / 2).extrude(j["washer_t"]) \
            .translate((xb, 0, z_w))
        z_h = z_w + j["washer_t"]
        across_corners = 2 * j["s"] / math.sqrt(3)
        head = cq.Workplane("XY").polygon(6, across_corners).extrude(j["head_k"]).translate((xb, 0, z_h))
        shank = cq.Workplane("XY").circle(j["d"] / 2).extrude(j["screw_l"]).translate((xb, 0, z_h - j["screw_l"]))
        parts[f"screw_{i + 1}"] = head.union(shank)
        parts[f"washer_{i + 1}"] = washer
    parts = {"bar": bar, "clamp_plate": clamp, "pad": pad, **parts}
    for name, wp in parts.items():
        sol = wp.solids().vals()
        if len(sol) != 1 or not sol[0].isValid():
            raise RuntimeError(f"part {name}: {len(sol)} solids or invalid")
    return parts


def hand_volumes(design: str = "in516x78") -> dict:
    j, p = JOINT, DESIGNS[design]
    t, w, lc = p["t"], p["w"], clamped_length()
    a = lambda d: math.pi * d * d / 4  # noqa: E731
    out = {"bar": (FREE_LENGTH + lc) * w * t - 2 * a(j["hole_d"]) * t,
           "clamp_plate": lc * w * j["clamp_t"] - 2 * a(j["hole_d"]) * j["clamp_t"],
           "pad": (lc + j["pad_behind"]) * j["pad_width"] * j["pad_depth"] - 2 * a(j["d"]) * j["tap_depth"]}
    for i in (1, 2):
        out[f"screw_{i}"] = hex_area(j["s"]) * j["head_k"] + a(j["d"]) * j["screw_l"]
        out[f"washer_{i}"] = (a(j["washer_od"]) - a(j["washer_id"])) * j["washer_t"]
    return out


def mass_g(design: str, density_g_per_mm3: float = 7.85e-3) -> dict:
    """The bar's mass: the overhang (part 1's arm, the budget's scope) and the whole bar with its clamped tab."""
    p = DESIGNS[design]
    v = hand_volumes(design)["bar"]
    return {"overhang": FREE_LENGTH * p["w"] * p["t"] * density_g_per_mm3, "bar": v * density_g_per_mm3}


def export(design: str, step: Path) -> dict:
    import cadquery as cq

    parts = build(design)
    col = {"bar": (0.55, 0.58, 0.62), "clamp_plate": (0.62, 0.66, 0.70), "pad": (0.42, 0.45, 0.48)}
    asm = cq.Assembly(name=f"bracket_arm_{design}")
    for name, wp in parts.items():
        asm.add(wp, name=name, color=cq.Color(*col.get(name, (0.30, 0.30, 0.32))))
    asm.export(str(step), exportType="STEP")
    return {k: float(wp.val().Volume()) for k, wp in parts.items()}


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "portfolio" / "cad"
    for d in DESIGNS:
        vols = export(d, out / f"bracket_arm_{d}.step")
        print(d, {k: round(v, 1) for k, v in vols.items()}, mass_g(d))
