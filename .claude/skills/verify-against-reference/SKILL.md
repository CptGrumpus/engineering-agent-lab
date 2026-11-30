---
name: verify-against-reference
description: Verify a completed simulation or CAD run against independent checks (analytical references, conservation, convergence, mesh GCI, model-validity limits, cross-tool comparison) using tolerances fixed in the case file. Use when the user asks to verify, check, validate numerically, or sanity-check a run in runs/.
---

# Verify a run against independent references

## Supported

Any run produced by the `run-case` skill. Checks are defined per study in
`studies/<name>.py` (`verify_point`, and `verify_run_level` for checks that need several
points). References live in `validation/` and must not import from `models/`; keep it that way.

The checks of each study, per point and run level, are in
[references/checks-by-study.md](references/checks-by-study.md): look the study up there before reading its
`verification.json`.

Two kinds of check, both gating verification:
- **numerical**: were the equations solved correctly?
- **validity**: does an assumption of the model hold for this result? A validity FAIL
  means the model is the wrong tool for that point. Say so plainly. Do not suggest
  loosening the limit. The fix is a different scenario or a better model, and that is
  the user's call.

A failed run-level check that names a metric (mesh convergence of that metric) withholds
the verdict of every requirement on that metric at every point; the report says so.

Tolerances come from `[verification]` in the run's saved `inputs/case.toml`.

## Procedure

1. Confirm `runs/<run_id>/manifest.json` exists. If the user did not name a run, use the newest
   directory in `runs/` and say which one you picked.
2. Run `.venv/Scripts/python.exe -m harness verify runs/<run_id>`.
   Exit code 0 means every check passed. Exit code 1 means at least one FAIL or NOT_RUN.
3. Read `runs/<run_id>/verification.json`. For each point, report the status. For each FAIL,
   give the value, the tolerance, and the ratio between them.
4. Look at one or two `points/<label>/response.png` plots, at least the worst-case point, and
   say whether the overlay and error panel agree with the numbers.
5. Interpret failures. Do not fix them silently:
   - `reference_agreement` + `solver_convergence` fail together: the solver tolerance is too
     loose, or the model differs from the reference equations.
   - `reference_agreement` fails alone: the model and reference disagree on the equations
     (units, sign, parameter mapping).
   - `steady_state` fails: `t_end_s` is too short; metrics that use the final value are
     unreliable.
   - `energy_balance` fails: the output grid is too coarse for the integral, or the
     model dissipates energy wrongly.
   - FEA `tip_deflection_reference` fails while the discretization check fails too: the mesh is
     too coarse or the element type is too stiff (for example linear tets in bending).
   - `discretization_*` reports regime `divergent`: the refinement study is not converging.
     Check the mesh sizes and element order before reading any result.

## Cross-tool check

When a case file has a `[cross_check]` section (for example `cases/msd_step_modelica.toml`
checked against case `msd_step`), compare it with a completed run of the other case:

1. Find a run of the `against_case` with the same sweep. If there isn't one, run that case with
   the `run-case` skill.
2. Run `.venv/Scripts/python.exe -m harness compare runs/<this_run> runs/<other_run>`.
   This writes `cross_check_<other_run>.json` into `<this_run>`.
3. Run `.venv/Scripts/python.exe -m harness report runs/<this_run>` again so the report
   includes the cross-check table.

The two tools agreeing does not replace the analytical check. It adds evidence that neither
implementation has a set-up error, such as a sign, units, or parameter-mapping slip, that the
other lacks.

When a model disagrees with test data, a second solver answers one question only: is the field
solve right? Make it differ in everything but the inputs (mesher, element order, domain, gap or
interface treatment, nonlinear method), verify it on its own closed form first, and check that
its regions tile the domain exactly once. Agreement then moves the search to the shared inputs
and to what both models leave out. Study 7: ElmerFEM matched the FEMM motor model to 0.1 %, so
the 18 % back-EMF excess is not a solver artefact. Its first attempt meshed the steel twice over
the bore and read 10x low while its own mesh study converged; only the area balance caught it.
Predict convergence on the reported quantity, not the solver's residual norm (Elmer's stalled at
1.4e-3 while the flux linkage was stable to 1e-9 Wb). Judge iterative convergence by the outputs and the iteration
error against the mesh error, not by a residual target that was never tied to them (frame-requirements 5). When a
case gated on such a target and missed it, do not rerun to chase it and do not quietly loosen it: write the
replacement criterion and its reason first, commit it, then apply it to every run of that configuration and keep
the runs' own verification files as they are (study 19 part 3, 2026-11-29: four reruns chased a p floor at 17x
its 2D-derived target while the recovery held to 3e-7; `validation/step_driver_seegmiller/part3/CONVERGENCE.md`).

## Rules

- A solver success message or a plausible plot is not verification.
- Never loosen a tolerance to turn a FAIL into a PASS. Changing a tolerance needs a written
  reason, an edited case file, and a new run.
- If `verify` raises "no longer matches the hash", the saved inputs were edited after the run.
  Report this. Do not re-hash.
- These checks establish **numerical verification** only. Say so. Physical validation needs test
  data, and none exists for synthetic cases.
- When test data does exist, compare against it once, blind, after the predictions are written
  (`frame-requirements`, "Blind validation against test data").
- **A scoring script outside the harness must carry the point's verification status.** The step's `compare.py`
  printed PASS against the measurements for a point whose run had failed `converged` and `continuity`. It now reads
  the point's `checks.json` and marks every verdict "(unverified)" when a check failed, as the harness report does
  (2026-11-28). Part 2's finest point had also failed `converged`; its page had reported that.
- **Code checks are verified against the code body's own worked examples** (steel frame study, 2026-11-25: AISC 360
  member checks against nine v16.0 Design Examples; the frame analysis against Example C.1A, which also gives a
  Direct Analysis Method benchmark with published drifts, moments and reactions). Match to the printed precision
  (three figures, 0.5 %), and where the example rounds an intermediate (Lc/r to 103, Lb to 11.7 ft), say so in the
  test and allow for it explicitly (0.8 %). Read figure-only inputs (member sizes on an elevation) by rendering the
  page, not from the text layer. Pin borderline classifications (a flange compact by 0.002) in a test.
- **A comparison between two methods can pass because of a shared mistake.** Check that each side has its own
  inputs: the B1-B2 "lateral translation" frame first carried the gravity load again, and that error put the two
  methods 85 % apart; had the exact side shared it, they would have agreed.
- **Read the reference's own definition before comparing, and compare at more than one point.** A published FE
  value (Le and Le's keyseat factors, study 26) defined KTB by the axial "bending stress", not the principal stress:
  that halved the gap (13.9 to 5.5 %). Three ratios then showed the rest growing as the corner sharpened (3.5, 5.5,
  8.7 %): not a fixed definition offset but most likely the reference's peak resolution (a global strain-energy
  criterion). One point cannot tell an offset from a trend; three can.

- **A reduced model that passes all its own checks is still not confirmed by them.** Study 10 part 2's half-space
  model met both Hertz references to 1e-4 and converged to 0.03 %, yet one coarse 3D FE solve read 5 % higher at
  mid-length (2 % of it known mesh bias) against a 5.1 % margin. When an independent fuller model disagrees by more
  than about half the margin, state the verdict as conditional on settling it, on the page and in the backlog.
  When the fuller model then agrees on the controlling location but its own margin (0.4-2.4 %) is thinner than its
  unverified checks (contact integral 6-11 %), report it as a cross-check of the location, not confirmation of the
  margin (study 10 part 2, roller_fe_mesh and roller_fe_end).
- **Test a reference against its own limit before trusting it against the model.** The Hertz elliptical-contact
  reference first disagreed with the half-space solver by 2.4x; its long-ellipse limit (minor semi-axis -> 2 p0 R
  / E*, Hertz's line contact) showed the reference was the one wrong (a factor I had "fixed" in), and the test
  case's load was wrong too (15 kN for 20). Both found in minutes, before any run, because the limit was cheap to
  write (study 10 part 2; tests/test_roller_halfspace.py keeps it).
- **A check that fails by the same amount on every mesh points at what the refinement does not touch.** The
  nozzle limit-load runs' axial self-balance read 1.08e-5 at every mesh and every load step: the refinement stays
  at the junction, so all three meshes share the coarse far end, whose curved end face carries 5.5e-6 too much
  area. Its 1e-5 tolerance came from part 1, whose far mesh was finer. Re-derive an exactness tolerance when the
  far mesh changes, before the run (study 18 part 2; the failure stands).
- **State a reference's conditions exactly, and test them in a trial before the case.** "The stress averaged
  through the thickness equals plane stress" holds only in the thin limit: averaged stresses satisfy
  plane-stress equilibrium exactly but not its stress-strain law (sigma_zz averages to zero without vanishing).
  The 3D strap's trials showed 0.4 % that did not shrink with the mesh; the reference became the thin-plate
  limit (t / d 0.0025, within 0.13 %), and the 0.4 % a reported thickness effect (study 2 part 2).
- **A validity check's premise can fail in the limit case run to check the model.** "Peak at mid-thickness"
  failed on the thin plate, where the profile is uniform to 1e-4 and the maximum lands on a mid-side node. Write
  validity checks so they skip where their premise does not apply (or state it in the check), before the run.
- **A geometry drawn by the mesh can make a peak; test that in the fast model, then confirm it in the slow one.**
  The 3D roller applies its crown as a drop of each layer plane, straight between planes, and the half-space model
  fed that piecewise profile peaked at the end with 0.2 mm end layers (667.5 MPa, against 616.6 for the exact
  crown) and lost the peak at 0.05 mm (`scripts/roller_crown_layers.py`). Size the layers by the profile's
  curvature (the interpolation error grows as h^2 A / u^2 near a log crown's end) before reading an end peak. But
  the fast model's agreement is not the FE's diagnosis: the FE confirmation run (`cases/roller_fe_end.toml`) showed
  the FE's end peaks were something else (next two rules). Study 10 part 2, 2026-11-28.
- **Check that a local value follows the load between the steps before reading it.** The 3D roller's end layer
  read 751 / 771 / 697 / 816 MPa over four evenly rising loads, and 466 -> 692 MPa for 4.9 % more load on another
  mesh, while mid-length rose smoothly. A peak that appears at one mesh of three and one step of two is not
  settled, and it is no evidence of a peak there or of its absence. No geometric or physical cause (a drawn crown,
  a free end face) comes and goes like that. Tabulate every step's local maximum against a smooth reference value
  (`scripts/roller_step_consistency.py`), and make it a check (`end_consistency`: the end/mid ratio within 0.03
  between the bracketing steps). It failed exactly the three readings over the limit and passed the other three.
- **Interpolate the field, then take its maximum, never the other way round.** The roller study blended each load
  step's own maximum (640 MPa at mid-length, 692 MPa 14.6 mm away at the end) into 668.1 MPa at the end, a
  pressure the model computed nowhere: the interpolated profile read 589 there. When two steps' maxima can sit in
  different places, the interpolated maximum and its location must come from the interpolated field
  (`studies/roller_3d.py` interpolate_to_target, tested).
- **Predict where a full case's numerical trouble sits from where its limit case's failed check sat.** The 3D step's
  symmetry case had located its spanwise-velocity failure in the first cell column behind the step face. When the
  side-wall runs stalled, I predicted the stall at the side wall, where the largest symptom was (|Uz| 8 % of U_ref).
  The stall-locating rerun put it in the same cells as the symmetry case, behind the step face, across the span. It
  was a noise floor: in those cells U barely moved, and its change reversed in about half of them (56 %), as random
  jitter does; the probe there jittered with no period and little memory between iterations (lag-1 0.06-0.23). Read
  the limit case's located failures first. Tell a noise floor from a mode by the reversal fraction and the
  iteration-to-iteration correlation in the located cells (study 19 part 3, `cases/step3d_stall_locate.toml`).
- **Compute a statistic over the cells it describes.** The stall summary's sign-flip fraction is taken over the
  cells ranked by change, which sat 266-629 mm downstream and never reversed. I first quoted it as "nothing
  reverses" for the stall, whose own cells reversed 56 % of the time. A review by the other session caught it. It
  also caught a probe number (lag-1 0.13) from a scratch calculation that no reader could reproduce. Before a page
  quotes a statistic, check which cells it ranks. Quote only numbers a committed script prints
  (`scripts/step3d_stall_summary.py`).
- **A pre-written "if this prediction fails" branch assumes how it fails.** roller_fe_end's P3 said a persistent
  end peak would mean the roller's own end effect, and a stronger crown next. It failed at one point of three, not
  persistently, so that branch did not apply. Read the failure's form before taking the branch, and say on the
  record why it was not taken.

## Artifacts

`verification.json`, plus `points/<label>/{checks.json, reference.csv, response.png}`.
