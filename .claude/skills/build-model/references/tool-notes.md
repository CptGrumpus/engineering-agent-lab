# Tool notes

Traps found while building the studies in this repo, by tool.

Split by tool on 2026-11-29: read only the file for the tool in use. Add a new trap to the matching file, under
its tool's heading; a new tool gets its own file and a row here. Git history before 2026-11-29 has the single file.

| File | What's in it |
|---|---|
| [tools/calculix.md](tools/calculix.md) | solvers, modal, NLGEOM statics and dynamics, buckling, axisymmetric, plane stress, beams, heat transfer, nodal stresses, the FreeCAD route |
| [tools/calculix-contact.md](tools/calculix-contact.md) | surface-to-surface penalty contact (roller, bolted root, end layers), hyperelastic self-contact (O-ring) |
| [tools/openfoam.md](tools/openfoam.md) | openfoam.org v14 in WSL: meshing, solvers, RANS pipe and step, passive-scalar heat transfer, buoyancy and radiation |
| [tools/coupling.md](tools/coupling.md) | partitioned OpenFOAM-CalculiX coupling (cold plate) and preCICE (study 6) |
| [tools/motor.md](tools/motor.md) | FEMM 4.2 and Pyleecan, ElmerFEM magnetostatics (study 7) |
| [tools/cad-and-python.md](tools/cad-and-python.md) | CadQuery, CAD to mesh to solver, Python model sources, OpenModelica, reading dimensions from PDFs, optimisation loops |
