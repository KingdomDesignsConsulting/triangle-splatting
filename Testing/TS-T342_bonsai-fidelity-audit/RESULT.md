# TS-T342 · Bonsai fidelity audit

December 14, 2026 Pacific. The owner returned priority to reconstruction fidelity. Read-only CPU analysis of frozen TS-T315 evaluation receipts, with 12 fixed development cameras per lineage. Both RGB archives and score receipts verified by SHA-256. The 37 final views remained sealed. Report means over cameras and take the worst PSNR change from the same matched cameras. All changes are relative to step 3,000.

| Checkpoint | Mean PSNR change | Worst camera PSNR change | Mean detail MAE reduction | Mean fine relative error reduction |
|---|---|---|---|---|
| Continuous 3,825 | +0.483 dB | −0.659 dB | 4.48% | 5.33% |
| Resumed 3,825 | +0.484 dB | −0.690 dB | 4.47% | 5.36% |
| Continuous 4,000 post-prune | +0.409 dB | −0.509 dB | 3.78% | 4.26% |
| Resumed 4,000 post-prune | +0.408 dB | −0.519 dB | 3.99% | 4.12% |

Step 3,825 had the lowest mean detail MAE and fine relative error among the saved checkpoints in both arms. Both arms miss the 5% detail target and −0.25 dB worst-camera floor at 3,825 and 4,000. The worst camera was DSCF5566 in all four rows. Step 3,825 is useful as a comparison point. It does not qualify as a replacement checkpoint. See [metrics](metrics.json).

The local comparison plate shows misplaced texture in the weave and folds of the cloth. An exploratory two-fold spatial probe on DSCF5566 fits one scalar contrast gain on alternating 52-pixel blocks and checks it on the other blocks. The image band is luma minus a Gaussian blur with sigma 1.15 pixels. At step 4,000, fitted gains were 0.262–0.302 across the two lineages. Test-relative fine residual stayed at 0.988–0.992 after applying the gain. Test cosine was 0.131–0.157. A global sharpening adjustment is a poor fit to the measured differences on this camera. This single-view result cannot identify a geometry, sampling or appearance mechanism for the scene.

Verified the existing signed luminance-edge loss on exact, displaced and contrast-reversed edges. All measured image gradients were finite on the saved 3,000, 3,825 and 4,000 frames. A provisional coefficient of 0.1 gives a weighted gradient RMS about 15% of the unweighted L1 gradient RMS on those files. This CPU probe tests numerical behavior on clamped saved RGB. Differentiable renderer and optimizer validation remain open. See [objective probe](objective-probe.json).

## Candidate for the next matched training screen

Compare the stock objective to the same objective plus 0.1 times the existing signed luminance-edge loss, with detail boost 1. Start from the same sealed state and cover the same camera order, Adam updates, population and wall budget. Apply the same loss to the complete frame for every camera. Evaluate unmodified RGB on the same 12 development views. Use fixed checkpoint steps and the established 5% detail reduction, 3% fine-band reduction and −0.25 dB worst-camera limit before widening. Keep TS-T338’s repeatability failure and TS-T310’s continuation gate. Record first the short stock repeat around the initial divergence before attributing a candidate effect. No GPU task launched in this audit.
