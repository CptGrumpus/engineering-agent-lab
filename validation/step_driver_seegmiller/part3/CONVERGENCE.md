# Study 19 part 3: the iterative-convergence criterion, revised

Written 2026-11-29 18:57, before the criterion below was applied to any run (user, 18:50: "the more accurate
convergence target you explain should be what we follow, not just picking a number arbitrary and rerunning forever").
The results are appended under "Results" after `scripts/step3d_convergence.py` has run; nothing above that heading
changes after it.

## Why the original criterion is replaced

Every 3D step case gated verification on part 2's residual targets: the normalised initial residual of p under
1e-6 (U 2e-7, k and omega 2e-6) and the time step's continuity error ("sum local") under 1e-6. Those numbers were set
in part 2 (2D, `cases/step_mesh.toml`) as values the 2D model could reach (k stalls at about 1.1e-6 there, so its
target sits just above); no reason tied to the accuracy of the reported outputs was recorded. A normalised residual
depends on the solver, the mesh and the normalisation, so a value that is reachable in one set-up says nothing about
the iterative error of another. In 3D with the side walls the p residual levels at 1.1-2.9e-5 whatever was tried (two
couplings, a resolved step face, a ten times tighter pressure solve), in about 0.5 % of the cells, in the near-stagnant
corner behind the step face, while every reported output stops changing. Measured from the start of the 3D stage
the p residual falls 2.9 orders (SIMPLEC) to 3.8 orders (SIMPLE), but that start is the converged 2D field, not a cold
start, so the fall does not measure the iterative error either.

The revised criterion judges iterative convergence the way the verification literature does (Roache, ASME V&V 20):
by the reported quantities themselves, and by the iterative error against the discretisation error.

## The criterion

A point is iteratively converged when all of these hold:

- **C1, the reported output settled.** The mid-span recovery Cp(30 H) - Cp(-4 H), from the probe history (one mesh,
  so the probes' cell offset is constant within a run), moves at most `recovery_settled_tol` (2e-4, fixed in the case
  files before the runs: a tenth of what would matter against REQ-S3's 0.02) over the last 10 % of the iterations.
  This is the existing `recovery_settled` check.
- **C2, iterative error well under discretisation error.** That same last-10 % movement is at most a tenth of the
  spanwise refinement's change in the recovery (the run's two spanwise levels). A one-point run uses the change
  measured by `step3d_sidewalls` (run 20261127-223049) on the same x-y mesh (level 0.5), and says so.
- **C3, mass conserved.** The global mass balance, |inflow + outflow| / inflow, at most 1e-6 (the existing
  `mass_balance` check and tolerance).
- **C4, an independent iteration path agrees, where one exists.** For the side-wall configuration, SIMPLE (part 2's
  algorithm, step3d_sidewalls_simple) and SIMPLEC (step3d_sidewalls) reach the same recovery, reattachment length and
  skin friction from different iteration paths: the difference in the recovery at most a tenth of the spanwise
  refinement change, and in Xr/H and Cf(20 H) at most 0.1 %.

Reported, not gating: every equation's final initial residual and its fall from the 3D stage's first iteration, and
the continuity error (sum local). `converged` and `continuity` stay in each run's `verification.json` as they were
written: the runs' evidence is not edited. A run that fails C1-C3 is unconverged whatever its residuals.

Applies to every 3D step run that finished with fields: step3d_symmetry, step3d_sidewalls (both levels),
step3d_sidewall_start, step3d_sidewalls_simple (the rerun, both levels) and step3d_p_tol. Stopped runs without final
fields (step3d_stall_locate, step3d_face_layer, the first SIMPLE start) are not re-verified: they were tests of the
floor, not results.

What this does not change: every other check of those runs, and the requirements. A point that passes C1-C3 and every
other check is verified; the page then says the original residual target was not reached and why it was replaced.

## Results

Applied 2026-11-29 18:58 by `scripts/step3d_convergence.py` (output `convergence.json`). The refinement change C2 uses
is step3d_sidewalls' 3.72e-4 in the field recovery (its two spanwise levels), so C2's limit is 3.7e-5 for every
point; step3d_sidewalls_simple's own change is 3.71e-4.

| Run, point | Iterations | Recovery moved, last 10 % (C1 2e-4, C2 3.7e-5) | Mass balance (C3) | C4 | p residual fell (orders, from the 3D start) | Converged |
|---|---|---|---|---|---|---|
| step3d_symmetry | 8,000 | 5.7e-7 | 9.4e-11 | - | 3.33 | yes |
| step3d_sidewalls, level 1 | 12,000 | 3.0e-7 | 2.9e-10 | yes | 2.90 | yes |
| step3d_sidewalls, level 1.41 | 12,000 | 3.1e-7 | 2.9e-10 | yes | 2.91 | yes |
| step3d_sidewall_start | 12,000 | 6.4e-7 | 2.8e-8 | - | 2.43 | yes |
| step3d_sidewalls_simple, level 1 | 20,000 | 1.4e-6 | 8.2e-11 | yes | 3.76 | yes |
| step3d_sidewalls_simple, level 1.41 | 20,000 | 1.6e-6 | 1.4e-10 | yes | 3.68 | yes |
| step3d_p_tol | 3,000 | 7.2e-6 | 3.6e-9 | - | 3.06 | yes |

C4: SIMPLE and SIMPLEC agree on the recovery to 1.2e-6 and 6.6e-7 on the two levels (limit 3.7e-5), on Xr/H to
0.013 % and on Cf(20 H) to 0.006 % (limit 0.1 %).

With `converged` and `continuity` replaced by C1-C4, each run's remaining checks decide its status:
- **step3d_sidewalls: verified** (both levels; every other point check and both refinement checks passed). This is
  the run the page's verdicts rest on: REQ-S1, S2 and S3 pass, now verified.
- **step3d_sidewalls_simple (rerun): verified** (both levels; every other check passed).
- **step3d_sidewall_start: verified** (one point; every other check passed): the thin side of the inflow bracket.
- **step3d_symmetry: still FAILS `uz_zero`** (a spanwise velocity of 1.3e-3 U_ref where the symmetry limit needs
  zero, in the near-stagnant corner): a different check, not changed here. Its comparison with the 2D model (recovery
  to 2e-5, Xr/H to 8e-5) stands as before, with that check stated.
- **step3d_p_tol: run-level FAIL** on the refinement check, as designed (one spanwise level); its point is converged.

The original `verification.json` and `report.md` in each run folder still show the residual-target verdicts; this
file supersedes them on iterative convergence only.
