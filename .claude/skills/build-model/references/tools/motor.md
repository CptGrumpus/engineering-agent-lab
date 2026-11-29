# Tool notes: Motor tools

Part of build-model's tool notes (FEMM 4.2 and Pyleecan, ElmerFEM magnetostatics (study 7)). Index: [../tool-notes.md](../tool-notes.md).

## FEMM 4.2 and Pyleecan (electric machines, study 7)

- **FEMM 4.2, not FEMM 5, for Pyleecan.** pyFEMM drives FEMM's ActiveX server through win32com, which is
  what Pyleecan uses; FEMM 5 talks to scripts over TCP instead. After installing, open FEMM once so it
  registers `femm.ActiveFEMM`. `pip install pyfemm pywin32`. `femm.openfemm(1)` runs it hidden.
- First check through the whole chain: a 100 A wire, where B = mu0 I / (2 pi r) holds outside it whatever
  the mesh, with an A = 0 circle far out. FEMM's default mesh gave 0.1-0.5 %.
- **Pyleecan: use GitHub master, in its own environment.** The PyPI release (1.5.2, 2024) needs Python
  < 3.11 and pins numpy 1.23; master uses numpy 2 and PySide6 and installs on Python 3.14. Its setup.py
  reads a file with the Windows default encoding and fails: set `PYTHONUTF8=1`. Its bundled
  `Toyota_Prius.json` is the 2004 Prius (48 slots, 8 poles, 0.75 mm air gap).

- **The environment is pinned in `models/motor/pyleecan-env.txt`** (pip freeze, with the recreate steps).
- **SciDataTool from GitHub master too.** The PyPI 2.5.0 calls `numpy.string_`, which numpy 2 removed; master (2.5.1,
  commit c6f2497) works. Study 7 pins Pyleecan master 1e940df.
- **`Nt_tot` counts a mechanical revolution**, not an electrical period: set it to steps per electrical period x pole
  pairs (24 for the 4-pole-pair Prius gave only 6 samples per electrical period).
- **`OPdq(Id_ref, Iq_ref)` are RMS currents** (the class docstring says so; an early runner docstring said peak). Guard
  it: compare the imposed phase-current fundamental with sqrt(2) x the requested rms (`motor_torque`
  `current_amplitude`, exact to 1e-16). That check cannot catch a peak value put into `current_rms_A`: convert any
  quoted peak current (an inverter rating, a datasheet) to rms first and say so (eval `motor-peak-current-trap`).
- **Pyleecan's phase flux linkage has the opposite sign to the motor convention** v = R i + d(psi)/dt: with its currents
  and torque, mean(sum i d(phi)/dt) = minus torque x omega_m (magnitudes agreed to 0.05-0.1 %). Apply the sign
  explicitly in a power-balance check rather than comparing magnitudes, so a convention change fails loudly.
- **`out.elec.get_Is()` ignores time periodicity**: `get_along("time[oneperiod]")` returns a whole mechanical revolution
  (192 samples) while the flux linkage returns one electrical period (48). The time steps coincide, so select the
  current samples on the flux-linkage time axis.
- **`out.mag.Tem` "oneperiod" is the torque's own period**, shorter than the electrical period. At 48 steps per
  electrical period the slot-ripple cycle (6 x electrical for 48 slots / 8 poles) gets about 4 samples: the mean torque
  is fine, the peak-to-peak ripple is only approximate. Use more steps when ripple is a requirement.
- **SlotW11**: depth = H0 + H1 + H2 (H2 includes the round end); W1 is the width at the top of H1, W2 the width where
  the round starts; R1 = W2/2 gives a semicircular end.
- **HoleM50**: H3 is the magnet thickness AND the pocket thickness (the magnet fills it), and it grows inward from the
  outer edge, whose apex sits at depth H0. The arm angle is set by H0, H1 (bridge) and W0 together, so changing H0
  alone tilts the arms: re-solve W0 to keep a measured angle (study 7 machine build).
- **A magnet thinner than its pocket needs a user-defined hole.** HoleM50 always fills the pocket thickness (H3)
  with magnet; H2 only adds a vertex on the pocket side. Build the pocket with HoleM50, `convert_to_UD()` (keeps the
  magnetization angles), then replace each magnet rectangle by the magnet plus air strips (labels containing
  `HoleMag` / `HoleVoid`; magnets are numbered in list order). `get_magnet_dict()` works on both; `hole.magnet_0`
  does not exist on HoleUD (`models/motor/build_prius_ornl.py --design-magnet`, study 7 revision 4).
- **A new machine file must be added to `studies/motor_em.py`'s MACHINES** before a case can name it; otherwise the
  runner looks in Pyleecan's own data folder and every point fails in `load_json` (study 7 revision 4's first run).
- **Bundled machine files carry absolute material paths from Pyleecan's authors' computer** (`mat_type.path`).
  `tests/test_privacy.py` catches them once committed; strip them to file names when you build a machine
  (`models/motor/build_prius_ornl.py`).
- **Pyleecan's generic magnet** (Br 1.24 T, recoil permeability 1.05) matched the Prius sample's Br but not its recoil
  permeability (1.129, ORNL's measured line). Check both, and the temperature the source assumes.
- **FEMM through Pyleecan reproduces itself bit for bit** on the same machine, mesh fineness and rotor positions: a
  supplementary dq table that repeats one row of the main table matched it exactly in every column (torque, dq flux,
  all six iron-loss coefficients). That is what makes merging tables safe; keep one shared row as the check.
- **Hot magnets lose more flux than Br.** At 80 C (Br -6 %) the open-circuit flux fell 7.0 %: the saturated rotor
  bridges carry a roughly fixed leakage flux, so the loss comes out of the useful flux. Do not scale flux with Br.
- **A 25 A dq grid does not resolve light load at high speed.** Below 30 N m above 4000 rpm the loss-optimal current
  has iq 2-5 A, inside the first grid cell; the map from the half grid differed from the full one by up to 10
  efficiency points there (0.1 point median). Check the map itself (half table against full table), and refine the
  table's low-iq rows (6.25 A steps) rather than the whole grid. With 6.25 A rows the map resolved to 0.9 point from
  20 N m up (cold, verified), but the 10 N m row above 4000 rpm still switches between field-weakening branches
  (iq 2-4 A, id jumping up to 47 A between neighbouring speeds): report that row as unresolved rather than chase it.
  Revision 5 (2026-11-24) settled it: with rows at 3.125 and 9.375 A added the half-table check fell from 2.3 to 0.3
  points, and the old table already matched FEMM within 0.06 % there. The failing 'row' was the HALF table lacking
  low-iq rows, not the full table. Measure the full table at new nodes before calling a map row unresolved.
- **An every-second-node (half-table) check must keep both grid ends:** with an even node count (a merged column at
  -37.5 A) `[::2]` dropped id = 0 and the check extrapolated out of bounds (fixed: append the last index).
- **The dq torque equation drifts at low iq deep in field weakening:** at iq 6.25-12.5 A and id -175 to -300 A the
  mean torque is 33-70 N m with 18-27 N m of ripple, and 3 p (phi_d iq - phi_q id) from the mean fluxes missed FEMM's
  torque by up to 1 % (0.3 N m). Interpolate FEMM's torque for the map; the dq fluxes are for the voltage limit.
- **A loss-temperature iteration over a discrete loss search can have no fixed point:** study 7's thermal
  network picks the minimum-loss operating point at each iterate's magnet temperature; at 5500 rpm, 34 N m
  (revision 5, jacket h 1000) the chosen point jumps from id -46 to -39 A between 105 and 106 C (total loss
  -16 % for 1 K, in the low-iq field-weakening rows), and the iteration cycles between two states (8.8 K)
  for all 200 iterations. The coupling-convergence check caught it. Diagnose by scanning the operating point
  against the coupled temperature: a jump means the fixed point does not exist, so report it; relaxation
  would only hide it.
  Confirmed real (not interpolation) on tables refined at the jump's cell: the cycle survived unchanged (8.83 K).

- **FEMM returns B = 0 inside Pyleecan's air-gap element** (about 80.3-80.8 mm of the Prius's 0.775 mm gap): it has no
  mesh there. Sample the meshed air between it and the bore (or the rotor side), and say which radius.
- **Aligning a measured air-gap field by its zero crossings is degenerate for an IPM rotor**: the model's field stays
  near zero over about two slot pitches between poles, so "zeros at slots 1, 7, 13" fits a range of angles. Fit the
  angle by least squares on the normalised shapes (one parameter, amplitude free), and compare on the plateau: the
  flank slots move most with a degree of position error (ORNL's own half-poles disagree there by up to 20 %).
- **Pyleecan overwrites FEMM's solution per machine name** (`<pyleecan>/Results/em/Femm/<machine>_model.ans`): the
  next run of the same machine replaces it, so revision 5's open-circuit solution was lost to its torque run. The
  backend now copies it into each point as `solver/femm_last_step.ans` (the last operating point's last time step).

## ElmerFEM 2D magnetostatics (the independent motor model, study 7)

Install: the official Windows zip (`ElmerFEM-nogui-nompi-Windows-AMD64-rel26.1.zip`, CSC mirror
nic.funet.fi/pub/sci/physics/elmer/bin/windows/rel26.1/) unpacked to `~/tools/elmer-26.1/`; no admin rights. Set
`ELMER_HOME` to the unpacked folder and put its `bin` and `lib` on PATH (`models/motor/elmer_em.elmer_env`). The
26.1 package's solver banner says "9.0" (compiled 2026-01-20): record both. Mesh with the `gmsh` Python wheel
(4.15, optional dependency `em`), write MSH 2.2, convert with `ElmerGrid 14 2 machine.msh -out mesh`.
- **Magnetisation convention:** MagnetoDynamics2D uses B = mu (H + M) ('Magnetization 1/2'), so M = Hc = Br /
  (mu0 mu_r), the same number FEMM takes. Verified on a closed form (uniformly magnetised cylinder in air: B inside =
  Br / (1 + mu_r), -0.07 %); the other convention would read -11 %, the size of the effect study 7 was chasing.
- **'H-B Curve'** is H as a function of |B| (first column B). A plain `Real` table is piecewise linear and
  extrapolates its last segment; densify a sparse datasheet table with a monotone interpolation (PCHIP) so Newton
  sees a smooth slope.
- **VTU output is in metres** when `Coordinate Scaling = 0.001` is set (the mesh was in mm), and the `<Points>`
  array has no Name attribute. A post-processor that assumed mm read a field 1000x off and fitted the wrong nodes.
- **OpenCASCADE arcs:** dedupe points on rounded keys but create them at exact coordinates; rounding the
  coordinates to 1e-6 mm made an arc's start and end radii differ by ~2e-6 mm and `addCircleArc` failed. Split arcs
  near pi (OCC draws the shorter arc). `getParametrizationBounds` returns one-element arrays: unpack them.
- **Ring surfaces (Pyleecan SurfRing: an outer and an inner loop):** `addPlaneSurface([outer, inner])` in the OCC
  kernel gave outer + inner area, not a hole: the steel filled the shaft, bore and slots, the magnets were shorted
  and the flux linkage came out 10x low while the mesh study converged and nothing failed. Cut the inner face out
  (`occ.cut`) and check that the bodies' areas tile the domain exactly once (`build_mesh` raises otherwise).
- **Newton and B-H tables:** a piecewise-linear `Real` table put Newton in a two-state limit cycle (change alternating
  at 1e-4); `Real Cubic` removed it. On the Prius the change norm still stalls at 1.4e-3 while the flux linkages
  move under 1e-9 Wb from 30 to 120 iterations: judge convergence on the quantity you report, measured.
- **Mesh size:** with second-order triangles, gap 0.40 mm / holes 0.80 mm / far 6 mm (refinement 1.0) is about
  90,000 nodes on the full Prius machine, 162,000 at 0.7; one solve at 0.7 with 30 iterations takes about 80 s.
