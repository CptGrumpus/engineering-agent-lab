# run-case: the supported models

Part of the run-case skill ([../SKILL.md](../SKILL.md)). Every model the harness registers, with its study, tool
and source (`tests/test_skill_harness.py` checks that this table and `harness/registry.py` agree: add a row with
every new model), then how the harness finds each tool.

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

## How the harness finds each tool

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
