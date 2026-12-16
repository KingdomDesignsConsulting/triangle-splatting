# Checkpoint 47 · Private capture smear intervention

December 15, 2026 Pacific. [TS-T352](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/0ad798200e07f5cfffe03139c7465902d9d20871/Testing/TS-T352_living_room_smear/RESULT.md) found broad low-contrast triangle support around smeared edges. Tests on training views found that direct deletion or uniformly steeper falloff reduced fidelity. A fresh stock step-4,000 test extended the growth window through 2,000 with the same 239-camera map. The added growth event removed many wide-support triangles. The final population was 43,334 versus 71,079 in the reference.

Both variants were evaluated with identical fixed views and the original replay matched archived metrics exactly. The candidate lost 2.181 dB on average across five walkthrough poses and 2.781 dB across the two stricter shared poses. Edge contrast and width worsened in both comparisons. The worst loss was 3.898 dB. The added growth and longer size-regularizer window are a combined recipe change.

Preserve TS-T351 as the 4,000 reference and keep step 5,000 on hold. Preserve the diagnostic candidate, raw readbacks, and private model artifacts locally. Keep the shared strict under-35% GPU rule and existing qualification decisions.
