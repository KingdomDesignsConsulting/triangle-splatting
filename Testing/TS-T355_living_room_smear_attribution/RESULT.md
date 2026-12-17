# TS-T355 · Private indoor capture smear attribution and edge-weighted training

December 16, 2026 Pacific. The frozen five walkthrough poses and two stricter shared poses support two distinct observations. Edges near verified map landmarks were substantially more likely to retain contrast and be detected. In TS-T354, the median retained contrast with versus without a verified landmark within 48 pixels was 54.4% versus 7.9% on the five walkthrough poses and 41.8% versus 8.5% on the stricter pair. Even detected edges with that local support had median excess widths of 2.92 and 2.66 pixels. Nearby verified landmarks are a measure of correspondence support and also depend on visibility and texture. Training-angle proxies were inconsistent.

The broad-splat analysis used approximate CPU alpha attribution and measured edges in the archived Metal images at the exact same poses. Among locally supported edges, those dominated by splats with a projected inradius of at least 16 pixels had wider transitions. Median within-view width differences were +1.14 and +1.17 pixels for TS-T351 stock and +1.74 and +0.88 pixels for TS-T354. Thus, weak correspondence support tracks missing edges, and broad splats track wider transitions even where verified landmarks exist. These associations do not quantify how much of the smear each factor caused. The earlier 185-to-239-camera coverage replay improved average PSNR but left edge metrics mixed. In a fixed-camera CPU development proxy, broad-splat falloff and higher-order shading perturbations gave no reliable joint improvement in sharpness, alignment, and detection.

The training repair kept the 239 views, 960 × 540 inputs, seed, stock renderer, two growth events, cutoff of the size term after step 1,000, and broad-splat protection at step 2,000. It reweighted only the original L1 term using a bounded, normalized edge-weight map derived from the training target after step 2,000. The held-out pixels and poses did not enter the objective. The live audit checked the exact weighting and size-term schedules and second-growth mask.

At the second growth event 61,249 triangles remained eligible that would have been removed by projected size alone. The candidate finished with 80,599 triangles and retained the nominal 4,000 terminal skip and 3,999 Adam calls. The training loop took 564.86 seconds including 153.68 for the last 1,000 steps. All 4,000 camera draws matched TS-T354. Small training differences predated the loss change, so the TS-T354 comparison is a matched-run result.

## Matched 4,000-step results against TS-T351 stock

Both variants used the same poses, optics, pixels, and scoring code. The stock rerender reproduced the archived PNGs and all quality metrics exactly. Width and displacement summarize reference edges with valid measurements in both models.

| View set | Mean PSNR change | Worst PSNR change | Retained edge contrast | Excess edge width | Edge displacement | Detected reference edges |
|---|---:|---:|---:|---:|---:|---:|
| Five walkthrough poses | −0.043 dB | −0.13821 dB | 27.32% → 28.45% | 3.151 → 3.185 px | 0.855 → 0.855 px | 94 → 95 of 148 |
| Two stricter shared poses | +0.005 dB | −0.11499 dB | 30.67% → 30.59% | 2.824 → 3.018 px | 1.293 → 1.051 px | 42 → 42 of 64 |

Mean LPIPS fell by 0.00224 and 0.00472. Fine-band relative error fell by 0.00380 and 0.00062. In the locally supported cohorts, median paired width improved by 0.09 and 0.15 pixels against stock. Median paired contrast declined in the cohorts without nearby verified landmarks. These cohort results coexist with worse aggregate mean excess width on both pose sets. Against TS-T354, mean PSNR improved by 0.012 and 0.087 dB, while excess width increased by 0.076 and 0.274 pixels on the mutually measurable edges.

**Disposition.** The PSNR floor passed. The useful-smear-reduction criterion did not pass, and step 5,000 remains on HOLD. The TS-T351 stock 4,000 checkpoint remains the reference. Both live jobs used one worker and a shared TS-T307 lease. All four spaced and eight immediate GPU readiness readings per job were strictly below 35%. The lease was released. Camera data, media, exact logs, and models remain local.
