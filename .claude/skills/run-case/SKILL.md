---
name: run-case
description: Run an engineering simulation case from a TOML case file and capture reproducible evidence in runs/. Use when the user asks to run, execute, simulate, sweep, or rerun a case (e.g. cases/msd_step.toml), or to reproduce a previous run directory.
---

# Run a case

Executes a case file through the harness and preserves inputs, environment,
solver diagnostics, time series, and metrics. Does not judge correctness; that
is the `verify-against-reference` skill.

## Supported

| `model` in case file | Study | Tool | Source |
|---|---|---|---|
| `msd` | mass-spring-damper | SciPy `solve_ivp` | `models/msd.py` |
| `msd_modelica` | mass-spring-damper | OpenModelica 1.26.3 + MSL 4.1.0 | `models/modelica/EngLab.mo` (`EngLab.MSDStep`) |
| `quarter_car` | quarter car | SciPy `solve_ivp` (road `bump` or `iso8608`) | `models/quarter_car.py`, `excitation/road.py` |
| `quarter_car_modelica` | quarter car | OpenModelica + MSL (road `bump` only) | `EngLab.mo` (`EngLab.QuarterCarBump`) |
| `quarter_car_modelica_liftoff` | quarter car, tire that can leave the road | OpenModelica + MSL (road `bump`, `tire_model = "liftoff"`, no bump stop) | `EngLab.mo` (`EngLab.QuarterCarBumpLiftoff`) |
| `cantilever_freecad` | cantilever FEA | FreeCAD 1.1.4 (`freecadcmd`) + Gmsh + CalculiX 2.22 | `models/fea/cantilever_freecad.py` |
| `cadquery_plate` | mounting plate | CadQuery 2.8 (OpenCASCADE) | `models/cad/mounting_plate.py` |
| `cadquery_ccx_strap` | strap with a hole (CAD to FEA) | CadQuery -> STEP -> Gmsh -> CalculiX, plane stress | `models/fea/strap_hole.py` |
| `cadquery_ccx_modal` | bracket modal analysis | CadQuery -> STEP -> Gmsh (C3D10) -> CalculiX *FREQUENCY | `models/fea/bracket_modal.py` |
| `cadquery_ccx_random` | bracket random vibration (study C): base PSD, 3 sigma stress, fatigue | CadQuery -> Gmsh (C3D10) -> CalculiX *FREQUENCY (modal stresses, participation factors) + *STEADY STATE DYNAMICS check; modal superposition in Python | `models/fea/bracket_random.py`, `studies/bracket_random.py` |
| `cadquery_ccx_random_uq` | probabilistic uncertainty on study C (study H): failure probability, Sobol indices | study C's model at several thicknesses (one mesh, z scaled), a surrogate in (log damping, thickness), Monte Carlo / Sobol, FORM and importance sampling (`harness/uncertainty.py`) | `models/fea/bracket_random.py`, `studies/bracket_random_uq.py` |
| `gmsh_ccx_edge_crack` | edge-cracked plate: stress intensity, critical crack, fatigue crack growth life (study F) | Gmsh half model, 6-node triangles at the tip -> CalculiX plane strain; K(a) by energy release rate and crack opening, BS 7910 / IIW growth law | `models/fea/edge_crack.py`, `studies/edge_crack.py` |
| `gmsh_ccx_surface_crack` | semi-elliptical surface crack in the same plate: K along the front against Newman-Raju, BS 7910 two-point growth life (study 24 part 2) | Gmsh quarter model (Python API), 10-node tetrahedra sized by distance to the front -> CalculiX; energy route (three solves per shape, front average) and crack opening (fit window from 3 elements behind the front) | `models/fea/surface_crack.py`, `studies/surface_crack.py` |
| `ross_rotor` | fan rotor critical speeds and unbalance response (study G) | ROSS 3.1 in its own environment (`~/.venvs/ross`): Timoshenko shaft, rigid disc, linear bearings; Campbell diagram, API 684 unbalance | `models/rotor/fan_rotor.py`, `studies/rotor_critical.py` |
| `ccx_rotor_solid` | the fan rotor as a 3D solid (study 23 part 2): first lateral frequency at rest against ROSS on the same rotor, with an optional hub and bearing journals; ROSS's critical speed corrected by the solid's ratio | CadQuery half solid -> Gmsh C3D10 -> CalculiX *FREQUENCY (point bearings as springs on rigid end faces) plus the ROSS runner in its environment; under a minute a point | `models/fea/rotor_solid.py`, `studies/rotor_solid.py`, `models/rotor/fan_rotor.py` |
| `ccx_nozzle_limit` | the study-18 nozzle by limit load (part 2): elastic-perfectly plastic at 1.5 S, small displacement, the collapse load factor as the last converged load; optional plain_shell = 1 for the exact cylinder reference | part 1's CadQuery quarter model and Gmsh mesh -> CalculiX *PLASTIC, one step per load factor (prints survive only at completed step ends; the stop is located from the .sta file) | `models/fea/nozzle_limit.py`, `models/fea/pressure_vessel.py`, `studies/nozzle_limit.py` |
| `cadquery_ccx_strap_3d` | study 2's strap in 3D (part 2): the hole-edge stress at mid-thickness, at the face and averaged through the thickness, against study 2's plane stress | study 2's CadQuery quarter face -> Gmsh all-quad mesh extruded through the half thickness (layers graded to the face, z_layers = 0 refines them with the hole) -> C3D20 -> CalculiX | `models/fea/strap_3d.py`, `models/fea/strap_hole.py`, `studies/strap_3d.py` |
| `ccx_roller_3d` | study 10's roller in 3D (part 2): contact pressure along a finite roller with its ends, plain (edge radius) or crowned | study 10's section extruded in graded layers, the profile as a micron drop of the roller's nodes, CalculiX penalty contact, one step per approach, results interpolated to the target load | `models/fea/roller_3d.py`, `models/fea/hertz_contact.py`, `studies/roller_3d.py` |
| `ccx_bracket_bolted` | study 4's bracket arm bolted flat on a pad under a clamp plate (part 2): its first natural frequency with the real root, against part 1's ideal clamp | structured C3D8I half model; per point four CalculiX solves: the ideal clamp, the joint bonded (*TIE), the joint in preloaded frictional contact sticking (high mu) and slipping (the real mu, CalculiX's slip tangent: the lower bound) (two SPRINGA bolts between rigid bodies, force-pair preload, modes by *FREQUENCY PERTURBATION, the root's 2 x 2 compliance by two *STATIC PERTURBATION steps) | `models/fea/bracket_bolted.py`, `studies/bracket_bolted.py`, `models/cad/bracket_arm.py` |
| `ccx_oring_cover` | study 25's pump cover between its bolts (part 2): its lift at the seal line and the squeeze left at the loosest corner | CadQuery quarter cover (underside split at the load radii and washer footprints) -> Gmsh C3D10 -> CalculiX static | `models/fea/oring_cover.py`, `studies/oring_cover.py` |
| `python_duct_section` | study 11's passage cross-section with side walls (part 2): fully developed flow and heat, the broad wall's peak excess over the bulk, corrected onto study 11's 2D wall temperature | finite volumes in Python (SciPy sparse), the plate as a conducting sheet | `models/thermal/duct_section.py`, `studies/duct_section.py` |
| `python_roller_halfspace` | study 10's roller along its length (part 2): peak contact pressure with its ends and profile (square, edge radius, logarithmic crown) | half-space influence coefficients in Python, active-set contact, the profiles from models/fea/roller_3d.drop_um | `models/contact/roller_halfspace.py`, `models/fea/roller_3d.py`, `studies/roller_halfspace.py` |
| `gmsh_ccx_contact` | roller-on-plate contact | scripted Gmsh .geo (C3D8 slab, plane strain) -> CalculiX surface-to-surface contact | `models/fea/hertz_contact.py` |
| `strap_fatigue` | strap fatigue life (chained) | strap CAD-to-FEA pipeline, then Peterson K_f, SWT, Basquin fit to cited 6061-T6 data | `models/fea/strap_hole.py`, `models/fatigue/sn_6061.py` |
| `openfoam_channel` | laminar channel flow | OpenFOAM 14 in WSL (blockMesh, checkMesh, foamRun) | `models/cfd/channel_openfoam.py`, `models/cfd/run_channel.sh` |
| `openfoam_duct` | rectangular duct (3D side-wall check) | OpenFOAM 14 in WSL, periodic quarter section | `models/cfd/duct_openfoam.py`, `models/cfd/run_channel.sh` |
| `ccx_fin` | heat-sink fin, 3D steady conduction | CalculiX 2.22 (`ccx.exe` bundled with FreeCAD), structured C3D8 deck written in Python | `models/thermal/fin_ccx.py` |
| `openfoam_heated_channel` | heated coolant channel (thermal entry) | OpenFOAM 14 in WSL, flow then scalarTransport on the frozen flow | `models/cfd/heated_channel_openfoam.py`, `models/cfd/run_heated.sh` |
| `openfoam_ccx_cold_plate` | cold plate, full thermal chain | OpenFOAM coolant CFD coupled to CalculiX plate conduction (Robin-Neumann, Aitken), then CalculiX thermal stress | `models/cfd/cold_plate_openfoam.py`, `models/cfd/run_cold_plate.sh`, `models/thermal/cold_plate_ccx.py` |
| `cadquery_ccx_tapered` | tapered cantilever bracket (the optimisation loop's model) | CadQuery -> STEP -> Gmsh (C3D10) -> CalculiX static | `models/fea/tapered_bracket.py` |
| `ccx_strut` | strut buckling (eigenvalue, then imperfect and nonlinear) | CalculiX *BUCKLE, then geometrically nonlinear static, structured C3D8I deck written in Python | `models/fea/strut_ccx.py` |
| `cadquery_ccx_strap_plastic` | strap proof test beyond notch yield | strap CAD-to-FEA pipeline with CalculiX isotropic-hardening plasticity, load then unload | `models/fea/strap_hole.py`, `models/fea/strap_plastic.py` |
| `ccx_bolted_joint` | preloaded bolted joint, friction contact to slip | CalculiX surface-to-surface penalty contact with Coulomb friction, structured polar C3D8I half model | `models/fea/bolted_joint_ccx.py` |
| `cadquery_ccx_clevis` | machined clevis bracket (the 3D optimisation loop's model) | CadQuery -> STEP -> Gmsh (C3D10; optional `fillet_element_size_mm` refines the fillets) -> CalculiX static, rigid pin | `models/fea/clevis_bracket.py` |
| `ccx_flag` | Turek-Hron elastic flag, static (CSM1, CSM2) | CalculiX NLGEOM static under gravity plus *FREQUENCY, structured plane-strain C3D8I mesh clamped on the cylinder arc | `models/fea/flag_ccx.py` |
| `ccx_flag_dynamic` | Turek-Hron elastic flag, dynamic (CSM3) | CalculiX NLGEOM *DYNAMIC (ALPHA 0), plus a gravity/1000 companion run and *FREQUENCY | `models/fea/flag_ccx.py` |
| `openfoam_turek_hron` | Turek-Hron fluid stage (cylinder + rigid flag, steady) | Gmsh .geo (FreeCAD's gmsh.exe) -> gmshToFoam -> OpenFOAM 14 incompressibleFluid in WSL, forces on the body | `models/cfd/turek_hron_openfoam.py`, `models/cfd/run_turek_hron.sh` |
| `openfoam_ccx_precice_fsi` | Turek-Hron FSI (flag behind a cylinder, coupled) | OpenFOAM v2512 pimpleFoam (moving mesh, Gmsh mesh) + CalculiX (`ccx_preCICE`) through preCICE 3.4, both in WSL; needs the v2512 bashrc (`OPENFOAM_V2512_BASHRC` to override) | `models/fsi/turek_hron_fsi.py`, `models/fsi/run_turek_hron_fsi.sh` |
| `pyleecan_femm` | electric-machine electromagnetics (study 7; the 2004 Prius motor) | Pyleecan master + FEMM 4.2, run as a subprocess in Pyleecan's own environment (`PYLEECAN_PYTHON`, default `~/.venvs/pyleecan`) | `models/motor/pyleecan_em.py` |
| `pyleecan_femm_load` | electric-machine torque against current (study 7): a current-angle sweep per point, MTPA torque | same runner in its current-angle mode | `models/motor/pyleecan_em.py` |
| `pyleecan_femm_lut` | electric-machine dq look-up table (study 7, efficiency map input): one d-axis current per point, a q-axis sweep inside, dq flux linkages, torque and iron-loss coefficients (P = A f + B f^2 + C f^1.5) | same runner in its dq-grid mode | `models/motor/pyleecan_em.py` |
| `lut_efficiency` | electric-machine efficiency map (study 7) from a `motor_lut` run: lowest-loss feasible current at each speed and torque under the bus voltage and a current limit; scenarios for temperatures | numpy/scipy, no solver | `models/motor/efficiency_map.py` |
| `lumped_thermal` | electric-machine steady thermal network (study 7) from the geometry, coupled to the cold and hot `motor_lut` tables: continuous torque-speed envelope under hotspot and magnet limits, hot-corner check; CalculiX slot-pitch conduction check on three meshes | numpy + Gmsh + CalculiX (seconds per mesh) | `models/motor/thermal_network.py`, `models/motor/stator_section_ccx.py` |
| `cadquery_ccx_vessel` | pressure vessel shell with a radial nozzle (study 18): quarter model, internal pressure with closed-end thrusts, stresses linearised along classification lines at the fillet toes and through the crotch (Pm, PL, P + Q); optional `scl_toe_offset_mm` | CadQuery + Gmsh C3D10 + CalculiX | `models/fea/pressure_vessel.py` |
| `ccx_vessel_head_axi` | cylindrical shell closed by a hemispherical head (study 18, the head-to-shell junction): axisymmetric, structured mesh generated in Python, lines through the wall on element boundaries | CAX8 + CalculiX | `models/fea/vessel_head_axi.py` |
| `openfoam_step_rans` | backward-facing step, Driver and Seegmiller (study 19 part 2): 2D steady RANS, k-omega SST, walls resolved; inflow boundary layer matched at x = -4 H; two-stage run (first-order k, omega start-up, then limitedLinear) | OpenFOAM 14 (in WSL, nice 19, one core) | `models/cfd/step_openfoam.py`, `run_step.sh` |
| `openfoam_step3d_rans` | the study-19 step in 3D (part 3): part 2's 2D model extruded over half the tunnel's span, the side wall a no-slip wall (side_wall 1) or a symmetry plane (0: the exact 2D limit), optionally slip upstream of side_wall_start_m (a thinner side-wall layer); each point solves the 2D model first (inlet_velocity_2d_m_per_s, part 2's inflow) and starts the 3D model from it, layer by layer | OpenFOAM 14 in WSL, `n_procs` MPI ranks (scotch, unbound, nice 19) | `models/cfd/step3d_openfoam.py`, `run_step3d.sh`, `studies/step_flow_3d.py` |
| `openfoam_pipe_rans` | fully developed turbulent pipe flow (study 19): axisymmetric periodic wedge, RANS (k-omega SST), bulk velocity held by meanVelocityForce; low-Reynolds or wall-function wall treatment; friction factor | OpenFOAM v14 in WSL | `models/cfd/pipe_openfoam.py`, `models/cfd/run_pipe.sh` |
| `pyleecan_gmsh_ccx_rotor` | IPM rotor lamination at overspeed (study 7): half a pole in plane stress, linearized bridge stress | Pyleecan export (its own environment) + Gmsh + CalculiX | `models/motor/export_rotor_pole.py`, `models/fea/rotor_ccx.py` |
| `ccx_oring` | O-ring face seal (study 12): axisymmetric upper half of the cross-section, neo-Hookean (E from Shore A by Gent), a steel cover pressed down by half the squeeze, optional groove walls, node-to-surface penalty contact | Gmsh (Python API, CAX8R / CAX6) + CalculiX NLGEOM | `models/fea/oring_ccx.py` |
| `openfoam_cavity` | differentially heated square cavity (study 11, de Vahl Davis): 2D laminar natural convection, Boussinesq | OpenFOAM 14 in WSL | `models/cfd/cavity_openfoam.py`, `run_cavity.sh` |
| `openfoam_annulus_radiation` | grey-surface radiation between concentric cylinders (study 11): fvDOM as an fvModel, conduction-only medium (rhoConst), mid-gap conserved flux | OpenFOAM 14 in WSL | `models/cfd/annulus_radiation_openfoam.py`, `run_annulus.sh` |
| `openfoam_enclosure_cht` | sealed electronics enclosure (study 11): 2D section, conjugate heat transfer (air, board, component), fvDOM radiation, transient to a settled state | OpenFOAM 14 foamMultiRun in WSL | `models/cfd/enclosure_openfoam.py`, `run_enclosure.sh` |
| `ccx_shaft_fillet` | stepped shaft's shoulder fillet (machine-elements study): half model revolved by 180 degrees, bending (symmetry) and torsion (antisymmetry) as two linear decks on one mesh, exact beam tractions as consistent nodal forces on the loaded end, large end clamped; Kt from nodal stresses on the fillet in y = 0 | Gmsh (OCC revolve, C3D10) + CalculiX | `models/fea/shaft_fillet_ccx.py` |
| `ccx_keyed_shaft` | keyed gear seat on the part 1 shaft: keyway and fillet Kt, fatigue and overload safety (study 26 part 2) | CadQuery half shaft with a DIN 6885 end-milled keyway (STEP) -> Gmsh C3D10 -> CalculiX; a coarse global model drives three fine submodels (keyway end with fillet, far end, middle) | `models/fea/keyed_shaft.py`, `studies/keyed_shaft.py` |
| `aisc_portal_frame` | single-bay steel portal to AISC 360-22 LRFD by the Direct Analysis Method (steel frame study): H1-1 per member with Cb from the moment diagrams, shear, live deflection, service drift | Python only: the verified plane-frame solver (exact second order by stability functions, member end releases) and the AISC member checks; runs in under a second | `validation/frame2d.py`, `validation/aisc_frame.py`, `validation/aisc360.py`, `validation/aisc_shapes_subset.json`, `studies/steel_frame.py` (optional knee springs, bolt slip and the flange-plated connection's Chapter J checks: `validation/flange_plated.py`) |
| `ccx_knee` | the same portal's knee (bolted flange-plated moment connection) as a 3D solid: rotational stiffness as k L/EI for the frame's centreline model and as AISC Commentary B3.4b's Ks L/EI (study 28 part 2) | CadQuery half solid (W-shape stubs with root fillets, flange plates, shear tab, continuity plates; bonded) -> Gmsh C3D10 -> CalculiX; tip load, section rotations against beam theory; about 1-3 min a point; keep meshes under about 350 k nodes (399 k crashed CalculiX) | `models/fea/moment_connection.py`, `studies/steel_knee.py` |

A case with an `[optimization]` section runs with `python -m harness optimize <case>`
(harness/optimize.py): COBYLA proposes designs, each candidate is a point under
`points/c###` with its own evidence and checks, and a candidate that fails any check is
infeasible to the optimiser. Confirm the optimum with a separate mesh-study case.

The registry is `harness/registry.py`; each study lives in `studies/<name>.py`.

- Python 3.14 in `.venv` (numpy, scipy, matplotlib, cadquery pinned in `requirements-lock.txt`).
- For `cantilever_freecad`, the harness finds `freecadcmd` via `FREECADCMD` or the FreeCAD
  install folder. Each point runs a fresh FreeCAD session (about 4 s at 8 mm mesh, 30 s at
  2 mm). The CalculiX deck, `.dat`, and native `cantilever.FCStd` are kept in
  `points/<label>/solver/`. Nodal results are parsed from the `.frd` file by
  `harness/calculix.py`, not by FreeCAD.
- For `ccx_fin`, the harness runs `ccx` directly (found via `CCX` or the FreeCAD install
  folder); no FreeCAD session. The deck, `.dat`, `.sta`, `.frd` and log are kept in
  `points/<label>/solver/`. About 15 s per point at 0.25 mm elements. The tip-face
  temperatures are read from the `.dat` (7 digits; the `.frd` has 6). CalculiX's base
  RFL total excludes the film load lumped on the base nodes; the study adds it back.
- For `openfoam_channel`, OpenFOAM runs inside WSL. The harness finds the newest
  `/opt/openfoam*/etc/bashrc` (override with `OPENFOAM_BASHRC`; pick a distro with
  `OPENFOAM_WSL_DISTRO`). The Python writer generates the case dictionaries and
  `run_channel.sh` runs blockMesh, checkMesh, foamRun, and writeCellCentres; the
  dictionaries and logs are kept in `points/<label>/solver/`. Fields are read from
  OpenFOAM's ASCII files by `harness/openfoam.py`. Giving `supply_height_mm`,
  `supply_length_mm`, and `contraction_length_mm` adds a supply header and smooth
  contraction ahead of the channel; without them the inlet is an idealized uniform
  velocity at the channel entry (singular inlet corners). If OpenFOAM is missing, stop:
  installing it needs `sudo apt` in WSL, which only the user can do.
- `openfoam_duct` runs a fixed number of iterations (`[numerics] iterations`), not a
  residual target: its p, Uy, and Uz fields are exactly uniform or zero, so their
  normalised residuals never fall. The finest mesh of `duct_side_walls` takes about
  7 minutes. Velocity relaxation above about 0.99 diverges.
- For the Modelica models, the harness finds `omc` via `OPENMODELICAHOME` or
  `C:/Program Files/OpenModelica*/bin`. It compiles the model once per run, then runs
  the executable for each point. Model parameters are passed with `-override`; stop
  time, step size, tolerance, and solver are passed as their own flags
  (`-stopTime`, `-stepSize`, `-tolerance`, `-s`), because OpenModelica 1.26 silently
  ignores them inside `-override`. The harness rejects any output that is not on the
  requested time grid.
- If MSL is missing, omc's build log (`<run_dir>/build/omc_build.log`) will say
  `Failed to load package Modelica`. Install it with an omc script containing
  `installPackage(Modelica);`, and tell the user.

For any other model, stop and tell the user it is not supported yet. Do not
improvise a new model inside this skill.

## Inputs

A case file under `cases/` with `[case]`, `[parameters]`, optional `[sweep]` (one
`parameter` with `values`, or named `[[sweep.scenarios]]` that each set several
parameters, e.g. tolerance corners),
`[numerics]`, `[metrics]`, `[verification]`, and `[[requirements]]`. See
`cases/msd_step.toml`.

## Procedure

Run every command from the repository root.

1. **Check the environment.** Run `.venv/Scripts/python.exe --version`. If `.venv` is missing,
   recreate it with Python 3.14 and `pip install -r requirements-lock.txt`, and tell the user.
2. **Read the case file** and restate to the user, briefly: the parameters (with units), the
   sweep, the numerical settings, and the requirements. If units are missing, if a requirement
   is not measurable, or if the verification tolerances are absent, stop and ask. Tolerances
   must exist **before** the run.
3. **Run.**
   - New run: `.venv/Scripts/python.exe -m harness run cases/<case>.toml` (solves only: no verification.json or
     report.md until `harness verify <run_dir>` and `harness report <run_dir>`; for an evidence run use
     `pipeline`, as six runs on 2026-11-27 had to be verified afterwards)
   - Run + verify + report in one step: `.venv/Scripts/python.exe -m harness pipeline cases/<case>.toml`
   - Reproduce an earlier run: `.venv/Scripts/python.exe -m harness rerun runs/<run_id>`
4. **Read the output.** The last lines are `RUN_DIR <path>` (and `REPRODUCIBILITY PASS|FAIL` for
   rerun). Exit code 0 means all points completed, 1 means some failed, and 2 means bad input.
5. **Inspect `<run_dir>/manifest.json`.** Report the status per point. For any point with
   status `failed`, quote its `error` or `solver.message` and the relevant lines of `run.log`.

## Resources (the user's machine is shared)

- Before a mesh study, run the coarsest point (or a scratch prototype) and look at its peak memory and output sizes;
  scale them by the node count to the finest mesh. Study C's finest mesh wrote a 16.5 GB result file and its reader
  took 38 of 64 GB of RAM (CalculiX output requests carried into later steps); the coarse mesh's 40 MB file would have
  shown it (x 12 nodes).
- While long runs go, check free RAM and the processes now and then (`Get-Process`, `Win32_OperatingSystem`), not only
  the log: a run can be "progressing" while the machine pages.
- To stop a run of your own, stop its background task (TaskStop), not by killing processes. Then fix the cause, note
  the stopped run in the case's Results, and rerun; don't keep the partial run as evidence of anything but the stop.
- Before a transient mesh study at a fixed time step, compute or measure the Courant number on every level: it
  scales as 1/h, so the finest level runs at a different temporal resolution from the coarsest. Write the
  per-level value in the case and decide on purpose: a fixed dt (the study then mixes in temporal error, and the
  fine level carries a stability risk under PISO, `nOuterCorrectors 1`) or a fixed Courant number (dt scaled with
  h, stated). Study 6 measured max Co 1.2-1.4 on the 3.54 / 2.5 mm levels and 2.36 on 1.77 mm.
- A deforming-mesh run that dies suddenly: read the last max Courant numbers in the kept tail. A jump of several
  times per step (study 6, FSI2 at 1.77 mm: 2.2 -> 5.8 -> 17.9, then a floating point exception in GAMG) means a
  cell collapsing under the mesh motion or a local PISO instability at Courant numbers above 1; the tail alone does
  not separate them (I first called it a collapse and had to correct it: the flag had passed the same position
  before). Choose the next single change so it separates them (more outer correctors fixes only the instability; a
  stiffer mesh motion only the collapse), and keep fields near a known crash time when rerunning.
- On long runs, read the live solver log in the work dir now and then, not only the harness log: the max Courant
  number per simulated second and the coupling iterations per window, from the log's tail (FSI / CFD studies:
  `%LOCALAPPDATA%/Temp/fsi_*/case/fluid/log.pimpleFoam`). A rising trend is the warning a crash otherwise gives
  only after hours.
- Predict a case's run time as the sum over its points: a sweep's scenarios run one after another (FEMM always,
  being one at a time). Study 7's steel case predicted 45-75 min from one point's 35 min and took 105 min for three.
  Where the points are independent, set `numerics.parallel_points` (harness/run.py, 2026-11-28): the run then
  takes as long as its slowest point. Each backend's solve must work in its own temporary folder. Both 3D step
  and roller backends do; check any other before using it. To stop one point of such a run, find its solver by
  working directory (`scripts/proc_cwd.py <pid>`: the processes share name and command line) and stop only that
  PID; the harness records the point as failed and the others carry on.
- **Before offering a refined run, price it from the earlier runs' node counts and solve times, not by feel.** On
  2026-11-28 I offered study 10's "contact mesh and end layers refined together" at 6-10 h. In roller_fe_mesh the
  solve time had grown about as nodes^2.75 (54 k nodes: 0.38 h per step; 101 k: 2.1 h), so the offer would have
  taken about 40 h. Read the earlier `job.sta` too: there, step 1 took 87 Newton iterations and each later step
  10-12, so extra load steps are cheap and the finest mesh sets the time. The affordable version came from checking
  a cheaper discretisation against the exact one before the run (end layers growing 1.4 instead of 1.2: 29 % fewer
  layers, the drawn crown within 0.1 % / 0.8 %; scripts/roller_crown_layers.py). Say in the case header that the
  estimate was wrong and what changed.
- CalculiX contact solves use about one core whatever `threads` says (roller runs, 2026-11-27/28), so several
  roller points can run beside a 12-rank OpenFOAM job on the 12-core machine.
- In a coupled (preCICE) run the slower participant sets the pace: a fluid mesh study on a fixed solid mesh does not
  speed up below the solid's cost. Study 6's 3.54 mm FSI2 level took 8.75 h, as long as the 2.5 mm level (8.9 h),
  against a prediction of 3 h; the solid ran at about 90 % of a core throughout. FSI3 repeated it the next night
  (predicted 4-6 / 9-12 / 22-30 h, took 9.9 / 9.3 / 11.0 h): the time hardly depends on the fluid level at all.
  Time one coupling window per participant before predicting, and predict a mesh level's time from the slower
  participant, never by scaling with the fluid cell count.
- **Overnight runs from a session that will end (a subagent): launch them outside its process tree.** A
  background Bash task belongs to the session, and stopping it stops the WSL ranks too. Write the chain as a
  `.cmd` (one `harness pipeline` after another, appending to a log) and start it through WMI:
  `Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = 'cmd.exe /c
  "<path>.cmd"'; CurrentDirectory = '<repo>'; ProcessStartupInformation = (New-CimInstance -ClassName
  Win32_ProcessStartup -ClientOnly -Property @{ShowWindow = [uint16]0})}`. wsl and the venv work from it (tested
  2026-11-27, study 19 part 3). Note the PID and the log path in the BACKLOG handoff. Daytime runs: add
  `PriorityClass = [uint32]16384` (below normal) to the startup object, and the harness, its ccx children and their
  threads all inherit it, so the user's programs come first. WSL's MPI ranks do not (nice 19 inside the VM is not a
  Windows priority): a 12-rank OpenFOAM job saturates the machine whatever its nice value. How much of the machine
  to use is the user's call, case by case: say the CPU share and the end time when launching (2026-11-28: the step
  run was stopped after 3 h 20 min because the user needed the PC that evening; other days full use is wanted).
  A single scratch solve at below normal: PowerShell `Start-Process -PassThru -NoNewWindow
  -RedirectStandardOutput ...`, then `$p.PriorityClass = 'BelowNormal'` and `$p.WaitForExit()`. Not
  `cmd //c 'start "" /belownormal /wait /b ...'` from Git Bash: the quotes reach cmd escaped (`\"\"`) and it sits
  there without starting anything (2026-11-28, lost 2 min before a check of the process list showed no ccx).
- **Keep long solver logs thinned, not dropped.** The step backends keep files under 5 MB; a 3D foamRun log is
  about 1 KB per iteration, so the first 3D symmetry run lost its stage-2 log. `studies/step_flow_3d.py`
  `thin_log` keeps the header, every 50th iteration and the last ones.
- **Keep what would locate a residual stall.** The 3D step with side walls stalled its p residual at 17x its target
  for 10,000 iterations on both meshes (study 19 part 3, 2026-11-28), and the backend keeps no fields, so the stall
  could not be placed: only the largest spanwise velocity (8 % of U_ref behind the step lip, near the side wall)
  hinted where. For a new 3D CFD configuration, write the final fields of one point (or the residual field) so a
  stall can be located without a rerun. On the step a full rerun costs 3-4 h of all six ranks. A stall set early
  (by iteration 2,000 there) can be located by a rerun stopped soon after, with the step's opt-in stall diagnostics
  (`snapshot_start`, `snapshot_interval`, `stall_probes_m`; `cases/step3d_stall_locate.toml`): about 1 h.
- **Run every script before committing it, a subagent's too.** The step figure script went in with a line break
  inside a string literal (a syntax error) and was found only when the figure was first needed.
- **MPI OpenFOAM: one job at a time, with all the ranks allowed.** The 3D step (566 k cells) ran 0.77 s per
  iteration on 6 ranks, but two 3-rank jobs side by side ran 2.2-2.5 s each (study 19 part 3, 2026-11-27): the
  ranks compete for memory bandwidth and cache, so concurrent MPI jobs lose throughput. Chain cases instead.
  Time a few hundred iterations on the real mesh first; early iterations are slower (more GAMG cycles).
  This includes a case's own `numerics.parallel_points = 2`: step3d_face_layer (2026-11-29) ran its two 6-rank
  points side by side, with a roller point beside them, at 2.4 and 4.0 s per iteration. Alone they would have taken
  about 1.1 and 1.3 s (SIMPLEC's 0.88 and 1.09 plus 22 % more cells), so one after the other would have been faster.
- **A watcher that waits for a log line: test its pattern on the live log first.** OpenFOAM 14 prints
  `Time = 3000s` (with the s), so a wait on `^Time = 3000$` never matched, and the stop rule due at iteration 3,000
  was applied at 3,466, only because the user asked for a status (step3d_face_layer, 2026-11-29). Match
  `^Time = 3000s\?$`, and before relying on the watcher, grep the same pattern for an iteration already in the log.
- One FEMM at a time; OpenFOAM under `nice -n 19`; several single-core jobs at once are fine on this machine, but
  watch memory more than CPU.

## Artifacts

`runs/<run_id>/`: `inputs/case.toml`, `manifest.json`, `run.log`,
`points/<label>/{timeseries.csv, point.json}`; for Modelica, also `inputs/EngLab.mo` and
`build/{build.mos, omc_build.log}`. See `runs/README.md`.

Committing a run (runs/ is gitignored): `scripts/scrub_paths.py runs/<run_id>` first (solver logs print the home
path: OpenFOAM's `Case :` line, Gmsh, FreeCAD), then `git add -f` without `*.inp`, `*.dat`, `__pycache__`, and
`tests/test_privacy.py` before the commit and again before any push. A fix to a tracked file in a run folder is
`git add -u <run dir>` (a plain `git add` refuses the ignored path and may leave other files staged). A subagent's
3D step run went in unscrubbed (10 OpenFOAM logs, 2026-11-27); only the pre-push privacy test caught it.

If a point fails with `output grid mismatch`, the executable ignored the requested time
settings. Check the flags in `harness/backend_base.py` against `<exe> -help`. Do not relax
the grid check.

## Failure handling

- Never delete or overwrite a run directory, including failed ones. Failed runs are evidence.
- **A sweep must be numeric.** The harness formats sweep values as numbers for the point labels; a sweep over a text
  parameter (`bc = ["H2", "H1"]`) stops before any point runs ("Unknown format code 'g' for object of type 'str'").
  Sweep a numeric parameter that selects the case instead (study 11 part 2: the plate's conductivity, 0 and 1e9, for
  the two bounds).
- **Every failed run gets a row in `FAILURES.md` in the same session** (software and version, what happened, cause
  or "not diagnosed", status), and its lesson goes into the matching skill. `tests/test_failures_ledger.py` fails
  when a committed run with a failed point is missing; `python scripts/list_failures.py --all` lists every failed
  point, uncommitted ones too. Before diagnosing a new crash, read the ledger: the same software may have failed
  the same way before (the FSI solid's crash chain took four runs to see because each was treated alone).
- **Track the solver's effort over the run, not only its end.** A solver whose Newton iterations per step creep
  upward (CalculiX's `.sta`, column ITRS; 2 for most of the run, then 3, 4, 7, 14) is heading for a failure long
  before it fails; finished runs stay flat. Look at what all failed attempts SHARE, settings never changed
  included: the FSI attempts all kept `solid_alpha = 0`, the undamped integrator that had already broken CSM3.
  Start long dynamic or coupled solids damped (HHT alpha -0.05, the FSI model's default since 2026-11-26: no creep
  in any of six full-length damped runs, FSI2 a / b / c to 15 s and FSI3 dt_a / b / c to 8 s, 2 Newton iterations in
  all of about 750,000 solid attempts; results within 0.06 % of the undamped runs, 0.004 % at the finest step;
  build-model `references/tool-notes.md`).
- A failed point keeps the last 400 lines of every solver log the study did not copy, in
  `points/<label>/solver/failure_tails/` (`harness/run.py`, `keep_failure_tails`). Read them before
  changing anything, then change one thing per rerun. If the tail is missing (a study that deletes its own work
  dir), rerun unchanged first to capture the error: a serial solve repeats the same crash.
- Do not change the case's tolerances or requirements to make a run pass. If a change is
  justified, edit the case file, say why, and start a new run.
- If a solver fails, report it. Changing `method`, `rtol`, or `atol` is an engineering decision
  for the user to make.
- **A coupled run can die without ending.** `ccx_preCICE` (adapter 2.20.2) crashed twice on 2026-11-24 with heap
  corruption ("corrupted double-linked list") at 6.9 s and 14.0 s, while a sibling ran 15 s cleanly. It is NOT
  random: the unchanged rerun of FSI3 dt_a died again at 6.902 s, so a plain rerun repeats it (do not spend hours on
  one; cut-and-score below, or change something in the solid's setup, with the user's decision). Read the solid's
  log tail before the abort: in every case the solid's Newton residual was rising at iterations 5-7 of a window's
  first coupling iteration, and under `*DYNAMIC, DIRECT` CalculiX stops on non-convergence (its divergence check fires
  after I_0 = 4); the stop is what corrupts the heap. Tested 2026-11-25: `numerics.solid_iteration_limit = 40`
  (FSI study) carried FSI3 dt_a through its 6.902 s window (14 Newton iterations) but it died 9 ms later, where the
  COUPLING stopped converging (preCICE residual stuck at 0.4-1.4 over seven iterations; IQN-ILS with 15 reused
  windows, about 70 columns) and handed the solid a 0.27 m increment. Read `precice-*-convergence.log` for the crash
  window too: a stalled coupling residual means the next change is the acceleration (fewer reused windows, a
  stronger filter), not the solid. Raising one limit only moves the crash to the next weakest link. Then the
  acceleration from preCICE's own FSI3 tutorial (r2, 2026-11-25) died at 6.895 s, in the solid on a window's first
  coupling iteration, on an ordinary-looking load. **Stop rule:** when fixes to different parts of the numerics all
  fail within a few steps of the same physical time, with different symptoms, and the records agree to 0.1 % up to
  there, the numerics you are changing are not the cause. Look at what all the attempts share, settings never
  changed included (here first read as the coarse step; it was the undamped solid integrator, alpha 0, shared by
  every attempt: alpha -0.05 alone cured it, 2026-11-26, Newton at 2 in all 44,948 attempts, metrics within
  0.06 %), and test that one shared thing alone, or cut and score the record and state the limit. The dead solver process:
  its abort handler never exits, so the dead process holds a core and the harness waits forever. **Fixed
  2026-11-25:** the handler is Open MPI's (`opal_signal` 6,7,8,11; preCICE links Open MPI 4.1.2), which prints a
  backtrace from the corrupted heap and spins. `export OMPI_MCA_opal_signal=""` before launching a participant
  (`models/fsi/run_turek_hron_fsi.sh`) makes it exit at once (code 134) and the run fail cleanly. A crash is
  reproducible in seconds with `numerics.solid_iteration_limit = 1` and `ramp_time_s = 0` (the solid's first
  increment cannot converge): use that to test anything on the crash path, not a 4-hour run. Check long coupled
  runs by the age of their solver logs, not only the newest time directory: a log untouched for longer than a few
  write intervals while `ps` still lists both participants (or only one) means a hang. Killing a process needs the
  user's go-ahead; then rerun unchanged and record the crash in the case header. A third crash (FSI2 r1 level c,
  14.05 of 15 s) was scored instead, with the user's decision: the harness keeps a failed point's watch-point, force
  and coupling logs, and `scripts/score_truncated_fsi.py OUT.json --t-end T RUN...` applies the study's own metrics,
  point checks and run-level check to records cut at T, every level on the same window (it reproduces a finished
  run's harness metrics exactly at its full length). Ask before choosing between that and a rerun. Checked
  against full records on 2026-11-26: FSI2's three levels scored cut at 14.0 s (alpha 0, two of them crashed) and
  rerun to 15 s (alpha -0.05) gave the same classification for every quantity and GCIs within 0.04 percentage
  points, so a cut a few periods short of the end is a sound basis for a verdict when the cut window is periodic.
  The script refuses runs whose [numerics] differ, on purpose. To show that a mixed set (one level at other settings)
  would not change the verdict, call its `score()` and the study's `verify_run_level` on both sets in a labelled
  comparison and keep the output in the run (FSI3 time steps, 2026-11-26: alpha 0 against -0.05 at level b, same
  classification, GCIs within 0.02 percentage points, `p4_alpha_vs_mixed_t7999.json`). Do not loosen the refusal.
- **Check how a coupled run ends, not only how it runs.** Ending a preCICE coupling on `max-time` makes preCICE
  shorten the last window to a float remainder (8 - 7.999000000000001 = 0.000999999999999446 s); a solver that also
  clips its increment to its own step's end (CalculiX, from its accumulated step fraction) can come up about 1e-12 s
  short, preCICE then asks for a 1e-12 s sub-step and CalculiX takes dt = 0 and corrupts its heap (FSI3 dt_a alpha
  -0.05, 2026-11-26: 7,999 good windows, then SIGABRT; FSI3 dt_c's last-step crash was most likely the same). Whether
  a given end time trips it depends on round-off, so it cannot be predicted (an emulation of both clocks did not
  reproduce it). End on `max-time-windows` (an integer) and give the participant's own step a margin past the end
  (`models/fsi/turek_hron_fsi.py`), then confirm on a short coupled run that both participants exit 0. Confirmed on
  full length 2026-11-26: every rerun with this end, FSI3 dt_c included (its alpha-0 run died on the last step),
  ended normally on both sides.
- **Predict convergence per quantity, not from one ratio.** FSI3's force predictions assumed the tip's ratio per
  halving of the step (0.38) for every force: drag followed it (0.36), lift converged faster (0.27, order 1.9), so its
  GCI landed under the predicted range. Wall-time predictions made beside other runs miss when those runs end early:
  dt_c took 17 h 19 min against 18-24 h once it ran alone; state the load assumed.
- **Settling time depends on the corner, not only the model.** Study 11's emissivity-0.1 corners had a time constant
  of about 534 s against 242 s at 0.9 (radiation carried 22 % of the heat instead of 75 %), so a 2,400 s run sized from
  one prototype corner left them unsettled (0.62 K over the last tenth against 0.3). Size the run length from the
  slowest corner: a short pilot at each extreme, or about 7 time constants of the slowest.
- **A settled check on one temperature can pass in a run that has not settled.** The redesign runs (shell and bridge)
  all passed "component change over the last tenth under 0.3 K" while heat out was still 1-4 % off the input: a slow
  mode of the whole box (time constant about 1,200 s) moves the component only a few tenths of a kelvin per tenth of
  the run. Judge settling by the heat balance (computed with real face areas) as well, and when a run stops short,
  estimate the settled values (Aitken over the last three equally spaced samples) and say how far each verdict sits
  from them, rather than reporting the end values as settled. Tested 2026-11-25: Aitken over the last three 3,600 s
  writes predicted all ten 9,000 s redesign runs (seven time constants, heat balance under 0.05 %) to within 0.02 K
  on the component, air and board maximum. For a single slow first-order mode it is reliable; still confirm with a
  long run before a verdict sits within about 1 K of a limit (one did: 84.34 C against 85).

## Human judgment needed

The choice of parameters, assumptions, and acceptance tolerances. A completed run only means the
solver finished. It says nothing about whether the result is correct.
