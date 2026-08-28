# Findings and recommendations

## Evidence-backed findings

1. **Encounter validity is the first business problem.** 154 of 200 treatments and bills (77.0%) are linked to appointments that are not completed. They contribute ₹427,149.39, or 77.5% of raw billed value. ₹142,361.63 marked as paid is tied to these non-completed encounters.
2. **Central Hospital has the clearest operational gap.** It carries 84 appointments (42.0% of workload), but has the lowest completion rate (17.9%) and highest branch no-show rate (31.0%).
3. **The leakage pattern differs by branch.** Westside has the highest cancellation rate (31.5%), so a single hospital-wide intervention would conceal different causes.
4. **Doctor-level exceptions are actionable but sample sizes must be shown.** D005 has the lowest completion rate (13.8%, 4/29); D004 has a 35.7% no-show rate (5/14); D007 has a 38.5% cancellation rate (5/13).
5. **Financial performance worsens after governance.** Raw collection rate is 31.5%, while the rate on strict valid encounters is 25.0% (₹31,063.27 paid on ₹124,100.46 valid billed).

## Three recommendations

1. **Add a completed-care gate before treatment and billing creation.** Permit treatment/bill creation only after a completed appointment, or require a documented override and audit reason. Reconcile the 154 historical exceptions before publishing revenue KPIs.
2. **Run branch-specific appointment recovery.** At Central, test confirmations/reminders and capture reason codes for no-shows; at Westside, capture cancellation timing and reason. Track weekly rates with minimum-volume context rather than ranking percentages alone.
3. **Create a governed revenue layer.** Publish valid billed, valid paid, valid outstanding and valid collection rate as primary metrics. Keep raw totals only as reconciliation metrics, with an exception queue owned jointly by operations and finance.

