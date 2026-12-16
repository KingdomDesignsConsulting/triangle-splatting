# TS-T354 · Private indoor capture size regularizer cutoff

December 16, 2026 Pacific. The candidate used the same 239-camera training map, pixels, seed, 960 × 540 resolution, nominal 4,000 horizon, and stock Metal renderer as TS-T353. It kept growth at steps 1,000 and 2,000 and excluded projected-size rejection at the second event. The only generated training-function change relative to TS-T353 was the size term's inclusion in the objective. The live trace confirmed inclusion through step 1,000 and exclusion on steps 1,001–4,000. The camera draws matched the prior run. Small differences in loss and population already existed at the first growth event, so the comparison with TS-T353 measures the outcome of a matched run with the new setting.

The second growth mask left 61,357 triangles eligible that projected size alone would have rejected. Of those, 11,424 were split. Population reached 125,304 after growth, 87,377 after the step-3,000 prune, and 80,153 after the terminal prune. TS-T353 ended with 79,977; TS-T351 stock ended with 71,079. Independent verification confirmed the exact cutoff, 3,999 Adam calls, terminal skip, finite state, and exact final gather. Training took 521.21 seconds, including 145.76 seconds for the last 1,000 steps.

## Same-view comparison against the stock TS-T351 checkpoint

The stock rerender matched the archived PNGs and metrics exactly. Both variants used the same fixed poses, optics, pixels, and evaluator. Width and displacement use edges measurable in both variants.

| View set | Mean PSNR change | Worst PSNR change | Retained edge contrast | Mean excess edge width | Mean edge displacement | Detected reference edges |
|---|---:|---:|---:|---:|---:|---:|
| Five walkthrough poses | −0.055 dB | −0.11284 dB | 27.32% → 29.29% | 3.160 → 3.137 px | 0.869 → 0.980 px | 94 → 92 of 148 |
| Two stricter shared poses | −0.082 dB | −0.11338 dB | 30.67% → 30.51% | 2.677 → 2.475 px | 1.228 → 1.093 px | 42 → 38 of 64 |

Mean LPIPS fell by 0.00377 and 0.00024, respectively. Mean SSIM fell by 0.00213 and 0.00162. Fine-band relative error rose by 0.00211 on the five walkthrough views and fell by 0.00181 on the stricter pair. The stricter set's mean width improvement was concentrated in one pose. Only 34 of 90 and 14 of 38 paired measurable edges became both narrower and stronger. The same-view images still showed substantial smearing.

Compared with TS-T353, which kept the size term active through the second growth pass, retained edge contrast rose by 4.40 and 2.86 percentage points, and mean paired excess width fell by 0.201 and 0.274 pixels, respectively. Some of the previous candidate's edge loss recovered. Against the stock reference, narrower edges and stronger contrast did not consistently coincide with accurate alignment and detection.

**Disposition: the PSNR floor passed and the smear-reduction criterion did not. Step 5,000 remains on HOLD.** Keep the TS-T351 stock 4,000 checkpoint as the reference. Both live jobs used one worker under the shared TS-T307 GPU lock. Every spaced and immediate launch reading was below 35%, and the lease was released. Camera data, media, exact logs, and models remain local.
