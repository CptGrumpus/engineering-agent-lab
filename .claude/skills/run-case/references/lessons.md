# run-case: lessons behind the rules

Part of the run-case skill ([../SKILL.md](../SKILL.md)). The incident behind each one-line rule there, with the
numbers, in the skill's order. Add a new lesson here and its one-line rule to the skill.

## Resources

- Before a mesh study, run the coarsest point (or a scratch prototype) and look at its peak memory and output sizes;
  scale them by the node count to the finest mesh. Study C's finest mesh wrote a 16.5 GB result file and its reader
  took 38 of 64 GB of RAM (CalculiX output requests carried into later steps); the coarse mesh's 40 MB file would have
  shown it (x 12 nodes).
- While long runs go, check free RAM and the processes now and then (`Get-Process`, `Win32_OperatingSystem`), not only
  the log: a run can be "progressing" while the machine pages.
- To stop a run of your own, stop its background task (TaskStop), not by killing processes. Then fix the cause, note
  the stopped run in the case's Results, and rerun; don't keep the partial run as evidence of anything but the stop.
- Before a transient mesh study at a fixed time step, compute or measure the Courant number on every level: it
  scales as 1/h, so the finest level runs at a different temporal resolution from the coarsest. Write the
  per-level value in the case and decide on purpose: a fixed dt (the study then mixes in temporal error, and the
  fine level carries a stability risk under PISO, `nOuterCorrectors 1`) or a fixed Courant number (dt scaled with
  h, stated). Study 6 measured max Co 1.2-1.4 on the 3.54 / 2.5 mm levels and 2.36 on 1.77 mm.
- A deforming-mesh run that dies suddenly: read the last max Courant numbers in the kept tail. A jump of several
  times per step (study 6, FSI2 at 1.77 mm: 2.2 -> 5.8 -> 17.9, then a floating point exception in GAMG) means a
  cell collapsing under the mesh motion or a local PISO instability at Courant numbers above 1; the tail alone does
  not separate them (I first called it a collapse and had to correct it: the flag had passed the same position
  before). Choose the next single change so it separates them (more outer correctors fixes only the instability; a
  stiffer mesh motion only the collapse), and keep fields near a known crash time when rerunning.
- On long runs, read the live solver log in the work dir now and then, not only the harness log: the max Courant
  number per simulated second and the coupling iterations per window, from the log's tail (FSI / CFD studies:
  `%LOCALAPPDATA%/Temp/fsi_*/case/fluid/log.pimpleFoam`). A rising trend is the warning a crash otherwise gives
  only after hours.
- Predict a case's run time as the sum over its points: a sweep's scenarios run one after another (FEMM always,
  being one at a time). Study 7's steel case predicted 45-75 min from one point's 35 min and took 105 min for three.
  Where the points are independent, set `numerics.parallel_points` (harness/run.py, 2026-11-28): the run then
  takes as long as its slowest point. Each backend's solve must work in its own temporary folder. Both 3D step
  and roller backends do; check any other before using it. To stop one point of such a run, find its solver by
  working directory (`scripts/proc_cwd.py <pid>`: the processes share name and command line) and stop only that
  PID; the harness records the point as failed and the others carry on.
- **Before offering a refined run, price it from the earlier runs' node counts and solve times, not by feel.** On
  2026-11-28 I offered study 10's "contact mesh and end layers refined together" at 6-10 h. In roller_fe_mesh the
  solve time had grown about as nodes^2.75 (54 k nodes: 0.38 h per step; 101 k: 2.1 h), so the offer would have
  taken about 40 h. Read the earlier `job.sta` too: there, step 1 took 87 Newton iterations and each later step
  10-12, so extra load steps are cheap and the finest mesh sets the time. The affordable version came from checking
  a cheaper discretisation against the exact one before the run (end layers growing 1.4 instead of 1.2: 29 % fewer
  layers, the drawn crown within 0.1 % / 0.8 %; scripts/roller_crown_layers.py). Say in the case header that the
  estimate was wrong and what changed.
- CalculiX contact solves use about one core whatever `threads` says (roller runs, 2026-11-27/28), so several
  roller points can run beside a 12-rank OpenFOAM job on the 12-core machine.
- In a coupled (preCICE) run the slower participant sets the pace: a fluid mesh study on a fixed solid mesh does not
  speed up below the solid's cost. Study 6's 3.54 mm FSI2 level took 8.75 h, as long as the 2.5 mm level (8.9 h),
  against a prediction of 3 h; the solid ran at about 90 % of a core throughout. FSI3 repeated it the next night
  (predicted 4-6 / 9-12 / 22-30 h, took 9.9 / 9.3 / 11.0 h): the time hardly depends on the fluid level at all.
  Time one coupling window per participant before predicting, and predict a mesh level's time from the slower
  participant, never by scaling with the fluid cell count.
- **Overnight runs from a session that will end (a subagent): launch them outside its process tree.** A
  background Bash task belongs to the session, and stopping it stops the WSL ranks too. Write the chain as a
  `.cmd` (one `harness pipeline` after another, appending to a log) and start it through WMI:
  `Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = 'cmd.exe /c
  "<path>.cmd"'; CurrentDirectory = '<repo>'; ProcessStartupInformation = (New-CimInstance -ClassName
  Win32_ProcessStartup -ClientOnly -Property @{ShowWindow = [uint16]0})}`. wsl and the venv work from it (tested
  2026-11-27, study 19 part 3). Note the PID and the log path in the BACKLOG handoff. Daytime runs: add
  `PriorityClass = [uint32]16384` (below normal) to the startup object, and the harness, its ccx children and their
  threads all inherit it, so the user's programs come first. WSL's MPI ranks do not (nice 19 inside the VM is not a
  Windows priority): a 12-rank OpenFOAM job saturates the machine whatever its nice value. How much of the machine
  to use is the user's call, case by case: say the CPU share and the end time when launching (2026-11-28: the step
  run was stopped after 3 h 20 min because the user needed the PC that evening; other days full use is wanted).
  A single scratch solve at below normal: PowerShell `Start-Process -PassThru -NoNewWindow
  -RedirectStandardOutput ...`, then `$p.PriorityClass = 'BelowNormal'` and `$p.WaitForExit()`. Not
  `cmd //c 'start "" /belownormal /wait /b ...'` from Git Bash: the quotes reach cmd escaped (`\"\"`) and it sits
  there without starting anything (2026-11-28, lost 2 min before a check of the process list showed no ccx).
- **Keep long solver logs thinned, not dropped.** The step backends keep files under 5 MB; a 3D foamRun log is
  about 1 KB per iteration, so the first 3D symmetry run lost its stage-2 log. `studies/step_flow_3d.py`
  `thin_log` keeps the header, every 50th iteration and the last ones.
- **Keep what would locate a residual stall.** The 3D step with side walls stalled its p residual at 17x its target
  for 10,000 iterations on both meshes (study 19 part 3, 2026-11-28), and the backend keeps no fields, so the stall
  could not be placed: only the largest spanwise velocity (8 % of U_ref behind the step lip, near the side wall)
  hinted where. For a new 3D CFD configuration, write the final fields of one point (or the residual field) so a
  stall can be located without a rerun. On the step a full rerun costs 3-4 h of all six ranks. A stall set early
  (by iteration 2,000 there) can be located by a rerun stopped soon after, with the step's opt-in stall diagnostics
  (`snapshot_start`, `snapshot_interval`, `stall_probes_m`; `cases/step3d_stall_locate.toml`): about 1 h.
- **Run every script before committing it, a subagent's too.** The step figure script went in with a line break
  inside a string literal (a syntax error) and was found only when the figure was first needed.
- **MPI OpenFOAM: one job at a time, with all the ranks allowed.** The 3D step (566 k cells) ran 0.77 s per
  iteration on 6 ranks, but two 3-rank jobs side by side ran 2.2-2.5 s each (study 19 part 3, 2026-11-27): the
  ranks compete for memory bandwidth and cache, so concurrent MPI jobs lose throughput. Chain cases instead.
  Time a few hundred iterations on the real mesh first; early iterations are slower (more GAMG cycles).
  This includes a case's own `numerics.parallel_points = 2`: step3d_face_layer (2026-11-29) ran its two 6-rank
  points side by side, with a roller point beside them, at 2.4 and 4.0 s per iteration. Alone they would have taken
  about 1.1 and 1.3 s (SIMPLEC's 0.88 and 1.09 plus 22 % more cells), so one after the other would have been faster.
- **A watcher that waits for a log line: test its pattern on the live log first.** OpenFOAM 14 prints
  `Time = 3000s` (with the s), so a wait on `^Time = 3000$` never matched, and the stop rule due at iteration 3,000
  was applied at 3,466, only because the user asked for a status (step3d_face_layer, 2026-11-29). Match
  `^Time = 3000s\?$`, and before relying on the watcher, grep the same pattern for an iteration already in the log.

## Failure handling

- **A sweep must be numeric.** The harness formats sweep values as numbers for the point labels; a sweep over a text
  parameter (`bc = ["H2", "H1"]`) stops before any point runs ("Unknown format code 'g' for object of type 'str'").
  Sweep a numeric parameter that selects the case instead (study 11 part 2: the plate's conductivity, 0 and 1e9, for
  the two bounds).
- **Every failed run gets a row in `FAILURES.md` in the same session** (software and version, what happened, cause
  or "not diagnosed", status), and its lesson goes into the matching skill. `tests/test_failures_ledger.py` fails
  when a committed run with a failed point is missing; `python scripts/list_failures.py --all` lists every failed
  point, uncommitted ones too. Before diagnosing a new crash, read the ledger: the same software may have failed
  the same way before (the FSI solid's crash chain took four runs to see because each was treated alone).
- **Track the solver's effort over the run, not only its end.** A solver whose Newton iterations per step creep
  upward (CalculiX's `.sta`, column ITRS; 2 for most of the run, then 3, 4, 7, 14) is heading for a failure long
  before it fails; finished runs stay flat. Look at what all failed attempts SHARE, settings never changed
  included: the FSI attempts all kept `solid_alpha = 0`, the undamped integrator that had already broken CSM3.
  Start long dynamic or coupled solids damped (HHT alpha -0.05, the FSI model's default since 2026-11-26: no creep
  in any of six full-length damped runs, FSI2 a / b / c to 15 s and FSI3 dt_a / b / c to 8 s, 2 Newton iterations in
  all of about 750,000 solid attempts; results within 0.06 % of the undamped runs, 0.004 % at the finest step;
  build-model `references/tool-notes.md`).
- **A coupled run can die without ending.** `ccx_preCICE` (adapter 2.20.2) crashed twice on 2026-11-24 with heap
  corruption ("corrupted double-linked list") at 6.9 s and 14.0 s, while a sibling ran 15 s cleanly. It is NOT
  random: the unchanged rerun of FSI3 dt_a died again at 6.902 s, so a plain rerun repeats it (do not spend hours on
  one; cut-and-score below, or change something in the solid's setup, with the user's decision). Read the solid's
  log tail before the abort: in every case the solid's Newton residual was rising at iterations 5-7 of a window's
  first coupling iteration, and under `*DYNAMIC, DIRECT` CalculiX stops on non-convergence (its divergence check fires
  after I_0 = 4); the stop is what corrupts the heap. Tested 2026-11-25: `numerics.solid_iteration_limit = 40`
  (FSI study) carried FSI3 dt_a through its 6.902 s window (14 Newton iterations) but it died 9 ms later, where the
  COUPLING stopped converging (preCICE residual stuck at 0.4-1.4 over seven iterations; IQN-ILS with 15 reused
  windows, about 70 columns) and handed the solid a 0.27 m increment. Read `precice-*-convergence.log` for the crash
  window too: a stalled coupling residual means the next change is the acceleration (fewer reused windows, a
  stronger filter), not the solid. Raising one limit only moves the crash to the next weakest link. Then the
  acceleration from preCICE's own FSI3 tutorial (r2, 2026-11-25) died at 6.895 s, in the solid on a window's first
  coupling iteration, on an ordinary-looking load. **Stop rule:** when fixes to different parts of the numerics all
  fail within a few steps of the same physical time, with different symptoms, and the records agree to 0.1 % up to
  there, the numerics you are changing are not the cause. Look at what all the attempts share, settings never
  changed included (here first read as the coarse step; it was the undamped solid integrator, alpha 0, shared by
  every attempt: alpha -0.05 alone cured it, 2026-11-26, Newton at 2 in all 44,948 attempts, metrics within
  0.06 %), and test that one shared thing alone, or cut and score the record and state the limit. The dead solver process:
  its abort handler never exits, so the dead process holds a core and the harness waits forever. **Fixed
  2026-11-25:** the handler is Open MPI's (`opal_signal` 6,7,8,11; preCICE links Open MPI 4.1.2), which prints a
  backtrace from the corrupted heap and spins. `export OMPI_MCA_opal_signal=""` before launching a participant
  (`models/fsi/run_turek_hron_fsi.sh`) makes it exit at once (code 134) and the run fail cleanly. A crash is
  reproducible in seconds with `numerics.solid_iteration_limit = 1` and `ramp_time_s = 0` (the solid's first
  increment cannot converge): use that to test anything on the crash path, not a 4-hour run. Check long coupled
  runs by the age of their solver logs, not only the newest time directory: a log untouched for longer than a few
  write intervals while `ps` still lists both participants (or only one) means a hang. Killing a process needs the
  user's go-ahead; then rerun unchanged and record the crash in the case header. A third crash (FSI2 r1 level c,
  14.05 of 15 s) was scored instead, with the user's decision: the harness keeps a failed point's watch-point, force
  and coupling logs, and `scripts/score_truncated_fsi.py OUT.json --t-end T RUN...` applies the study's own metrics,
  point checks and run-level check to records cut at T, every level on the same window (it reproduces a finished
  run's harness metrics exactly at its full length). Ask before choosing between that and a rerun. Checked
  against full records on 2026-11-26: FSI2's three levels scored cut at 14.0 s (alpha 0, two of them crashed) and
  rerun to 15 s (alpha -0.05) gave the same classification for every quantity and GCIs within 0.04 percentage
  points, so a cut a few periods short of the end is a sound basis for a verdict when the cut window is periodic.
  The script refuses runs whose [numerics] differ, on purpose. To show that a mixed set (one level at other settings)
  would not change the verdict, call its `score()` and the study's `verify_run_level` on both sets in a labelled
  comparison and keep the output in the run (FSI3 time steps, 2026-11-26: alpha 0 against -0.05 at level b, same
  classification, GCIs within 0.02 percentage points, `p4_alpha_vs_mixed_t7999.json`). Do not loosen the refusal.
- **Check how a coupled run ends, not only how it runs.** Ending a preCICE coupling on `max-time` makes preCICE
  shorten the last window to a float remainder (8 - 7.999000000000001 = 0.000999999999999446 s); a solver that also
  clips its increment to its own step's end (CalculiX, from its accumulated step fraction) can come up about 1e-12 s
  short, preCICE then asks for a 1e-12 s sub-step and CalculiX takes dt = 0 and corrupts its heap (FSI3 dt_a alpha
  -0.05, 2026-11-26: 7,999 good windows, then SIGABRT; FSI3 dt_c's last-step crash was most likely the same). Whether
  a given end time trips it depends on round-off, so it cannot be predicted (an emulation of both clocks did not
  reproduce it). End on `max-time-windows` (an integer) and give the participant's own step a margin past the end
  (`models/fsi/turek_hron_fsi.py`), then confirm on a short coupled run that both participants exit 0. Confirmed on
  full length 2026-11-26: every rerun with this end, FSI3 dt_c included (its alpha-0 run died on the last step),
  ended normally on both sides.
- **Predict convergence per quantity, not from one ratio.** FSI3's force predictions assumed the tip's ratio per
  halving of the step (0.38) for every force: drag followed it (0.36), lift converged faster (0.27, order 1.9), so its
  GCI landed under the predicted range. Wall-time predictions made beside other runs miss when those runs end early:
  dt_c took 17 h 19 min against 18-24 h once it ran alone; state the load assumed.
- **Settling time depends on the corner, not only the model.** Study 11's emissivity-0.1 corners had a time constant
  of about 534 s against 242 s at 0.9 (radiation carried 22 % of the heat instead of 75 %), so a 2,400 s run sized from
  one prototype corner left them unsettled (0.62 K over the last tenth against 0.3). Size the run length from the
  slowest corner: a short pilot at each extreme, or about 7 time constants of the slowest.
- **A settled check on one temperature can pass in a run that has not settled.** The redesign runs (shell and bridge)
  all passed "component change over the last tenth under 0.3 K" while heat out was still 1-4 % off the input: a slow
  mode of the whole box (time constant about 1,200 s) moves the component only a few tenths of a kelvin per tenth of
  the run. Judge settling by the heat balance (computed with real face areas) as well, and when a run stops short,
  estimate the settled values (Aitken over the last three equally spaced samples) and say how far each verdict sits
  from them, rather than reporting the end values as settled. Tested 2026-11-25: Aitken over the last three 3,600 s
  writes predicted all ten 9,000 s redesign runs (seven time constants, heat balance under 0.05 %) to within 0.02 K
  on the component, air and board maximum. For a single slow first-order mode it is reliable; still confirm with a
  long run before a verdict sits within about 1 K of a limit (one did: 84.34 C against 85).
