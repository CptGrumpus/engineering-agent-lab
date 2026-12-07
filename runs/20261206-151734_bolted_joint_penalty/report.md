# Engineering review report: bolted_joint_penalty

- **Run:** `20261206-151734_bolted_joint_penalty`
- **Generated:** 2026-12-07T00:17:35+00:00
- **Case file SHA-256:** `d29b222e55726344dfc6395bb9d1e567feadb989c5ab8f480c2929976b99bd84`
- **Environment:** Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, cadquery 2.8.0; Windows-11-10.0.26100-SP0
- **Tools:** CalculiX This is Version 2.22
- **Code version:** git `aa6206bdec3c3eb2509993ce705ef5a490787e2d`
- **Simulation status:** partial
- **Verification status:** FAIL

> **Warning:** verification did not pass for every point. Requirement verdicts marked *(unverified)* are not supported by evidence and must not be used for acceptance.

## Scope

Two 6 mm steel plates clamped by an M8 8.8 bolt at 15 kN, friction 0.2: CalculiX half model with penalty friction contact at 0.5 mm elements (bolted_joint_mesh_r1's finest point), the normal contact penalty swept 10 / 50 / 250 x E / h (stick slope fixed at 50), to test whether the penalty moves the contact diameter and the interface pressure's integral.

**Assumptions**

- The bolt acts through its clamp force: uniform pressure on the washer annuli (head and nut bearing areas); its shank is not modelled and must not touch the hole (checked: slip displacement below the 0.5 mm clearance).
- Coulomb friction, mu = 0.2 at the plate interface (dry machined steel): synthetic.
- Clamped region represented by circular plates of 40 mm diameter (the VDI substitute body; checked: the pressure cone fits inside).
- Embedding (settling) 9.5 um: VDI 2230 Table 5 for Rz < 10 um, axial load (thread 3, head 2.5, nut 2.5, one interface 1.5): synthetic surface finish.
- Axial load introduced at mid-thickness of the plates (load introduction factor n = 0.5): synthetic.
- Linear elastic steel, small displacement.
- Normal contact penalty 10 / 50 / 250 x E / h; the stick slope 50 x E / h throughout.

## Requirements

| ID | Requirement | Metric | Limit |
|---|---|---|---|
| REQ-J1 | After settling, the joint shall carry 2.5 kN of side load by friction before slipping (2 kN service load, safety 1.25 against slip). | `design_slip_load_N` | >= 2500 N |
| REQ-J2 | After settling, the joint shall not open under a 10 kN axial separating load. | `opening_load_N` | >= 10000 N |

## Summary across points

| Point | contact_stiffness_factor | REQ-J1 | REQ-J2 | Checks |
|---|---|---|---|---|
| p00_contact_stiffness_factor-10 | 10 | - N: **NO RESULT** | - N: **NO RESULT** | 0/0 NOT_RUN |
| p01_contact_stiffness_factor-50 | 50 | 2390 N: **FAIL (unverified)** | 1.308e+04 N: **PASS (unverified)** | 10/11 FAIL |
| p02_contact_stiffness_factor-250 | 250 | 2390 N: **FAIL (unverified)** | 1.308e+04 N: **PASS (unverified)** | 10/11 FAIL |

![Requirement metrics across the sweep](sweep.png)

## Point details

### p00_contact_stiffness_factor-10

Parameters: plate_outer_diameter_mm = 40, hole_diameter_mm = 9, washer_diameter_mm = 13, top_thickness_mm = 6, bottom_thickness_mm = 6, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, preload_N = 1.5e+04, friction_coefficient = 0.2, element_size_mm = 0.5, contact_stiffness_factor = 10, stick_slope_factor = 50, slip_displacement_mm = 0.012, slip_increments = 6, bolt_thread = M8, bolt_shank_length_mm = 8, bolt_free_thread_length_mm = 4, bolt_proof_stress_MPa = 600, embedding_um = 9.5, load_introduction_factor = 0.5

Derived: bolt_compliance_mm_per_N = 2.6e-06, plate_compliance_vdi_mm_per_N = 4.513e-07, cone_limit_diameter_mm = 19.11, slip_load_vdi_N = 3000, embedding_loss_vdi_N = 3113, load_factor_vdi = 0.07394, opening_load_vdi_N = 1.284e+04, design_slip_load_vdi_N = 2377, bolt_stress_area_mm2 = 36.61, bolt_preload_stress_MPa = 409.8, hole_clearance_mm = 0.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-J1 | - N | >= 2500 | - | **NO RESULT** | [point.json](points/p00_contact_stiffness_factor-10/point.json) |
| REQ-J2 | - N | >= 10000 | - | **NO RESULT** | [point.json](points/p00_contact_stiffness_factor-10/point.json) |

No verification checks recorded (status: NOT_RUN).

### p01_contact_stiffness_factor-50

Parameters: plate_outer_diameter_mm = 40, hole_diameter_mm = 9, washer_diameter_mm = 13, top_thickness_mm = 6, bottom_thickness_mm = 6, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, preload_N = 1.5e+04, friction_coefficient = 0.2, element_size_mm = 0.5, contact_stiffness_factor = 50, stick_slope_factor = 50, slip_displacement_mm = 0.012, slip_increments = 6, bolt_thread = M8, bolt_shank_length_mm = 8, bolt_free_thread_length_mm = 4, bolt_proof_stress_MPa = 600, embedding_um = 9.5, load_introduction_factor = 0.5

Derived: bolt_compliance_mm_per_N = 2.6e-06, plate_compliance_vdi_mm_per_N = 4.513e-07, cone_limit_diameter_mm = 19.11, slip_load_vdi_N = 3000, embedding_loss_vdi_N = 3113, load_factor_vdi = 0.07394, opening_load_vdi_N = 1.284e+04, design_slip_load_vdi_N = 2377, bolt_stress_area_mm2 = 36.61, bolt_preload_stress_MPa = 409.8, hole_clearance_mm = 0.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-J1 | 2390 N | >= 2500 | -110 | **FAIL (unverified)** | [point.json](points/p01_contact_stiffness_factor-50/point.json) |
| REQ-J2 | 1.308e+04 N | >= 10000 | 3.08e+03 | **PASS (unverified)** | [point.json](points/p01_contact_stiffness_factor-50/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| slip_rigid_limit | \|slip load extrapolated to a rigid interface (E and 100 E, linear in 1/E) - mu F_V\| / mu F_V (Coulomb: exact) | 1.10e-07 | 1e-05 | PASS |
| slip_deformable | \|slip load (FE, gross slip) - mu F_V\| / mu F_V (model form: the interface tilts by about the strain under the side load) | 1.39e-03 | 0.005 | PASS |
| gross_slip_reached | spread of the rim force over the last three increments / force (a plateau: the whole interface slides) | 4.01e-05 | 0.0001 | PASS |
| clamp_force_balance | \|z reaction at the support\| / (F_V / 2) (the clamp forces balance; none lost into a support) | 8.85e-17 | 1e-06 | PASS |
| shear_balance | \|top rim force + bottom rim force\| / rim force, last increment | 0.00e+00 | 1e-06 | PASS |
| plate_compliance_reference | \|plate compliance FE - VDI 2230 pressure cone\| / VDI (model form; the plates are about 15 % of the joint compliance) | 1.82e-01 | 0.25 | PASS |
| contact_diameter_reference | \|interface contact diameter FE - VDI cone limit D_A,Gr\| / D_A,Gr (model form) | 1.07e-01 | 0.2 | PASS |
| contact_integral | \|2 pi * integral of the interface pressure r dr (theta = 0 line, end of the preload step) / F_V - 1\| (penalty contact's nodal pressures) | 7.13e-02 | 0.03 | FAIL |
| cone_fits (validity) | VDI cone limit diameter / plate diameter (cone formula valid at or below 1) | 4.78e-01 | 1 | PASS |
| no_bolt_bearing (validity) | slip displacement / hole clearance (the bolt shank is not modelled: it must not touch the hole) | 2.40e-02 | 1 | PASS |
| bolt_within_proof (validity) | preload stress in the bolt / proof stress | 6.83e-01 | 0.9 | PASS |

![p01_contact_stiffness_factor-50 response](points/p01_contact_stiffness_factor-50/response.png)

### p02_contact_stiffness_factor-250

Parameters: plate_outer_diameter_mm = 40, hole_diameter_mm = 9, washer_diameter_mm = 13, top_thickness_mm = 6, bottom_thickness_mm = 6, youngs_modulus_MPa = 2.1e+05, poisson_ratio = 0.3, preload_N = 1.5e+04, friction_coefficient = 0.2, element_size_mm = 0.5, contact_stiffness_factor = 250, stick_slope_factor = 50, slip_displacement_mm = 0.012, slip_increments = 6, bolt_thread = M8, bolt_shank_length_mm = 8, bolt_free_thread_length_mm = 4, bolt_proof_stress_MPa = 600, embedding_um = 9.5, load_introduction_factor = 0.5

Derived: bolt_compliance_mm_per_N = 2.6e-06, plate_compliance_vdi_mm_per_N = 4.513e-07, cone_limit_diameter_mm = 19.11, slip_load_vdi_N = 3000, embedding_loss_vdi_N = 3113, load_factor_vdi = 0.07394, opening_load_vdi_N = 1.284e+04, design_slip_load_vdi_N = 2377, bolt_stress_area_mm2 = 36.61, bolt_preload_stress_MPa = 409.8, hole_clearance_mm = 0.5

| Requirement | Result | Limit | Margin | Verdict | Evidence |
|---|---|---|---|---|---|
| REQ-J1 | 2390 N | >= 2500 | -110 | **FAIL (unverified)** | [point.json](points/p02_contact_stiffness_factor-250/point.json) |
| REQ-J2 | 1.308e+04 N | >= 10000 | 3.08e+03 | **PASS (unverified)** | [point.json](points/p02_contact_stiffness_factor-250/point.json) |

| Check | Description | Value | Tolerance | Status |
|---|---|---|---|---|
| slip_rigid_limit | \|slip load extrapolated to a rigid interface (E and 100 E, linear in 1/E) - mu F_V\| / mu F_V (Coulomb: exact) | 2.60e-07 | 1e-05 | PASS |
| slip_deformable | \|slip load (FE, gross slip) - mu F_V\| / mu F_V (model form: the interface tilts by about the strain under the side load) | 1.38e-03 | 0.005 | PASS |
| gross_slip_reached | spread of the rim force over the last three increments / force (a plateau: the whole interface slides) | 4.61e-05 | 0.0001 | PASS |
| clamp_force_balance | \|z reaction at the support\| / (F_V / 2) (the clamp forces balance; none lost into a support) | 1.62e-16 | 1e-06 | PASS |
| shear_balance | \|top rim force + bottom rim force\| / rim force, last increment | 0.00e+00 | 1e-06 | PASS |
| plate_compliance_reference | \|plate compliance FE - VDI 2230 pressure cone\| / VDI (model form; the plates are about 15 % of the joint compliance) | 1.82e-01 | 0.25 | PASS |
| contact_diameter_reference | \|interface contact diameter FE - VDI cone limit D_A,Gr\| / D_A,Gr (model form) | 1.07e-01 | 0.2 | PASS |
| contact_integral | \|2 pi * integral of the interface pressure r dr (theta = 0 line, end of the preload step) / F_V - 1\| (penalty contact's nodal pressures) | 1.28e-01 | 0.03 | FAIL |
| cone_fits (validity) | VDI cone limit diameter / plate diameter (cone formula valid at or below 1) | 4.78e-01 | 1 | PASS |
| no_bolt_bearing (validity) | slip displacement / hole clearance (the bolt shank is not modelled: it must not touch the hole) | 2.40e-02 | 1 | PASS |
| bolt_within_proof (validity) | preload stress in the bolt / proof stress | 6.83e-01 | 0.9 | PASS |

![p02_contact_stiffness_factor-250 response](points/p02_contact_stiffness_factor-250/response.png)

## Limitations

- One mesh (0.5 mm): shows the penalty's effect at that mesh, not mesh convergence (bolted_joint_mesh_r1 has that).
- The contact integral is read from the nodal pressures on one radial line at the end of the preload step (the clamp state is axisymmetric).
- No tightening torque scatter, cyclic loading, fretting or self-loosening; no physical test data.
- A converged solver run that matches an analytical reference shows that the equations were solved correctly. It does not show that the equations represent real hardware.

## Engineering acceptance

Pending human review. This report does not accept or reject the design.
