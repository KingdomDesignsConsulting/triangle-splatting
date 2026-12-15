# TS-T343 · Bonsai first divergence

December 14, 2026 Pacific. Two fresh stock workers restored the sealed continuous step-3,061 Bonsai checkpoint and saved every completed update through 3,065. Camera order, sampler and RNG, topology, Adam step counts and exact 35-tensor restore passed in both arms. All 37 final views stayed sealed. Both workers completed inside budget after four spaced and eight immediate GPU observations below 35%. The project lease was released.

**Repeatability MISS.** Step 3,062 already showed bitwise differences in five model parameter arrays and both moment arrays in each of the six Adam groups. The scalar losses matched exactly. The discrepancies remained within the frozen tolerance through 3,064. Its logged losses differed by one float32 rounding unit, with one matching TS-T315 and the other TS-T338.

Step 3,065 used DSCF5835. The losses matched again, but one vertex coordinate exceeded tolerance in both directions. At zero-based index [55486, 1, 2], the absolute difference was 4.38690e−5 versus an allowed 2.75505e−5. No other element breached. The coordinate itself matched through 3,064. See [paired readback](verify/attempt-01-paired.json) and [independent seal](verify/attempt-01-seal.json).

A post-selected CPU reconstruction of Adam at that coordinate reproduced both observed updates within 1.3e−7 using the saved moments and learning rates. Inverting the first-moment recurrence gives approximate gradient values of −3.74e−5 and −2.75e−5 for step 3,065. The estimate comes from saved moments. No raw forward images or gradients were captured. These differences do not identify the cause of the drift. See [Adam readback](lead/adam-readback.json).

## Signed-edge readiness

The isolated adapter passed all seven CPU saved-image comparisons. Stock paths matched bitwise and the edge candidate's image gradients matched explicit loss addition bitwise. The largest candidate scalar difference was 7.451e−9. Eleven invalid inputs were rejected. See the [adapter](lead/candidate/edge_adapter.py) and [CPU receipt](lead/candidate/screen-01.json). Saved RGB was clamped. Live renderer gradients and training fidelity remain unmeasured. The signed-edge GPU trial was withheld after the stock repeatability miss.

## Next controlled measurement

Use the same exact step-3,064 state and DSCF5835 for repeated one-step stock observations. Capture forward RGB and the actual gradient before Adam, then compare the indexed geometry coordinate and moments after the update. Use both saved 3,064 states as separately labeled controls to separate within-state variability from sensitivity to earlier path differences. Keep the earlier TS-T301 backward accumulation evidence as context. It does not establish the source of this specific divergence. Require separate registration before dispatch. Preserve the TS-T338 repeatability result and TS-T310 hold.
