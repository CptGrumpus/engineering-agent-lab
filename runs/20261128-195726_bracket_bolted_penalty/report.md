# Engineering review report: bracket_bolted_penalty

- **Run:** `20261128-195726_bracket_bolted_penalty`
- **Generated:** 2026-11-29T02:48:39+00:00
- **Case file SHA-256:** `37d342a87cbbbc40b985d98342d984899c0ce090c0f3fe52ae83aa379be8bd7a`
- **Environment:** Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, cadquery 2.8.0; Windows-11-10.0.26100-SP0
- **Tools:** CalculiX This is Version 2.22
- **Code version:** git `9705c44b04508e9be41377209adab8f3d75abc14`
- **Simulation status:** partial
- **Verification status:** FAIL

> **Warning:** verification did not pass for every point. Requirement verdicts marked *(unverified)* are not supported by evidence and must not be used for acceptance.

## Scope

Study 4 part 2's bolted bracket arm with the contact's interface stiffness held at 1.4e6 N/mm^3 on three meshes (both sections), and varied alone (x 0.5, x 2) at mesh_scale 1: separates the discretisation from the penalty that bracket_bolted's 10 E / h tied to the mesh.

**Assumptions**

- Linear elastic steel (E 210 GPa as part 1, nu 0.3, 7850 kg/m^3) for every part; frequencies scale with sqrt(E) (x 0.9757 at AISC's 29,000 ksi).
- Half model, symmetric about the arm's centre plane: flapwise bending and the other symmetric modes (part 1's first in-plane and torsion modes are 3.5 x and more above the first).
- The pad stands for the customer's structure: steel, 3/4 in deep, fixed on its bottom face [synthetic]; bolt holes not cut (inside the clamp).
- Bolts: axial springs at E A_t / L_b between rigid footprints (washer outer diameter on the clamp plate, the screw's diameter over the engaged thread in the pad); preload 12.68 kN each (75 % of proof).
- Penalty contact at a fixed 1.4e6 N/mm^3 (10 E / h at mesh_scale 1), stick slope a tenth of it, Coulomb friction mu 0.2 [assumed]; modes linearised about the preloaded state, bracketed between a sticking interface (mu 5) and the slip tangent at mu 0.2 (the requirement is judged on the latter).

## Requirements

| ID | Requirement | Metric | Limit |
|---|---|---|---|
| REQ-F1 | The arm's first natural frequency, with its bolted root, shall be at least 250 Hz (25 % above the engine's 2nd order at 6000 rpm: part 1's requirement). | `first_frequency_Hz` | >= 250 Hz |
| REQ-M1 | The overhanging arm shall weigh at most 220 g (part 1's budget, applied to the 150 mm overhang as part 1 did). | `overhang_mass_g` | <= 220 g |

## Summary across points

| Point | scenario | REQ-F1 | REQ-M1 | Checks |
|---|---|---|---|---|
| p00_mm7x25_K1.4e6_s2 | mm7x25_K1.4e6_s2 | 248.3 Hz: **FAIL (unverified)** | 206.1 g: **PASS** | 9/9 PASS |
| p01_in516x78_K1.4e6_s2 | in516x78_K1.4e6_s2 | 280.3 Hz: **PASS (unverified)** | 207.7 g: **PASS** | 9/9 PASS |
| p02_mm7x25_K1.4e6_s1.41 | mm7x25_K1.4e6_s1.41 | 248 Hz: **FAIL (unverified)** | 206.1 g: **PASS** | 9/9 PASS |
| p03_in516x78_K1.4e6_s1.41 | in516x78_K1.4e6_s1.41 | 279.9 Hz: **PASS (unverified)** | 207.7 g: **PASS** | 9/9 PASS |
| p04_mm7x25_K1.4e6_s1 | mm7x25_K1.4e6_s1 | 248.8 Hz: **FAIL (unverified)** | 206.1 g: **PASS** | 9/9 PASS |
| p05_in516x78_K1.4e6_s1 | in516x78_K1.4e6_s1 | 280.1 Hz: **PASS (unverified)** | 207.7 g: **PASS** | 9/9 PASS |
| p06_mm7x25_K7e5_s1 | mm7x25_K7e5_s1 | - Hz: **NO RESULT** | - g: **NO RESULT** | 0/0 NOT_RUN |
| p07_mm7x25_K2.8e6_s1 | mm7x25_K2.8e6_s1 | 249.4 Hz: **FAIL (unverified)** | 206.1 g: **PASS** | 9/9 PASS |
| p08_in516x78_K7e5_s1 | in516x78_K7e5_s1 | 279.7 Hz: **PASS (unverified)** | 207.7 g: **PASS** | 9/9 PASS |
| p09_in516x78_K2.8e6_s1 | in516x78_K2.8e6_s1 | 280.6 Hz: **PASS (unverified)** | 207.7 g: **PASS** | 9/9 PASS |

## Run-level checks

Checks that use several points together (for example mesh convergence).

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| discretization_t7_w25_mu0.2_K1.4e+06_first_frequency_Hz | relative discretization uncertainty of first_frequency_Hz (t7_w25_mu0.2_K1.4e+06), oscillatory (R = -0.372): 1.25 x half-range of the 3 finest solutions | 0.00217 | 0.01 | PASS |
| discretization_t7_w25_mu0.2_K1.4e+06_first_frequency_stick_Hz | relative discretization uncertainty of first_frequency_stick_Hz (t7_w25_mu0.2_K1.4e+06), oscillatory (R = -0.280): 1.25 x half-range of the 3 finest solutions | 0.00152 | 0.01 | PASS |
| discretization_t7_w25_mu0.2_K1.4e+06_first_frequency_bonded_Hz | relative discretization uncertainty of first_frequency_bonded_Hz (t7_w25_mu0.2_K1.4e+06), monotone (R = 0.543): GCI_fine, observed order 1.76, extrapolated 251.788 | 0.00172 | 0.01 | PASS |
| discretization_t7.9375_w22.225_mu0.2_K1.4e+06_first_frequency_Hz | relative discretization uncertainty of first_frequency_Hz (t7.9375_w22.225_mu0.2_K1.4e+06), divergent (oscillating, growing) (R = -2.348): no estimate | inf | 0.01 | FAIL |
| discretization_t7.9375_w22.225_mu0.2_K1.4e+06_first_frequency_stick_Hz | relative discretization uncertainty of first_frequency_stick_Hz (t7.9375_w22.225_mu0.2_K1.4e+06), oscillatory (R = -0.322): 1.25 x half-range of the 3 finest solutions | 0.000345 | 0.01 | PASS |
| discretization_t7.9375_w22.225_mu0.2_K1.4e+06_first_frequency_bonded_Hz | relative discretization uncertainty of first_frequency_bonded_Hz (t7.9375_w22.225_mu0.2_K1.4e+06), monotone (R = 0.609): GCI_fine, observed order 1.43, extrapolated 283.358 | 0.00267 | 0.01 | PASS |

A failed run-level check withholds the verdicts of requirements on `first_frequency_Hz` at every point: they are marked *(unverified)* in the table above.

![Requirement metrics across the sweep](sweep.png)

## Point details

### p00_mm7x25_K1.4e6_s2

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 1.4e+06, initial_overlap_mm = 0.0001, mesh_scale = 2, n_modes = 4, tip_load_N = 10, scenario = mm7x25_K1.4e6_s2

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 248.3 Hz | >= 250 | -1.73 | **FAIL (unverified)** | [point.json](points/p00_mm7x25_K1.4e6_s2/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS** | [point.json](points/p00_mm7x25_K1.4e6_s2/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 5.69e-04 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.28e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 5.42e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.73e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 1.66e-09 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.48e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 2.22e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 9.87e-06 | 0.05 | PASS |

![p00_mm7x25_K1.4e6_s2 response](points/p00_mm7x25_K1.4e6_s2/response.png)

### p01_in516x78_K1.4e6_s2

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 1.4e+06, initial_overlap_mm = 0.0001, mesh_scale = 2, n_modes = 4, tip_load_N = 10, scenario = in516x78_K1.4e6_s2

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 280.3 Hz | >= 250 | 30.3 | **PASS (unverified)** | [point.json](points/p01_in516x78_K1.4e6_s2/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS** | [point.json](points/p01_in516x78_K1.4e6_s2/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.83e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.24e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 5.00e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.53e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 8.40e-09 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.24e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 2.47e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p01_in516x78_K1.4e6_s2 response](points/p01_in516x78_K1.4e6_s2/response.png)

### p02_mm7x25_K1.4e6_s1.41

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 1.4e+06, initial_overlap_mm = 0.0001, mesh_scale = 1.414, n_modes = 4, tip_load_N = 10, scenario = mm7x25_K1.4e6_s1.41

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 248 Hz | >= 250 | -2.05 | **FAIL (unverified)** | [point.json](points/p02_mm7x25_K1.4e6_s1.41/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS** | [point.json](points/p02_mm7x25_K1.4e6_s1.41/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 2.73e-04 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.19e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 6.97e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.80e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 8.44e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.96e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 4.59e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p02_mm7x25_K1.4e6_s1.41 response](points/p02_mm7x25_K1.4e6_s1.41/response.png)

### p03_in516x78_K1.4e6_s1.41

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 1.4e+06, initial_overlap_mm = 0.0001, mesh_scale = 1.414, n_modes = 4, tip_load_N = 10, scenario = in516x78_K1.4e6_s1.41

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 279.9 Hz | >= 250 | 29.9 | **PASS (unverified)** | [point.json](points/p03_in516x78_K1.4e6_s1.41/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS** | [point.json](points/p03_in516x78_K1.4e6_s1.41/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.54e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.05e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 6.13e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.60e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 2.16e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 5.35e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 5.90e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p03_in516x78_K1.4e6_s1.41 response](points/p03_in516x78_K1.4e6_s1.41/response.png)

### p04_mm7x25_K1.4e6_s1

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 1.4e+06, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = mm7x25_K1.4e6_s1

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 248.8 Hz | >= 250 | -1.19 | **FAIL (unverified)** | [point.json](points/p04_mm7x25_K1.4e6_s1/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS** | [point.json](points/p04_mm7x25_K1.4e6_s1/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 2.31e-04 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.14e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 6.33e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.86e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 4.27e-09 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.90e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 2.73e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p04_mm7x25_K1.4e6_s1 response](points/p04_mm7x25_K1.4e6_s1/response.png)

### p05_in516x78_K1.4e6_s1

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 1.4e+06, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = in516x78_K1.4e6_s1

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 280.1 Hz | >= 250 | 30.1 | **PASS (unverified)** | [point.json](points/p05_in516x78_K1.4e6_s1/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS** | [point.json](points/p05_in516x78_K1.4e6_s1/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.08e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.01e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 7.31e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.68e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 2.43e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 5.63e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 4.98e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p05_in516x78_K1.4e6_s1 response](points/p05_in516x78_K1.4e6_s1/response.png)

### p06_mm7x25_K7e5_s1

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 7e+05, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = mm7x25_K7e5_s1

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | - Hz | >= 250 | - | **NO RESULT** | [point.json](points/p06_mm7x25_K7e5_s1/point.json) |
| REQ-M1 | - g | <= 220 | - | **NO RESULT** | [point.json](points/p06_mm7x25_K7e5_s1/point.json) |

No verification checks recorded (status: NOT_RUN).

### p07_mm7x25_K2.8e6_s1

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 2.8e+06, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = mm7x25_K2.8e6_s1

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 249.4 Hz | >= 250 | -0.626 | **FAIL (unverified)** | [point.json](points/p07_mm7x25_K2.8e6_s1/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS** | [point.json](points/p07_mm7x25_K2.8e6_s1/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 2.31e-04 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.84e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 6.75e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.86e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 4.27e-09 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 5.06e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 5.88e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p07_mm7x25_K2.8e6_s1 response](points/p07_mm7x25_K2.8e6_s1/response.png)

### p08_in516x78_K7e5_s1

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 7e+05, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = in516x78_K7e5_s1

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 279.7 Hz | >= 250 | 29.7 | **PASS (unverified)** | [point.json](points/p08_in516x78_K7e5_s1/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS** | [point.json](points/p08_in516x78_K7e5_s1/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.08e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 1.43e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 6.69e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.68e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 2.43e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 3.31e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 6.28e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p08_in516x78_K7e5_s1 response](points/p08_in516x78_K7e5_s1/response.png)

### p09_in516x78_K2.8e6_s1

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, penalty_N_per_mm3 = 2.8e+06, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = in516x78_K2.8e6_s1

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 280.6 Hz | >= 250 | 30.6 | **PASS (unverified)** | [point.json](points/p09_in516x78_K2.8e6_s1/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS** | [point.json](points/p09_in516x78_K2.8e6_s1/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.08e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.77e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 8.01e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.68e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 2.43e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 7.33e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 9.95e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p09_in516x78_K2.8e6_s1 response](points/p09_in516x78_K2.8e6_s1/response.png)

## Limitations

- No attached component at the tip (as part 1); no damping; the contact's microslip under vibration is not modelled (stick or slip as the preloaded state left it).
- The customer's structure beyond the pad is rigid.
- The interface stiffness is a modelling choice, not a measured value: the x 0.5 and x 2 points show its effect, not its true value.
- A converged solver run that matches an analytical reference shows that the equations were solved correctly. It does not show that the equations represent real hardware.

## Engineering acceptance

Pending human review. This report does not accept or reject the design.
