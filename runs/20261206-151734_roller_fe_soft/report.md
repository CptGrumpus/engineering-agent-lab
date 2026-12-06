# Engineering review report: roller_fe_soft

- **Run:** `20261206-151734_roller_fe_soft`
- **Generated:** 2026-12-06T21:52:30+00:00
- **Case file SHA-256:** `0fe3089e9086094092f83ec565932ac9d4d123fccf4fac7e5664f19c3997124b`
- **Environment:** Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, cadquery 2.8.0; Windows-11-10.0.26100-SP0
- **Tools:** gmsh 4.15.0; CalculiX This is Version 2.22
- **Code version:** git `aa6206bdec3c3eb2509993ce705ef5a490787e2d`
- **Simulation status:** completed
- **Verification status:** PASS

## Scope

Study 10's track roller (100 mm diameter, 30 mm long [synthetic], 500 N/mm) with the chosen logarithmic crown (A = 1.793 um, z_m 30 um) on a 60 mm plate, 3D CalculiX penalty contact; roller_fe_penalty's 0.08 mm point (0.025 mm end layer, growth 1.4, three approach steps) at a softer penalty, 3 x E / h, to test whether 10 x E / h is soft enough.

**Assumptions**

- Linear elastic steel (E 210 GPa, nu 0.3), frictionless penalty contact (linear pressure-overclosure), 3 x E / h; study 10 used 50 E / h, roller_fe_penalty swept 10 / 50 / 250.
- Quarter model: symmetric about the plane through the roller's axis and about its mid-length; the plate 60 mm wide, 50 mm deep, 120 mm long (study 10's section).
- The crown applied as a micron drop of the roller's nodes (each slice shifted), capped at 60 um; between layer planes the surface is straight (8-node bricks); end layer 0.025 mm growing 1.4 x per layer to 1.0 mm.
- The results interpolated linearly in load between the two steps that bracket 500 N/mm.

## Requirements

| ID | Requirement | Metric | Limit |
|---|---|---|---|
| REQ-C1-3D | The peak contact pressure anywhere along the crowned roller shall not exceed 650 MPa (study 10's REQ on the peak pressure), on the 3D finite-element model. | `peak_contact_pressure_MPa` | <= 650 MPa |

## Summary across points

| Point | penalty_stiffness_factor | REQ-C1-3D | Checks |
|---|---|---|---|
| p00_penalty_stiffness_factor-3 | 3 | 631.2 MPa: **PASS** | 6/6 PASS |

## Point details

### p00_penalty_stiffness_factor-3

Parameters: roller_radius_mm = 50, roller_length_mm = 30, plate_width_mm = 60, block_half_width_mm = 60, block_depth_mm = 50, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, yield_strength_MPa = 1200, contact_element_size_mm = 0.08, far_element_size_mm = 4, refined_zone_mm = 1.6, end_layer_mm = 0.025, layer_growth = 1.4, max_layer_mm = 1, penalty_stiffness_factor = 3, line_load_N_per_mm = 500, profile = log, crown_A_um = 1.793, crown_zm_um = 30, cap_um = 60, approach_mm = 0.0155, approach_factors = [0.98, 1.0, 1.02]

Derived: hertz_long_roller = {'E_star_MPa': 115384.61538461539, 'half_width_mm': 0.5252319183236601, 'peak_pressure_MPa': 606.0368288349923, 'max_shear_MPa': 181.98262131343319, 'max_shear_depth_mm': 0.4129117977874304}, lundberg_A_um = 1.379, total_load_N = 1.5e+04

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-C1-3D | 631.2 MPa | <= 650 | 18.8 | **PASS** | [point.json](points/p00_penalty_stiffness_factor-3/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| load_bracketed (validity) | the target load lies between two completed steps (0 = yes) | 0.00e+00 | 0 | PASS |
| equilibrium | max over the steps of \|roller reaction + plate reaction\| / roller reaction | 0.00e+00 | 1e-05 | PASS |
| contact_integral | \|contact pressure integrated over the patch / roller reaction - 1\| at the target load (the nodal pressures' smearing of the contact edge) | 1.36e-02 | 0.03 | PASS |
| hertz_mid_pressure | \|peak pressure at mid-length - Hertz p0 for the local line load there\| / p0 (long-roller limit) | 2.43e-03 | 0.03 | PASS |
| end_consistency | change between the two steps bracketing the load of the largest pressure beyond 0.8 of the half-length from mid-length, relative to mid-length's (a settled end follows the load) | 2.20e-03 | 0.03 | PASS |
| elastic (validity) | max subsurface shear / shear yield (Tresca, yield / 2) | 3.20e-01 | 1 | PASS |

![p00_penalty_stiffness_factor-3 response](points/p00_penalty_stiffness_factor-3/response.png)

## Limitations

- One in-plane mesh and one end drawing: shows whether the penalty has settled at this mesh, not the mesh convergence.
- No misalignment; contact pressure and the shear below it only.
- A converged solver run that matches an analytical reference shows that the equations were solved correctly. It does not show that the equations represent real hardware.

## Engineering acceptance

Pending human review. This report does not accept or reject the design.
