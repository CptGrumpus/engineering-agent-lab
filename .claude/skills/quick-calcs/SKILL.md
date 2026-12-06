---
name: quick-calcs
description: Size or screen a part by hand calculation, with tested calculators that show their work - preloaded bolts, shaft diameter (DE-Goodman), rolling-bearing life, helical springs, fillet welds, spur-gear bending (Lewis), pipe friction and pressure drop, heat-exchanger effectiveness (e-NTU), 1D tolerance stack-ups (worst case, RSS, Monte Carlo) and Ashby material ranking. Use when the user asks to size, select or quickly check a machine element, a pipe run, a heat exchanger, a fit or a material; for the hand estimate written as a prediction before a model run; and to decide whether a model is needed at all.
---

# Quick calculations

Hand calculations come first in this repo: the simple model before the fuller one (the user's standing rule), and
the prediction written into a case file before a run (`frame-requirements` step 6). This skill covers calculations
that need no mesh. When one decides a client's verdict, write it up with `requirements-report`'s hand-calculation
format.

## The calculators

All in `calcs/`, SI units (N, mm, MPa for machine elements; m, kg, s, Pa, W for thermal-fluids). Each returns a dict
of inputs, intermediate values and PASS/FAIL `checks` against stated targets. From Python:
`from calcs import machine_elements as me; me.bearing_life(16500, 2000, 1725)`. From the shell, printing JSON:
`.venv/Scripts/python -m calcs machine_elements.bearing_life C_N=16500 P_N=2000 rpm=1725`.

| Need | Function | Method, source |
|---|---|---|
| Bolts in tension: proof, separation, fatigue | `machine_elements.bolt_tension` | Shigley ch. 8; ISO 898-1 classes |
| Joint constant C from geometry | `validation.bolted_joint` | VDI 2230 compliances |
| Shaft diameter for a fatigue factor | `machine_elements.shaft_diameter` | DE-Goodman, Shigley eq 7-8 |
| Fatigue check at a known shoulder fillet | `validation.shaft_fatigue.assess` | Shigley 11th ed., Pilkey Kt |
| Rolling bearing life, or rating needed | `machine_elements.bearing_life`, `bearing_required_rating` | ISO 281 with a1 |
| Helical compression spring | `machine_elements.compression_spring` | Shigley ch. 10 |
| Fillet weld, shear and bending | `machine_elements.fillet_weld` | Shigley ch. 9, AISC 0.30 Sut |
| Spur-gear tooth bending (screen) | `machine_elements.lewis_gear` | Lewis with Barth Kv |
| Pipe friction factor, pressure drop | `thermal_fluids.friction_factor`, `pipe_pressure_drop` | Colebrook, Darcy-Weisbach |
| Heat exchanger rating or sizing | `thermal_fluids.heat_exchanger` | e-NTU, Incropera Table 11.3 |
| Straight fin | `validation.fin_conduction` | 1D fin, convective tip |
| Tolerance stack-up | `stackup.stackup` (CSV via `stackup.load_csv`) | worst case, RSS, Monte Carlo |
| Material shortlist | `materials.rank` | Ashby indices |
| Contact pressure, cylinder on a flat | `validation.hertz` | Hertz line contact |
| Column buckling, beams, plates, notches | `validation.column_buckling`, `beam_theory`, `stress_concentration`, `notch_plasticity` | see each docstring |
| Steel members and connections | `validation.aisc360`, `aisc_connections` | AISC 360-22 LRFD |

`validation/` holds the references the studies verify against; `calcs/` adds the sizing tools around them (adapted
in part from CMU BaratiLab's MIT-licensed skills; see `THIRD_PARTY_NOTICES.md`). Use the existing function where
both exist, and don't copy a formula into a new place.

## Procedure

1. **Write the question as a requirement:** what is being sized or checked, the limit, and where it comes from
   (`frame-requirements` step 2). A quick calc answers the same question a model would.
2. **List every input with its source**: the drawing, datasheet, standard or catalogue, or "synthetic". Fluid and
   material properties are inputs, not defaults: quote the table used. Only information a real job would have
   (CLAUDE.md).
3. **State what the calculators deliberately don't assume.** `bolt_tension` needs the joint constant C and the
   preload fraction; `shaft_diameter` needs Kf and Kfs; `pipe_pressure_drop` needs rho, mu and the roughness. Take
   each from the geometry, a standard or a stated first-pass value (Kf = Kt is conservative), and write which.
4. **Run, keep the JSON**, and read the `checks`. A FAIL on a check you didn't intend to use is still reported.
5. **Judge the margin against the simplification.** When the margin is about the size of what the hand method
   leaves out (Lewis ignores load sharing and stress concentration; RSS assumes centred normal processes; Colebrook
   is a curve fit to scattered pipe data), run the fuller check: a model, a standard method or a test. The answer stays
   "unverified" until then.
6. **Report** with `requirements-report`'s hand-calculation section: summary table first, inputs with sources,
   numbered assumptions, margins as MS = allowable / (applied x FoS) - 1.

## Method limits worth knowing

- **Lewis** is a screen. A final gear design uses AGMA 2001 or ISO 6336 (paid standards here: say so, don't imitate
  them).
- **Welds:** `fillet_weld` checks the weld metal on its throat only. The base metal next to it has its own allowable
  and is checked separately.
- **Bearings:** ISO 281's a1 covers reliability only. Lubrication and contamination (a_ISO) need the maker's
  method. Apply the application factor (from the maker's catalogue or Shigley's table for the service) to the load,
  not the life.
- **Shafts:** round the computed diameter up to a stock size, then re-check the notch at the real fillet radius.
  Kf depends on the radius, and the first pass guessed it.
- **Stack-ups:** worst case for a few parts, safety stops and interchangeability; RSS for many parts made under
  statistical control. The Monte Carlo uses each link's own distribution and cpk, so it can differ from RSS.
  Dimension from datums where a stack matters, so the chain stays short.
- **Pipes:** `friction_factor` refuses Re 2300-4000 unless `allow_transitional=True`; no correlation holds there.
  Colebrook is a fit to scattered data: quote the friction factor's uncertainty from the textbook or standard used,
  and treat a pressure-drop margin of a few percent as unresolved.
- **Heat exchangers:** for a sizing run, check the duty is reachable (`checks`) and that the outlet temperatures
  don't cross.
- **Materials:** `calcs/data/materials_screening.csv` is unsourced typical data for a first shortlist. A verdict
  cites the supplier datasheet, the material standard or MMPDS values.

## Adding a calculator

Put it in `calcs/` (or extend `validation/` when a study will verify against it), state each source in the
docstring, and test it in `tests/test_calcs.py` against a published worked example or table from a page that was
actually fetched and read. Values quoted from memory don't count. No silent engineering defaults: an input that
changes the answer is a required argument, or a default the docstring justifies.
