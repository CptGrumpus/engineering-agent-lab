---
name: cad-modeling
description: Build detailed CAD for a study in CadQuery (the real part with the features a drawing shows: keyways, fillets, chamfers, grooves, holes, welds, bolts), export STEP, mesh it in Gmsh, and check the detailed model against the study's verified idealised one and against hand volumes. Use when a study needs a 3D part or assembly, when upgrading an idealised model (beam, 2D, axisymmetric) to real geometry, when a feature might change a verdict, or when a page needs a CAD deliverable (STEP, drawing, render).
---

# Detailed CAD for a study

The geometry should be the part a client would hand over, not a stand-in. A detailed model earns its place only
when the study shows whether each feature matters: keep the verified idealised model and use it as the check.
Worked example: study 26 (`models/fea/keyed_shaft.py` for the analysed half model, `models/cad/intermediate_shaft.py`
for the whole part, `tests/test_intermediate_shaft.py`).

## Two models, one source of dimensions

- **The analysed model** (in the study's model module): only the region the verdict depends on, cut to symmetry,
  built from the case parameters.
- **The deliverable part** (`models/cad/<part>.py`): the whole part with every drawing feature, as a dict of named
  designs (`DESIGNS = {"d36": {...}, "d40": {...}}`), `build(design)`, `hand_volume(design)`, `export(design, path)`,
  and a `__main__` that writes `portfolio/cad/<part>_<design>.step`. A design per verdict: the one that fails, the
  one recommended, any alternative the study found.
- The dimensions the study analysed come from the study; every other dimension is a plausible layout, marked
  `[synthetic]` in the source and said so on the page. Standard features (DIN 6885 keyways, DIN 471 grooves,
  bearing seats) from published tables, with the source named; a paid standard not read is said so.

## Build

- CadQuery (`.venv`, 2.8): a half profile revolved (`Workplane("XZ")`, `radiusArc` for concave fillets, revolve
  about the axis) or a sketch extruded, then features cut or added as solids. No hand-edited geometry.
- Fillets: round the cutter, not the part (`cutter.faces("<X").edges().fillet(r)` before `cut`): concave fillets
  on the part fail more often in OpenCASCADE than convex ones on a tool. An end-milled keyway is `slot2D` on a
  YZ workplane, extruded past the surface, its bottom edges filleted to the corner radius.
- Symmetry: cut to the half or quarter with `intersect(box)` only when the geometry is symmetric about that plane;
  a reflection reverses a torque, so torsion takes the antisymmetric condition (u_x = u_z = 0 on y = 0).
- Check every solid: `isValid()`, then its volume against a hand calculation, as a test:
  - the revolved body by cylinders plus Pappus for fillets and chamfers (concave fillet r on radius a: spandrel area
    r^2 (1 - pi/4), centroid at a + r (10 - 3 pi) / (3 (4 - pi))): agrees to 1e-9;
  - each cut feature against the analysed model's (twice the half model's removed volume): agrees to about 1e-4,
    OpenCASCADE's volume integration on blended faces differs 1-2.5e-5 between a whole and a half solid.
  Parametrize the tests over `DESIGNS`, so a new design is checked without new code.
- Sketch signs: `radiusArc(end, r)` bulges one way, `-r` the other. A W-section's root fillets drawn with the wrong
  sign came out 4.7 % heavy (portal knee): only the hand volume showed it.
- Rolled shapes: root fillets r = kdes - tf reproduce the tabulated area (0.5 %) but not the tabulated Ix (0.3-0.8 %
  low: the rolled profile differs). Beam theory checked against the solid uses the drawn section's own Ix, or the gap
  lands in whatever the check is meant to measure (a 4 % bias on the knee's spring).
- Assemblies (bolted joints): each part a separate solid in a `cq.Assembly`, saved as one STEP (`asm.export(...,
  exportType="STEP")`; `save` is deprecated in 2.8; 1.2-1.6 MB for a 56-72 part knee, 126 kB for a 6-part rotor).
  A keyway's curved top: integrate it (`models/cad/fan_rotor.keyway_volume`) and test the quadrature on a closed
  form. Test by part type (plate with holes, hex head and nut with
  its hole, washer annulus, shank from the grip, weld triangle x length) against hand volumes, and pairs of
  neighbours for interference (`a.intersect(b)` empty). See `models/cad/portal_knee.py`.
- Welds on a saddle (a nozzle in a shell): fuse the parts, fillet the corner edge (select it as the edges lying on
  both cylinders), and take the weld as the filleted union minus the union: the weld then matches the analysed
  model's fillet exactly. Hand volume: Pappus in each meridional plane of the nozzle, V = integral of A(phi)
  rho_c(phi) d phi, the section a fillet spandrel whose corner opens from 90 deg (plane along the shell) to 90 deg +
  asin(rho / R) (across it): 0.8 % at a 10 mm fillet on a 112 mm nozzle, shrinking as f^2; test that shrinkage too
  (`models/cad/vessel_nozzle.py`). Saddle-cut layers (shell, pad) integrate exactly over the disk in the (y, z)
  plane: wall thickness sqrt(R2^2 - y^2) - sqrt(R1^2 - y^2), with y = a sin(theta) to keep the integrand smooth.
- **Check a deliverable's supports against the analysis's end conditions, not only its volume.** Study 13's strut
  was first drawn with its pins through the 16 mm thickness, which clamps the weak axis the analysis assumed
  pinned (the buckling load would be about 4x the analysed); the volume test passed. Pins across the width, eyes in
  the plane of the thickness (models/cad/strut.py, tested by a probe along the pin axis).
- A hand volume catches a drill that breaks out of a face: a 6 mm port centred 2.5 mm under a cold plate's top
  face cut through it under the brazed cover (a leak path); the CAD removed less than the hand formula, 3e-4 off
  (models/cad/cold_plate.py, 2026-11-27). Intended overlaps (an O-ring drawn free against its cover, a screw's
  shank in its tapped hole) are measured against their own hand formulas, not exempted (models/cad/oring_cover.py).
- OpenCASCADE's default `Volume()` is good to only about 1e-6 on saddle-cut faces; for a 1e-8 test call
  `BRepGProp.VolumeProperties_s(shape, props, 1e-9)` (agrees with the quadrature to 1e-13).
- **An extruded section with many features (a lamination): one closed outline, no booleans.** Write every feature
  (ears, notches, reliefs) as edges of the outer wire and the slots as the inner wire, then `Face.makeFromWires` and
  `Solid.extrudeLinear`. A relief tangent to an ear's flank is the tangent contact OCC booleans fail on. Check the
  face by its exact area: lines plus each arc's circular segment by Green's theorem (`loop_area`, 1e-13 on a
  400-edge stator); check each feature's edges by closing them with the outer circle and comparing a closed form or an
  independent grid count (`models/cad/prius_motor.py`, 2026-11-27).
- Repeated parts in a STEP assembly: add one shape several times with a rotated `cq.Location`; the writer instances
  it. 48 windings and 16 magnets as instances cut the motor from 4.3 to 2.8 MB. Test the round trip: solid count,
  total volume, and the instances' centres against the built parts.
- **Undimensioned features from a client's PDF drawing** (PyMuPDF, study 7): report figures are often vector
  drawings, so `page.get_text("words")` gives the dimension labels exactly and `page.get_drawings()` the outline as
  line segments you can measure.
  - Scale by a dimensioned circle with an ellipse fit, since pages are scaled unevenly: ORNL/TM-2005/33 Fig. 21 was
    stretched 1.1 % in x, which showed as one pole's OD reading 0.7 mm larger than the next. Correct x and y
    separately before measuring positions (widths and thicknesses suffer less), then check against a second
    dimensioned circle and the dimensioned features.
  - Labels govern; the outline confirms and fills gaps. Measure every repeat of a feature (8 poles, 48 slots) and
    report the spread: a small spread is the evidence that the reading is right.
  - A dimension arrow placed loosely on a tapered feature is ambiguous: measure the outline at the parameter's own
    definition point (slot width at the shoulder, not where the arrow happens to sit).
  - Dimension and extension lines land in the measurement windows: plot each feature locally before trusting a
    number (`scripts/motor_drawing_stator.py`).
  - Check each view's registration against the model frame: the drawing's slots sat half a pitch from the model's,
    so features placed by angle alone would have landed on slots instead of teeth.
  - Overlay the model you built on the drawing's outline: that overlay is the check (it found Pyleecan's slot 50 %
    too large, and a pocket thickened on the wrong side). Read the drawing, not an audit's summary of it (an audit
    recorded four hub keys; the drawing shows two).
- Weigh the part against the client's bill of materials. The motor core was 0.9 % light without the drawing's ears and
  notches and 0.02 % off with them: the check confirms the features and the density together.
- **Take every overall dimension from the client's data, not a tool's default.** The motor's first end winding was a
  ring as long as the machine file's overhang (19.4 mm), half the teardown's stated 1.5 in; the dashboard session
  caught it reviewing the render. The ring's own volume test passed: a self-consistent check cannot see a wrong input.
- **Windings from the analysed model's layout** (store the slot phases with the section): coils, spans and phases come
  from it; what the data does not give (concentric or lap, tiers, the turn's shape) is drawn plausibly and marked
  `[synthetic]`. Gate with numbers the CAD did not set: copper from the turns against the BOM (it must come in
  under, since leads and jumpers are not drawn: 6.57 against 6.8 kg) and the mean turn against the length the
  resistance model used (116.0 against 120.6 mm) (`models/cad/prius_motor.py`, 2026-11-28).
- **A shape swept radially on a cylinder, exactly:** build its (theta, z) region as a face on the inner cylinder
  (`Geom_CylindricalSurface`; segments, and circles in (s = r theta, z) as `Geom2d_Ellipse` in (u, v) with semi-axes
  rho and rho / r), then `Face.thicken(d)`: the offset runs along the normal, so the side walls are radial. Volume
  (r_out^2 - r_in^2) / 2 x the (theta, z) area = d w L when r is the band's mean radius (to 1.5e-8 on 48 end turns).
- A mirror image cannot be a STEP instance, but a part symmetric about a line turned 180 deg about that line is its
  mirror: the motor's -z end turns are the +z ones turned over about their middle radial line (test it against
  `mirror`); 3.78 -> 3.32 MB.

## Mesh

- Gmsh imports the STEP (`occ.importShapes`). Find feature faces by bounding box (a fillet face has an extent of
  r in one direction), not by tag: tags change with the CAD.
- Size by distance to the feature faces (`Distance` field, `SurfacesList`) plus a growth rate; MathEval traps
  (no `Atan2`, rejects `*-1`): build-model tools/cad-and-python.md.
- Quadratic tetrahedra invert where one element spans a small arc: size every small radius at no more than 0.75 r,
  also in a coarse global model, and keep the mesh-quality check on every point (build-model tools/calculix.md,
  'Quadratic tetrahedra invert').
- Thin walls (a W-shape's half web is 3.4 mm in a half model) and fillets: let Gmsh size by curvature
  (`Mesh.MeshSizeFromCurvature` 10 per circle) and keep the far size near 4 x the wall; 25 mm elements on the knee's
  3.4 mm half web inverted 23-45 elements. But a curvature count does not scale with the global size, so a mesh
  study must scale it too or the curved regions never refine (build-model tools/cad-and-python.md and
  convergence-diagnosis.md, the `MeshSizeFromCurvature` rows).
- Mesh size limit and submodels: CalculiX's SPOOLES (the FreeCAD build) fails past about 350 k nodes; plan under
  it, and past it submodel (scan the global peak along each feature before drawing a box, read no peak within
  about 1 mm of a driven face, check the global peak lies inside a box): build-model tools/calculix.md, 'Plan meshes
  under about 350 k nodes' and the two bullets after it.
- Deck number formats: build-model tools/calculix.md, 'Input fields are at most 20 characters'.

## Deliver

- STEP files in `portfolio/cad/` (about 150 kB for a shaft); check the header holds no user or path
  (`FILE_NAME` reads 'Author'), and run `tests/test_privacy.py`.
- A dimensioned drawing and a render from the same solid are the dashboard session's (`scripts/make_drawings.py`,
  `render-results`): send it the STEP paths and the feature to show.
- The page links the STEP files, says which dimensions are analysed and which synthetic, and states the checks
  (hand volume, feature volume against the analysed model). Record in the case header what the detailed model adds
  over the idealised one, and what it changed in the answer.
