---
name: design-review
description: Review a part or assembly the way a design review board would - the drawing and its GD&T (ASME Y14.5 / ISO GPS), manufacturability and assembly (DFM/DFA for machining, sheet metal, moulding, casting, additive), and a design FMEA with action priorities, plus the gate checklists (concept, PDR, CDR, production). Use when the user asks to check or red-line a drawing, asks about GD&T callouts or datums, asks whether a part can be made or made cheaper, asks which process to use, or is preparing a design review, an FMEA or a gate review; also on this repo's own CAD models and drawings before they are published.
---

# Design review

Three reviews, run separately or together: the drawing, manufacturability, and failure modes. Each produces a
findings table a reviewer can act on. This skill reviews; it doesn't redesign. Fixes go back through `cad-modeling`
(geometry) or `frame-requirements` (requirements), and any analysis a finding calls for through `quick-calcs` or
`build-model`.

Adapted from CMU BaratiLab's drawing-gdt-review, dfm-review and design-review-package skills (MIT; see
`THIRD_PARTY_NOTICES.md`). Their rule-of-thumb numbers are typical values, not a supplier's capability: confirm
the ones a verdict rests on with the supplier.

## Before any review

- **Write down the part's function in two or three lines:** what it does, which features mate with what, and which
  loads and seals matter. Every later judgement depends on it. Ask only if the drawings, BOM and requirements don't
  say.
- **Collect what a real review would have:** the drawing or STEP file, the BOM, the requirements, the intended
  process and the annual volume. Only information a real job would have (CLAUDE.md). List what is missing rather than
  guessing it.
- **Measure, don't eyeball.** From a STEP file, take wall thicknesses, hole sizes and depths, internal radii and
  setup directions with CadQuery (`cad-modeling`). From a drawing, render each sheet at 200 dpi or more and read the
  title block, the notes and each view. Say what could not be measured.

## 1. Drawing and GD&T

1. Identify the standard (ASME Y14.5-2018 or ISO 1101 / ISO 8015) and the projection (first or third angle).
2. Run [references/drawing-checklist.md](references/drawing-checklist.md) section by section: title block and
   notes, views, dimensioning, GD&T, inspection.
3. Record each finding as `Location (sheet / view / zone) | Issue | Severity | Fix`. Severity:
   - **Critical:** the part can't be made or inspected as drawn, or the drawing contradicts itself.
   - **Major:** ambiguous, so a supplier could make a conforming part that doesn't work.
   - **Minor:** a deviation from the standard or house style.
   - **Suggestion:** cheaper or clearer.
4. Check tolerances against the process (section 2's table) and against function. Run a stack-up with
   `quick-calcs` where a chain of dimensions sets a fit or a clearance.

## 2. Manufacturability and assembly (DFM / DFA)

1. If no process is given, pick one by volume and geometry ([references/dfm-rules.md](references/dfm-rules.md),
   last table), and say why.
2. Apply that process's rules. Each violation: `Feature | Rule | Measured | Limit | Impact | Fix`, with numbers
   ("R0.5 internal corner; R3 lets a 6 mm end mill reach").
3. Rank the top three cost drivers: setups, tight tolerances, deep pockets or small tools, secondary operations,
   tooling complexity.
4. For assemblies, count the parts and mark each as necessary or not (does it move relative to its neighbours,
   need a different material, or have to come apart for assembly or service?). Propose consolidations.
5. Every suggestion keeps the function. If one trades function away, say what it costs.

## 3. Design FMEA and the gate review

1. Build the FMEA table: `item | function | failure mode | effect | S | cause | O | current controls | D | action`.
   Rate S, O and D 1-10 on the scales in [references/dfmea.md](references/dfmea.md).
2. Rank by action priority, not by RPN alone. Every High row needs an action, an owner and a date, or the reason
   it is accepted.
3. A design control that is an analysis counts only when the analysis is verified. In this repo that means a
   study's verification PASS. An unverified model is "unproven analysis" on the detection scale.
4. For a gate review (concept, PDR, CDR, production readiness), mark each checklist item in
   [references/dfmea.md](references/dfmea.md) Ready, Gap or N/A, with its evidence.

## Output

A findings table sorted by severity or priority, then a short summary: counts by severity, the top three fixes,
and the decision being asked for. A red-line is the page image with numbered balloons that match the table rows.
Mark every generated FMEA rating or requirement as a draft for the team to confirm. The ratings are judgements,
and the people who own the product make them.
