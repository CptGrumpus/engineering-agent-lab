---
name: run-case
description: Run an engineering simulation case from a TOML case file and capture reproducible evidence in runs/. Use when the user asks to run, execute, simulate, sweep, or rerun a case (e.g. cases/msd_step.toml), or to reproduce a previous run directory.
---

# Run a case

Executes a case file through the harness and preserves inputs, environment,
solver diagnostics, time series, and metrics. Does not judge correctness; that
is the `verify-against-reference` skill.

## Supported

Every registered model, with its study, tool and source, and how the harness finds each tool (FreeCAD, ccx,
OpenFOAM in WSL, omc and MSL): [references/models.md](references/models.md).

A case with an `[optimization]` section runs with `python -m harness optimize <case>`
(harness/optimize.py): COBYLA proposes designs, each candidate is a point under
`points/c###` with its own evidence and checks, and a candidate that fails any check is
infeasible to the optimiser. Confirm the optimum with a separate mesh-study case.

The registry is `harness/registry.py`; each study lives in `studies/<name>.py`.

For any other model, stop and tell the user it is not supported yet. Do not
improvise a new model inside this skill.

## Inputs

A case file under `cases/` with `[case]`, `[parameters]`, optional `[sweep]` (one
`parameter` with `values`, or named `[[sweep.scenarios]]` that each set several
parameters, e.g. tolerance corners),
`[numerics]`, `[metrics]`, `[verification]`, and `[[requirements]]`. See
`cases/msd_step.toml`.

## Procedure

Run every command from the repository root.

1. **Check the environment.** Run `.venv/Scripts/python.exe --version`. If `.venv` is missing,
   recreate it with Python 3.14 and `pip install -r requirements-lock.txt`, and tell the user.
2. **Read the case file** and restate to the user, briefly: the parameters (with units), the
   sweep, the numerical settings, and the requirements. If units are missing, if a requirement
   is not measurable, or if the verification tolerances are absent, stop and ask. Tolerances
   must exist **before** the run.
3. **Run.**
   - New run: `.venv/Scripts/python.exe -m harness run cases/<case>.toml` (solves only: no verification.json or
     report.md until `harness verify <run_dir>` and `harness report <run_dir>`; for an evidence run use
     `pipeline`, as six runs on 2026-11-27 had to be verified afterwards)
   - Run + verify + report in one step: `.venv/Scripts/python.exe -m harness pipeline cases/<case>.toml`
   - Reproduce an earlier run: `.venv/Scripts/python.exe -m harness rerun runs/<run_id>`
4. **Read the output.** The last lines are `RUN_DIR <path>` (and `REPRODUCIBILITY PASS|FAIL` for
   rerun). Exit code 0 means all points completed, 1 means some failed, and 2 means bad input.
5. **Inspect `<run_dir>/manifest.json`.** Report the status per point. For any point with
   status `failed`, quote its `error` or `solver.message` and the relevant lines of `run.log`.

## Resources (the user's machine is shared)

One-line rules; the incident and numbers behind each are in [references/lessons.md](references/lessons.md).

- Before a mesh study, run the coarsest point and scale its peak memory and output sizes to the finest by node count.
- On long runs, check free RAM and the processes now and then, not only the log.
- Stop a run of your own through its task, not by killing processes; note the stop in the case's Results.
- Transient mesh study at a fixed time step: write each level's Courant number and choose fixed dt or fixed Courant on
  purpose.
- A deforming-mesh run that dies suddenly: read the last max Courant numbers; make the next single change one that
  separates mesh collapse from a PISO instability.
- On long runs, read the live solver log's trends (max Courant, coupling iterations per window), not only the harness
  log.
- Predict a case's time as the sum over its points, or its slowest point with `numerics.parallel_points`; stop one
  parallel point by its working directory (`scripts/proc_cwd.py`).
- **Price a refined run from the earlier runs' node counts and solve times, not by feel** (roller contact grew about
  as nodes^2.75).
- CalculiX solves use about one core whatever `threads` says.
- A coupled (preCICE) run goes at the slower participant's pace: time one window per participant before predicting.
- **Runs that outlive the session: a `.cmd` started through WMI** (command in lessons.md), not a background Bash
  task (stopping that stops the WSL ranks too); below normal priority for daytime runs. Note the PID and log in the
  BACKLOG handoff; say the CPU share and the end time when launching: the share is the user's call, case by case.
- No `timeout` inside a long solve's command; stop scratch solves by process tree, never by image name.
- **Keep long solver logs thinned, not dropped** (`thin_log` in `studies/step_flow_3d.py`).
- **Keep what would locate a residual stall**: for a new 3D CFD configuration, write one point's final fields, or use
  the step's stall diagnostics.
- **Run every script before committing it, a subagent's too.**
- **MPI OpenFOAM: one job at a time, with all the ranks allowed**, a case's own `parallel_points = 2` included; time a
  few hundred iterations on the real mesh first.
- **A watcher that waits for a log line: test its pattern on the live log first** (OpenFOAM 14 prints `Time = 3000s`;
  match `^Time = 3000s\?$`).
- One FEMM at a time; OpenFOAM under `nice -n 19`; several single-core jobs at once are fine on this machine, but
  watch memory more than CPU.

## Artifacts

`runs/<run_id>/`: `inputs/case.toml`, `manifest.json`, `run.log`,
`points/<label>/{timeseries.csv, point.json}`; for Modelica, also `inputs/EngLab.mo` and
`build/{build.mos, omc_build.log}`. See `runs/README.md`.

Committing a run (runs/ is gitignored): `scripts/scrub_paths.py runs/<run_id>` first (solver logs print the home
path: OpenFOAM's `Case :` line, Gmsh, FreeCAD), then `git add -f` without `*.inp`, `*.dat`, `__pycache__`, bulky
result CSVs and long solver logs. Always keep `manifest.json`, even over the size limit (a 13-point dq table's is
2-3.5 MB): `harness rerun` and `verify` need it. Run `tests/test_privacy.py` before the commit and again before any
push. A fix to a tracked file in a run folder is `git add -u <run dir>` (a plain `git add` refuses the ignored path
and may leave other files staged). A subagent's 3D step run went in unscrubbed (10 OpenFOAM logs, 2026-11-27); only
the pre-push privacy test caught it.

A point that fails with `output grid mismatch` (enforced in `harness/backend_base.py`) means the executable ignored
the requested time settings: check its flags against `<exe> -help`; never relax the check.

## Failure handling

The incidents behind the bold rules are in [references/lessons.md](references/lessons.md).

- Never delete or overwrite a run directory, including failed ones. Failed runs are evidence.
- **A sweep must be numeric**: sweep a numeric parameter that selects the case, not a text one.
- **Every failed run gets a row in `FAILURES.md` in the same session** (enforced for committed runs:
  `tests/test_failures_ledger.py`), and its lesson goes into the matching skill; read the ledger before diagnosing a
  new crash (`scripts/list_failures.py --all`).
- **Track the solver's effort over the run, not only its end**, look at what all failed attempts share, and start long
  dynamic or coupled solids damped (HHT alpha -0.05).
- A failed point keeps the last 400 lines of every solver log the study did not copy, in
  `points/<label>/solver/failure_tails/` (`harness/run.py`, `keep_failure_tails`). Read them before
  changing anything, then change one thing per rerun. If the tail is missing (a study that deletes its own work
  dir), rerun unchanged first to capture the error. A deterministic crash usually repeats (the FSI case), but rerun
  once before diagnosing any crash: bracket_bolted's ccx access violation did not repeat.
- Do not change the case's tolerances or requirements to make a run pass. If a change is
  justified, edit the case file, say why, and start a new run.
- If a solver fails, report it. Changing `method`, `rtol`, or `atol` is an engineering decision
  for the user to make.
- **A coupled run can die without ending**: a preCICE crash repeats on a plain rerun; read the solid's log tail and
  the coupling convergence log; when fixes to different parts all fail at the same physical time, test what the
  attempts share; scoring a cut record (`scripts/score_truncated_fsi.py`) is the user's call.
- **End a preCICE coupling on `max-time-windows`**, with the participant's own step a margin past the end, and confirm
  both participants exit 0 on a short run.
- **Predict convergence per quantity, not from one ratio**, and state the machine load a wall-time prediction assumes.
- **Size a transient's length from its slowest corner** (a pilot at each extreme, or about 7 time constants).
- **Judge settling by the heat balance too**; when a run stops short, estimate the settled values (Aitken) and say how
  far each verdict sits from them.

## Human judgment needed

The choice of parameters, assumptions, and acceptance tolerances. A completed run only means the
solver finished. It says nothing about whether the result is correct.
