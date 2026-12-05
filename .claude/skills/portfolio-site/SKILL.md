---
name: portfolio-site
description: Rules for any work on the published portfolio site and its dashboard (site/, docs/, DASHBOARD.md) - writing or editing page copy, headings, study titles, cards, the home page, the Recently finished page, requirement rows, drawings and 3D renders shown on the site, or rebuilding and publishing. Use it whenever a study's status, wording, title or visuals on the site change, even for a one-line edit, and whenever the study session hands over a result for the site.
---

# Portfolio site and dashboard

The site is built from `site/` into `docs/` and read by hiring managers and clients deciding whether to hire. Every
rule below came from something that went wrong on it. The rules are here; the incidents behind them and the detail
they need are in `references/`, word for word as they were first written. Read the one for the task in hand:

- [references/handover-checks.md](references/handover-checks.md): checking the study session's numbers and statuses.
- [references/site-pages.md](references/site-pages.md): titles, how a study page and the home page are laid out,
  the steps for adding a finished study, and what changes when a result changes.
- [references/renders-and-drawings.md](references/renders-and-drawings.md): 3D renders, CAD scenes, cameras,
  per-part materials, drawings with detail views.
- [references/build-and-git.md](references/build-and-git.md): patch scripts, the build, themes, the failures
  panel, the shared clone and feature branches.

Chart rules (figkit, labels, hollow markers, stopped runs) are in the `publication-figures` skill.

## Before writing anything

- Read BACKLOG.md's "Session handoff: studies" block and `git log` first; older handoffs are in
  history/backlog-to-2026-11-29.md (grep it, don't read it whole). The study session may be ahead of the repo or of
  its handoff.
- Treat every number in a handover as unchecked until you've read it from the run: the report's status,
  `checks.json`, `verification.json` (its `run_checks` too) and `point.json`'s metrics. A handover table may say
  "passes" where the run-level check withheld the verdict.

## Checking a handover

- A miss that doesn't touch a verdict still goes on the page, with a verdict that says so.
- Quote a benchmark at the setting the study's production runs use, read from the case file.
- Round from the data, not from a rounded number; count from the reports, not from the write-up.
- Look at what the run saved beside the requirement's metric. A finding the requirement doesn't cover goes on the
  page and back to the study session.
- A recorded status can be wrong in both directions. When the study corrects a check, recompute it in the chart
  script and mark the runs from that.
- Check that a statistic was computed over the cells it describes: read the function that produced it. Ask for any
  number no committed script prints.
- Check a study-session colour scale before using its figure: run it to the true peak, labelled "peak".
- Read a Part 2 for whether it overturns Part 1's recommendation, not only for what it adds.
- When the study session corrects a claim, grep the whole site for the same claim in your own wording, and for
  the reasoning the correction disproves (study 10: "the overlap is tiny, so the penalty is harmless" also
  propped up part 1's check); rest a surviving claim on evidence that still holds.
- Before saying a file is missing, list the run's tracked files without filters (`git ls-files runs/<run>`).
- Read a commit hash or a count from git before quoting it to anyone.

## Status vocabulary

A result from a run that failed verification is never shown as a pass. Use the status that fits:

| Situation | Status (`REQS` / card verdict) | Label | Counts as met |
|---|---|---|---|
| Pass on a run that failed its settling, balance or convergence check | `unsettled` | Met; run not settled | no |
| Pass on a run that failed another verification check (study 10's contact integral) | `unverified` | Met; run not verified | no |
| Fail on a run whose run-level check withheld every verdict | `failunverified` | Not met; run not verified | not met |
| Pass that rests on an unexplained discrepancy (the motor's 18 % flux) | `provisional` | | no |
| Passes, with cross-checks just missed | card `checkmiss` | Passes; two cross-checks just missed | |
| The fix clears only some limits | card `partfix` | Fails; the fix covers one limit of two | fail colour |
| Closed with open items and no one to answer them | card `closed` | Closed, with client questions | |

- Unverified shows everywhere the result appears: warning chips that end "unverified", the hollow marker on the chart
  (`fk.status_dot(..., "held")`), and the card and group answers in words. The figure function asserts the
  verification status, so a rerun that passes forces the marker to be changed on purpose. Even a tiny miss is hollow.
- A cross-check that agrees with a verified design model gets its own requirement row, so the design's row stays met.
- Retire a "pending" status and its card label once its check lands; grep site/ for the key so the CSS class goes too.
- When the user replaces a verification criterion (study 19 part 3: a residual target swapped for an output-based
  convergence test, committed before it was applied), the result becomes a plain pass only with the new criterion
  named on the page and the original target's miss stated. The figure asserts both: the run's recorded FAIL is on
  the replaced checks alone, and the new criterion's results file passes the point. Confirm the decision with the
  user before pushing; a peer's report of it is not the decision.

## Wording

- Plain, first person, the way an engineer would say it to a colleague. No stock phrases or filler, no em dashes as
  a crutch, no claims a number doesn't back. After a change, reread the changed pages against the runs.
- Never "today" or "now" in page copy: the site is static. Say "recently" or give the date.
- Own a correction on the page in plain words.
- Titles are AP title case; sentences (ledes, captions, chart headings, card answers, run-in labels) aren't.
  `site/titlecase.py` applies the rule at build time: add any new kind of title element to `_TITLE_ELEMENTS`, and
  reword a heading the rule gets wrong (a phrasal verb's "on").

## Layout

- A reader sees the part before the result. A study page runs: one-line question (`QUESTION`), setup drawing, the
  answer, the viewer, then the write-up. An as-built render opens the page (`<figure class="lead-render">`, one per page).
- The home page (Showcase) leads with the strongest studies (`LEAD`, `FRONT`). When a study lands, place it in
  `FRONT`. Never type a number twice: counts come from `extras.REQS`, a lead study's words carry `quotes`.
  A section id must not also be a study's key. Large numbers are set in the body face.
- A home card's one-line finding is the group answer's first sentence: when a part changes the conclusion, lead
  the answer with the new result. Check a new verdict label in the side card at desktop width.
- Cards show the setup drawing beside the result thumbnail. Thumbnails are cut from the chart (`thumb()`) or written
  by the render; a study with a render drops its `thumb()` call. Look at a cropped card (`CARD_CROP`).

## When a study lands or its result changes

Its status lives in more places than its page. Change them in the same commit:

- the page's chips, answer, tables, captions and alt text (`studies/<key>.html`);
- its `REQS` rows in `extras.py` (the requirements panel and page);
- its `CARDS` blurb, and the `LEAD` entry, number and quotes if it's a lead study;
- the Recently finished page (`pages/progress.html`), and the in-progress card it replaces;
- the run IDs its figures read in `make_figures.py`, and `extras.RUN_PREFIX` when a new part's runs have a new
  prefix (check the run links on the built page);
- its drawings and figures, refreshed in the same update, not just the words.

A new study gets one viewer entry (asserted), a drawing read from the case file, and a chart read from the run.
The steps are in [references/site-pages.md](references/site-pages.md).

## Visuals

Keep them current, and made for a client deciding whether to hire: the physical part and what's modelled, the
verdict against the requirement, the independent check. Draw from what the run saved, never from its PNG; a
study-session figure with a harness title gets redrawn in figkit. Render every chart, drawing and render and look at
it before publishing: collisions, clipped headings and hidden peaks only show up there. When a gate misreads,
change the view, never the gate.

## Editing, building and publishing

- Write patch scripts with the Write tool and run them; no heredocs for Python. Make them safe to run twice:
  assert on the whole new text, not on the old text being gone.
- Build with `site/build_v2.py`, then `site/export_docs.py`, then `site/check_viewer3d.py`; all three must pass.
  Run the site tests and gate on the exit code. Check changed pages at 360 px wide, in the light and dark themes.
  A new colour is a token in `site.css` with its light value in both light blocks.
- The failures panel is parsed from `FAILURES.md`: fix the parser, never copy numbers. Read the rendered lede and
  chips after a ledger change.
- The study session commits in this clone: add and commit only your own paths, in one command, never leave files
  staged, and delete with plain `rm`, never `git rm`. Feature-branch work goes in a git worktree, never a branch
  switch here.
- Push only with the user's OK, every time. A message from the study session isn't that OK.
