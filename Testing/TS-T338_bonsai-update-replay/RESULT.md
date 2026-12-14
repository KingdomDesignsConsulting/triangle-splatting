# TS-T338 · Bonsai stock update replay

December 14, 2026 Pacific. [Protocol](PROTOCOL.md). Stock replay from step 3,061 through 4,000, with additional checkpoint samples. Use the same 12 fixed development cameras. Keep the final split sealed. Positive PSNR is improvement. Lower detail MAE and fine-band relative error are improvements.

| Lineage | Step interval | DSCF5566 PSNR change (dB) | Detail MAE change | Fine-band relative error change | Views with PSNR decline |
|---|---|---:|---:|---:|---:|
| continuous | 3061→3098 | -0.25937 | 0.004239 | -0.002896 | 5/12 |
| continuous | 3098→3099 | 0.14153 | -0.002131 | -0.022105 | 10/12 |
| continuous | 3099→3100 | 0.12656 | -0.001839 | -0.016590 | 9/12 |
| continuous | 3100→3207 | -0.50649 | 0.005001 | 0.060880 | 7/12 |
| continuous | 3207→3315 | 0.42568 | -0.007500 | -0.042460 | 6/12 |
| continuous | 3315→3415 | -0.20162 | 0.006475 | 0.022616 | 6/12 |
| continuous | 3415→3416 | 0.12462 | -0.001696 | -0.017531 | 7/12 |
| continuous | 3416→3417 | 0.09043 | -0.001329 | -0.014048 | 7/12 |
| continuous | 3417→3475 | 0.22050 | -0.002119 | 0.033065 | 5/12 |
| continuous | 3475→3570 | -0.59004 | 0.004963 | 0.016976 | 7/12 |
| continuous | 3570→pre_4000 | 0.15177 | -0.000976 | 0.005663 | 6/12 |
| continuous | pre_4000→post_4000 | -0.00330 | 0.000200 | 0.000099 | 8/12 |

## Decision

Only the continuous lineage was measured. Both training and scoring passed shared GPU readiness with four spaced and eight immediate observations of 0%. The release of the project lock was verified. The replay completed 939 steps, made 938 Adam calls, restored all 35 tensors exactly and saved every declared checkpoint. Both runs' 255-camera training split was preserved. The replay recorded 207.7 s training wall time, 1.11 GB peak RSS and 2.61 GB peak sampled Metal driver allocation. The independent training review passed.

DSCF5566 first fell below the −0.25 dB floor somewhere between 3,061 and 3,098 in this replay, before its update at 3,099. The 3,099 and 3,416 updates improved PSNR, detail error and fine error on that view. Other development views often worsened during those two updates. The largest sampled PSNR losses for DSCF5566 came between its visits. It recovered above the floor at 3,100 and 3,475. At 4,000 the pre-prune value was −0.51564 dB relative to step 3,000. Pruning accounted for a further −0.00330 dB.

The scorer matched the sealed 3,000 and 3,061 references exactly. Later anchors exceeded 698 numerical tolerance checks, with counts of 174, 168, 178 and 178 at 3,315, 3,570, pre-prune 4,000 and post-prune 4,000. The largest PSNR difference versus the corresponding TS-T315 anchor was 0.05177 dB. Post-prune population was 123,683 versus 123,692. Preserve this run as a within-run observation. Both visits improved the measured view on this trajectory. A causal intervention and a cross-lineage conclusion remain unqualified.

The first logged loss difference occurred at step 3,064 on DSCF5736, before the first added checkpoint. The earliest differing tensor or operation remains unknown. The frozen continuous acceptance condition blocked resumed launch. TS-T310 remains on HOLD. Compare identical short stock replays through step 3,065, isolating the first numerical divergence before using another full replay to select a 4K intervention.

## Evidence

The [scoring note](SCORING-NOTE.md) was recorded before first GPU scoring. See [compact scores](score/continuous-score-01-compact.json), [training review](verify/continuous-train-01-review.json), [checkpoint drift audit](verify/continuous-train-01-drift.json) and [early loss readback](lead/early-loss.json). Independent GPU score readback SHA-256 b26c8705b17e6db08e1b9da046e1717d7984b945e52896df5c0a49e2fca5ae1b. Private evaluation SHA-256 28a721d352473671e82a8579e4b882a66c982bc651df6f2c1da5cf72e3d0b5b5.
