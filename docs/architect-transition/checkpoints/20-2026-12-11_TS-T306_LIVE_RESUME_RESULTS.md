# TS-T306 live prune and checkpoint-resume result

December 11, 2026 Pacific · **PASS for structural integrity and exact legacy restoration**

The original renderer ran uninterrupted from step 1500 through 2061. It emitted a checkpoint immediately after the actual step-2000 prune and the Adam call. A fresh process loaded that exact sealed checkpoint and ran steps 2001–2061. Both used the unchanged nominal 3000-step schedule. Independent readback matched both terminal checkpoint digests, the exact boundary payload and both traces. [Compact result and receipt identities](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T306_live-prune-resume/pair-result-20261211.json)

| Checkpoint boundary gate | Observation |
|---|---|
| Live prune and SH schedule | 180,268 → 142,207 triangles at 2000, with SH degree 1 → 2. |
| Retained state | All six parameter groups and Adam moment tensors matched the retained rows exactly. All three live render-stat buffers reset. |
| Optimizer semantics | One Adam call at step 2000. Zero rebound parameter groups carried gradients at that call. All counters stayed at 1,998. |
| Fresh process restore | 35 tensors restored exactly, including saved model, optimizer, and device RNG evidence. Scalar and loop state, live group bindings, and saved camera queue also matched. |
| Continuation | All 61 paired camera, queue, refill, flags, topology, counter and SH records matched. Refill at step 2041 on DSCF5611 left 254 pending. Both ended with 234 pending, Adam counters at 2,059 and exact terminal RNG states. |

The new boundary retained 15 more triangles than the historical step-2000 snapshot. Both paired suffixes used the same freshly emitted state and the same keep mask. The resume did not depend on substituting historical topology.

## Floating-point trajectory findings

The first suffix loss matched exactly. The first recorded loss difference was at step 2005. The largest absolute loss difference was `5.0030648708343506e-5` at step 2059. Five of the six terminal trainable parameter groups differed. Opacity logits had the largest observed parameter difference, max absolute 0.1882036 and RMS 0.00291513. Vertex coordinates differed with max absolute 0.0444425 and RMS 0.00053325. The largest Adam first-moment discrepancy was 0.0001973963 in the vertex group. The image-size statistic differed by up to 819 pixels. These measurements make the terminal loss difference alone insufficient to characterize the trajectory.

This pair qualifies the live structural event, legacy exact restore and deterministic replay fields within the measured scope. Repeat-original controls and development-camera comparisons remain needed to assess whether terminal drift is attributable to restart or within-backend nondeterminism, and whether it matters to reconstruction. Atomic generation publication, the 4K-horizon experiment, and final-view quality remain separate scopes.

## Execution receipts

The continuous gate used spaced 8/10/7/9% and immediate 6/11/8/10/16/0/14/14%. The resumed gate used spaced 7/9/11/9% and immediate 6/17/12/8/18/9/10/0%. No owned job remained running. The repo stores compact digest-bound evidence. Raw model bytes and traces remain in the physical checkout.

[Prospective protocol and run command](19-2026-12-11_TS-T306_LIVE_RESUME_PLAN.md)
