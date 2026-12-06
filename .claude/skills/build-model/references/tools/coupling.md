# Tool notes: Coupling

Part of build-model's tool notes (partitioned OpenFOAM-CalculiX coupling (cold plate) and preCICE (study 6)). Index: [../tool-notes.md](../tool-notes.md).

## Partitioned coupling (OpenFOAM <-> CalculiX, cold-plate chain)

- Match the meshes at the interface one to one (same cell size along the wall), so heat passes
  across exactly and the handoff energy check can be tight (1e-6 or better).
- Robin-Neumann coupling: the CFD takes the wall flux from the solid (fixedGradient,
  nonuniform list), the solid takes a film with a constant coefficient h* and sink
  T_wall,CFD - q/h*. Keep h* constant if an exact series reference for the solid needs it.
- **Coupling passes scale with the mesh, so budget for them.** The cold plate needed 21 passes at
  20 cells and 26 at 40 (Aitken, about 0.75 contraction per pass), not the under-10 a plate Biot
  number of 0.045 suggested: the rate is set by the coolant's local coefficient at the plate's
  leading edge, far above h*. Set `coupling_max_iterations` from a pilot run (60 here), and make
  each pass cheap (inner T tolerance, in openfoam.md) rather than cutting passes.
- The plain fixed point converges only as fast as 1 - h*/h_fluid for short-wavelength errors;
  where the coolant's local coefficient is far above h* (start of heating) that was 0.81 per
  iteration. Aitken dynamic relaxation fixes it (allow omega up to about 10).
- Aitken steps with omega > 2 amplify the rounding error of the total heat by |1 - omega| each
  pass (1.4e-6 after 20 passes). Rescale the flux to the known total after every step.
- The `functions` solver restarting from a temperature-stage time directory needs the frozen
  flow fields there (`p`, `U`, `phi`): the temperature stage writes only `T`. Copy them from the
  flow time before each pass.
- When the heated wall reaches the inlet cells, the fixed-temperature inlet draws heat back
  out, and an outlet column misses the last half cell of heating (5e-4 of the energy balance).
  Let the channel run past the heated region with adiabatic walls at both ends.
- A plate that conducts dumps a flux spike into the fresh coolant at its leading edge. With
  plain linearUpwind the cell just upstream undershot below the inlet temperature (24.58 C
  for a 25 C inlet). A cell-limited reconstruction gradient (`cellLimited Gauss linear 1`
  for `grad(T)` in the `linearUpwind` scheme) removed it and still converged exactly; the TVD
  flux limiters that cycled in the heated-channel study were not needed.

## preCICE coupling (OpenFOAM v2512 + CalculiX, study 6)

- **OpenFOAM function objects write at every coupling sub-iteration** under implicit coupling (FSI3 at dt 0.0005 s:
  104,426 force rows for 16,001 steps, 18 MB). At dt 0.00025 s force.dat passed the harness's 20 MB keep limit and was
  lost with the work dir. The FSI study now keeps one row per time, the last (the converged iteration): the metrics
  are identical to four decimals and the file is 6x smaller.
- **The coupled runs are deterministic**: unchanged reruns of FSI3 dt_a and FSI2 r1 level a crashed at the same time
  as their first runs (6.902 and 14.009 s) with byte-identical watch-point logs. A rerun is a reproducibility check,
  never a cure (the crash chain and its cure: run-case lessons.md, 'A coupled run can die without ending').
- **Take the coupling numerics from the tool's own setup for the same problem, and record where each setting came
  from.** Study 6 copied the IQN-ILS block from preCICE's perpendicular-flap tutorial, a mild case (time window
  0.01 s, tolerance 5e-3): QR2 filter 1e-2, initial relaxation 0.5, 100 used iterations. preCICE ships a
  Turek-Hron FSI3 tutorial (`~/precice-tutorials/turek-hron-fsi3`) with QR2 1.2e-3, relaxation 0.1 and 60 used
  iterations; it sat unread on disk through three days of crashes (FSI3 dt_a at 6.902 s in the solid; with
  `solid_iteration_limit` at 6.911 s, the coupling residual stalled at 0.4-1.4 in one window after 6,910 good ones).
  The settings are now `numerics.coupling_filter_limit`, `coupling_initial_relaxation`,
  `coupling_max_used_iterations` and `coupling_time_windows_reused` (the defaults are unchanged). Revision 2 of
  dt_a tested the tutorial's values and still died (6.895 s): the cause was the undamped solid (tools/calculix.md,
  HHT). Before writing any solver setting, look for the tool's own example of the same benchmark.

- The preCICE OpenFOAM adapter (v1.4.0) supports the openfoam.com line v1812 to v2606, not
  openfoam.org v14 (its newest .org branch is OpenFOAM 10). Install openfoam.com v2512 beside v14; its
  bashrc is `/usr/lib/openfoam/openfoam2512/etc/bashrc`, outside the `/opt/openfoam*` the harness
  searches.
- preCICE 3.5 has no Ubuntu 22.04 package; 3.4.1 does. A simulated install (`apt-get install -s ./*.deb`)
  showed the dependencies (about 137 packages, Boost and PETSc) without sudo.
- `apt-get install openfoam2512-dev` downloads well over 1 GB; it can look stalled for minutes.
- The OpenFOAM adapter v1.4.0 builds without sudo: unpack the release tarball, source the v2512 bashrc,
  run `./Allwmake`. The library lands in `$FOAM_USER_LIBBIN`.
- **Smoke test the adapter pair before your own case:** the tutorials' `perpendicular-flap` with
  `fluid-openfoam` and `solid-calculix` (2026-11-21: 5 s run in about 10 min). Compare the flap-tip
  watchpoint (`solid-calculix/precice-Solid-watchpoint-Flap-Tip.log`) with
  `reference-results/watchpoints.tar.gz`. Its peak matched the OpenFOAM v2404 reference to 5 digits,
  with the largest difference 0.7 % of the peak.
- The tutorials' `reference-results/*.tar.gz` are Git LFS pointers in a plain clone. Fetch the real file from
  `https://media.githubusercontent.com/media/precice/tutorials/develop/<path>` and check it against the
  pointer's sha256.
- Use the tutorials' develop branch with adapter v1.4.0; the last tutorials release dates from 2024.
- **Clear the positional arguments before sourcing the openfoam.com bashrc in a script** (`set --`).
  `source` passes the script's own arguments on, and the v2512 bashrc parses them as its options: with a case
  path and a bashrc path inherited it crawled through `foamEtcFile` for minutes; cleared, it loads in 0.4 s.
  The openfoam.org v14 bashrc did not care, which is why run_heated.sh never showed it.
- Wetted node set for `ccx_preCICE`: leave out the clamped nodes. Their loads are missing from CalculiX's reaction
  totals (tools/calculix.md, 'RF is the internal nodal force'), which breaks a force-transfer check (fluid force on
  the body + clamp reaction = 0); preCICE's conservative mapping hands their share to the neighbours.
- Coupled start-up from rest: relative convergence on near-zero forces costs 5-8 iterations per window at
  first, falling to 2-3 once the flow builds. A ramped channel inflow puts large unsteady forces on the body
  (the whole channel accelerates): drag ran ahead of the ramp (13 N/m at half speed in FSI1).
- **Lift jitter at every coupling window is coupling noise, not shedding** (FSI1, Re 20): about 600 sign changes in
  800 steps, +-2 % peak to peak, zero mean. A peak-to-peak steadiness check and an end-of-run value both pick it up.
  Judge steadiness by drift (the mean of each half of the last window) and report window means
  (`numerics.metric_average_s`, `verification.steady_measure = "drift"`); a coupling tolerance of 1e-6 instead of
  1e-4 cut the jitter 72 x for 19 % more coupling iterations and left the means unchanged to 5 digits.
- **Refining the solid is expensive and, for FSI1, nearly irrelevant:** 1.25 mm instead of 2.5 mm moved uy(A) by
  0.035 % and took 3 h 45 min instead of 51 min (ccx dominates once the solid has about 9500 nodes).
- **Under the adapter, CalculiX writes its `.dat` (`*NODE PRINT`) only at the last increment**, whatever FREQUENCY
  says: FSI3's flag.dat stayed 0 bytes for 7.7 h and 15000 increments, and FSI1's "2 s mean" of the clamp reaction
  equalled the end value to every digit. Fine for a steady case; a periodic case cannot average the reaction over
  whole periods from it, and the end-of-run balance of an oscillating body includes its inertia (FSI2's check read
  1.52 against 1e-2 and meant nothing). For a periodic force-transfer check compare what the solid RECEIVES each
  window with the fluid's force at the same instant: `<watch-integral mesh="..." name="Wet"
  scale-with-connectivity="false" />` in each participant writes `precice-<Participant>-watchintegral-Wet.log`
  (Time and the sums of every data on the mesh, columns named `Force0 Force1 ...`, every window; preCICE 3.4.1).
  FSI1 smoke (5 mm, 40 windows): received against written 0.0 (the conservative RBF mapping keeps the sum exactly),
  written against OpenFOAM's forcesFlag 2.8e-9. Take per-window histories from these logs and the watchpoint log,
  not from the `.dat`.
- **Test that a fallback path cannot replace the quantity a check is defined on.** The periodic force-transfer
  check fell back, silently, to end values when its whole-period means were empty; report "not evaluable"
  (a NaN value fails visibly) instead.
- Turek-Hron FSI2 (density ratio 10, Re 100) at fluid 2.5 mm, dt 0.001: the oscillation grows from rest with no
  imposed perturbation (from about 5 s) and is periodic by 9 s; 7.2 coupling iterations per window at 1e-5 (twice
  FSI1's), 15000 windows in 7 h 42 min while sharing the CPU; every quantity within 2.1 % of the benchmark.
