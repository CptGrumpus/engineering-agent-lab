"""Ashby material screening: rank materials by a performance index under hard constraints.

Adapted from CMU BaratiLab's mechanical-engineering-skills (MIT licence, skills/material-selection/scripts/
rank_materials.py and references/materials.csv at commit 119b1a9; see THIRD_PARTY_NOTICES.md).

``data/materials_screening.csv`` is CMU's table unchanged: typical mid-range values with no source or date given, the
costs included. Use it for a first shortlist only. A verdict needs the supplier's datasheet, the material standard or
MMPDS values for the chosen material, cited in the case. Any CSV with the same columns can be passed instead.
"""

from __future__ import annotations

import csv
from pathlib import Path

DEFAULT_TABLE = Path(__file__).parent / "data" / "materials_screening.csv"

# index name -> (function of a row in SI, formula, meaning); larger is better. Ashby, Materials Selection in
# Mechanical Design, ch. 5.
INDICES = {
    "stiff-tie": (lambda m: m["E"] / m["rho"], "E/rho", "light stiff tie"),
    "stiff-beam": (lambda m: m["E"] ** 0.5 / m["rho"], "E^1/2/rho", "light stiff beam, section size free"),
    "stiff-panel": (lambda m: m["E"] ** (1 / 3) / m["rho"], "E^1/3/rho", "light stiff panel, thickness free"),
    "strong-tie": (lambda m: m["sy"] / m["rho"], "sy/rho", "light strong tie"),
    "strong-beam": (lambda m: m["sy"] ** (2 / 3) / m["rho"], "sy^2/3/rho", "light strong beam"),
    "strong-panel": (lambda m: m["sy"] ** 0.5 / m["rho"], "sy^1/2/rho", "light strong panel"),
    "spring": (lambda m: m["sy"] ** 2 / m["E"], "sy^2/E", "most elastic energy per volume"),
    "light-spring": (lambda m: m["sy"] ** 2 / (m["E"] * m["rho"]), "sy^2/(E rho)", "most elastic energy per mass"),
    "flexure-hinge": (lambda m: m["sy"] / m["E"], "sy/E", "elastic hinge or snap fit"),
    "damage-tolerant": (lambda m: m["KIC"] / m["sy"], "KIC/sy", "flaw tolerance, leak before break"),
    "heat-spreader": (lambda m: m["k"] / m["rho"], "k/rho", "light heat spreader"),
    "thermal-stability": (lambda m: m["k"] / m["alpha"], "k/alpha", "least thermal distortion"),
}


def load_table(path: str | Path = DEFAULT_TABLE) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({"name": r["name"], "family": r["family"], "E": float(r["E_GPa"]) * 1e9,
                         "rho": float(r["rho_kg_m3"]), "sy": float(r["sy_MPa"]) * 1e6,
                         "KIC": float(r["KIC_MPa_sqrtm"]), "cost": float(r["cost_usd_kg"]), "k": float(r["k_W_mK"]),
                         "alpha": float(r["alpha_ue_K"]), "Tmax": float(r["Tmax_C"]), "notes": r.get("notes", "")})
    return rows


def rank(index: str, *, table: list[dict] | None = None, per_cost: bool = False, T_service_C: float | None = None,
         sy_min_MPa: float | None = None, E_min_GPa: float | None = None, KIC_min: float | None = None,
         exclude_families: tuple[str, ...] = ()) -> dict:
    """Screen by the hard constraints, then rank the rest by the index (divided by cost per kg if per_cost)."""
    fn, formula, meaning = INDICES[index]
    rows = load_table() if table is None else table
    passed, rejected = [], []
    for m in rows:
        why = []
        if m["family"] in exclude_families:
            why.append("family excluded")
        if T_service_C is not None and m["Tmax"] < T_service_C:
            why.append(f"Tmax {m['Tmax']:g} C below {T_service_C:g}")
        if sy_min_MPa is not None and m["sy"] / 1e6 < sy_min_MPa:
            why.append("strength too low")
        if E_min_GPa is not None and m["E"] / 1e9 < E_min_GPa:
            why.append("modulus too low")
        if KIC_min is not None and m["KIC"] < KIC_min:
            why.append("toughness too low")
        if index == "thermal-stability" and m["alpha"] <= 0:
            why.append("no expansion coefficient for k/alpha")
        if why:
            rejected.append({"name": m["name"], "reasons": why})
            continue
        value = fn(m) / (m["cost"] if per_cost else 1.0)
        passed.append({"name": m["name"], "family": m["family"], "index": value, "E_GPa": m["E"] / 1e9,
                       "sy_MPa": m["sy"] / 1e6, "rho": m["rho"], "cost_usd_kg": m["cost"], "notes": m["notes"]})
    passed.sort(key=lambda d: -d["index"])
    for d in passed:
        d["relative"] = d["index"] / passed[0]["index"]
    return {"index": index, "formula": formula + (" / cost" if per_cost else ""), "meaning": meaning,
            "ranked": passed, "rejected": rejected}
