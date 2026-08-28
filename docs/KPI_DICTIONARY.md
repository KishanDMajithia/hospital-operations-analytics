# KPI dictionary

All rates use distinct, structurally valid IDs after duplicate quarantine. “Valid encounter” means the appointment is `Completed`, patient IDs agree, appointment/treatment/bill dates agree, and treatment cost equals bill amount within ₹0.01.

| KPI | Numerator / calculation | Denominator | Exclusions / governance rule |
|---|---|---|---|
| Total appointments | Distinct appointment IDs | Not applicable | Duplicate/blank IDs and invalid patient/doctor foreign keys |
| Completed appointments | Appointments with status `Completed` | Not applicable | Same structural exclusions |
| Completion rate | Completed appointments | Total appointments with a recognised status | Unknown/null status and quarantined rows |
| No-show rate | Appointments with status `No-show` | Total appointments with a recognised status | Unknown/null status and quarantined rows |
| Cancellation rate | Appointments with status `Cancelled` | Total appointments with a recognised status | Unknown/null status and quarantined rows |
| Open/scheduled backlog | Appointments still marked `Scheduled` at dataset snapshot | Not applicable | Not a live backlog unless an extraction timestamp confirms status currency |
| Unique patients | Distinct patients with at least one valid appointment | Not applicable | Patients with no appointment; quarantined appointment rows |
| Repeat-patient rate | Patients with 2+ valid appointments | Unique patients with 1+ valid appointments | Patients with no appointments |
| Appointments per doctor | Valid appointments | Doctors included in selected scope | Use all 10 doctors for system-wide average; disclose filter context |
| Branch workload | Appointments assigned to branch doctors | Total appointments in selected scope | Missing/unmapped doctor branch |
| Total billed value (raw) | Sum of all bill amounts | Not applicable | Label as ungoverned because invalid encounters are included |
| Valid billed value | Sum of bill amount for valid encounters | Not applicable | Exclude every failed encounter-audit row |
| Paid value | Sum of amounts where payment status is `Paid` | Not applicable | For decision use, also require valid encounter |
| Collection rate | Valid paid value | Valid billed value | Exclude invalid encounters; denominator zero returns blank |
| Outstanding value | Valid billed value less valid paid value | Not applicable | Includes pending and failed valid bills; excludes invalid encounters |
| Average bill value | Valid billed value | Count of valid bills | Exclude invalid encounters and duplicate bills |
| Treatment mix | Count of valid treatments by type | Total valid treatments | Exclude invalid encounters |
| Payment failure rate | Valid failed bills | Total valid bills | Count-based; additionally show failed-value share separately |
| Orphan-record count | Sum of child rows without a matching required parent | Not applicable | Report separately by relationship; do not double-count a row in a relationship |
| Bill/cost mismatch count | Bills where absolute(amount − treatment cost) > ₹0.01 | Not applicable | Missing links are orphan exceptions, not mismatches |
| Treatments linked to non-completed appointments | Treatments whose appointment status is not `Completed` | Not applicable | None after structural validation |
| Data-quality pass rate | Encounters passing all strict validity rules | All audited appointments | A failed rule makes the encounter fail; also retain rule-level results |

## Verified whole-dataset values

| KPI | Result |
|---|---:|
| Total appointments | 200 |
| Completed appointments | 46 |
| Completion rate | 23.0% |
| No-show rate | 26.0% |
| Cancellation rate | 25.5% |
| Scheduled records | 51 |
| Unique patients with appointments | 48 |
| Repeat-patient rate | 100.0% |
| Raw billed value | ₹551,249.85 |
| Raw paid value | ₹173,424.90 |
| Raw collection rate | 31.5% |
| Raw outstanding value | ₹377,824.95 |
| Valid billed value | ₹124,100.46 |
| Valid paid value | ₹31,063.27 |
| Valid collection rate | 25.0% |
| Invalid-status treatment/bill records | 154 |
| Invalid-status billed value | ₹427,149.39 |
| Orphan records | 0 |
| Bill/cost mismatches | 0 |
| Strict encounter DQ pass rate | 23.0% |

