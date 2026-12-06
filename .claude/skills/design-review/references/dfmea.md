# DFMEA scales and gate checklists

From CMU BaratiLab's design-review-package skill (MIT). The scales are a condensed paraphrase of the AIAG-VDA FMEA
handbook, and the action-priority rule below is a simplification of its table. For a client deliverable, use the
client's FMEA standard or the handbook's own table, and say which.

## Rating scales (1-10)

| Rating | Severity (effect) | Occurrence (likelihood of the design cause) | Detection (design control finds it before release) |
|---|---|---|---|
| 10 | Safety or regulatory, no warning | New technology, no history | No control; can't detect |
| 9 | Safety or regulatory, with warning | - | Not likely to detect |
| 8 | Loss of primary function | Very high: new design, little experience | Unproven analysis |
| 7 | Degraded primary function | High | Simulation not correlated |
| 6 | Loss of secondary function | Moderate to high | Test after design freeze |
| 5 | Degraded secondary function | Moderate: similar designs had problems | Pass/fail test during development |
| 4 | Annoyance most customers notice | Low to moderate | Test to failure during development |
| 3 | Annoyance some notice | Low: few failures on similar designs | Degradation testing |
| 2 | Annoyance discriminating customers notice | Very low | Proven, correlated analysis |
| 1 | No discernible effect | Prevented by design or a standard | Failure mode designed out |

In this repo, a verified study (verification PASS, its model validated against data or an exact reference) can
count as "proven analysis" for the quantity it verified. An unverified run is "unproven analysis" (8), whatever its
margin.

**Priority (simplified):** High if S >= 9 with O >= 4 or D >= 7, or S >= 7 with O >= 4 and D >= 5. RPN = S x O x D is
the legacy ranking; it treats a severe, rare failure like a mild, common one, so don't rank by it alone.

## Gate checklists

**Concept:** problem statement, users and use cases; requirements baselined and measurable; at least two concepts on
a weighted decision matrix; key risks with a plan to retire each.

**PDR:** architecture and interfaces defined; key analyses to first order (loads, stress margins, thermal, tolerance
stacks); make/buy and long-lead items identified; DFMEA started, with actions on its High rows; preliminary BOM and
cost against the target; test and verification plan.

**CDR:** release-quality drawings with GD&T checked; analyses final with margins meeting the requirements; DFMEA
actions closed or accepted; DFM review with the chosen suppliers; BOM costed from quotes; prototype tests
correlated with the analysis; production, assembly and inspection plans.

**Production readiness:** PFMEA, control plan, first-article inspection; supplier approvals (PPAP); work
instructions, fixtures and gauges validated; service and spares plan.
