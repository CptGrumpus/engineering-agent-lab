# Patch scripts, building, themes, the failures panel, the shared clone and feature branches

Moved word for word from SKILL.md on 2026-11-29 (the rules are summarised there); each paragraph is the
incident behind a rule, or the detail a rule needs.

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
