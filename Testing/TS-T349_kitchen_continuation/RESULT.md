# TS-T349 · Kitchen continuation to 6,000

December 15, 2026 Pacific. Kitchen completed the nominal-6,001 stock continuation through step 6,000. The TS-T348 stock Kitchen checkpoint at step 4,000 remains the verified fidelity reference. Kitchen used the same sealed inputs, stock renderer and optimizer, seed, resolution, and 12 development views. Its 35 reserved images stayed out of training and scoring. Every launch used the shared project lock and passed the strict under-35% GPU checks.

## Continuation gates

- The fresh and resumed step-4,000 lineages passed all eight quality gates independently. The 3,000-step score repeated within the frozen comparator tolerances. The resumed lineage restored 35 tensors exactly and completed 999 updates through step 3,999. Its step-4,000 result retained 20 more triangles than the original fresh lineage. [Eligibility review](verify/eligibility.json)
- Two live arms restored the same step-3,999 state. The original horizon skipped Adam. The extended horizon called it with gradients absent in all six groups after pruning. Both retained the exact same prune mask, parameters, moments, counters, RNG, and queue. Only the two horizon fields differed. [Bridge review](bridge/bridge-review.json)
- The original qualified step-4,000 checkpoint transferred to nominal 6,001 with exact payload preservation. A fresh process restored the atomic generation from step 4,148. Both smoke workers reproduced their first refill at step 4,149 on DSCF0703, with 243 pending cameras and Adam counter 4,145. Discrete state matched and the independently compared model and Adam tensors stayed within numeric tolerance. [Smoke GO](verify/smoke-go.json)

## Training and fidelity

The main worker completed 1,851 camera draws and Adam calls after the refill. The training loop took 294.26 seconds against its 900-second limit. Peak worker RSS was 2.48 GB. Generated artifacts totaled 797,045,101 bytes at scoring completion. Exact ordered prune survivors fell from 79,719 to 76,468 at 5,000 and to 74,233 at 6,000. The stock normal loss activated at step 5,001. Both milestones have sealed pre-prune and post-prune checkpoints. [Training review](verify/quality/full-training.json)

The repeated step-4,000 reference passed comparator tolerances. These post-prune comparisons use that reference for both endpoints.

| Milestone | Mean detail error reduction | Fine-band error reduction | Mean PSNR change | Worst-view PSNR change | Fidelity checks |
|---|---:|---:|---:|---:|---:|
| 5,000 | −0.07% | 4.60% | +0.181 dB | −0.800 dB | 4/8 |
| 6,000 | 4.32% | 13.40% | +0.557 dB | −0.441 dB | 6/8 |

The worst view at both endpoints was DSCF0833. Step 5,000 missed mean detail, the eight-camera detail-improvement count, worst-view PSNR, and worst per-view detail. Step 6,000 missed the 5% mean detail target and the −0.25 dB worst-view PSNR floor. See the [scoring receipt](score/full-score-01/score-receipt.json).

Retain both new Kitchen checkpoints as experimental evidence. Keep the qualified 4,000 checkpoint as the Kitchen reference. The results cover one continuation and the fixed training views. The separate Bonsai TS-T310 hold remains in force.
