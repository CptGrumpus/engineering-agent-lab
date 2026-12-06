# Tool notes: CAD and Python

Part of build-model's tool notes (CadQuery, CAD to mesh to solver, Python model sources, OpenModelica, reading dimensions from PDFs, optimisation loops). Index: [../tool-notes.md](../tool-notes.md).

## Python model sources

- Generated text (solver dictionaries, input decks) must not contain numpy reprs: numpy 2 prints `np.float64(0.5)`,
  which breaks OpenFOAM dictionaries and CalculiX decks. Cast with `float()` first; CalculiX number formats:
  tools/calculix.md, 'Input fields are at most 20 characters'.
- When writing files from a bash heredoc that contains Python, `\n` inside a
  string literal can become a real newline. Prefer the Write/Edit tools for
  source files.
- Solver outputs pass through the privacy redaction before `verify_point` sees them: the home folder becomes `~`.
  A work-folder path stored in the outputs then does not exist at verify time (study 7 thermal: the FE logs were never
  copied and the temp folders were left behind). `os.path.expanduser` it, or keep the path on the backend.

## OpenModelica (omc 1.26)

- The harness finds `omc` via `OPENMODELICAHOME` or `C:/Program Files/OpenModelica*/bin`.
- Experiment settings (stopTime, stepSize, tolerance) inside an override are silently ignored. Pass model
  parameters with `-overrideFile`, and the settings as their own flags: `-stopTime`, `-stepSize`, `-tolerance`,
  `-s`. `-tol` is not a valid flag. The harness rejects any output that is not on the requested time grid
  (`output grid mismatch`, `harness/backend_base.py`).
- Use absolute paths for `loadFile` and for the executable.
- Compile once per run; run the executable per point with `-overrideFile`.
- The harness calls `omc` directly rather than through OMPython: one compile per
  run, every setting as an explicit flag, and no background session. Use the
  same pattern for new Modelica models unless there is a reason not to.
- Missing MSL shows as `Failed to load package Modelica` in the build log (`<run_dir>/build/omc_build.log`);
  install with an omc script `installPackage(Modelica);`, and tell the user.

## CAD to mesh to solver (CadQuery -> STEP -> Gmsh -> CalculiX)

- Export a planar face with a +z normal. A face with a -z normal makes Gmsh
  number the triangles clockwise, and CalculiX rejects every element
  ("nonpositive jacobian"). In a hand-written .geo each surface follows its curve loop's direction, so a model
  with several surfaces easily mixes both: reorient the clockwise triangles when reading the mesh (corners 1 3 2,
  midsides 6 5 4; `models/motor/stator_section_ccx.py`).
- Gmsh's .inp writes the elements per geometric surface (`ELSET=Surface1` ...) and each physical group as a
  separate `*ELSET` listing element ids: read the regions from those lists, not from the element blocks' names.
- Gmsh CLI: `gmsh mesh.geo -2 -format inp -o mesh.inp` with
  `Mesh.ElementOrder = 2` writes 6-node `CPS6` triangles that CalculiX reads
  with `*INCLUDE`. Refine at a feature with a Distance + Threshold field on
  curves picked by `Curve In BoundingBox{...}`.
- Gmsh's MathEval parser rejects `*-1` (a negative coefficient right after an operator) and has no `Atan2`: put
  coefficients in parentheses, write angular bands as distances outside a wedge. A parser error aborts the whole
  Python process (C++ terminate), so the harness records nothing: test new size formulas by hand first.
- Build the deck from the node numbers of the mesh it includes. After a
  remesh, a deck written for the previous mesh still runs and still balances
  its reactions, so equilibrium alone will not catch it.
- Apply a uniform edge traction on quadratic edges as consistent nodal forces:
  1/6, 4/6, 1/6 of each segment's load on corner, mid-side, corner nodes.
- **CalculiX plane-stress elements are not plane stress for a thick section.**
  They are expanded into one-layer 3D wedges of the section thickness. At a
  hole in a 4 mm plate (t/d = 0.4) that added part of the 3D thickness effect:
  Kt 3.045 against Kirsch's exact 3.000, converging to the wrong value with a
  clean observed order. For true plane stress, analyse a thin layer (about
  1 % of the feature size) and scale the forces by the same factor; stresses
  are unchanged, and reactions scale back.
- Write `*NODE FILE, OUTPUT=2D` and `*EL FILE, OUTPUT=2D` to get results on the
  2D nodes, which `harness/calculix.py` reads.
- **3D quadratic tets: Gmsh's second-order curving can invert an element** (the log's `1 elements with jac. < 0`
  is only a warning; CalculiX then stops with "nonpositive jacobian", exit 201). Remeshing once with
  `Mesh.HighOrderOptimize = 1` moves the nodes of a small patch (0.2 s; minimum scaled Jacobian -0.019 -> +0.086)
  and changes nothing where no element is bad (enforced in the clevis backend, 8 of 21 candidates in one run:
  tests/test_clevis_bracket.py). Small radii: tools/calculix.md, 'Quadratic tetrahedra invert'.
- **`Mesh.MeshSizeFromCurvature` is a count per circle, independent of `MeshSizeMax`, and
  `MeshSizeMin` clamps it.** With a fixed count and `MeshSizeMin = h/4`, halving the global
  size barely refined a 3 mm fillet, so a global mesh study at the fillet peak was not a mesh
  study. Sweep a separate fillet element size (count = 2 pi r / h_f, minimum h_f / 2) or scale
  both with h.
- **A fillet peak needs local refinement** (fillet elements r/3 or smaller), and once resolved it jitters: declare
  the measured scatter (`verification.mesh_noise_rel`); convergence-diagnosis.md, 'Peak at a fillet'.

## CadQuery (OpenCASCADE)

- Measure every reported quantity back from the B-rep (faces, closed circular
  edges), not from the parameters.
- Re-import the STEP export and compare volume and features.
- **`+` on selectors (`SumSelector`) returns `list(set(...))`, and shapes hash by memory address**, so the edge
  order changes from run to run; fed to `.fillet()` it changed the face split (40 or 41 faces, same volume to 10
  digits) and so the mesh (93.97 or 94.94 MPa, or a crash). Pass edges in a fixed geometric order (enforced:
  `models/fea/clevis_bracket.py`, two builds give a byte-identical STEP body in tests/test_clevis_bracket.py).

## Reading dimensions from published PDFs (PyMuPDF, study 7)

- See cad-modeling SKILL.md, 'Undimensioned features from a client's PDF drawing'.

## Optimisation loops (harness/optimize.py)

- An optimiser pushes the design onto a constraint, so the verdict there depends on the
  discretisation error: give the constraints a design margin and confirm the optimum with a
  separate mesh study.
- **Size the margin from a measurement, not a guess.** 0.5 % was right for a smooth beam stress
  (tapered bracket: GCI 0.005 %). For a fillet peak, 1 % failed (clevis_opt) and 9 %, sized from
  a global mesh study, failed too (clevis_opt_r1), because that study never refined the fillet.
  What worked: at a candidate, refine where the peak sits until it settles; measure the scatter
  between designs a few hundredths of a mm apart; margin = offset of the optimisation mesh from
  the refined levels + their oscillation + the scatter (clevis_opt_r2: 1.05 + 0.65 + 0.25 ->
  2.5 %).
- **Mesh noise in the constraint stops COBYLA among slightly infeasible points**: at 4 mm the
  clevis stress scattered 1.5 % between near-identical designs, the trust region shrank onto
  the noise, and the reported optimum (the best candidate meeting the margin) was an early
  step. Resolving the peak helps, but the scatter is design-dependent: 0.23 % near one design,
  1.5 % where the next run converged (clevis_opt_r2), whose only feasible point was then the
  start. Measure the scatter where the optimiser ends, not where it began.
- **When the optimiser stalls in noise, choose the design from a local response surface**
  (`harness/response_surface.py`): fit the constraint linearly over the converged candidates
  (residual sd = the noise), start at their centroid, move the most mass-efficient dimensions
  until the fit sits 2 sd inside the limit, and never leave the sampled range. Then give that
  design its own verified run and mesh study; the fit only chooses it. The objective there was
  flat (370 +- 1 g), so the safe design cost 0.4 % of mass.
- Never let the optimiser see an unverified result: a candidate that fails any check returns
  an infeasible constraint vector. The smoke run rejected a candidate whose tip deflection
  broke the small-deflection assumption.
- SLSQP on the beam-theory reference stops with "positive directional derivative" at a corner
  where several constraints are active; judge it by constraint satisfaction, not its flag.
  The peak of a tapered beam's stress has a kink where it leaves the root (h_t / h_r = 1/2):
  constrain the stress at stations along the span as well as the analytic peak.
