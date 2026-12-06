# Drawing review checklist

From CMU BaratiLab's drawing-gdt-review skill (MIT), lightly edited. Run it section by section; record each miss
as a finding with its location.

## Title block and notes
- [ ] Part number, revision, title, material (with specification and condition), finish or coating, scale, units,
      projection symbol
- [ ] General tolerance note (e.g. ISO 2768-mK) or a block-tolerance table
- [ ] Standard note (ASME Y14.5-2018 or ISO 8015)
- [ ] Edge-break, deburr and default surface-finish (Ra) notes
- [ ] Heat treatment or hardness, with the test location where it matters
- [ ] Revision table matches the revision letter

## Views
- [ ] Enough views to define every feature without ambiguity, and none redundant
- [ ] Hidden lines only where they clarify
- [ ] Section views labelled; cutting-plane arrows point the right way
- [ ] Detail views labelled, with their scale

## Dimensioning
- [ ] Every feature fully defined in size and location
- [ ] No double dimensioning, unless marked as reference (in parentheses)
- [ ] No chained dimensions where a stack-up matters: dimension from the datums
- [ ] Dimensions on the view where the feature shows its true shape
- [ ] Turned parts: diameters on the longitudinal view; radii called out correctly
- [ ] Hole callouts complete: diameter, depth, thread (M6x1-6H), counterbore or countersink, quantity (4x)
- [ ] Units consistent; decimal places follow the convention (inch: places imply tolerance; metric under ASME: no
      trailing zeros)

## GD&T
- [ ] Datum features chosen by function (how the part locates in its assembly), on real, stable surfaces or
      features of size
- [ ] Datum precedence (A|B|C) follows the assembly order; a planar primary datum takes three degrees of freedom
- [ ] Feature control frames valid: symbol | tolerance (with a diameter sign for a cylindrical zone) | modifiers |
      datums
- [ ] Basic (boxed) dimensions locate every positioned or profiled feature; a +/- dimension on a positioned feature
      is a Critical finding
- [ ] Modifiers (M, L, F, P) only where valid: MMC and LMC on features of size only, never on a plane
- [ ] Hierarchy holds: form within orientation within location within size; a flatness or straightness on a feature
      of size is tighter than its size tolerance (Rule 1), or it does nothing
- [ ] Profile without datums controls form only: check whether location was meant
- [ ] No concentricity or symmetry under Y14.5-2018 (removed): position, profile or runout instead
- [ ] Composite and multiple single-segment frames read as intended

## Manufacture and inspection
- [ ] Tolerances the intended process can hold (`dfm-rules.md`)
- [ ] Every critical dimension measurable, with a datum simulator possible
- [ ] Threads, inserts and keyways call out their standards
- [ ] Surface finish on mating and sealing surfaces
