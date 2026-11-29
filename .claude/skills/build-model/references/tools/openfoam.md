# Tool notes: OpenFOAM

Part of build-model's tool notes (openfoam.org v14 in WSL: meshing, solvers, RANS pipe and step, passive-scalar heat transfer, buoyancy and radiation). Index: [../tool-notes.md](../tool-notes.md).

## OpenFOAM (openfoam.org v14, in WSL)

- Install: the openfoam.org apt repository downloads through SourceForge
  mirrors, which can time out. Download the `.deb` over HTTPS, check its SHA256
  against `apt-cache show`, then have the user `apt-get install` the local file
  (sudo needs the user's password).
- Map paths with `harness.openfoam.to_wsl_path`, never `wsl wslpath` on a Windows path from Python: the backslashes
  arrive eaten (`C:UsersmrstegoAppData...`), and a following `cd '<that>'` with an empty or bad path left the shell
  in the repo root, where blockMesh / checkMesh wrote their logs (2026-11-29; removed, nothing else touched). Write
  `cd '<dir>' || exit 9` so a bad path stops the script.
- An optional mesh parameter (study 19's `step_face_layer`): dump every existing case's blockMeshDict (2D and 3D)
  before and after the change and diff them (all 15 byte-identical there), and pass the option to every stage that
  builds the mesh: the 3D backend's 2D stage filtered its parameters to the 2D writer's required PARAMS and would
  have built the old x-y mesh under the new 3D one (`OPTIONAL_PARAMS`, tested).
- Calling from Windows: `wsl -- bash <script> <case> <bashrc>` with paths mapped
  `C:\x` → `/mnt/c/x`. Use a script file rather than an inline `bash -c` from
  PowerShell, which expands `$` first. From Git Bash, call `wsl` through
  PowerShell to avoid path mangling.
- blockMesh `simpleGrading` is last cell / first cell along each block edge.
  Check which end is the wall before choosing the ratio.
- `polyLine` edges give smooth curved walls (cosine contraction).
- `flowRateInletVelocity` with `profile laminarBL` gives a fully developed
  inlet at an exact flow rate; it needs `wallDist { method meshWave; }` in
  fvSchemes. Its written `U` contains nested sub-dictionaries with their own
  `value`, so a patch parser must match braces and take only the top-level
  `value`.
- `meanVelocityForce` is an fvConstraint in `system/fvConstraints`; it prints
  `pressure gradient = <kinematic>` each iteration.
- All-Neumann pressure (cyclic, walls, symmetry) needs `pRefCell` / `pRefValue`.
  Cyclic patches need at least two cells across.
- Use `foamPostProcess -func writeCellCentres -latestTime` for cell centres; its
  boundary values are face centres, useful for matching patch faces to cells.
- Pressure is kinematic (p/rho); multiply by density.
- Steady laminar SIMPLE: `residualControl` uses normalised initial residuals,
  which stall for fields that are exactly zero or uniform. See
  convergence-diagnosis.md.
- **Each foamRun writes its function objects' files into `postProcessing/<name>/<its own start time>/`.** A
  two-stage run (start-up, then `startFrom latestTime`) has `yPlus/0/` (the start-up stage) and `yPlus/500/` (the
  real run). Study 19 part 2 read `yPlus/0/yPlus.dat` and so checked the y+ of iteration 500, not of the converged
  field (found 2026-11-27; at level 0.5 the start-up max was 1.44, the converged 0.47). Read the last start-time
  directory, or the final field's patch values.
- **3D, sublayer-resolved, from a uniform start diverged in 30 iterations** (FPE in GAMG's coarsest level) where
  the same 2D mesh starts fine (study 19 part 3). Start the 3D case from the 2D solution copied to every spanwise
  layer: blockMesh numbers cells block by block, i fastest, then j, then k, so the map is index arithmetic
  (`models/cfd/step3d_openfoam.py` `extrude_index`); check it on the cell centres after the run (exact to 1e-13 m).
- **A velocity component that is zero everywhere stalls `residualControl` for the whole vector.** A 3D case with
  both z planes symmetry planes (the 2D limit of the 3D step) has Uz = 0; its normalised residual sat at 1.7e-3
  while Uy fell to 7e-5, and OpenFOAM's U criterion takes the largest component, so the run could never stop
  (study 19 part 3, first attempt stopped after 192 iterations). Judge the other components yourself, check
  that the zero component is zero, and give such a run a fixed iteration budget.
- **SIMPLEC (`consistent yes`) leaves a larger continuity error at the same residual targets.** Its pressure
  equation has larger coefficients, so a normalised p residual of 1e-6 is a larger flux imbalance, and the
  error after each pressure solve is relTol x the initial one. The 3D step converged to part 2's residual
  targets with sum local 1.84e-6 (part 2's SIMPLE runs: 2.6e-8) and failed the 1e-6 check; p relTol 0.01
  instead of 0.05 cut it 5.4x at once for 24 % more time per iteration (study 19 part 3). Set relTol with the
  solver, not the check.
- **A tighter pressure solve lowers the continuity error, not a residual floor.** The 3D step with side walls
  levelled its outer p residual at about 1.1e-5 whatever the coupling; p relTol 0.001 instead of 0.01
  (step3d_p_tol, 2026-11-29) gave the same p and Uz residuals to 0.4 % at every iteration and cut only the
  continuity error, 8.7x (3.9e-6 to 4.5e-7). GAMG (Gauss-Seidel) takes the first two decades fast and the third
  slowly: 17-19 cycles per solve at the floor against 6, 59-69 early against 25-28, so price a tighter relTol at
  about 3x the cycles, not 1.5x (predicted 9-12, missed).
- **`probes` read the cell that contains the point, not the point.** The 3D step's recovery probes at x = -4 H and
  30 H returned whole cells 0.2-0.3 H from the stations, while the study's field reading interpolates the wall cells
  to the station. Resolving the step face (a wall layer at x = 0 that shortened the segments) moved the 30 H probe
  from the cell at 29.71 H (Cp 0.13230) to the one at 30.21 H (0.13183): a "recovery shift" of -0.0005 read from the
  probes was mostly the probe changing cells; on the interpolated field it was -0.0001 to -0.0002 (step3d_p_tol,
  2026-11-29, correcting step3d_face_layer). Compare probe histories only between runs on one mesh; across meshes,
  compare values interpolated to the station.
- In the 3D step with both z planes symmetry planes, a spurious Uz of 1.3e-3 U_ref appeared only in the first
  cell column behind the step face, inside the nearly stagnant corner eddy (local Ux about 0.1 m/s); every
  output matched the 2D model to 1e-4. To locate such things: `foamPostProcess -func writeCellVolumes` and
  `-func "div(phi)"` on the final time, then rank cells by |field| x volume (scratch uzwhere.py, 2026-11-27).
  In openfoam.org v14 writeCellVolumes writes the field `Vc`, not `V`. v14's `residuals` function object logs
  totals only (no residual fields, unlike OpenFOAM.com's `solverInfo`). For fields at late iterations, use
  `writeObjects` with `writeControl timeStep; writeInterval N; startTime T;` (it fires when the time index divides
  by N) and reconstruct those times with `reconstructPar -time "t1,t2,..."`. The 3D step's opt-in
  `snapshot_start`, `snapshot_interval` and `stall_probes_m` numerics do all of this
  (`studies/step_flow_3d.py stall_diagnostics`, 2026-11-28).
- MPI in WSL: `nice -n 19 mpirun -np N --bind-to none foamRun -parallel` (the ranks inherit nice; unbound so a
  shared machine's scheduler places them), `decomposePar -force` with `method scotch`, then `reconstructPar
  -latestTime` before `writeCellCentres`. Function-object files (probes, surfaceFieldValue) are written once, at
  the case level. Killing the Windows-side task (TaskStop) ended the WSL ranks too; check with `ps` in WSL.
- `growth_for` (the step writers' geometric grading) searches growth ratios up to 2 only: with too few cells for the
  length it returns 2 and the cells no longer fill it. Assert the filled length after calling it.
- Write ASCII fields with `writePrecision 12` so mesh-convergence differences
  are resolved.


- **`flowRateInletVelocity` with `profile laminarBL` is not an exact parabola.** It normalises each
  face's wall distance by the largest distance among the inlet faces, not by the half-height, then
  rescales to the flow rate: on 22 inlet faces the Turek-Hron profile was +1.5 % at the walls and
  -1.6 % mid-channel (the heated channel's 0.57 % peak error at 20 cells was the same effect). When a
  benchmark prescribes the profile, use `fixedProfile` (`direction (0 1 0); origin 0; profile table
  (...)`, a few thousand points) and check the face values against it; the flow rate then carries
  the midpoint-sampling error 0.5 (face width / H)^2, which converges with the mesh.
- **Budget wall time per mesh level from a measured cost per iteration, and keep timeouts in the case.**
  The heated channel's SIMPLE iteration took 0.39 s at 80 cells across and 7.4 s at 160 (19x for 4x the
  cells, with the CPU shared by other runs), so the 160-cell point hit a fixed 2-hour backend timeout
  halfway through. Set `flow_iterations` from where the residuals actually reach the convergence check's
  limit (here about 1e-8 by iteration 940), and give the backend a `solver_timeout_s` numerics setting.
- **Gmsh's quad recombination (`Mesh.Algorithm = 8; Recombine`) can wrap one cell around a convex corner.** At a 1.72 mm size
  (turek_hron_fsi1_noise_a) the flag's upper tip corner was shared by two quads (165 and 105 deg) instead of three of
  about 90; checkMesh said OK (max skewness 0.994, limit 4), every check passed, and uy(A) came out 28 % low; at 1.75
  mm the corner was clean again. It depends on the exact size, so nothing warns you: check the angles of the cells on
  the measured surface (`studies/turek_hron_fsi.py` `flag_cell_quality`), and rebuild a suspect mesh from the kept
  mesh.geo: Gmsh regenerates it exactly (same cell count), so a defect can be located after the run.
- **Nested 2D meshes: refine in Gmsh, not with OpenFOAM's `refineMesh`.** On an extruded unstructured quad mesh,
  `refineMesh -all` (with or without a dict, `useHexTopology` or `hexRef8`) cut about 800 of 13,047 skewed quads twice
  in one direction: 3,345 polyhedra at the first split, skewness 6.4 and a failed checkMesh at the second. (Without
  the `empty` patch type set first it splits in z too: 8x, not 4x.) What works: mesh the 2D surface once at the base
  size, then `Mesh 2; RefineMesh; ... Save "mesh2d.msh";` in the .geo, run with `gmsh mesh.geo -parse_and_exit`.
  Each quad splits into four, the new boundary nodes land on the true OpenCASCADE curves (arc nodes on the circle to
  1e-16 m), and the counts are exact (x4 per level). Gmsh's extrusion cannot follow (the extruded side faces would be
  split into two layers), so extrude in Python (`models/cfd/turek_hron_openfoam.py` `extrude_msh22`: base quads
  ordered counter-clockwise for positive hex volumes; boundary quads from the physical curves' lines). Midpoint
  splitting is not angle-preserving: non-orthogonality grew 34 -> 42 -> 45 deg over two levels; check it.
- **Gmsh `-setnumber` did not override a `DefineNumber` in the .geo** (the mesh came out unchanged);
  write the sizes into the .geo itself. `gmshToFoam` names patches after the physical groups and types
  them all `patch`: set `empty`, `wall` with `foamDictionary constant/polyMesh/boundary -entry
  entry0/<name>/type -set <type>`.

### OpenFOAM turbulent pipe flow (RANS on a periodic wedge, study 19)

- **checkMesh's aspect ratio on a wedge is about axial length / radial cell height.** A wedge mesh is 2D, so the
  3D measure is skipped and the face-area ratio in the two solution directions is what counts. A fixed axial
  length (D/50) against sub-micron wall cells at Re 2e6 gave 2884 and failed the mesh check.
  `numerics.axial_length_rule = "geometric_mean"` ties the length to the cells (sqrt(wall x axis cell), ratio about
  19 at both ends), and the converged f does not change (4e-8). **But it slows SIMPLE's convergence by orders of
  magnitude on wall-resolved grids** (study 19, r1): the same n160 mesh converged to 3e-11 in 15000 iterations with
  2 mm, and only to 9e-5 after 80000 with 0.10 mm; n320 and a probe at n640 never converged. Use the default D/50
  wherever checkMesh allows it (at Re 1e5 up to n320, ratio 759). Where it does not, shorten the length only as far as
  checkMesh needs, not to the geometric mean: n640 at Re 1e5 with 1 mm (half the default, ratio 760) converged, slowly
  (gradient steady to 1.6e-10 within the 300000-iteration cap; residuals never reach 1e-9), and n160 / n320 repeated
  their 2 mm values exactly (r3). Wall-function meshes converged fine with the rule.
- **The pressure residual never falls in a fully periodic domain** (pressure is a constant there): set its
  residual control to 1 and judge convergence on the meanVelocityForce gradient's history and on U, k, omega.
- **Until converged, the two routes to f disagree:** the wall shear and the meanVelocityForce gradient differ by the
  momentum still changing in the domain (7e-3 on the unconverged n320). The force-balance check is therefore also a
  convergence check; do not report the wall-shear f of a point that fails it.
- **k-omega SST with the sublayer resolved (y+ below 1) converges at about first order in f.** 0.01730 / 0.01783 /
  0.01813 / 0.01828 on 40 / 80 / 160 / 320 cells (wall cell halved each time; observed order 0.84, then 0.98),
  extrapolating to +2.4 % on Prandtl: the -0.9 % agreement at 80 cells was mesh error with the wrong sign. Do not
  quote one mesh's agreement; extrapolate, and expect a GCI near 1 % even at 320 cells.
- **Wall functions (nutkWallFunction, kqRWallFunction, omegaWallFunction, v14) sit about 5 % below Prandtl's
  smooth-pipe law** at Re 1e5 to 2e6, independent of the core mesh (GCI 0.02 %) and only weakly dependent on
  where the first cell sits (-5.23 to -4.75 % over cell-centre y+ 29-196). For a 5 % pressure-drop
  requirement, resolve the sublayer instead.
- **A wall-function mesh study must hold the wall cell and refine the core,** which needs room: at Re 1e5 the
  pipe radius is only about 2400 wall units, so a first cell of 100 leaves the grading uniform and refining
  shrinks the wall cell. Use a higher Reynolds number for that study.

### OpenFOAM heat transfer (temperature as a passive scalar)

- Constant properties make temperature a passive scalar: keep `incompressibleFluid` and add
  the `scalarTransport` function object (`diffusivity viscosity; alphal 1/Pr`), with
  `div(phi,T)` in fvSchemes and a `T` solver in fvSolution.
- A `fixedGradient` wall (heat flux q/k) writes no wall value. Evaluate it as the BC does:
  wall-cell value + gradient x centre-to-wall distance.
- `linearUpwind` overshoots at a step in the wall condition (heated to adiabatic): +0.06 to
  +0.11 K at the last heated cell, exactly where the peak wall temperature is. **Bounded TVD
  schemes were not the fix** (heated channel, revision 2): `limitedLinear 1`, `limitedLinear 0.2`,
  `vanLeer` and `Minmod` all cycled from one iteration to the next (a cell flipping 0.025-0.1 K,
  the energy balance stuck at 4-7e-5), and under-relaxing T only masked it. Keep `linearUpwind`,
  which converges exactly; its overshoot is conservative and shrinks with the mesh, and the
  peak-vs-reference and GCI checks bound it. Where the overshoot is at the inflow (a flux spike),
  `cellLimited Gauss linear 1` for `grad(T)` removed it (cold plate, in coupling.md).
- Judge scalar convergence on the field itself (keep two writes with `purgeWrite 2`, compare
  them), not on the normalised residual, which a limiter can hold near 1e-5.
- Validate a thermal-entry model against the Graetz solution (validation/graetz.py), not the
  fully developed Nusselt number: at Pe ~ 1400 a 50 mm channel never reaches it.
- **Don't solve each outer iteration's T system to machine precision.** With `relTol 0` and
  `tolerance 1e-14` every one of 1000 outer iterations took about 200 BiCGStab sweeps at 90 k
  cells (8 min per coupling pass, growing about 12x per mesh doubling). The outer iterations only
  converge the deferred `linearUpwind` correction, so `relTol 0.01` gave the same field to 5e-7
  at a third of the time (cold plate: numerics `temperature_solver_rel_tol`). Keep the tight
  absolute tolerance; judge convergence on the field, as above.
- **A step in the wall flux is a singular point for any wall-temperature reference.** Where a
  conducting plate starts, the flux jumps from zero and the wall temperature goes like x^(1/3)
  (Leveque); the maximum error against the no-axial-conduction reference sat in the cell at the
  step and did not converge (5.5 / 2.8 / 6.3 % at 20 / 40 / 80 cells). Compare outside a band of
  about 2 gap heights round each step (verification `wall_edge_exclusion_gaps`): there it
  converged at second order (1.04 / 0.27 / 0.08 %).

### Buoyancy and radiation with the `fluid` solver (study 11)

- **OpenFOAM's `Boussinesq` equation of state is not the Boussinesq approximation**: rho = rho0 (1 - beta (T - T0))
  enters every term, including the energy equation's diffusion. Over a 100 K span a pure-conduction annulus missed the
  exact log profile by 3 K; keep beta dT small (3e-4 in the cavity: Ra set through g) or, with no gravity, use
  `rhoConst`.
- **`wallHeatFlux` reported a conductivity 1.33 x mu Cp / Pr** for `heRhoThermo` + `hConst` + Boussinesq (Nu 1.49 at
  Ra 1e3 against 1.117, a constant factor at every Ra), while the temperature field gives the bench mark and Ra 1e4
  shows the solver's diffusivity is the intended one. Take heat fluxes from the field, not from `wallHeatFlux`.
- **The wall gradient in the solver is first order**: a wall-gradient readout (even a second-order one-sided fit) was
  2-5 % off on a 20-cell annulus; with no source the flux is conserved, so read it across an interior face (central,
  second order): 0.05 %.
- **Radiation is an fvModel** (OpenFOAM 11+): `constant/fvModels { radiation { type radiation; libs
  ("libradiationModels.so"); } }`; without it `radiationProperties` is silently ignored. fvDOM's wall emissivity
  is set in `IDefault`'s `greyDiffusiveRadiation` condition (`emissivityMode lookup`). The `viewFactor` model and its
  `faceAgglomerate` / `viewFactorsGen` utilities exist in v14 but no tutorial uses them.
- **Conjugate heat transfer (`foamMultiRun`, regions from `splitMeshRegions -cellZones all`; v14 takes `all`, not
  `-overwrite`)**: a hollow board with fixed surface fluxes overheated its component (154 C: no spreading), so the board
  is a solid region with `heatSource` fvModels (q in W/m3) and `coupledTemperature` interfaces (`qr qr` on the fluid
  side, `qrNbr qr` on the solid). A steady coupled SIMPLE solve looked converged for thousands of iterations, then
  diverged (continuity errors, FPE in the pressure solve) at 9,246: run it transient to a settled state, as the CHT
  tutorials do, and judge steadiness from the heat balance and the temperature history.
- **Perfect gas needs absolute pressure**: p = 0 with `perfectGas` gives rho = 0 and an FPE in nu = mu / rho at the first
  step; p 1e5, p_rgh 0 and `constant/pRef` 1e5, as the tutorials have.
- **A wall as a boundary condition has no lateral conduction.** `externalTemperature` on the air's wall patch loses each
  face's heat where it arrives. Fine for distributed heating (conservative for hot spots), wrong for any concentrated
  path into a wall: a 5 W bridge to a 20 mm strip of lid would sit about 110 K above ambient. Model the walls as a thin
  solid region (study 11's `shell`, an outer ring of blocks with `outside` carrying the external condition) before
  sizing any conduction path. A region's interfaces come out of `splitMeshRegions` as `<owner>_to_<neighbour>` for
  each adjacent pair; generate the boundary entries from the block adjacency (explicit names, never two regex keys).
  Inertia grows with the shell (2 mm aluminium about doubles the time constant): lengthen the settling run.
  Measured (study 11 redesign, 2026-11-24): shell plus bridge settled with a time constant of about 1,200 s (ratio 0.74
  per 360 s), five times the corners' 242 s; 3,600 s left heat out 1-4 % off the input.
- **Patch totals need the real face areas.** blockMesh rounds each block's cell count, so a block whose length is not
  a whole number of cells gets slightly larger cells: at 2 mm cells the enclosure's 25 and 29 mm blocks had 2.083 and
  2.071 mm faces, and `flux.sum() * cell_mm * depth` came out 1.9 % low, failing a 1 % heat balance in runs that in
  fact closed to 0.03 % (study 11 redesign). Use `harness.openfoam.patch_face_areas(constant/<region>/polyMesh,
  patch)` (exact, tested) and `flux @ areas`; a mean flux times the true perimeter is a close fallback for stored
  results. A mean flux compared with a mean input flux (the corners' check) does not suffer from it.
