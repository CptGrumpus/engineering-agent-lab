"""One-dimensional tolerance stack-up: worst case, root sum of squares (RSS) and Monte Carlo.

Adapted from CMU BaratiLab's mechanical-engineering-skills (MIT licence, skills/tolerance-stackup/scripts/stackup.py
at commit 119b1a9; see THIRD_PARTY_NOTICES.md). The calculation is the script's; this version takes the chain as a
list of dicts (or a CSV with the same columns), checks its inputs, and leaves plotting to the caller.

Each link: name, nominal, plus, minus (both positive: 0.05, 0.05 for +/-0.05), direction (+1 or -1 around the loop),
optional dist ('normal', 'uniform', 'triangular') and cpk (normal only; the half tolerance is 3 cpk sigma).
Asymmetric tolerances shift the link's mean to the middle of its band. RSS treats every half tolerance as the same
number of sigmas; the Monte Carlo uses each link's own distribution and cpk, so the two differ when cpk or the
distributions differ.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np


def load_csv(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: v for k, v in row.items() if v not in (None, "")} for row in csv.DictReader(f)]


def _links(rows: list[dict]) -> list[dict]:
    links = []
    for r in rows:
        direction = float(r["direction"])
        if direction not in (1.0, -1.0):
            raise ValueError(f"{r['name']}: direction must be +1 or -1")
        plus, minus = float(r["plus"]), float(r["minus"])
        if plus < 0 or minus < 0:
            raise ValueError(f"{r['name']}: give plus and minus as positive numbers")
        dist = str(r.get("dist") or "normal").strip()
        if dist not in ("normal", "uniform", "triangular"):
            raise ValueError(f"{r['name']}: unknown distribution {dist!r}")
        links.append({"name": r["name"], "nominal": float(r["nominal"]), "plus": plus, "minus": minus,
                      "direction": direction, "dist": dist, "cpk": float(r.get("cpk") or 1.0)})
    return links


def stackup(rows: list[dict], *, lsl: float | None = None, usl: float | None = None, n: int = 200_000,
            seed: int = 0) -> dict:
    links = _links(rows)
    rng = np.random.default_rng(seed)
    half = [(lk["plus"] + lk["minus"]) / 2.0 for lk in links]
    mid = [lk["nominal"] + (lk["plus"] - lk["minus"]) / 2.0 for lk in links]
    nominal_gap = sum(lk["direction"] * lk["nominal"] for lk in links)
    mean_gap = sum(lk["direction"] * m for lk, m in zip(links, mid))
    wc = sum(half)
    rss = math.sqrt(sum(h * h for h in half))
    samples = np.zeros(n)
    for lk, h, m in zip(links, half, mid):
        if lk["dist"] == "uniform":
            x = rng.uniform(m - h, m + h, n)
        elif lk["dist"] == "triangular":
            x = rng.triangular(m - h, m, m + h, n)
        else:
            x = rng.normal(m, h / (3.0 * lk["cpk"]), n)
        samples += lk["direction"] * x
    out = {
        "nominal_gap": nominal_gap, "mean_gap": mean_gap,
        "worst_case": {"min": mean_gap - wc, "max": mean_gap + wc, "half_range": wc},
        "rss": {"min": mean_gap - rss, "max": mean_gap + rss, "half_range": rss},
        "monte_carlo": {"n": n, "seed": seed, "mean": float(samples.mean()), "std": float(samples.std()),
                        "p0.135": float(np.percentile(samples, 0.135)),
                        "p99.865": float(np.percentile(samples, 99.865))},
        "contributors": sorted(({"name": lk["name"], "half_tol": h, "pct_rss": 100.0 * h * h / rss ** 2}
                                for lk, h in zip(links, half)), key=lambda c: -c["pct_rss"]),
        "checks": [],
    }
    if lsl is not None or usl is not None:
        lo = -math.inf if lsl is None else lsl
        hi = math.inf if usl is None else usl
        reject = float(np.mean((samples < lo) | (samples > hi)))
        for label, h in (("worst case", wc), ("RSS", rss)):
            ok = mean_gap - h >= lo and mean_gap + h <= hi
            out["checks"].append({"check": f"{label} within [{lsl}, {usl}]", "value": [mean_gap - h, mean_gap + h],
                                  "target": [lsl, usl], "status": "PASS" if ok else "FAIL"})
        out["monte_carlo"] |= {"reject_fraction": reject, "reject_ppm": reject * 1e6}
    return out
