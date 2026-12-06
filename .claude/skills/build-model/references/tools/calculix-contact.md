# Tool notes: CalculiX contact

Part of build-model's tool notes (surface-to-surface penalty contact (roller, bolted root, end layers), hyperelastic self-contact (O-ring)). Index: [../tool-notes.md](../tool-notes.md).

## CalculiX hyperelastic contact (study 12, O-ring)

- **Surface-to-surface contact would not converge** for a near-incompressible neo-Hookean ring (K = 1000 G, CAX8R)
  pressed by a steel plate: too many cutbacks in the first increment. Node-to-surface converged at once.
- **The second value of `*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR` is sigma_inf, the tension carried at large
  clearance.** 1.0 MPa (fine for steel on steel) let the edges of a 2-3 MPa rubber contact pull, and the pressure
  integral missed the reaction by up to 47 %; use a small fraction of the expected pressure (0.01 MPa here).
- **Node-to-surface on quadratic faces lumps about equal areas per slave node**: corner and mid-side pressures alternate
  by about 30 %, and the trapezoid rule over the nodes reproduces the reaction (1.6 %) where Simpson's 1/6-2/3-1/6 does
  not (+11 %). Report contact pressure as a two-node average; CPRESS is written on the expanded 3D nodes of CAX
  elements (no simple map to the 2D numbers), so compute it as k x overclosure on the 2D nodes.
- **An axisymmetric ring squeezed between plates grows in diameter**: the incompressible squeeze spreads into the hoop
  too, so a ring with no radial restraint drifts outward (1.7-2.0 mm for a 3.53 mm ring at 20 %). A 2D plane-strain
  model hides it. Model the groove wall that locates the ring; the free ring is Lindley's case (his force relation
  matched the free FE ring within 0.6-10 % from 10 to 30 % squeeze).

## CalculiX contact (surface-to-surface, penalty)

- Two bodies that touch at a point: in a Gmsh .geo on the built-in kernel set
  `Geometry.AutoCoherence = 0`, or the coincident points merge and the bodies
  are glued at one node.
- Load by displacement, not force: before the contact closes, a force-loaded
  body is unconstrained and the solve is singular. Read the load back from
  `*NODE PRINT ... TOTALS=ONLY` RF and compare references at that load.
- Surfaces: `*SURFACE` from element faces (C3D8 S1..S6 = 1234, 5876, 1562,
  2673, 3784, 4851); build them from the mesh by testing face nodes against
  the analytic boundary. Slave = convex/finer body.
- `*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR` with K about 50 E / h;
  check the penetration (COPEN in `*CONTACT FILE`) against the approach.
- Read contact pressure from `*CONTACT FILE` CPRESS, not from element stresses
  at the surface: on linear hexes the extrapolated surface stress read 3.5-6.5 %
  high while CPRESS was within 0.2 % of Hertz. The .frd CONTACT block lists all
  nodes (zeros away from the slave surface); filter to surface nodes.
- `*NODE FILE, FREQUENCY=10000` keeps only the last increment; otherwise every
  increment of the nonlinear step is written.
- Grade the mesh only near the contact: a size field graded over the whole
  model cost 7.6x the nodes for the same answer (0.2 %).
- A sampled maximum (largest nodal value) is not smooth in h and can fail a
  GCI while agreeing to 0.06 %; locate peaks between nodes (parabola) instead.
- **CalculiX limit load (non-convergence as collapse)**: when a *STATIC step stops on "increment size smaller
  than minimum", CalculiX writes none of that step's *NODE PRINT output to the .dat and only DISP and FORC to the
  .frd. Use one step per load factor (each step's loads ramp from the previous step's), read the history at the
  completed step ends, and locate the stop inside the last step from the .sta file (the last attempt without a U
  suffix). Prints follow the .frd FREQUENCY unless FREQUENCYF is set. Check the stop against an exact collapse load
  first: the plain closed-end cylinder, (2 / sqrt 3) sigma_y ln(Ro / Ri), came out to 6e-5 with C3D10 and
  NLGEOM=NO (study 18 part 2, 2026-11-27). A collapse mechanism need not stay local: the nozzle's plastic zone at
  1.5 x design ran 290 mm along the shell; save the plastic strain on the symmetry cut faces (small, and it shows
  the mechanism) rather than predicting where it sits.
- **CalculiX's RF is a node's internal force, not only its reaction**: at a support node that also carries load
  (a pressure face touching the support), the printed RF includes that node's share of the load, so a support's
  RF total falls short of the applied load (0.8 % for an edge-supported plate under pressure; summed over every
  node, RF is zero to 1e-12). Check equilibrium on supports that carry no load, or subtract the load on them
  (study 25 part 2, 2026-11-27).
- **A long solve: no `timeout` inside the command.** The Bash tool moves a long command to the background at its
  own limit, but a `timeout 1800` inside the command still kills it, solver and all, at 30 minutes (the 3D roller
  trial, 2026-11-27, lost at 47 %). Run long solves with run_in_background and no inner timeout.
- **CalculiX 2.22 `*SPRING` (SPRING1) wants a decimal point in its stiffness**: `50000` gives "*SPRING card without data", `50000.` works (rotor solid, 2026-11-27); write it with `f"{k:.14e}"`.
- **A hub on a beam model**: as a shaft section of the hub's diameter it over-stiffens (+2.0 to +3.2 % on f1 for a 130 x 100 mm hub on a 65 mm shaft), as mass only it under-stiffens (-5.9 to -8.8 %); the 3D solid sits between (study 23 part 2). Check a hub's effect with a solid before trusting either.
- **Coulomb friction itself is exact in CalculiX 2.22 surface-to-surface penalty contact.** A
  block sliding on a block (C3D8I, K and stick slope 50 E / h, mu 0.2) carried mu p A to 5e-5
  under uniform pressure and to 6e-7 under a central patch load. Use that exact case to separate
  a solver effect from a model effect before blaming the contact formulation.
- **Contact is evaluated on the deformed surfaces even with `NLGEOM=NO`.** In the bolted joint
  the interface tilts by about the strain under the side load, so the slip plateau fell short of
  mu F_V by 1.3e-3, independent of mesh, mu and penalty, but exactly linear in 1/E (1.31e-3 /
  1.32e-4 / 1.33e-5 at E / 10 E / 100 E) and 10 times larger for thin plates. Coulomb mu F_V is
  exact only for a rigid interface. To keep an exact check, add a companion solve at 100 E and
  extrapolate the slip load linearly in 1/E (`rigid_limit_slip`, numerics
  `rigid_limit_stiffness_factor`): 2e-7 from mu F_V. Report the deformable value as model form.
- Contact stresses at the end of a step: `*CONTACT FILE` / `CSTR` (read with
  `harness.calculix.read_frd`, blocks named CONTACT: CPRESS, CSHEAR1/2). Nodal values are fine
  for the ratio shear / (mu p) and the shear direction, but integrating them for a force total
  was 9 % off (extrapolation at the contact edge). `*CONTACT PRINT` with `CF` stopped with "no
  existing contact pair defined" for this surface-to-surface pair.
- **The last loaded layers at a contact's edge zigzag; don't read a peak there.** On the crowned 3D roller (study 10
  part 2) the profile along the roller falls smoothly from mid-length to 0.83-0.90 of it at 0.6 mm from the end. Then
  the last two loaded layers alternate, e.g. 516 then 635 MPa on layers 0.13 mm apart, and which one reads high changes
  with the contact mesh (0.08 / 0.06 / 0.045 mm) and the load step. The study's step check (the end's peak must follow
  the load between the steps bracketing the target) passed on the finest mesh only because the high layer happened to
  be the same at all three steps (roller_fe_fine_045, 2026-11-29). Agreement between steps is necessary, not
  sufficient. Before calling an end settled, print the profile's last loaded layers against their inner neighbours: a
  real edge peak rises over several layers, a zigzag alternates. Not every fine end zigzags: roller_fe_end's 0.1 and
  0.025 mm end layers (growing 1.2 per layer) fell smoothly to the edge, its 0.05 mm one zigzagged; what decides it
  is not established, so state the scope of the meshes that show it.
- **Sweep the penalty stiffness before reading nodal contact pressures; the overclosure does not bound the error.**
  roller_fe_penalty (2026-12-05) repeated the zigzagging 0.08 mm roller point at 10 / 50 / 250 E / h: reactions equal
  to 0.1 %, but the nodal CSTR pressures oscillate more as the penalty stiffens. Their integral over the patch exceeded
  the reaction by 3.2 / 10.5 / 49 %, mid-length read 634.5 / 647.1 / 768.0 MPa, and the end zigzag vanished at 10 and
  grew at 250. I had predicted no effect because the overclosure (0.005 um at 50 E / h) was a thousandth of the
  geometry's change between layers: wrong mechanism. So the "edge smearing about h / b" blamed for every roller FE
  point's contact-integral excess was mostly the penalty. Rules: (1) the pressure integral against the reaction is the
  check that exposes it; (2) choose the penalty by a sweep (the softest whose overclosure stays negligible, then one
  softer point that must read the same), not by a fixed 50 E / h; (3) the layer-by-layer line load can be smooth where
  the nodal peak spikes; (4) a penalty set as a multiple of E / h stiffens as the mesh refines, so a mesh study at a
  fixed factor changes two things at once: hold the penalty in N/mm^3 across the meshes (as bracket_bolted_penalty
  did) or sweep it at one mesh. Survey of the other contact studies (2026-12-05): study 10 part 1's 2D roller at
  50 E / h integrates to 16 / 7.6 / 2.2 % over the load at 0.08 / 0.04 / 0.02 mm (the same signature; its published
  numbers are the 0.02 mm point, which passes); the O-ring computes its own pressure from the overclosure and checks
  the integral (1.4-3.1 %); the bolted joint reads its contact diameter, the outermost loaded radius, from nodal
  pressures at 50 E / h with no integral check, so its 19 to 11 % approach to the VDI cone over the meshes mixes the
  mesh with the penalty.
- One contact solve can stall on a particular mesh: the 0.7 mm joint hit a 4 h timeout while
  0.5 mm took 22 min. Swap the level (0.75 mm) rather than raise the timeout.
- **Modes of a preloaded bolted joint (study 4 part 2, 2026-11-28; `models/fea/bracket_bolted.py`).** What worked,
  after a day of scratch tests:
  - `*STEP, PERTURBATION` + `*FREQUENCY` after the contact steps keeps the contact: the log prints "number of contact
    spring elements" for the modal step and the closed contact acts as linear springs. Its eigenvalue table has no
    eigenvalue column (mode, rad/time, cycles/time, imaginary): a parser written for the plain table read the wrong
    column and reported 0 Hz, which looked like the contact being dropped (`read_frequencies` handles both).
  - Print requests carry into the modal step and print each mode shape as a "displacements" block. Read the static
    state from the step's own block, by order, not as "the last block" (I once read a mode shape as an 11 mm slide).
  - Parts held only by contact (a bar and a clamp plate between a pad and bolt heads) need holding before the contact
    grips: pin one node of each in the sliding direction in the preload step, release them (`*BOUNDARY, OP=NEW`) in a
    second static step where friction holds them, and start the parts overlapping by about 1e-4 mm so the contact is
    closed at the first iteration. Weak springs (1 N/mm) were not enough: linear convergence, cut-backs.
  - Bolts as T3D2 trusses shrunk thermally, joined to `*RIGID BODY` footprints, stalled every contact solve at 13 %
    residual reduction per iteration (CalculiX expands trusses into solids tied by rotation constraints). A two-node
    SPRINGA at the bolt's stiffness between the same rigid bodies, with the preload as a force pair on their
    reference nodes, converges in 10-11 iterations per increment. The spring takes its share of the pair (11 % here):
    scale the pair to the target clamp force from a linear (bonded) solve and report the clamp force reached.
  - A truss's stress is along its axis: for a vertical truss read szz, not sxx (I read zero preload once).
  - A deck number field holds at most 20 characters: `repr` of a tiny float (`-1.812609019796174e-15`, a couple's
    force on the mid-plane node) is 22 and stopped the deck after a 4-minute preload. Write `f"{v:.14g}"` (at most
    20, with a decimal point added for `*SPRING`) and test the longest field (`tests/test_bracket_bolted.py`).
  - Constrain the rotation nodes of rigid bodies that cross a symmetry plane (`ROT NODE` dofs 1 and 3 for y = 0),
    and leave every rigid-body member and tie slave off the symmetry SPC ("DOF ... on the dependent side of a MPC
    and a SPC").
  - Slip in the preload state matters little here: mu 0.2 to 0.6 moved f1 by 0.3 %; a 5x stiffer penalty
    (50 E / h) converged badly. Check both before trusting a contact frequency.
  - **But know which linearisation the modes use.** With mu 0.2, 84 % of the closed points sat at the friction limit
    after the preload (the stick slope K / 10 allows only nanometres of elastic slip, and clamping's Poisson strains
    exceed that). CalculiX linearises those points with its slip tangent: unsymmetric (the modal step factors with
    the unsymmetric solver), a joint that keeps sliding: its tip flexibility breaks Maxwell reciprocity by 1-3 %
    (sticking: 0.3-0.7 %). (The 95-99 % once seen came from reading the root section's own displacements, below,
    not from the slip tangent.) A vibrating joint reverses and sticks, so that frequency is a lower bound.
    Bracket it: the same preloaded contact with mu high enough that nothing slips (stick, symmetric: reciprocity
    holds) and with the real mu (slip). Judge a requirement on the lower bound unless the joint's behaviour is known.
  - Measure a root's compliance for a beam check with perturbation steps (`*STEP, PERTURBATION` + `*STATIC`), not an
    ordinary static step: the ordinary step let the points at the friction limit slide under a 10 N tip load and
    made the root look 27 x softer in deflection than the modes see it. A perturbation static step prints the
    increment, not the total. Give the couple step the tip force explicitly as zero instead of `*CLOAD, OP=NEW`
    (OP=NEW would also drop the preload pair), so either reading of a perturbation load gives the pure couple.
  - **A penalty set as factor x E / h is part of the mesh.** bracket_bolted's 10 E / h doubled from mesh_scale 1 to
    2, so its mesh study changed the discretisation and the interface stiffness at once. The bar converges from
    above (ideal and bonded frequencies fall with refinement), and a stiffer interface raises the contact
    frequencies. The stock bar's stick and slip then rose with the mesh while bonded fell (GCI: divergent, R 2.6 and
    3.8), and the 7 x 25 mm section's came out "oscillatory", which passed but meant nothing. For a mesh study of a
    contact result, hold the penalty in N/mm^3 (`penalty_N_per_mm3`, models/fea/bracket_bolted.py) and vary it
    alone at one mesh (x 0.5, x 2) to state its effect (bracket_bolted_penalty, 2026-11-28).
- **CalculiX can crash once and not again.** bracket_bolted's stock-bar s1 point died with an access violation
  in ucrtbase.dll in the slip release step, residuals falling normally, with 27 GB of memory free. The same deck
  rerun alone passed that iteration with identical residuals and finished. Before diagnosing a crash, rerun its
  deck alone (in the scratchpad, below normal priority) to see whether it repeats; record it in FAILURES.md either
  way.
- **Git Bash `timeout` does not stop a Windows grandchild**: `timeout 900 python script.py` killed nothing when
  the script's ccx.exe ran on; scratch solves kept running for an hour beside the evidence runs. Stop scratch runs
  by process tree (PowerShell `Get-CimInstance Win32_Process`, by parent id), never by image name: the evidence
  runs' ccx.exe have the same name.
