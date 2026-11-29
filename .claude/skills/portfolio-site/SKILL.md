---
name: portfolio-site
description: Rules for any work on the published portfolio site and its dashboard (site/, docs/, DASHBOARD.md) - writing or editing page copy, headings, study titles, cards, the in-progress page, requirement rows, or rebuilding and publishing. Use it whenever a study's status, wording or title on the site changes, even for a one-line edit.
---

# Portfolio site and dashboard

The site is built from `site/` into `docs/` and read by hiring managers and clients. Every rule here came from
something that went wrong on it.

## Titles are in title case

Anything that is a title uses title case: page titles and `<title>`, every heading (h1 to h4), study titles on
cards, pagers and the requirements table, card titles on the In Progress, How I Work and home pages, the "Simulation
Portfolio" label beside the name in the top bar, the nav, the filter buttons and the 404 page. Sentences are not titles: ledes, captions, chart headings, card answers and run-in labels stay in
sentence case.

The style is AP: capitalise every word, including the first, the last and the first after a colon; keep
articles, coordinating conjunctions and prepositions of three letters or fewer in lower case (a, an, the, and, but,
or, nor, for, yet, as, at, by, in, of, off, on, per, to, via, vs); capitalise each part of a hyphenated word
except those short words ("Mass-Spring-Damper", "Roller-on-Plate"); leave acronyms and units as written (CAD, FEA,
3D, kW, 12 mm).

**How it's enforced.** `site/titlecase.py` applies the rule to every title as `site/build_v2.py` writes the pages,
so a heading typed in sentence case in a study fragment still publishes correctly. Write titles in title case in the
source anyway, so the source reads like the site. When you add a new kind of title element (a new card type, a new
page section), add its pattern to `_TITLE_ELEMENTS` in `site/titlecase.py` and check the built page; a title the
patterns don't reach is published as written. Run `python site/titlecase.py` to see the rule on sample titles.

Why: titles in sentence case after the first word read as unfinished on a portfolio page (the user's call,
2026-11-23).

## Before publishing a study's status

Read BACKLOG.md's "Session handoff: studies" block and `git log` first; older handoffs are in
history/backlog-to-2026-11-29.md (grep it, don't read it whole). The study session may be ahead of the repo or of
its handoff; the first motor page was written from a handoff an hour old and said a comparison hadn't run.

## Numbers handed over by the study session

Check any summary number against the data before it goes in a caption. The motor field export came with "stator
≤ 0.8 T"; the data says 95 % of the stator is under 0.9 T and the tooth tips reach 1.76 T. A one-line percentile
check is cheap; a wrong number on the page isn't.

The same goes for a finished write-up. Before a study's page goes up, read each run's report status and its
`checks.json`: the O-ring write-up said "passes every requirement" and "volume conserved to 3e-4", but its runs'
reports said verification FAIL (two cross-checks just over tolerance, one not in the write-up) and the volume check
read 5e-4. A miss that doesn't touch a verdict still goes on the page, with a verdict that says so
(`"checkmiss"`: "Passes; two cross-checks just missed").

Four more checks, all from the sealed enclosure's write-up (study 27, 2026-11-25):

- **Quote a benchmark stage at the setting the study's own runs use.** The write-up said radiation was "within 0.05 %
  at the chosen angular resolution"; the box runs used 16 ray directions, where the same stage reads 0.92 % against
  a 1 % limit. Read the setting from the production case file (`n_phi`) and quote that row.
- **Round from the data, and count from the reports.** 98.446 had become 98.45 and then 98.5 (it's 98.4), and
  "five runs failed the heat balance" was six in the `checks.json` files.
- **Look at what the run saved beside the requirement's metric.** The requirement is on the component; the saved
  `board_max_C` showed the board hotter than the component once the fix was in (98 °C, with no limit set for it).
  That goes on the page as a finding the requirement doesn't cover, and back to the study session.
- **A recorded status can be wrong in both directions.** After the study's own correction to the heat balance, two
  recorded FAILs were settled runs and four recorded PASSes weren't. Recompute the corrected check in the chart
  script, gate it on the values the case headers record, and mark the runs from that.

A pass from a run that failed its own settling or balance check is `"unsettled"` in `REQS` ("Met; run not settled"),
which doesn't count as met. A study whose fix clears only some of its requirements gets the card verdict `"partfix"`
("Fails; the fix covers one limit of two"), in the fail colour.

## Wording

Plain, first person, the way an engineer would say it to a colleague. No stock phrases or filler, no em dashes as
a crutch, no claims a number doesn't back. After a wording change, reread the changed pages and check every
statement against the runs (a "the problems are made up" line went out after two studies used published data).

## How a study page is ordered

The user's rule (2026-11-23): a reader must see what the thing is before the result. Recruiters give a page under a
minute, and a verdict about a part they haven't seen means nothing; the drawings used to sit halfway down, after the
result chart, so every page read as "just results". Every study page runs, top to bottom:

1. Title and a **one-line question** (`QUESTION` in `build_v2.py`, plain words, the part and the decision in one sentence).
2. **The setup**: the study's drawing from `scripts/make_drawings.py`, captioned. A page made of several studies opens
   with the drawing that best shows the part (`SETUP`); the other parts keep theirs in their own sections.
3. **The answer**: the verdict and the one-paragraph answer.
4. The result viewer (the chart or 3D render).
5. The write-up: question, answer, **the model** (moved up by the build to follow the answer), why it matters, how it
   works, the checks, what I caught, the limits, the case record and the evidence.

The home cards follow the same rule: each card shows the study's setup drawing on the left and its result on the
right, with the finding and the verdict under both. The build cuts `v2/tc_<study>.webp` from the drawing itself
(title block off, trimmed, fitted to 16:10), so a redrawn part updates its card; the result is the chart's
`th_<key>.webp`. When a drawing carries a table or a second plot beside the part, add a `CARD_CROP` entry and look at the card:
a crop through a block of notes leaves half-words at the edge. A long part (the shaft is 3.5 times wider than
tall) shrinks to a strip on the card: crop to the part itself and leave the detail views and text blocks for the page. The setup-first rule was settled for the pages on
2026-11-23; applying it to the cards was asked again a day later, so apply it to every new place a study is shown
rather than asking.

The home page leads with the strongest studies (user, 2026-11-24): the first screen's picture, the three lead
studies (`LEAD` in `build_v2.py`) and the cards (`FRONT`, which also sets the pager's order). Strongest means what a
hiring client values most: real hardware or measured data, a cause traced, several physics, a design decision. The
traction motor leads. When a study lands, decide where it goes in `FRONT` rather than letting it fall to the end.

The home page is the Showcase (user's choice, 2026-11-24, on the `ui-redesign` branch): one dark theme, the result
plots' colour scale as the brand. It answers a first-time visitor's questions in order: who and what (the first
screen names the person, the work and how to get in touch), proof (three lead studies, each a pair: the part, then the
answer, with one number and what the checks caught), range (every kind of analysis as a tag that opens its study),
what's on offer and what comes back (`SERVICES`, the sample memo shown as a page, the four method steps), trust
(one dot per requirement and the mistakes the checks caught), then every part. What it must not do:

- Type a number twice. Counts come from `extras.REQS`, the method steps and lessons from `pages/how.html`, the memo
  from the memo file. A lead study's typed words carry `quotes`, and the build fails when the study's card or lesson
  stops saying them: change the card first, then the lead's words.
- Use a section id that is also a study's key (`contact` is the roller study and the footer): links written as
  `#key` are rewritten to the study's page, and old one-page links are redirected by key.
- Put a heading through the title-case rule that it gets wrong. A phrasal verb's "on" comes out lower case ("What I
  Can Take on"): reword the heading.
- Set large numbers in the display face: its 1 reads as a broken glyph, so they use the body face.

The first screen's picture is exported by `scripts/make_field_map.py --hero` from the gated field data, not cropped
from the figure. A lead study with a 3D render shows it bare on the dark page; a chart or a drawing sits on a
paper-coloured plate (`on-plate`).

Every study needs a drawing, so a new study isn't finished without one. The drawing shows the physical setup: the
part with its main dimensions, the supports and loads, what's modelled (a half or a quarter), the inputs that are
uncertain, and the load history when it matters (a cycle, a proof load). Read every value from the case file; a result
shown on a drawing is labelled as the result. Render it and look at it before publishing: leader lines through holes
and labels crowding the footer only show up there. The build asserts every page has its `QUESTION`.

Visuals are kept current, and made for a client deciding whether to hire (user, 2026-11-24). When a study's
result lands, refresh its drawings and figures in the same update, not just the words; an In progress card gets
its setup drawing too. Aim each one at what a hiring client scans for: the physical part and what's modelled, the
verdict against the requirement, and the independent check. Where a run saved more than its figure shows (a time
history, a Campbell table), draw from it: the flag's real tip paths, the rotor's real mode shapes.

## Adding a finished study to the site

A study the study session has written up (`portfolio/NN-*.md`) gets a section on the site, not just an in-progress
card. The pieces, all in `site/`:

1. `studies/<key>.html`: the hand-written section (same headings as the others, `{{CASE}}` where the case record goes).
   A drawing in `scripts/make_drawings.py` with its caption in `DRAWINGS`, and the page's line in `QUESTION`.
2. `build_v2.py`: a `CARDS` row, one `VP` viewer entry (a chart can be the viewer: `"kind": "figure"`), `CASES`, and
   either a `SLUG` of its own or a place in `GROUPS` with a `PART_LABEL` when it's another study of the same part
   (study 21 joined study 4's bracket arm; the step joined study 19). Keep an existing page's slug so shared links work.
3. `extras.py`: `STUDY_DOCS`, its `REQS` rows, and `RUN_PREFIX` when two parts share one write-up, so each part lists
   only its own runs. `RUN_LIST` instead names the exact runs and drops the write-up link, for a page whose write-up
   tells a different story than the page (the motor, until `portfolio/20` is rewritten). `RUN_GLOB` adds runs the
   write-up cites by a pattern (`runs/20261124-1714*_enclosure_fix_*`), which the run-name search doesn't see.
4. A chart in `scripts/make_figures.py` read from the run and the case file, never copied from the run's PNG. Render
   a PNG preview and look at it before publishing: label collisions and clipped headings only show up there.
   A study with its own card needs a gallery thumbnail, `site/v2/th_<key>.webp`: call `thumb(fig, ax, key)` before
   `fk.save` so the card's picture is cut from the chart and changes with it. Hand-cut thumbnails went stale twice
   (the motor card kept a withdrawn result, the pipe card the word "converged"). On a study's own page the chart is
   already the viewer, so don't repeat it in the body; a part of a grouped page does show its chart in the body.
5. Take the study off the in-progress page in the same commit.

When an existing study's result changes, its status lives in more places than its page. Update them together:
the page's chips, answer, tables and figure captions (`studies/<key>.html`); its `REQS` rows in `extras.py`
(the requirements panel beside the page and the requirements page: the motor's still said "withheld" after its
text was updated); its `CARDS` blurb; its In progress card; and the run IDs its figures read in
`make_figures.py` (the motor's rotor chart still drew the blind run). A pass that rests on an unexplained
discrepancy gets its own `REQS` status that doesn't count as met (the motor's rated power, which rides on the
18 % flux, is "provisional").

A study closed with open items (the motor: no client to answer its last questions) isn't in progress any more. Give
its card a verdict that says so (`"closed"`: "Closed, with client questions"), take it off the In progress page, drop
any "where it stands day to day" link to it, and reword limits that said data "isn't used" if the closing step used it.

Don't write "today" or "now" into page copy: the site is static, so "Finished today" on the In progress page was a
day stale before anyone noticed. Say "recently" or give the date.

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

When the last in-progress study closes, the in-progress page doesn't go away: it became "Recently finished" at the
same address (in-progress.html, so old links still work), a newest-first list linking each study's page, with the
menu and home links renamed. Read a Part 2 for whether it overturns Part 1's recommendation, not only for what it
adds: the keyed shaft's Part 2 made the site's "36 mm passes" wrong, so the card, the viewer line and the
requirement rows changed with it. A benchmark study with many stages (the flag) charts best as one row per stage,
each requirement as a share of its limit, read from the case files' own limits; a stage whose finest point failed
a check is drawn hollow and labelled, never swapped for a coarser point that passed. A study-session figure with a
harness title (the run label as its heading) isn't client-ready; redraw it in figkit from the run's saved data.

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
A result that meets its limits on a run that failed verification is shown as unverified everywhere it appears, never
as a pass (study 19 part 3: the 3D step's residual stall): warn chips that end "unverified", the requirement status
`unsettled` ("Met; run not settled"), the hollow not-verified marker in the chart (`fk.status_dot(..., "held")`), and
the card and group answers saying so in words; the figure function asserts the comparison's verification status, so
a later rerun that passes forces the marker to be changed on purpose. A later part's runs may not share the earlier
part's name prefix (`step3d_` against `step_`): add it to `extras.RUN_PREFIX` (a tuple works) or the evidence list
drops them silently; check the run links on the built page. When the run failed verification on a check other than
convergence (study 10's 3D FE: the contact integral), use the status `unverified` ("Met; run not verified"), not
`unsettled`. A cross-check that agrees with a verified design model gets its own requirement row, so the design's row
can stay met while the cross-check's says unverified; retire a "pending" status and its card label once its check
lands (grep site/ for the key so the CSS class goes too). A readings-over-the-limit story that turns out to be
unsettled values is drawn, not only told: plot the unsettled meshes grey with a note "not a result", and recompute the
study's settledness test inside the figure function from the kept steps, asserting it picks out exactly the readings
the study says.
Check that a handover's statistic was computed over the cells it describes (study 19's stall: "nothing reverses" came
from a flip fraction over the largest-change cells, far downstream, while 56 % of the stalled cells reversed): read the
function that produced it, re-rank the saved cells yourself, and ask for any number no committed script prints. Before
telling the study session a file is missing, list the run's tracked files without filters (`git ls-files runs/<run>`,
no `grep -v`): I once filtered out `solver/case*` and reported committed files as absent.
Check a study-session colour scale before using its figure: the nozzle's plastic-strain panel capped the scale at
the 98th percentile without saying so, so the brightest colour stood for everything from 1.6 to 2.7 %. Run the scale to
the true peak (label it "peak") and leave zero as plain metal, not the colour map's lightest step. When a Part 2
changes a lead study's answer, the home page's LEAD entry changes too: its number, line and quotes (the build checks
the quotes against the card). A design whose runs missed one check is drawn hollow on its chart and marked
"unverified" in the text, even when the miss is tiny.

## Editing the source safely

- Write patch scripts with the Write tool, not a Git Bash heredoc: the heredoc turns `\\n` into a real newline
  inside Python strings and the patch silently stops matching. A quoted heredoc (`<<'EOF'`) does it too; it broke
  a chart label on 2026-11-23. No heredocs for Python at all.
- Make a patch script safe to run twice. Check for the whole new text, not just the old: when the old text is a
  prefix of the new (adding entries after a line), a second run inserts them again. The build's
  one-viewer-entry-per-study assert caught that once. A line inserted twice isn't caught by anything (study 25's
  `QUESTION` line and the motor's air-gap table row both published twice): check for the new line itself, not for
  the old one being gone.

## Building and publishing

```
.venv\Scripts\python.exe site\build_v2.py
.venv\Scripts\python.exe site\export_docs.py
.venv\Scripts\python.exe site\check_viewer3d.py
```

All three must pass. Check changed pages at 360 px wide for sideways overflow.

The site has a light and a dark theme (2026-11-25): the reader's system setting, or their choice from the top
bar's toggle. A new colour goes in as a token in `site.css`'s `:root` with its light value in both light blocks
(`[data-theme="light"]` and the `prefers-color-scheme: light` one); a hard-coded colour shows up in one theme only.
The result viewer and terminal are dark stages in both themes, on purpose. Screenshot a changed page in both
(`cdp.mjs ... light` and `... dark`).

How I Work's "When the Software Broke" panel is read from the study session's `FAILURES.md` by
`extras.failures_panel()`, which asserts the by-software heading and table shape; if the ledger's layout changes,
the build stops, and the fix goes in the parser, not in copied numbers. The status chip comes from the Open
cell's wording ("under test" → fix under test; "runs with ... fix" → fixed, reruns going; "not reproduced" →
"Open: not reproduced", added 2026-11-28 for a one-off CalculiX crash; else plain "Open"). Numbers parsed
from the ledger are formatted in the parser (the heading lost its thousands comma on 2026-11-29 and the page
printed "1125"); read the rendered lede after every ledger change.
When the study session corrects a claim on its page (study 19: "every wall resolved" was never true of the step
face), search the whole site page for the same claim in your own wording too, Part 2's spec list included.
A run-level check that fails withholds every verdict in the run, a fail as much as a pass: the report marks both
"(unverified)". Show a withheld fail as `failunverified` ("Not met; run not verified", counted as not met) and a
withheld pass as `unverified`; read verification.json's run_checks yourself, since a handover table may say "passes"
plainly (study 4 part 2, 2026-11-29). The home card's one-line finding is the group answer's first sentence, so
when a part changes the conclusion, lead the answer with the new result. Verdict chips in the side card may wrap
(`.side-card .v`); check a new verdict label there at desktop width.
When the ledger's wording moves on, read the rendered chip: a bare "Open" for a row whose cause is found and fixed
undersells it, so add a rule. The study session commits in the
same clone: add and commit only your own paths, in one command, and never leave files staged. That includes
deletions: `git rm` stages at once, and on 2026-11-25 the old enclosure chart's deletion went out in the study
session's next commit (b5b2ddc) while the site was still building. Delete a file with plain `rm` and let the
commit's `git add site docs` pick the deletion up.

Work on a feature branch goes in a git worktree (a second folder), never a branch switch in this clone: a switch
would move the study session onto the branch and its commits with it. The "Showcase" redesign was built that way
in `../engineering-agent-lab-ui` on `ui-redesign` and became `main` on 2026-11-25 (fast-forward, pushed), so site
work now goes on `main` again; keep the worktree for the next feature branch, run its scripts with this clone's
`.venv`. Design mock-ups are filled from `build_v2.py`'s own data by `site/proposals/build_proposals.py`, so a
mock-up never shows a number the site doesn't.

While a feature branch is open, a study lands on `main` first (the live site's source) and is then merged into the
branch and rebuilt there; the built pages in `docs/` conflict on every merge, so take either side and rebuild. Build
only after the resolved files are staged: while a file is still unmerged, `git ls-files` lists it three times, and
the method page's line and file counts came out 2,000 lines and two files too high (2026-11-25). To land the branch,
merge `main` into it last, then `git merge --ff-only ui-redesign` in this clone: the study session's uncommitted
files stay as they are, and main can move between the check and the merge, so re-check right before.
