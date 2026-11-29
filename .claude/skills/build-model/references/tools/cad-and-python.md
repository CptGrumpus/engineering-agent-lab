# Tool notes: CAD and Python

Part of build-model's tool notes (CadQuery, CAD to mesh to solver, Python model sources, OpenModelica, reading dimensions from PDFs, optimisation loops). Index: [../tool-notes.md](../tool-notes.md).

## Python model sources

- Generated text (solver dictionaries, input decks) must not contain numpy
  reprs: numpy 2 prints `np.float64(0.5)`. Cast with `float()` first.
- When writing files from a bash heredoc that contains Python, `\n` inside a
  string literal can become a real newline. Prefer the Write/Edit tools for
  source files.
- Load model sources in `prepare()` from the run's saved `inputs/` with
  `importlib.util.spec_from_file_location`, so reruns use the saved version.
- Solver outputs pass through the privacy redaction before `verify_point` sees them: the home folder becomes `~`.
  A work-folder path stored in the outputs then does not exist at verify time (study 7 thermal: the FE logs were never
  copied and the temp folders were left behind). `os.path.expanduser` it, or keep the path on the backend.

## OpenModelica (omc 1.26)

- Experiment settings passed through `-override` (stopTime, stepSize,
  tolerance) are silently ignored. Use `-stopTime`, `-stepSize`, `-tolerance`,
  `-s`. `-tol` is not a valid flag.
- Use absolute paths for `loadFile` and for the executable.
- Compile once per run; run the executable per point with `-overrideFile`.
- The harness calls `omc` directly rather than through OMPython: one compile per
  run, every setting as an explicit flag, and no background session. Use the
  same pattern for new Modelica models unless there is a reason not to.
- Missing MSL shows as `Failed to load package Modelica` in the build log;
  install with an omc script `installPackage(Modelica);`.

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
- **3D quadratic tets: Gmsh's second-order curving can invert an element.** The log says
  `1 elements with jac. < 0` (only a warning) and CalculiX then stops with "nonpositive
  jacobian" (exit 201). Remesh once with `Mesh.HighOrderOptimize = 1`: it moves the nodes of a
  small patch (0.2 s; minimum scaled Jacobian -0.019 -> +0.086) and changes nothing where no
  element is bad. The clevis backend does this automatically (8 of 21 candidates in one run).
- **`Mesh.MeshSizeFromCurvature` is a count per circle, independent of `MeshSizeMax`, and
  `MeshSizeMin` clamps it.** With a fixed count and `MeshSizeMin = h/4`, halving the global
  size barely refined a 3 mm fillet, so a global mesh study at the fillet peak was not a mesh
  study. Sweep a separate fillet element size (count = 2 pi r / h_f, minimum h_f / 2) or scale
  both with h.
- **A fillet peak needs local refinement.** At 3 mm fillets the peak von Mises under-read by
  6 % with 4 mm global tets (about 1.6 mm on the fillet) and settled only with fillet elements
  of r/3 or smaller; global refinement to 2.67 mm (180 k nodes) was still short. Once resolved,
  the peak (a nodal maximum on a tet mesh) wobbles by about +-0.5 to 0.8 % from mesh to mesh, so
  a three-level order test reads it as oscillatory or divergent by chance (clevis c011: 96.6 /
  97.6 / 96.8 / 96.7 MPa at 1.0 / 0.85 / 0.75 / 0.667 mm; design D: 97.36 / 97.54 / 98.33).
  Declare the measured scatter as the study's noise floor (`verification.mesh_noise_rel`).

## CadQuery (OpenCASCADE)

- Measure every reported quantity back from the B-rep (faces, closed circular
  edges), not from the parameters.
- Re-import the STEP export and compare volume and features.
- **`+` on selectors (`SumSelector`) returns `list(set(...))`, and shapes hash by memory
  address**, so the edge order changes from run to run. Fed to `.fillet()`, that changed the
  fillet's face split (40 or 41 faces, same volume to 10 digits) and so the mesh: the same
  parameters gave 93.97 or 94.94 MPa, or a crash. Collect the edges yourself and pass them in a
  fixed geometric order (`models/fea/clevis_bracket.py`); test that two builds give a
  byte-identical STEP body (`tests/test_clevis_bracket.py`).

## Reading dimensions from published PDFs (PyMuPDF, study 7)

- Engineering figures in reports are often vector drawings: `page.get_text("words")` gives the dimension labels
  exactly, and `page.get_drawings()` the outline as line segments you can measure.
- Scale from a labelled circle, then **check the aspect ratio**: fit an ellipse to a feature that must be round (a rotor
  OD). ORNL/TM-2005/33 Fig. 21 was stretched 1.1 % in x; it showed as one pole's OD reading 0.7 mm larger than the next.
  Correct x and y separately before measuring positions; widths and thicknesses suffer less.
- Measure every repeat of a feature (8 poles, 48 slots) and report the spread; a small spread is the evidence that
  the reading is right.
- Labels govern; the outline confirms and fills gaps. Then overlay the model you built on the drawing's outline: that
  overlay is the check (it found Pyleecan's slot 50 % too large, and a pocket thickened on the wrong side).
- A dimension arrow placed loosely on a tapered feature is ambiguous; measure the outline at the parameter's own
  definition point (slot width at the shoulder, not where the arrow happens to sit).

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
