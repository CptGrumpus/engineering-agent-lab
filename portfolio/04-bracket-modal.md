# Bracket arm vibration, modal analysis

[Portfolio index](../PORTFOLIO.md) · Structures and vibration

| | |
|---|---|
| **Answer** | 7 mm thick with an ideal clamp: the first mode is 261.7 Hz against a 250 Hz minimum, at 206 g against a 220 g budget. **Part 2, with the root bolted as it would be built:** 7 mm no longer passes. The bolted joint takes 4.5-5.5 % off the first mode, which lands at 248-249 Hz while the joint slips and about 250 Hz while it sticks. **The stock 5/16 x 7/8 in flat bar passes at 280 Hz, a 12 % margin, at 208 g**, and needs no machining. Both verdicts are formally unverified: one mesh check fails on a 0.16 % scatter. It is delivered as a detailed CadQuery part with STEP files. |
| **Discipline** | Structures and vibration |
| **Tools** | CadQuery 2.8, Gmsh 4.15, CalculiX 2.22 |
| **Methods** | 3D modal analysis (quadratic tetrahedra), a 1D Timoshenko beam model as an independent reference, effective modal mass, mode-shape correlation (MAC), mesh refinement; part 2: a bolted joint in preloaded frictional contact, modes about the preloaded state, the root's stiffness read from tip loads and checked with a beam on root springs |

![Bracket arm, CadQuery geometry](img/bracket_render.png)

## The question

A steel bracket arm, 150 by 25 mm, is bolted near an engine and carries a light component. The engine's 2nd order reaches 200 Hz at 6000 rpm, so the arm's first natural frequency has to stay above 250 Hz, which gives 25 % separation. The arm also has a 220 g mass budget. How thin can it be?

## The answer

**7 mm.** The first mode sits at 261.7 Hz and the arm weighs 206 g. At 6 mm the first mode drops to 224 Hz, inside the danger band. At 8 mm it's 299 Hz, but the arm weighs 236 g, over budget. So 7 mm is the only whole-millimetre thickness that meets both.

![The first four mode shapes, animated](img/bracket_modes.gif)

![The first four mode shapes, rendered in Blender](img/render_bracket_modes.png)

## How I know it's right

- **The tool chain.** CadQuery builds the arm, Gmsh meshes it with quadratic tetrahedra, and CalculiX extracts the first six modes. Each mode is classified automatically from how its mass moves, as flapwise bending, in-plane bending or torsion, rather than assuming the order.
- **Against an independent beam model.** I built a separate 1D Timoshenko beam model, which includes shear deformation and rotary inertia, and tested it against the exact textbook frequencies first. The 3D flapwise modes agree with it to within 0.9 %, and the in-plane mode to within 0.4 %. The 3D arm is slightly stiffer, as a wide, fully clamped solid should be.
- **Mode shape and mass.** The first mode's shape along the arm matches the beam model almost exactly (modal assurance criterion 0.99999). Its effective mass is within 0.002 of the textbook 61.4 % of the arm's mass.
- **Torsion.** The torsion mode is 3.3 % above the simple twisting formula. That's expected, because the clamp stops the root from warping, and I predicted it before running.
- **Mesh dependence.** Refining from 5 mm to 1.2 mm elements leaves 0.03 % uncertainty on the first frequency. Every thickness landed within 0.7 to 0.9 % of the values I wrote down before running.

![Frequencies against the beam references, and the first mode shape](../runs/20261120-010318_bracket_modal_mesh/points/p03_element_size_mm-1.2207/response.png)

![First natural frequency and mass against arm thickness](../runs/20261120-010521_bracket_modal_thickness/sweep.png)

## What the checks caught

**A prediction that was wrong, and why it didn't matter.** I expected the frequencies to converge at the textbook rate for these elements. They converged more slowly, because the sharp corners where the arm meets the rigid clamp are singular and slow the convergence everywhere. Slower-than-expected convergence still gives an honest uncertainty estimate (0.03 % here), so the answer stands. A rate far faster than the textbook one would have been the warning sign, and the checks now flag that automatically.

## Limits

- The clamp is ideally rigid. A real bolted joint is softer and lowers the frequencies, which is the main risk to the 4.7 % margin. Part 2 models the joint, and the margin doesn't survive it.
- No attached component mass, damping, or prestress.
- Synthetic geometry, excitation, and mass budget.

## Part 2: the bolted root

![First natural frequency of the stock 5/16 x 7/8 in bar: ideal clamp, then the bolted root bonded, sticking and slipping](../runs/20261128-195726_bracket_bolted_penalty/points/p01_in516x78_K1.4e6_s2/response.png)

### The question

Part 1 clamped the arm's root perfectly rigidly and named that as the main risk to its 4.7 % margin. The portfolio's
standing rule is a simple model first, then a fuller one wherever the margin is about as large as the simplification's
likely error, and a bolted root can easily take 4.7 % off a first mode. So part 2 models the root as the arm would
really be built. There's no client for this study, so the joint follows US practice for a small, vibration-critical
bolted bracket. Does 7 mm still pass with a real root, and if not, what section does?

### The answer

**Not 7 mm: the stock 5/16 x 7/8 in flat bar.**

| Section | Ideal clamp (part 1) | Bolted, bonded | Bolted, sticks | Bolted, slips | REQ-F1, at least 250 Hz |
|---|---|---|---|---|---|
| 7 x 25 mm (part 1's; machined from 5/16 in plate), 206 g | 261.7 Hz | 252.1 Hz | 249.8 Hz (249.6-250.6) | 248.3 Hz (248.0-249.4) | **fails** (unverified) |
| **5/16 x 7/8 in stock flat bar, 208 g** | 296.2 Hz | 284.0 Hz | 281.4 Hz (280.8-281.9) | **280.3 Hz (279.7-280.9)** | **passes, 12 % margin** (unverified) |

Values at the finest mesh with the interface stiffness at its reference value; the brackets span every mesh and a
four-fold range of interface stiffness. The requirement is judged on the slipping joint, the lower bound.

Both verdicts are formally unverified, because each run fails one mesh check. In the second run it's the stock
bar's slipping frequency, which scatters by 0.16 % between meshes instead of converging (the first run lost a mesh
point to a solver crash). That scatter is about a seventieth of the stock bar's margin, so it can't change that
verdict, and the 7 x 25 mm section fails on every mesh and every interface stiffness tried.

The bolted joint takes 4.5 to 5.5 % off the first mode, about the whole of part 1's 4.7 % margin. Part 1's 7 mm arm
lands at 248-249 Hz while the joint slips. Even if it sticks it only reaches 249.6-250.6 Hz, and a perfectly bonded
joint gives 252 Hz. With AISC's design value for steel's stiffness (29,000 ksi, which multiplies every frequency here
by 0.9757) every one of those fails. The stock 5/16 x 7/8 in bar is thicker and narrower. The first mode goes about as
thickness over length squared, so it keeps 280 Hz at nearly the same mass: 12 % above the minimum on the lower bound,
9 % at AISC's stiffness, and 208 g against the 220 g budget. It also comes off the shelf, where 7 mm would have to be
machined from 5/16 in plate.

### The joint as built

- **Bolted, not welded.** The bar sits flat on a machined pad on the customer's structure, under a 1/4 in steel clamp
  plate the length of the clamped end. AISC 360-22's fatigue table (Table A-3.1) puts plain rolled steel in Category A
  (24 ksi threshold) and the toe of a pair of transverse fillet welds in Category C (10 ksi). A weld at the root of a
  vibrating arm would put that 10 ksi detail exactly where the bending peaks. Bolted, the clamp edge is plain bar; the
  bolt holes (Category B, 16 ksi, in a pretensioned joint) sit inside the clamp, where the bending is lower.
- **Two 1/4-20 UNC Grade 8 hex cap screws** in line, 1/2 in from the pad edge and from the bar's end, 3/4 in apart,
  with narrow plain washers, threaded into the pad (1.5-1.65 diameters of engagement). The preload is 75 % of the
  proof load, Shigley's value for a reusable joint: 0.0318 in² x 120 ksi = 3,816 lbf, tabulated as 3,800 lbf, so
  2,850 lbf (12.68 kN) per screw.
- **Material stiffness.** E stays at part 1's 210 GPa, so the joint's effect is isolated. With every part steel and the
  contact stiffness proportional to E, every frequency scales exactly with √E, so AISC's value is a simple factor.

### The detailed part

Both designs are built as detailed CadQuery assemblies (bar, clamp plate, pad, screws, washers) and exported as STEP:
[the stock bar](cad/bracket_arm_in516x78.step) and [part 1's section](cad/bracket_arm_mm7x25.step). Each part is
checked against a hand-calculated volume, the parts against each other for overlap, the screws for free length and
thread engagement, and the overhanging arm's mass against the analysis (206.1 and 207.7 g).

### How it works

- **Four solves per design and mesh**, on a half model of structured hexahedra (CalculiX C3D8I):
  1. part 1's ideal clamp on the same mesh, as the baseline;
  2. the joint bonded (both interfaces tied), the stiffest a real joint can be;
  3. the joint in preloaded frictional contact, then its modes about the preloaded state, with friction high enough
     that nothing slips: the joint **sticks**;
  4. the same with dry steel's friction coefficient of 0.2. After clamping, most of the interface sits at the
     friction limit, and CalculiX linearises it as sliding: the joint **slips**.

  A vibrating joint reverses and sticks, so the slipping value is a lower bound and the sticking one is close to the
  upper. The requirement is judged on the lower bound.
- **Bolts** are axial springs at the screw's stiffness between rigid footprints (the washer under the head, the
  engaged thread in the pad). The preload is a force pair, scaled so the clamp force reaches 12.68 kN.
- **A small tip force and tip couple**, applied as perturbations about the preloaded state, give the root's 2 x 2
  flexibility for the beam check below.

### How I know it's right

- **The baseline.** The ideal clamp on the hexahedral mesh matches the Timoshenko beam within 0.06 % for the 7 x 25 mm
  section, after part 1's 0.9 % plate effect, and within 0.2 % for the stock bar.
- **The joint, through a beam.** The root's flexibility is read from the tip loads, less the ideal clamp's, and mapped
  to the clamp line. A Timoshenko beam on those 2 x 2 root springs reproduces the 3D model's frequency drop within
  0.06 % for the bonded joint and 0.5-0.8 % for the sticking one, at every point. The beam with root springs was first
  tested against an exact Euler-Bernoulli solution, coupling term included.
- **Reciprocity.** The tip's flexibility obeys Maxwell's reciprocity to better than 1e-7 with the ideal clamp, and to 0.3-0.7 %
  for the sticking joint, whose contact stiffness is slightly unsymmetric.
- **The joint's state.** The clamp force reaches 12.68 kN within 0.3 % at every point. Every contact point is closed
  after the preload, and under 1.3 % of them reach the friction limit when the joint sticks.
- **Mesh.** Three meshes per section. The bonded frequency converges steadily (0.17 % and 0.27 % uncertainty) and the
  sticking one to 0.15 % and 0.03 %. The slipping one scatters by 0.16-0.35 % without settling, because which points
  are left sliding after the preload changes with the mesh. For the stock bar that fails the formal convergence check,
  so the page states the scatter instead. It is tiny against a 12 % margin.
- **Interface stiffness.** Contact is modelled with a penalty stiffness, a modelling choice. Halving or doubling it
  moves the frequencies by 0.13-0.24 %, and the 7 x 25 mm section fails even at double stiffness.
- **Friction.** At a friction coefficient of 0.6 the slipping value rises from 248.8 to 250.1 Hz, between the slipping
  and sticking bounds, as it should.
- **Repeatability.** Two points rerun in a second analysis matched the first to every digit.

### What the checks caught

**Which linearisation the modes use.** At friction 0.2, 84 % of the interface sat at the friction limit after
clamping, and CalculiX linearised it as a joint that keeps sliding, with an unsymmetric stiffness: the tip's
flexibility breaks Maxwell's reciprocity by 1-3 %, against 0.3-0.7 % for a sticking joint. A vibrating joint
reverses and sticks, so that frequency is only a lower bound. The fix was to bracket the answer between a sticking
joint and the slipping one, and judge on the lower bound.

**A static load let the joint slide.** The first check loaded the tip with an ordinary static step. The points at the
friction limit slid, so the root looked 27 times softer than the modes see it, and the beam check missed by 2.5 %. The
tip loads are now small perturbations about the preloaded state.

**The root section misled.** Reading the root's deflection and rotation off its own cross-section broke reciprocity by
95-99 % under contact, because the loaded corner deforms locally. Reading the root through the tip's flexibility, less
the ideal clamp's, fixed it.

**The penalty followed the mesh.** The first run set the contact stiffness to 10 E / h, so it doubled with each
halving of the element size, and the mesh study changed two things at once. The stock bar's contact frequencies rose
with refinement while its bonded one fell, which the convergence check called divergent. A second run held the
stiffness fixed across the meshes and varied it on its own. The sticking frequencies then converged, and the
stiffness's own effect turned out small.

**Two crashes that didn't come back.** CalculiX crashed twice inside the Windows C runtime, at the same address, with
no message. Each time the same input file, rerun alone, finished cleanly, and two repeated points matched to every
digit. Both are recorded in the [failure ledger](../FAILURES.md).

### Limits (part 2)

- The interface stiffness is a modelling choice, not a measured value. Its effect is stated (0.13-0.24 % per factor of
  two), not its true value.
- No component at the tip and no damping. The joint's microslip under vibration isn't modelled: it sticks or slips as
  the preload left it.
- The customer's structure beyond the pad is rigid. The pad and joint dimensions marked synthetic in the case are
  assumptions.
- Standard-part dimensions are from secondary sources; the ASME standards themselves weren't read.

## Evidence

Each report traces every requirement to its result, the checks behind it, and the saved inputs that reproduce it.

- [mesh study](../runs/20261120-010318_bracket_modal_mesh/report.md)
- [thickness sweep](../runs/20261120-010521_bracket_modal_thickness/report.md)
- [part 2, bolted root](../runs/20261128-172356_bracket_bolted/report.md)
- [part 2, interface stiffness fixed and varied](../runs/20261128-195726_bracket_bolted_penalty/report.md)
