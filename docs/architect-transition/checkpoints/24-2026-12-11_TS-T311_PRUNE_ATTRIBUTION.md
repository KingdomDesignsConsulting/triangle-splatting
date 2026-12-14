# TS-T311 Bonsai 4K quality attribution

December 11, 2026 Pacific. The experiment was frozen on research commit [4c26717](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/4c2671741f43ffd6c682e3fd3b9f7dcc103e0612). It uses five already-saved states and twelve development cameras under the original Metal engine.

## Attempt 03 decision

**Diagnostic PASS.** The original Metal engine replayed the five pinned states across all 12 development views. The independent verifier reproduced the DSCF5566 spatial sums and found zero deviation across the sealed endpoint metrics. Both failed quality gates were already present before the 4,000-step prune. The evaluator took 42.27 seconds including its immediate readiness gate.

| Quantity | Continuous | Resumed |
|---|---:|---:|
| DSCF5566 PSNR loss already present pre-prune | 0.5013 dB | 0.5161 dB |
| Detail MAE reduction already recorded pre-prune | 4.034% | 4.352% |
| Fraction of DSCF5566 excess MSE already present pre-prune | 99.27% | 99.30% |

The largest positive pre-prune error contribution for DSCF5566 is within x260–390 and y312–416 in both lineages. Keep the stock prune fixed for the next matched continuation. TS-T310 remains on HOLD pending a verified quality improvement and the existing restart prerequisites.

The independent readback and all 12 camera values are in the host campaign worktree at `Testing/TS-T311_4k-prune-quality-attribution/attempt-03-independent.json`. The published checkpoint records the evaluation digest. [Campaign checkpoint](26-2026-12-11_TRIANGLE_SPLATTING_CAMPAIGN_CHECKPOINT.md)

## Initial readiness deferral

The shared GPU controller deferred all six readiness windows because its Splat-Apple process watch signaled activity. The corresponding device readings were 19%, 17%, 22%, 26%, 11% and 12%. The controller exited with status 75 before entering the immediate GPU gate. There was no evaluation process, image output or phase receipt. The read-only CPU preflight and independent prune witness passed.

Attempt 02 also deferred after three readiness windows flagged activity. Attempt 03 used a fresh directory and passed the frozen protocol.

[Readiness and decision receipts](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T311_4k-prune-quality-attribution/diagnostic-status.json)

## Independently verified CPU evidence

The 3,000-step baseline is a single sealed atomic generation. Both nominal-4,000-step lineages start pruning at 127,919 triangles. The stock predicate removed 4,229 continuous and 4,248 resumed triangles. Ordered survivor rows match bit for bit across the six render parameter tensors. Vertex counts and repacked offsets match, and the triangle count is the sole scalar difference. All six Adam counters are 3,996. The terminal iteration skips Adam, so a replayed pre-to-post image difference can be attributed to the prune operation, including stable repacking.

| Exclusive predicate | Continuous | Resumed |
|---|---:|---:|
| Importance only | 2,137 | 2,155 |
| Opacity only | 6 | 8 |
| Importance and opacity | 186 | 180 |
| Area only | 115 | 118 |
| Importance and area | 1,779 | 1,781 |
| Opacity and area | 0 | 0 |
| All three | 6 | 6 |

The masks share 4,077 removed row positions. The per-lineage tests establish a valid comparison across the prune boundary. Per-view contribution from those rows requires the matched renders.

## Prior 3,000-to-4,000 post-prune measurements

Mean PSNR increased by 0.4086 dB and 0.4195 dB. The mean per-camera detail MAE reductions of 3.9724% and 4.2928% fell short of 5%. DSCF5566 fell below the −0.25 dB worst-camera floor in both lineages. The other six frozen quality checks passed. DSCF5644 had the largest relative detail MAE increase.

| Development camera | Continuous Δ PSNR (dB) | Continuous Δ detail MAE (%) | Resumed Δ PSNR (dB) | Resumed Δ detail MAE (%) |
|---|---:|---:|---:|---:|
| DSCF5566.JPG | -0.50472 | +3.950 | -0.51946 | +3.943 |
| DSCF5592.JPG | +0.18523 | -7.018 | +0.19068 | -6.826 |
| DSCF5618.JPG | +0.58437 | -12.683 | +0.62659 | -13.461 |
| DSCF5644.JPG | -0.23322 | +8.026 | -0.22413 | +7.654 |
| DSCF5671.JPG | +0.54239 | -2.915 | +0.54295 | -3.325 |
| DSCF5697.JPG | +1.52657 | -16.651 | +1.51842 | -16.674 |
| DSCF5723.JPG | +0.45491 | -5.145 | +0.47935 | -5.364 |
| DSCF5750.JPG | +1.25630 | -11.705 | +1.26758 | -12.063 |
| DSCF5776.JPG | +0.00123 | +2.595 | +0.04152 | +1.951 |
| DSCF5802.JPG | -0.04505 | +3.455 | -0.02516 | +3.412 |
| DSCF5828.JPG | +0.48927 | -2.136 | +0.47337 | -1.636 |
| DSCF5856.JPG | +0.64620 | -7.443 | +0.66284 | -9.124 |

[Frozen TS-T311 protocol](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T311_4k-prune-quality-attribution/PROTOCOL.md) · [CPU witness](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T311_4k-prune-quality-attribution/cpu-prune-witness.json) · [Prior structured decision](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T310_6k-continuation-protocol/overnight-decision.json) · [Bounded public Metal plan](23-2026-12-11_BOUNDED_PUBLIC_METAL_PLAN.md)
