# TS-T346 · Matched Bonsai 4,000-step screen

December 15, 2026 Pacific. Both Metal workers restored the same sealed continuous step-3,061 state, followed the same 939 camera draws and completed the nominal 4,000 endpoint with 938 Adam updates. The terminal update was skipped. Independent readback verified the pre-prune and post-prune checkpoints and the exact ordered survivors. Each training and scoring worker passed the strict under-35% launch checks. All 37 final views stayed sealed.

## Fidelity outcome

Both arms reached step 4,000 and passed six of eight quality checks on the 12 fixed development views relative to the sealed step-3,000 reference.

| Arm | Mean detail MAE reduction | Fine-band error reduction | Mean PSNR change | Worst PSNR change |
|---|---:|---:|---:|---:|
| Stock | 3.837% | 3.902% | +0.405 dB | −0.515 dB |
| Signed edge, weight 0.1 | 3.799% | 3.651% | +0.400 dB | −0.498 dB |
| Required | ≥5% | ≥3% | ≥−0.05 dB | ≥−0.25 dB |

DSCF5566 was the worst camera in both arms. Signed edge improved that camera by 0.017 dB relative to contemporary stock and raised mean detail MAE by 0.0335% and fine-band error by 0.258% relative to stock. The mean PSNR difference was −0.00438 dB. Both arms passed the fine-band, improved-camera count, mean PSNR, SSIM, LPIPS and worst-detail checks. See the [matched readback](score/stock-score-01-vs-edge-score-01.json).

Training-loop times were 169.60 seconds for stock and 172.82 seconds for signed edge. Peak sampled Metal driver allocation was 2.61 GB for both. The final stock and candidate populations were 123,712 and 123,711. The same prune criteria selected 176 stock-only and 175 edge-only survivors from identical starting topology. See the [prune comparison](verify/mask-intersection.json).

## Decision

Step 4,000 was executed and verified for both arms. The weight-0.1 candidate misses fidelity qualification. Preserve the stock baseline and both matched results. The DSCF5566 loss remains the binding camera failure for this screen. TS-T310 remains on hold and no 6,000-step work was dispatched.
