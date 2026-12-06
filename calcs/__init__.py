"""Quick engineering hand calculations for sizing and screening, before (or instead of) a model.

Modules: ``machine_elements`` (bolts, bearings, springs, welds, Lewis gears, shaft diameter), ``thermal_fluids``
(friction factor, pipe pressure drop, e-NTU), ``stackup`` (worst case, RSS, Monte Carlo) and ``materials`` (Ashby
indices). The hand references the studies verify against stay in ``validation/`` and are reused here where they
overlap. Adapted in part from CMU BaratiLab's mechanical-engineering-skills (MIT; see THIRD_PARTY_NOTICES.md).

Run one from the shell, printing JSON:  python -m calcs machine_elements.bearing_life C_N=16500 P_N=2000 rpm=1725
"""
