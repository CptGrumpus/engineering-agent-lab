# Tool notes: CalculiX

Part of build-model's tool notes (solvers, modal, NLGEOM statics and dynamics, buckling, axisymmetric, plane stress, beams, heat transfer, nodal stresses, the FreeCAD route). Index: [../tool-notes.md](../tool-notes.md).

## FreeCAD + Gmsh + CalculiX

- Run scripts headless with `freecadcmd`. This repo passes inputs through an
  environment variable (`CANTILEVER_INPUT`) pointing to a JSON file, and the
  script writes a summary JSON that the backend reads back.
- Check the force direction after building the constraint (the `Reversed` flag
  depends on the reference edge).
- Parse results from the `.frd` file directly (fixed-width fields: node id at
  columns 3-13, then 12-character values that can touch each other) and
  reaction totals from the `.dat` file.
- Keep the `.FCStd`, `.inp`, `.dat` files with each point.
- A loaded face sharing an edge with a fixed face (pressure on a cantilever's top) leaves its fixed nodes' share
  out of the `.dat` reaction total (0.57 % at 8 mm): see 'RF is the internal nodal force' below.
- `makeConstraintPressure`: positive pressure pushes into the face; CalculiX
  writes it as `*DLOAD` element-face loads (`P1` to `P4` for tetrahedra).

## CalculiX heat transfer (ccx run directly)

- A structured hex deck written in Python avoids a FreeCAD session for box-like
  parts; run `ccx -i <job>` in the work folder.
- `NALL` exists only if the `*NODE` card says `NSET=NALL`; `*INITIAL
  CONDITIONS` on it fails otherwise.
- The `*NODE PRINT ... RFL, TOTALS=ONLY` total for fixed-temperature nodes leaves out the film load lumped on
  them (1.3 % of the fin's heat flow): add it back before an energy balance ('RF is the internal nodal force' below).
- **Output precision: the `.frd` prints 6 significant digits, the `.dat` 7** (a `*NODE PRINT` of the nodes that
  matter). Check this is enough for the differences a GCI must resolve. An equilibrium check from `.dat` totals
  closes to about 2e-7, not to the Newton tolerance: set its tolerance at 1e-6 (Turek-Hron flag). A nodal maximum that reads the same at 6 digits on all three meshes
  (139.363 C, a 74 K rise: 1.4e-5 per step) is above `discretization_uncertainty`'s default 1e-5 noise floor and
  gets classed divergent; pass `noise_floor` from the output's precision (study 7 thermal used 1e-4).

## CalculiX nodal stresses from full-integration hexes

- The `.frd` nodal stresses of C3D8 and C3D8I are about 4e-5 low even for a uniform field
  (uniform thermal rise, fully restrained: integration points and reactions exact, `.frd`
  0.99996 of it; C3D8R is exact). Negligible for most decisions, but it fails an exact-case
  check at 1e-6. When that precision matters, write `*EL PRINT, ELSET=EALL` / `S` and
  extrapolate the 8 integration points yourself (`harness/calculix.py`, `hex8_nodal_stress`:
  Gauss points at +-1/sqrt(3), xi fastest).
- An exact case run through the same deck writer and solver (uniform temperature, homogeneous
  strain) is what exposed it; the beam-theory comparison at 1 % never would have.

## CalculiX equation solvers (the FreeCAD 1.1 build of ccx 2.22)

- SPOOLES runs on one core whatever `OMP_NUM_THREADS` / `CCX_NPROC_*` say (scheduling: run-case lessons.md,
  Resources); threads only speed assembly and stress recovery (1214 s -> 1150 s at 316 k nodes).
- `SOLVER=ITERATIVE CHOLESKY` was 11 times faster but 0.6 % off in peak stress and 0.5 % in
  deflection, with no tolerance setting in the deck: not for verification evidence.
- `SOLVER=PARDISO` fails: "the PARDISO library is not linked".
- For throughput, run independent solves as parallel processes (24 cores here).
- **Plan meshes under about 350 k nodes; past that, submodel.** Time goes up steeply with size (140 k nodes about
  4 min, 316 k about 20 min), and past about 350 k SPOOLES fails: a 399 k-node portal knee crashed with a
  segmentation fault after 2 min (steel_knee_mesh), a 540 k-node submodel (keyed shaft, 2026-11-26) ended after
  25 min with no output, and about 700 k did not finish in 2 h. Submodel: a coarse global model, then the part cut
  by a box around each feature, meshed finely, its cut-face nodes driven by the global displacements
  (`*SUBMODEL, TYPE=NODE, INPUT=global.frd`, then `*BOUNDARY, SUBMODEL, STEP=1`): a 154 k-node submodel solves in
  about 3.5 min. Check the path on a case the idealised model already answered: the keyless shaft through a coarse
  global model and a fine submodel reproduced the verified half model's fillet Kt within 0.4-0.6 %.
- Submodel boxes (keyed shaft, run 20261127-000418): before boxing a feature, scan the global model's peak along it
  (by angle, by length). A neighbouring feature moves the peak: with a keyway 2 mm off, the shoulder fillet's bending
  peak moved to about 27 deg from the keyway, and its torsion peak to the far side of the shaft (+6 %, the keyed seat
  being weaker in torsion), both outside a box drawn around the keyway. A global-against-submodel check at the
  feature catches this only when the global peak lies outside the box; it passed in bending (slow variation) and
  failed in torsion. Never read a peak within about 1 mm of a driven face: those nodes carry the global error, and
  a feature of uniform stress along its length (a keyway's long side in torsion) puts its maximum on the cut.
- A global-against-submodel Kt gap cannot tell mesh error from a missed peak (keyed shaft, run 20261127-021152): a
  2.18 % gap at a 1.8 mm fillet (global 0.5 mm elements) was the same point 0.4 mm apart, the coarser global mesh
  reading high; r0's 6.4 % gap had the peaks on opposite sides of the shaft. Nor can a distance limit (a near-uniform
  torsion peak wanders 10-50 mm round the ring at a 0.5 % gap). The test is whether the global peak lies inside a
  submodel box, clear of its driven faces: it fails all of r0's points, including four bending points whose Kt gap
  was under 1 %, and passes every r1 point (enforced: `studies/keyed_shaft.py` `fillet_coverage`, check
  `fillet_peak_covered_*`, tests/test_keyed_shaft.py).
- A gap then a spring (bolt slip into bearing, a support with clearance) is not a secant iteration: M = k (theta -
  gap) is linear once the gap has closed, so solve it as a lack of fit (`validation/frame2d.py`, a spring with an
  offset), starting from the gap open and closing it only where the open rotation exceeds it (portal knee,
  3ed6033). The secant fixed point crawled (factor near 1) and, started closed, a lightly loaded knee's imposed lack
  of fit drove the second-order iteration to diverge.
- Equilibrium tolerances on big solids: the base-reaction moment of a 268 k-node knee summed to 1.4e-6 (3,000 nodes,
  1.5 m levers) while its force balanced to 7e-8; round-off, not a missing load. Set moment checks near 1e-5 for
  models of that size, or normalise by the sum of |r x F| terms.
- **Quadratic tetrahedra invert where one element spans a small arc, in a coarse global model too:** one across a
  0.25 mm arc at a 0.3 mm size inverted (6 elements, minimum scaled Jacobian -0.18), and the submodels it drives
  inherit the error. Size every small radius at no more than 0.75 r, run Gmsh's `optimize("HighOrderElastic")` (or
  `Mesh.HighOrderOptimize`: tools/cad-and-python.md) and check the minimum scaled Jacobian. A rare inversion can
  still occur (1 in 54 k elements on the keyed shaft): keep the mesh-quality check on every point.
- Gmsh's MathEval size formulas: tools/cad-and-python.md, 'CAD to mesh to solver'.

## CalculiX frequency (modal) analysis

- Units N, mm, tonne, s: steel density is 7.85e-9 t/mm^3 and frequencies come
  out in Hz. `*FREQUENCY` with the number of modes, `*NODE FILE` U.
- The .frd holds one DISP block per mode; `read_frd(...)["blocks"]` keeps them
  all in order (`out["DISP"]` alone is only the last mode).
- The .dat prints the eigenvalue table and the effective modal mass table
  (x, y, z, rx, ry, rz); `read_dat_frequency` parses both. Classify modes from
  the effective mass fractions instead of assuming an order.
- The totals leave out the mass of constrained nodes (about 0.5 % here), so
  compare effective-mass fractions, not absolute masses.
- Frequencies of quadratic tetrahedra on a fully clamped root converged at
  order 1.8, not the textbook 4: the clamp corners are singular. A rate below
  the design order is fine for the GCI; only a rate far above it is suspect.
- Modes are mass-normalised; the .dat also prints PARTICIPATION FACTORS (x, y, z, rx, ry, rz), Gamma_i = phi_i^T M r,
  with effective mass = Gamma_i^2 (study C prototype, 2026-11-23).
- **Input fields are at most 20 characters, on any card** (`*NODE`, `*CLOAD`, `*SPRING`, ...). Write every number
  with `:.12g` (or `:.12e`), never Python's `repr` (17 digits plus an exponent) and never a numpy repr (iterating a
  numpy array yields numpy scalars, so `f"{x!r}"` wrote `np.float64(...)` into the shaft model's `*NODE` and
  `*CLOAD` cards: cast with `float()` first). `.14g` also fits (at most 20 with a sign and a two-digit exponent) and
  is what bracket_bolted, keyed_shaft and rotor_solid write. Snap points meant to lie on an axis or plane to exactly
  0. At 22 characters ccx stops with a bare "*ERROR reading *NODE. Card image:" (or `*CLOAD`) and exit 201:
  `1.2371056560109001e-15` (study H's thickness scaling, 2026-11-23), `-2.751132655021138e-13` (the keyed shaft's
  first deck), `-1.812609019796174e-15` (bracket_bolted: a couple's force on the mid-plane node, after a 4-minute
  preload), a small load whose repr crossed the limit only on a finer mesh (rotor, study 7), and a node at
  r = 3.07e-14 (cos 90 deg) in study 18's head model. **Worse at 21 characters: no error at all.** The field is cut
  at 20, so `8.726785618316274e-05` is read as `8.726785618316274e-0`, a node moved by five orders of magnitude, and
  ccx reports only "nonpositive jacobian" in the elements around it (the 3D roller's crowned profile, 2026-11-27: an
  hour lost suspecting the mesh, the contact and NLGEOM). Test the longest field a writer produces
  (`tests/test_bracket_bolted.py`). `models/fea/shaft_fillet_ccx.write_deck` still writes `repr` (fine for its own
  meshes so far): switch it when next touched. `*SPRING` (SPRING1) also wants a decimal point in its stiffness:
  `50000` gives "*SPRING card without data", `50000.` works (rotor solid, 2026-11-27; `f"{k:.14e}"` there).
- **`*NODE FILE` / `*EL FILE` requests carry over into later steps.** A `*STEADY STATE DYNAMICS` step after a
  `*FREQUENCY` step that wrote U and S writes them again for the whole mesh at every frequency point, real and
  imaginary: 16.5 GB of .frd on study C's 1.22 mm mesh, and reading it took 38 of 64 GB of RAM before the run was
  stopped (2026-11-23). Restate the requests in each later step, limited to what it needs (`*NODE FILE, NSET=TIP` /
  `*EL FILE, NSET=TIP`; 10x smaller on a coarse test, .dat printout unchanged). Check the .frd size on the coarsest
  mesh before a mesh study: it scales with the node count.
- **Harmonic base excitation** (`*FREQUENCY, STORAGE=YES`, then `*STEADY STATE DYNAMICS` f1, f2, n, bias with
  `*MODAL DAMPING` and `*BASE MOTION, DOF=3, AMPLITUDE=.., TYPE=ACCELERATION`): the output is the ABSOLUTE
  displacement (relative + the base's -a / w^2), one real and one imaginary block per frequency, with points added at
  the eigenfrequencies. Its modal damping acts on the absolute velocity, base included: each mode gets an extra
  forcing 2 j zeta w_i Gamma_i a / w, so q_i = (-Gamma_i + 2 j zeta w_i Gamma_i / w) a / (w_i^2 - w^2 + 2 j zeta w_i w).
  A Python modal sum with that term matches ccx to 1e-5 at every frequency (bar, 20 modes); without it the real part
  at resonance is off by Gamma phi / w_i^2 (4 % of the peak at zeta 0.02) and low-frequency imaginary parts by several
  times. Physical structural damping acts on the relative velocity: use ccx to verify the modal sum (with the term),
  then report the response without it.

## CalculiX axisymmetric (CAX8, study 18 head-to-shell junction)

- x is radial, y axial; nodes on the axis need u_r = 0 (dof 1). CalculiX expands CAX elements into a 2-degree wedge,
  and `*NODE PRINT ... RF` totals are for that segment: the axial reaction matched p pi Ri^2 to 6e-8 only after
  dividing by 2/360. The .frd keeps the 2D node numbers; S is SXX radial, SYY axial, SZZ hoop.
- A structured quad mesh written in Python (no CAD, no Gmsh) puts classification lines on element boundaries, so a
  line's corner and mid-side nodes are 2 n + 1 equally spaced points for Simpson's rule: no field sampling needed
  (`models/fea/vessel_head_axi.py`).

## CalculiX linear buckling (`*BUCKLE`, study 13)

- **The .dat prints the static pre-buckling solution before the first eigenvector.** A parser that takes the first
  displacement block as mode 1 reads the axial pre-buckling field and fails the mode-shape check (two wrong
  explanations came first: solver accuracy, support layout). Reuse `studies/strut_buckling.py` `read_dat_blocks`
  (enforced: tests/test_strut_buckling.py).

## CalculiX structural, NLGEOM (static and dynamic; the Turek-Hron flag)

- **Plane strain from hexes:** one layer of C3D8I with every node held in z. The flag's
  benchmark is plane strain although it does not say so; the elastica only matched it with
  E / (1 - nu^2) (plane stress missed by 17 %).
- **`RF` is the internal nodal force, not the reaction**, mechanical as well as thermal (`RFL`): at a
  constrained dof it is the reaction minus the load applied on that node, and at a free dof it
  equals the load applied there (summed over every node, RF is zero to 1e-12). So a set's `RF, TOTALS=ONLY`
  (1) leaves out the loads on the constrained nodes:
  - under gravity the flag clamp's total was 0.357 % short of the weight, exactly the body load lumped on the clamp
    nodes (compute it from the mesh and add it back);
  - a pressure face sharing an edge with the clamp (FreeCAD cantilever): 0.57 % at an 8 mm mesh, shrinking with
    element size; compare the reaction with the load on the non-fixed nodes, recomputed from the `.inp` deck;
  - an edge-supported plate under pressure: 0.8 % (study 25 part 2, 2026-11-27); check equilibrium on supports that
    carry no load, or subtract the load on them;
  - heat transfer: the `RFL` total of fixed-temperature nodes is the conduction part only, without the film load
    lumped on them (1.3 % of the fin's heat flow at 1 mm elements; the fin study adds it back);
  - coupled runs: a force-transfer check breaks unless the wetted set leaves out the clamped nodes (tools/coupling.md);

  and (2) picks up loads in the free directions: on the rotor's symmetry edges about 135 N of centrifugal
  load showed up as a "reaction" along the edge and broke equilibrium by 1.6 % until only the
  constrained components were used (study 7). For nodes under `*TRANSFORM` the printed totals
  were in global axes.
- **`*NODE PRINT` FREQUENCY is one setting for the whole step: the last request wins.** A
  centreline print with `FREQUENCY=10` (to get only the last increment) silently cut the
  point-A history, printed every increment, down to one block. Print everything at the same
  frequency and keep the last block in Python.
- The `.dat`'s 7 digits limit an equilibrium check to about 2e-7: see 'Output precision' above.
- **Long NLGEOM dynamics and long coupled runs: HHT `ALPHA=-0.05` (CalculiX's default), not 0.** With `*DYNAMIC,
  ALPHA=0` (trapezoidal) the Turek-Hron flag at dt 0.000625 s saw its Newton iterations creep from 2 to 12 per step
  over 9300 steps, then diverge, while 0.00125 s never needed more than 4. Loosening the force criterion (1e-8 to
  1e-6) changed nothing, to the increment, so that was NOT the cause (the first diagnosis, now corrected). The cause
  was energy building up in the stiff high-frequency modes, which a smaller step resolves and the undamped rule never
  removes. -0.05 fixed it and moved the 1.1 Hz swing's frequency by under 1e-4. It costs practically nothing: its
  damping of a mode is about -alpha * omega * dt / 2 of critical, 0.03 % for FSI2 (1.93 Hz, dt 0.001 s), 0.02-0.04 %
  for FSI3. Measured 2026-11-26 against alpha 0 on the same cases: FSI2 level b (both runs finished 15 s) moved by at
  most 0.019 % (lift amplitude) on every benchmark quantity, FSI2 level a by 0.017 % to 14.0 s, FSI3 dt_a by 0.06 % to
  6.9 s; the Newton count stayed at 2 in every one of about 260,000 solid attempts, while every long alpha-0 run whose
  count crept (FSI2 a and c at 14 s, FSI3 dt_a at 6.9 s three times) crashed. Alpha -0.05 alone cured the FSI3 dt_a
  crash chain (Newton at 2 in all 44,948 attempts, metrics within 0.06 %; run-case lessons.md, 'A coupled run can
  die without ending'), and six full-length damped runs (FSI2 a / b / c to 15 s, FSI3 dt_a / b / c to 8 s) showed no
  creep, 2 Newton iterations in all of about 750,000 solid attempts, results within 0.06 % of the undamped runs and
  0.004 % at the finest step. `models/fsi/turek_hron_fsi.py` defaults `solid_alpha` to -0.05 (test
  `test_solid_is_damped_by_default`); state it in the case's assumptions anyway. Check with a small-amplitude
  companion run and an energy (return-height) check. Use ALPHA = 0 only for short runs, or where the energy check
  proves the drift harmless (next bullets).
- With HHT damping and the trapezoidal energy gain pulling in opposite directions, last-period amplitudes moved by
  only 0.03-0.09 % between steps, not monotonically, and the GCI gave no estimate. At that level the band of the
  published reference matters more: report the spread, and do not chase it.
- St. Venant-Kirchhoff is plain `*ELASTIC` under `NLGEOM`; `*STATIC, DIRECT` with a fixed
  increment and `*CONTROLS, PARAMETERS=FIELD` `1.e-8, 1.e-6` converged in 2 iterations per step.

- **`*DYNAMIC, ALPHA=0` (trapezoidal rule) gains energy in a large-rotation problem.** It conserves
  energy only for linear problems. The released Turek-Hron flag climbed above its start height by
  2.9 / 1.27 / 0.45 / 0.07 % of its swing at dt 0.01 / 0.005 / 0.0025 / 0.00125 s over 6 s (about 4x
  less per halving), and the extra energy stiffened the swing and raised its frequency. Check the
  energy directly (an undamped body released from rest must return to its start height), and keep only
  the steps that pass in the GCI. ALPHA < 0 would hide the drift this energy check exists to measure, so keep
  ALPHA = 0 for the energy check itself (a short free release), and use -0.05 for long runs (above).
- **Measure a period from mid-level crossings, not from local extrema.** A sudden release also excites
  higher modes, which never decay without damping; a mode at 6.6 Hz riding on a 1.07 Hz swing made an
  extremum search find false troughs (a synthetic two-mode test read 1.71 Hz) and made the last-period
  frequency jitter between time steps. Downward crossings of the mid level with a quarter-amplitude
  hysteresis gave 1.0949-1.0952 Hz at every step. Test any signal-processing metric on a synthetic
  signal with the contamination you expect before trusting it.

## CalculiX plane stress under rotation (rotor overspeed, study 7)

- `*DLOAD, CENTRIF, omega^2, 0,0,0, 0,0,1` works on plane-stress elements (CalculiX expands them to wedges); keep the
  thin analysed layer of the strap study and scale concentrated loads by the same factor.
- A symmetry line that is not a coordinate axis: `*TRANSFORM, NSET=..., TYPE=R` with the line's direction as the first
  vector, then fix local dof 2 (the normal).
- Number fields (a small load's repr broke the rotor deck only on a finer mesh): see 'Input fields are at most 20
  characters' above.
- Check the pipeline on a plain annulus against the exact rotating disk (plane stress, free edges) before the pocketed
  part: 4e-4 on CPS6.
- Sharp pocket corners make the corner peak a singularity (742 / 929 / 1221 MPa over three meshes): judge a bridge by
  linearized stress along radial lines (`models/fea/rotor_ccx.py` `linearize`, Simpson's rule so a linear stress is
  integrated exactly).

## CalculiX beams in a frame (B32, the steel frame study)

- `*EL FILE, SECTION FORCES` needs `OUTPUT=2D` on the FILE cards; component 3 is the axial force, component 5 the
  bending moment (nodal values extrapolated: 1.4 % of the root moment showed at a free tip on 10 elements); the shear
  slot did not match statics.
- **Not for frame verdicts.** At a corner where members meet at an angle CalculiX makes a rigid knot the size of the
  expanded section: a portal frame came out 7-9 % stiff in sway with moments 3-5 % off against exact beam theory,
  unchanged by refinement, and its linear step's vertical reactions summed to 187.6 of 210 kN (NLGEOM balanced). Use
  an exact plane-frame solver (`validation/frame2d.py`) for member forces; CalculiX beams for single members.
