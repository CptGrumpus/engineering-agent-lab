# 3D renders, CAD scenes, cameras and drawings

Moved word for word from SKILL.md on 2026-11-29 (the rules are summarised there); each paragraph is the
incident behind a rule, or the detail a rule needs.

A study gets exactly one viewer entry (`build_v2.py` asserts it). When a 3D render arrives for a study whose entry
was a chart (`"kind": "figure"`), the entry becomes the render (tab, legend, unit; add the scene to
`make_mesh3d.SCENES` for the 3D view) and the chart moves into the study page's How It Works as a `<figure>` with
alt text and a caption, as on the vessel page. For a dimensionless field (a code ratio, a share of a limit), set
`"fixed": <decimals>` on the entry so the legend reads 0.8, not +8.000e-01. When a render's lit pass misreads, look
at `build/render/<id>_beauty.png` before touching anything: on the steel frame the midspan web sat in the top
flange's shadow (1.99 %, then 2.02 %); a lower camera fixed the picture itself. Change the view, never the gate.
The renderer's up is +z and its azimuth follows matplotlib (-90 looks from -y, so -60 to -70 is front-left), so
lay a 2D section's height along z with a proper rotation (det +1, faces keep their winding). Deep hollow parts
shadow their own insides: the enclosure's air misread 7.2 % inside a 30 mm-deep shell and 0.38 % at 12 mm. Look
where the result's peak is before accepting a camera: the shaft's first view passed every gate with the fillet's
peak hidden behind the shoulder. `make_study_renders.publish` writes `th_<id>.webp`, and so does
`make_figures.thumb()`; for a study with a render, remove its `thumb()` call or the next figure run swaps the
card back to the chart.

A CAD hero render (no field) goes through `make_study_renders` like the rest: `write_scene` without a value, and
`gate()` then checks the geometry only, the tessellated volume against a volume worked out without the CAD kernel
(for the keyed shaft, `intermediate_shaft.hand_volume` less the keyways). Each study has one viewer entry, so a
second render for a study that already has one (the shaft's stress render) goes into the page as a figure, beside
its drawing, not into the viewer. A contour render shown outside the viewer has no legend of its own: list it in
`make_study_renders.PAGE_FIGURES`, which writes `fig_<id>_render.webp` with the legend and title drawn from the
scene's own bands (the caption is left to the page). A camera picked blind for a small feature in a large part
shows the part, not the feature: the surface crack's first view was the plate's face with the crack plane
edge-on; `frame_box` round the feature fixed it. Check numbers in a handover against the run before captioning
(the crack's message quoted the 2 mm shape's K for the 7.5 mm one). `frame_box` frames on the tessellation's
vertices inside the box, and a big plain face has vertices only at its edges: the nozzle's 2 m shell put none in
the box, so the nozzle and flange alone set the frame and the shell was cropped flat. Pass `fill` (0.72 there) to
leave room round the framed feature; framing the whole vessel instead made the nozzle too small to read. A drawing
whose feature is small against the part (10 mm welds on a 1 m section) needs an enlarged detail: an inset axes at
an exact scale (`make_drawings.nozzle_pad`, 4 : 1), and `note(..., scale=k)` in it so the leader dots stay the size
of the main view's.
An assembly in one grey loses the parts that sit flush: the motor's windings fill their slots and the magnets their
pockets, so in plain metal the stator face read as solid and the magnets vanished. A plain CAD scene can carry
per-part materials: save a per-triangle `group` array in the scene's npz and pass `materials` (a list of
{base_color, metallic, roughness}, group 0 also as `base_color`) to `write_scene`; `scripts/blender/render_scene.py`
assigns them, and scenes without a group render as before (`make_study_renders.scene_motor_cad`). Say in the caption
that the colours tell parts apart and aren't finishes. To show what's inside a stacked part, draw it partly out
(the motor's rotor lifted two thirds of its stack) rather than exploding everything. For a drawing's section, read
the materials along the cut from the CAD's own outlines (`make_drawings.motor_cad` classifies points on the cut with
matplotlib's Path), so the section can't disagree with the model.
An as-built render is the picture a visitor reads at a glance, so it opens the study page, not the back of it (the
user, 2026-11-28; all ten pages with one): mark its figure in the fragment `<figure class="lead-render">`, where
it sits in the story, and the build (`build_v2.LEAD_FIG`) lifts it under the question with a "More under ..." link
back to that section, which keeps the checks and the drawing. One per page, asserted. A second render that sat beside
it (the nozzle's padded alternative) stays in the body: reword anything in it that leaned on the moved one ("the same
nozzle").
When a part hides what the view is for, draw it on one repeat only and say so: the motor's end turns cover every
slot in the front view, so one pole pair of four carries them. When a section cuts parts that have no outline in
that plane (the end turns), work the cut out from the model's own parameters and assert it against the CAD solids
(`solid.isInside` at each run's middle and just past its ends). When the study session changes a CAD module, its
handover lists the functions it removed: grep the drawing and scene scripts for them before the next build. Own a
correction on the page in plain words (the 19.4 mm ring that the teardown's 1.5 in replaced).
