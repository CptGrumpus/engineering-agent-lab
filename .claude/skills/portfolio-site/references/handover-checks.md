# Checking the study session's numbers, and the status vocabulary's cases

Moved word for word from SKILL.md on 2026-11-29 (the rules are summarised there); each paragraph is the
incident behind a rule, or the detail a rule needs.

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

When the study session corrects a claim on its page (study 19: "every wall resolved" was never true of the step
face), search the whole site page for the same claim in your own wording too, Part 2's spec list included.
A run-level check that fails withholds every verdict in the run, a fail as much as a pass: the report marks both
"(unverified)". Show a withheld fail as `failunverified` ("Not met; run not verified", counted as not met) and a
withheld pass as `unverified`; read verification.json's run_checks yourself, since a handover table may say "passes"
plainly (study 4 part 2, 2026-11-29). The home card's one-line finding is the group answer's first sentence, so
when a part changes the conclusion, lead the answer with the new result. Verdict chips in the side card may wrap
(`.side-card .v`); check a new verdict label there at desktop width.
