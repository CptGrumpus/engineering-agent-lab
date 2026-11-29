# Engineering review report: bracket_bolted

- **Run:** `20261128-172356_bracket_bolted`
- **Generated:** 2026-11-29T00:36:12+00:00
- **Case file SHA-256:** `546611c4c0e72ddfa466f756dd5a15605d46aebfdc3c803b52129fa2d30c0e1a`
- **Environment:** Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, cadquery 2.8.0; Windows-11-10.0.26100-SP0
- **Tools:** CalculiX This is Version 2.22
- **Code version:** git `a6f3fe84b0529035ab75557ea976e3e539ec3777`
- **Simulation status:** partial
- **Verification status:** FAIL

> **Warning:** verification did not pass for every point. Requirement verdicts marked *(unverified)* are not supported by evidence and must not be used for acceptance.

## Scope

Study 4's bracket arm (150 mm free length) bolted flat on a mounting pad under a 1/4 in clamp plate with two preloaded 1/4-20 Grade 8 screws: first natural frequency with the ideal clamp, the bonded joint and the preloaded frictional contact sticking and slipping; part 1's 7 x 25 mm section and the stock 5/16 x 7/8 in flat bar, three meshes each, and a friction check.

**Assumptions**

- Linear elastic steel (E 210 GPa as part 1, nu 0.3, 7850 kg/m^3) for every part; frequencies scale with sqrt(E) (x 0.9757 at AISC's 29,000 ksi).
- Half model, symmetric about the arm's centre plane: flapwise bending and the other symmetric modes (part 1's first in-plane and torsion modes are 3.5 x and more above the first).
- The pad stands for the customer's structure: steel, 3/4 in deep, fixed on its bottom face [synthetic]; bolt holes not cut (inside the clamp).
- Bolts: axial springs at E A_t / L_b between rigid footprints (washer outer diameter on the clamp plate, the screw's diameter over the engaged thread in the pad); preload 12.68 kN each (75 % of proof).
- Penalty contact 10 E / h, Coulomb friction mu 0.2 [assumed]; modes linearised about the preloaded state, bracketed between a sticking interface (mu 5) and the slip tangent at mu 0.2 (the requirement is judged on the latter).

## Requirements

| ID | Requirement | Metric | Limit |
|---|---|---|---|
| REQ-F1 | The arm's first natural frequency, with its bolted root, shall be at least 250 Hz (25 % above the engine's 2nd order at 6000 rpm: part 1's requirement). | `first_frequency_Hz` | >= 250 Hz |
| REQ-M1 | The overhanging arm shall weigh at most 220 g (part 1's budget, applied to the 150 mm overhang as part 1 did). | `overhang_mass_g` | <= 220 g |

## Summary across points

| Point | scenario | REQ-F1 | REQ-M1 | Checks |
|---|---|---|---|---|
| p00_mm7x25_s1 | mm7x25_s1 | 248.8 Hz: **FAIL (unverified)** | 206.1 g: **PASS (unverified)** | 9/9 PASS |
| p01_mm7x25_s1.41 | mm7x25_s1.41 | 248.1 Hz: **FAIL (unverified)** | 206.1 g: **PASS (unverified)** | 9/9 PASS |
| p02_mm7x25_s2 | mm7x25_s2 | 248.7 Hz: **FAIL (unverified)** | 206.1 g: **PASS (unverified)** | 9/9 PASS |
| p03_in516x78_s1 | in516x78_s1 | - Hz: **NO RESULT** | - g: **NO RESULT** | 0/0 NOT_RUN |
| p04_in516x78_s1.41 | in516x78_s1.41 | 280.2 Hz: **PASS (unverified)** | 207.7 g: **PASS (unverified)** | 9/9 PASS |
| p05_in516x78_s2 | in516x78_s2 | 280.9 Hz: **PASS (unverified)** | 207.7 g: **PASS (unverified)** | 9/9 PASS |
| p06_mm7x25_s1_mu0.6 | mm7x25_s1_mu0.6 | 250.1 Hz: **PASS (unverified)** | 206.1 g: **PASS (unverified)** | 9/9 PASS |

## Run-level checks

Checks that use several points together (for example mesh convergence).

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| discretization_t7_w25_mu0.2_first_frequency_Hz | relative discretization uncertainty of first_frequency_Hz (t7_w25_mu0.2), oscillatory (R = -0.796): 1.25 x half-range of the 3 finest solutions | 0.0017 | 0.01 | PASS |
| discretization_t7_w25_mu0.2_first_frequency_stick_Hz | relative discretization uncertainty of first_frequency_stick_Hz (t7_w25_mu0.2), oscillatory (R = -0.854): 1.25 x half-range of the 3 finest solutions | 0.00101 | 0.01 | PASS |
| discretization_t7_w25_mu0.2_first_frequency_bonded_Hz | relative discretization uncertainty of first_frequency_bonded_Hz (t7_w25_mu0.2), monotone (R = 0.543): GCI_fine, observed order 1.76, extrapolated 251.788 | 0.00172 | 0.01 | PASS |
| mesh_convergence_t7.9375_w22.225_mu0.2 | needs >= 3 mesh levels | inf | 0 | FAIL |

A failed run-level check withholds the verdicts of all requirements at every point: they are marked *(unverified)* in the table above.

![Requirement metrics across the sweep](sweep.png)

## Point details

### p00_mm7x25_s1

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = mm7x25_s1

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 248.8 Hz | >= 250 | -1.19 | **FAIL (unverified)** | [point.json](points/p00_mm7x25_s1/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS (unverified)** | [point.json](points/p00_mm7x25_s1/point.json) |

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

![p00_mm7x25_s1 response](points/p00_mm7x25_s1/response.png)

### p01_mm7x25_s1.41

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 1.414, n_modes = 4, tip_load_N = 10, scenario = mm7x25_s1.41

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 248.1 Hz | >= 250 | -1.86 | **FAIL (unverified)** | [point.json](points/p01_mm7x25_s1.41/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS (unverified)** | [point.json](points/p01_mm7x25_s1.41/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 2.73e-04 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.57e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 7.15e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.80e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 8.44e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.96e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 1.25e-02 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p01_mm7x25_s1.41 response](points/p01_mm7x25_s1.41/response.png)

### p02_mm7x25_s2

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 2, n_modes = 4, tip_load_N = 10, scenario = mm7x25_s2

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 248.7 Hz | >= 250 | -1.32 | **FAIL (unverified)** | [point.json](points/p02_mm7x25_s2/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS (unverified)** | [point.json](points/p02_mm7x25_s2/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 5.69e-04 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.90e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 5.60e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.73e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 1.66e-09 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.73e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 5.20e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p02_mm7x25_s2 response](points/p02_mm7x25_s2/response.png)

### p03_in516x78_s1

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = in516x78_s1

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | - Hz | >= 250 | - | **NO RESULT** | [point.json](points/p03_in516x78_s1/point.json) |
| REQ-M1 | - g | <= 220 | - | **NO RESULT** | [point.json](points/p03_in516x78_s1/point.json) |

No verification checks recorded (status: NOT_RUN).

### p04_in516x78_s1.41

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 1.414, n_modes = 4, tip_load_N = 10, scenario = in516x78_s1.41

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 280.2 Hz | >= 250 | 30.2 | **PASS (unverified)** | [point.json](points/p04_in516x78_s1.41/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS (unverified)** | [point.json](points/p04_in516x78_s1.41/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.54e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.44e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 6.33e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.60e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 2.16e-08 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.31e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 4.90e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p04_in516x78_s1.41 response](points/p04_in516x78_s1.41/response.png)

### p05_in516x78_s2

Parameters: free_length_mm = 150, width_mm = 22.23, thickness_mm = 7.938, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.2, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 2, n_modes = 4, tip_load_N = 10, scenario = in516x78_s2

Derived: overhang_mass_g = 207.7, beam_clamped_Hz = 294.1

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 280.9 Hz | >= 250 | 30.9 | **PASS (unverified)** | [point.json](points/p05_in516x78_s2/point.json) |
| REQ-M1 | 207.7 g | <= 220 | 12.3 | **PASS (unverified)** | [point.json](points/p05_in516x78_s2/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| ideal_against_beam | \|3D ideal clamp / Timoshenko clamped - 1 - plate effect\| (part 1: the 3D clamped arm 0.9 % stiffer than the beam) | 1.83e-03 | 0.006 | PASS |
| order (validity) | ideal >= bonded >= stick >= slip first frequency (0 = yes) | 0.00e+00 | 0 | PASS |
| preload | \|clamp force per bolt / target - 1\|, stick and slip solves | 2.87e-03 | 0.05 | PASS |
| spring_beam_stick | \|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1\| | 5.25e-03 | 0.01 | PASS |
| spring_beam_bonded | the same for the bonded joint | 5.53e-04 | 0.01 | PASS |
| reciprocity_ideal | \|C_w,M / C_theta,F - 1\| of the ideal clamp's tip flexibility (Maxwell, exact for the linear model: checks the tip measurement) | 8.40e-09 | 0.05 | PASS |
| reciprocity_stick | the same for the stick joint (a symmetric tangent gives 0; the slip tangent is unsymmetric, its value is reported) | 4.65e-03 | 0.05 | PASS |
| no_slip_in_stick (validity) | share of the closed contact points at the friction limit in the stick solve | 3.41e-03 | 0.02 | PASS |
| contact_closed (validity) | share of the contact points open at the end of the preload (slip solve) | 0.00e+00 | 0.05 | PASS |

![p05_in516x78_s2 response](points/p05_in516x78_s2/response.png)

### p06_mm7x25_s1_mu0.6

Parameters: free_length_mm = 150, width_mm = 25, thickness_mm = 7, bolt_edge_mm = 12.7, bolt_pitch_mm = 19.05, clamp_thickness_mm = 6.35, pad_depth_mm = 19.05, pad_width_mm = 44.45, pad_behind_mm = 9.525, bolt_diameter_mm = 6.35, bolt_stress_area_mm2 = 20.52, washer_od_mm = 12.7, washer_thickness_mm = 1.6, thread_pitch_mm = 1.27, screw_length_mm = 25.4, preload_N = 1.268e+04, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, density_t_per_mm3 = 7.85e-09, friction_coefficient = 0.6, stick_friction_coefficient = 5, penalty_factor = 10, initial_overlap_mm = 0.0001, mesh_scale = 1, n_modes = 4, tip_load_N = 10, scenario = mm7x25_s1_mu0.6

Derived: overhang_mass_g = 206.1, beam_clamped_Hz = 259.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-F1 | 250.1 Hz | >= 250 | 0.136 | **PASS (unverified)** | [point.json](points/p06_mm7x25_s1_mu0.6/point.json) |
| REQ-M1 | 206.1 g | <= 220 | 13.9 | **PASS (unverified)** | [point.json](points/p06_mm7x25_s1_mu0.6/point.json) |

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

![p06_mm7x25_s1_mu0.6 response](points/p06_mm7x25_s1_mu0.6/response.png)

## Limitations

- No attached component at the tip (as part 1); no damping; the contact's microslip under vibration is not modelled (stick or slip as the preloaded state left it).
- The customer's structure beyond the pad is rigid.
- A converged solver run that matches an analytical reference shows that the equations were solved correctly. It does not show that the equations represent real hardware.

## Engineering acceptance

Pending human review. This report does not accept or reject the design.
