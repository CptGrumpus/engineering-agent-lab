# Engineering review report: step3d_sidewalls_simple

- **Run:** `20261128-141346_step3d_sidewalls_simple`
- **Generated:** 2026-11-28T22:32:57+00:00
- **Case file SHA-256:** `db31915ef21b46c134ed43756c5c4d7f9c83bdd76a3d4620c0b79180d66d3a1a`
- **Environment:** Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, cadquery 2.8.0; Windows-11-10.0.26100-SP0
- **Tools:** openfoam_bashrc /opt/openfoam14/etc/bashrc
- **Code version:** git `3d129a53b1d49f184e7249ae325e986607c4bcfd`
- **Simulation status:** failed
- **Verification status:** FAIL

> **Warning:** verification did not pass for every point. Requirement verdicts marked *(unverified)* are not supported by evidence and must not be used for acceptance.

## Scope

Backward-facing step (Driver and Seegmiller, ERCOFTAC 030) in 3D over half the tunnel span with the side wall as a no-slip wall, spanwise levels 1 and 1.41 (x-y mesh level 0.5): step3d_sidewalls with the 3D stage run with part 2's SIMPLE (consistent no, relaxation p 0.3, U 0.7, k / omega 0.5) to test whether its pressure-residual floor clears.

**Assumptions**

- Steady, incompressible RANS, k-omega SST (openfoam.org v14), every wall resolved (y+ under 1), the side wall included.
- Geometry from the case description: step H 12.7 mm, inlet duct 8 H, parallel top wall; half span 75.5 mm (span 151 mm), mid-span a symmetry plane; Re_H 37500.
- The side walls' boundary layers start at the same uniform inlet as the floor's and the top wall's, 1.153 m upstream of the step (not in the case description: stated, bracketed by step3d_sidewall_start).
- Inflow re-matched to the stated edge velocity at x = -4 H at mid-span (44.2 m/s); 2D stage at part 2's 41.95 m/s.

## Requirements

| ID | Requirement | Metric | Limit |
|---|---|---|---|
| REQ-S3-HIGH | Part 2's REQ-S3 (upper side): the recovery Cp(30 H) - Cp(-4 H) at mid-span at most the measured 0.1307 + 0.02. | `cp_recovery_30h` | <= 0.1507 - |
| REQ-S3-LOW | Part 2's REQ-S3 (lower side): the recovery at mid-span at least the measured 0.1307 - 0.02. | `cp_recovery_30h` | >= 0.1107 - |

## Summary across points

| Point | spanwise_level | REQ-S3-HIGH | REQ-S3-LOW | Checks |
|---|---|---|---|---|
| p00_spanwise_level-1 | 1 | - -: **NO RESULT** | - -: **NO RESULT** | 0/0 NOT_RUN |
| p01_spanwise_level-1.4142 | 1.414 | - -: **NO RESULT** | - -: **NO RESULT** | 0/0 NOT_RUN |

## Run-level checks

Checks that use several points together (for example mesh convergence).

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| refinement | needs >= 2 completed spanwise_level levels | inf | 0 | FAIL |

A failed run-level check withholds the verdicts of all requirements at every point: they are marked *(unverified)* in the table above.

## Point details

### p00_spanwise_level-1

Parameters: step_height_m = 0.0127, inlet_height_ratio = 8, reynolds_number_h = 3.75e+04, inlet_velocity_m_per_s = 40.91, inlet_velocity_2d_m_per_s = 41.95, reference_velocity_m_per_s = 44.2, upstream_length_m = 1.153, downstream_length_over_h = 50, inlet_turbulence_intensity = 0.01, inlet_viscosity_ratio = 10, mesh_level = 0.5, turbulence_model = kOmegaSST, half_span_m = 0.0755, side_wall = 1, spanwise_level = 1, side_wall_start_m = -1.153

Derived: nu_m2_per_s = 1.497e-05, cells = 5.664e+05, cells_2d = 1.77e+04, nz = 32, y1_m = 6e-06, y1z_m = 6e-06, growth_z = 1.293, dz_mid_m = 0.01709, dx_lip_m = 0.000635, side_wall_split = None

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-S3-HIGH | - - | <= 0.1507 | - | **NO RESULT** | [point.json](points/p00_spanwise_level-1/point.json) |
| REQ-S3-LOW | - - | >= 0.1107 | - | **NO RESULT** | [point.json](points/p00_spanwise_level-1/point.json) |

No verification checks recorded (status: NOT_RUN).

### p01_spanwise_level-1.4142

Parameters: step_height_m = 0.0127, inlet_height_ratio = 8, reynolds_number_h = 3.75e+04, inlet_velocity_m_per_s = 40.91, inlet_velocity_2d_m_per_s = 41.95, reference_velocity_m_per_s = 44.2, upstream_length_m = 1.153, downstream_length_over_h = 50, inlet_turbulence_intensity = 0.01, inlet_viscosity_ratio = 10, mesh_level = 0.5, turbulence_model = kOmegaSST, half_span_m = 0.0755, side_wall = 1, spanwise_level = 1.414, side_wall_start_m = -1.153

Derived: nu_m2_per_s = 1.497e-05, cells = 7.965e+05, cells_2d = 1.77e+04, nz = 45, y1_m = 6e-06, y1z_m = 4.243e-06, growth_z = 1.199, dz_mid_m = 0.01254, dx_lip_m = 0.000635, side_wall_split = None

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-S3-HIGH | - - | <= 0.1507 | - | **NO RESULT** | [point.json](points/p01_spanwise_level-1.4142/point.json) |
| REQ-S3-LOW | - - | >= 0.1107 | - | **NO RESULT** | [point.json](points/p01_spanwise_level-1.4142/point.json) |

No verification checks recorded (status: NOT_RUN).

## Limitations

- One x-y mesh level (0.5): its 2D values differ from part 2's finest by 0.0019 in recovery and 0.2 % in Xr/H (stated, from the 2D levels).
- Two spanwise levels: a change, not a formal uncertainty.
- Linear eddy-viscosity model: no secondary flow of the second kind in the corners.
- A converged solver run that matches an analytical reference shows that the equations were solved correctly. It does not show that the equations represent real hardware.

## Engineering acceptance

Pending human review. This report does not accept or reject the design.
