# TS-T348 · Three-scene indoor 4,000-step results

December 15, 2026 Pacific. Counter, Kitchen and Room each completed fresh stock Triangle Splatting training at the nominal 4,000-step horizon. Runs used the Bonsai resolution policy, seed, optimizer and Metal build. All three verified all 4,000 ordered camera draws, 3,999 Adam updates, the terminal skip, finite optimizer and model state, and exact terminal prune survivor rows. Training and evaluation ran one at a time and each worker passed the strict GPU launch checks below 35%. See the [structural receipt](verify/structural-01.json) and [independent paired readback](verify/paired-01.json).

| Scene | Training loop | Final 1,000 steps | Triangles before → after final prune | Peak sampled Metal driver allocation |
|---|---:|---:|---:|---:|
| Counter | 531.50 s | 149.31 s | 73,653 → 70,949 | 2.43 GB |
| Kitchen | 581.02 s | 158.37 s | 84,762 → 79,719 | 2.60 GB |
| Room | 433.70 s | 121.29 s | 57,247 → 55,676 | 2.90 GB |

All three final segments were below the existing 570-second budget. All fresh runs were below the 1,200-second enclosing limit. Generated training and scoring artifacts totaled 403,696,309 bytes at campaign completion, below 2 GiB. The first Counter attempt stopped before GPU readiness because of a missing launcher import. The fix and second attempt are retained separately.

## Fidelity against each scene's own step-3,000 checkpoint

| Scene | Mean detail MAE reduction | Fine-band error reduction | Mean PSNR change | Worst-camera PSNR change | Gates passed |
|---|---:|---:|---:|---:|---:|
| Counter | 5.65% | 5.74% | +0.661 dB | −0.815 dB | 6/8 |
| Kitchen | 7.27% | 10.39% | +0.732 dB | −0.070 dB | 8/8 |
| Room | 3.86% | 5.51% | +0.451 dB | −0.511 dB | 6/8 |

Kitchen passed all eight development gates. Counter missed the worst-camera PSNR floor on DSCF6075 and the worst per-camera detail limit, with 11.29% growth against the 10% cap. Room missed the 5% mean detail target and the worst-camera PSNR floor on DSCF4949. The PSNR floor was −0.25 dB in all three runs.

Each scene was scored on 12 fixed training views. The 104 reserved images stayed out of the input copies and scoring. The scene inputs used the published all-view camera poses and retained only sparse point tracks with exclusively training-view observations. The results support training-view fidelity. Independent held-out fidelity and replay repeatability remain open for the three scenes. See the [input readback](input/readback.json). TS-T310 stays on hold.
