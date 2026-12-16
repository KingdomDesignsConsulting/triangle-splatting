# TS-T353 · Private indoor capture broad-splat preservation

December 16, 2026 Pacific. The second growth pass completed at 4,000 steps with the projected-size rejection disabled at step 2,000. The extended size-regularizer window, importance, opacity and area culling, ordinary splitting, and final prune followed the preregistered recipe. The run used the same 239 training cameras, pixels, seed, resolution (960 × 540), and Metal renderer as the prior experiment.

## Geometry and training

The mask audit found 61,318 triangles that would have been removed solely by projected size at the candidate’s step-2,000 state. Of those, 11,516 became split parents. The candidate had 125,303 triangles immediately after the second growth event and 79,977 after the terminal prune, compared with 77,624 and 43,334 in the prior second-growth run with stock culling. The single-growth stock reference finished with 71,079 triangles. The step-2,000 mask comparison applies to the candidate’s exact state. The preceding runs can reach different states, so the population counts alone do not establish a deterministic training effect.

Training verified all 4,000 steps, the camera sequence, 3,999 Adam calls, the nominal-horizon terminal skip, and the exact pruned checkpoint. The training loop took 534.22 seconds, including 144.12 seconds for the final 1,000 steps.

## Same-view comparison against the single-growth stock reference

Both models used identical frozen projection, pixels, and scoring inputs on the five accepted walkthrough poses and the two stricter shared poses. The stock rerender reproduced the archived image-quality metrics exactly. Excess width below is measured on edges with valid width measurements in both models.

| View set | Mean PSNR change | Worst PSNR change | Retained edge contrast | Mean excess edge width | Detected edges |
|---|---:|---:|---:|---:|---:|
| Five walkthrough poses | −0.119 dB | −0.251156 dB | 27.3% → 24.9% | 3.085 → 3.072 px | 94 → 95 of 148 |
| Two stricter shared poses | −0.075 dB | −0.158539 dB | 30.7% → 27.6% | 2.778 → 3.000 px | 42 → 40 of 64 |

Mean SSIM improved by 0.00148 and 0.00127, and mean LPIPS fell by 0.00169 and 0.00250, respectively. Mean fine-band relative error fell by 0.00170 and 0.00237. Mean paired edge displacement rose from 0.862 to 0.911 pixels on the five walkthrough poses and fell from 1.290 to 1.162 pixels on the stricter subset.

Bypassing the size rejection recovered most of TS-T352’s mean PSNR loss, from −2.181 to −0.119 dB on the five views and from −2.781 to −0.075 dB on the stricter two. Edge evidence still failed to show useful smear reduction against the single-growth stock reference. Retained contrast fell on both view sets, and excess width increased on the stricter set. The worst paired PSNR change also fell below the preregistered −0.25 dB floor.

**Disposition: failed the 4,000-step quality gate. Step 5,000 remains on HOLD.** Keep the TS-T351 stock 4,000 checkpoint as the reference. Training and scoring each used the TS-T307 shared GPU lease, one GPU worker, and the four spaced and eight immediate readings strictly below 35%. The lease was released. Scene assets, models, camera identities, and comparison renders remain local.
