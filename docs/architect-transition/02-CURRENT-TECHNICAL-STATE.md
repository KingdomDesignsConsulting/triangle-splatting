# Current technical state

Evidence reviewed December 14, 2026 Pacific. See the [projection reuse results](checkpoints/35-2026-12-14_PROJECTION_REUSE.md), the [selector cost measurements](checkpoints/34-2026-12-14_SELECTOR_ATTRIBUTION.md), the [adaptive renderer and research decisions](checkpoints/33-2026-12-14_ADAPTIVE_RENDERER_AND_RESEARCH.md), the [native viewer and Phase B follow-up](checkpoints/32-2026-12-14_NATIVE_VIEWER_AND_MONITOR.md), the [overnight Phase B evidence](checkpoints/31-2026-12-14_OVERNIGHT_PHASE_B.md), the [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md), the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) and [published evidence](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/e7bfe46ca2e843c1195b2c4cf703e381cd236fae).

| Track | Current decision |
|---|---|
| Projection reuse | [TS-T337](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/Testing/TS-T337_reuse-density/RESULT.md) Reuse missed the wider timing gates. Sparse median time fell 3.09% and 4.27% versus adaptive. Broad p95 rose 10.64% in one matched adaptive comparison. |
| Selector attribution | [TS-T335](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/Testing/TS-T335_conditioned-selector/RESULT.md) Extra projection increased aggregate p95 in both pairs. Neither dense pose showed a consistent additional cost from the prior route. |
| Adaptive Metal | [TS-T332](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/Testing/TS-T332_adaptive-native-renderer/RESULT.md) All 24 images matched. Adaptive routing passed 11 of 16 comparisons. Changing views missed all four p95 gates and broad overlap missed one median gate. Test a shared encoder implementation with identical compiler boundaries for both controls and reuse. Isolate dense dispatch and list cleanup on fresh broad and small scenes before changing thresholds. |
| Native macOS | TS-T328 and TS-T329 passed the bounded viewer and read-only monitor checks. Seven Metal frames matched CPU exactly, 27 tests passed and the signed local app passed visible navigation. A compatible preview publisher and separately qualified trainer are required for live training. TS-T331 passed image checks and missed seven of sixteen timing comparisons. Retain the dense viewer. |
| Bonsai 4K | Both TS-T309 lineages reached 4,000 and missed the frozen detail and worst-camera gates. TS-T311 reproduced the sealed endpoint metrics exactly. Before the final prune, DSCF5566 had already lost 0.5013/0.5161 dB and accumulated 99.27%/99.30% of the excess MSE. Keep stock pruning fixed. TS-T314 passed. DSCF5566 cleared narrowly at 3,061 in both lineages. TS-T315 reproduced the first sampled miss by 3,315 and the greatest drop by 3,570 in both lineages. |
| Bonsai 6K | TS-T310 HOLD. Require a peer-bound post-prune 4,000 quality/resource GO, nominal-6001 boundary transfer and step-4,081 atomic restart/refill smoke. Keep the 37 final views sealed. |
| Public Metal inference | TS-T300 historical source quarantine stands. TS-T308 GPU-independent CPU oracle passed 20 fixtures. TS-T312 reproduced on CPU but failed exact-zero cutoff parity on runtime Metal. One ULP in powered coverage changed the cutoff. TS-T317 fixed the half-power probes but failed two non-half controls. TS-T322 reproduced four false blends. TS-T323 passed the targeted runtime and offline controls using the installed compiler. TS-T325 reproduced the isolated host and offline library. TS-T326 passed nine simulated CLI failure and recovery checks. TS-T327 passed synthetic CPU tile selection. Source review remains open. |
| Performance | TS-T313 passed six diagnostic pairs on two views. SIMD medians were 61.73 and 69.04 ms. TS-T316 matched ordered lists, RGB and sampled traces. Median full-forward latency fell 15.7–25.0% in four pairs. An independent same-host rebuild repeated exact parity and cut median latency by 14.34–21.70%. One of four repeat medians met 50 ms. TS-T318 confirmed exactness on 12 cases. TS-T319 met all median targets at 50 ms. TS-T320 failed one reduced-size comparison. TS-T321 met 50 ms on all 600 optimized motion frames. TS-T324 met 33.33 ms on all 600 prepared motion frames, with 31.279 and 31.286 ms p95. No draw met 16.67 ms. |
| Training and resume | TS-T303/305 passed bounded development windows. TS-T306 passed exact saved-state restore and refill. TS-T307 passed bounded atomic resume. Structural SIMD coverage, wider recovery/fault coverage and production integration remain open. |

[Campaign checkpoint](checkpoints/27-2026-12-13_ARCHITECT_CAMPAIGN.md) · [Startup and commands](STARTUP-PROMPT.md)

## Evidence chronology

The [December 9 succession checkpoint](checkpoints/06-2026-12-09_LEAD-SUCCESSION-CHECKPOINT.md) independently reconciles the fork branches and TS-T302 summary, closes one public provenance lead and records a replay-harness defect and public resume gaps. The local checkout and GPU could not be verified in that session. The experimental evidence and status below still apply.

The [host verification and receipt preflight](checkpoints/07-2026-12-09_HOST_VERIFICATION_AND_RECEIPT_PREFLIGHT.md) restores local read evidence. It records the tree with no commit ancestry containing both disputed renderer files, CPU verification of the post-prune resume, and synthetic validation of campaign-bound receipts. TS-T300 and TS-T302 stay open. Local writes, fresh GPU runs, and public renderer qualification remain pending.

The [campaign evaluation draft](checkpoints/08-2026-12-09_TS-T302_EVALUATION_DRAFT.md) and [launcher handoff](checkpoints/09-2026-12-09_TS-T302_LAUNCHER_HANDOFF.md) add the TS-T302 campaign launcher and evaluator drafts. The restored Mac shell ran 15 Python tests, the independent historical camera replay and the CPU Adam hook rehearsal. The real pilot still needs a synchronized writable checkout and GPU lease. No TS-T303 reservation was made.

The [December 10 Metal launcher pilot](checkpoints/10-2026-12-10_TS-T302_LAUNCHER_PILOT.md) passed both arms and the receipt validator. It establishes launcher integration on two ten-step runs. PSNR evaluation, independent confirmation, and training qualification remain open.

The [December 10 overnight closeout](checkpoints/13-2026-12-10_OVERNIGHT_CLOSEOUT.md) adds a passing TS-T302 evaluator smoke, a passing TS-T304 synthetic checkpoint milestone, and the TS-T300 public renderer behavior and clearance package. TS-T303 is registered and its 48-arm manifest is frozen. The Mac launch approval ended before work began, leaving zero completed slots. Independent training qualification and renderer source clearance remain open.

The [completed TS-T303 first-window result](checkpoints/16-2026-12-10_TS-T303_CONFIRMATION_RESULTS.md) supersedes the unlaunched overnight status. All 48 slots and the original-renderer evaluator passed receipt verification, and 16 of 16 blocks cleared the prespecified quality screen. The longer independent training comparison and public source clearance remain open.

The [TS-T305 longer-window confirmation](checkpoints/18-2026-12-10_TS-T305_LONGER_WINDOW_RESULTS.md) passed all 16 blocks from the independently verified step-1500 state. All 48 arms exercised the camera refill with 50 actual updates. Together with TS-T303 this provides two bounded development-image qualification windows on Bonsai. Structural transitions, final-view evaluation, throughput, and source clearance remain open.

The [TS-T306 live prune/resume result](checkpoints/20-2026-12-11_TS-T306_LIVE_RESUME_RESULTS.md) passed live structural integrity and legacy checkpoint restoration under the unchanged nominal 3000 horizon. A fresh process restored the exact emitted post-prune step-2000 state, and deterministic fields matched for 61 suffix steps through camera refill. Terminal parameter and moment drift remains descriptive from one pair. Atomic live publication and 4K trajectory qualification remain open.

The [December 11 overnight closeout](checkpoints/22-2026-12-11_4K_TO_6K_OVERNIGHT_CLOSEOUT.md) adds TS-T307 atomic resume and TS-T308 CPU oracle PASS results. Both TS-T309 lineages reached step 4,000 and missed the frozen detail and worst-camera gates. The TS-T310 GPU study is on HOLD.

## Source identities and repository state

| Identity | Scope |
|---|---|
| [c3b6e9c](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/c3b6e9cc3429cf380224275aaae20595b75c5f28) | Audited Production layout and qualification note; codex/production-layout-public |
| [f685b17](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/f685b17a834b24d0ffcab837c1e1ce192b757f73) | Permanent Testing register and migration tooling; codex/testing-version-register |
| [d215d88](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/d215d886b5e4ef603f1191381795959235b826b6) | TS-T296–300; first divergence and Adam replay |
| [9052813](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/9052813a6b4e8d85d9461b0c254e379063fc7535) | TS-T297–302 follow-up; experiment/ts-t301-backward-isolation |
| 7d53742518d61ca4a1da96ada4a1df3c5d20f2af | Reported local runtime main used for December 8 experiments; not assumed published |
| 4699df9d93a26013de03b03c2491443f1dd73cd5 | GitHub main parent before this documentation publication |

Public fork: KingdomDesignsConsulting/triangle-splatting; upstream: trianglesplatting/triangle-splatting. Fresh public layout clone resolved nine compatibility links and initialized pinned rasterizer, GLM and simple-knn submodules. Private native build is not a public GPU qualification. Version migration assigned 295 permanent IDs, renamed 294 folders (TS-T271 retained nested checkout), and reportedly verified 16,352 files, five checkpoints, 294 new aliases and 279 existing symlinks. The campaign register and map reach TS-T337. Reconcile live reservations before allocating another ID. See [map](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/TESTING_VERSION_MAP.json) and [maintenance](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/TESTING_VERSION_MAINTENANCE.md).

## Qualified evidence, by scope

| Capability | Evidence and boundary |
|---|---|
| SIMD tile-list forward | Exact candidate IDs/order, rendered tensors in tested cameras; five additional Bonsai training cameras at two resolutions; 100 renders 109.55→68.63 ms (37.35%); 300 renders 108.57→67.80 ms (37.55%); sampled RGB exact, reported driver allocation constant after warmup. Fixed 780×520 sustained camera; not universal inference release. |
| Fixed-state gradients | TS-T297/298 PASS: eight draws per builder on four frozen workloads, three training cameras, 390×260–780×520; forward/loss bitwise exact; maxima <=2.03e-8, all gradients within original tolerances. Limited workload/overlap scope. |
| First divergence | TS-T296 PASS: step 2501 backward differs across original repeats and cross-builder while within tolerance; independent step 2502 forward crosses tolerance; shared checkpoint replay exact forward/loss. No demonstrated SIMD forward defect on tested path. |
| Optimizer replay | TS-T299 PASS: four CPU single-tensor Adam replays, beta .9/.999, eps 1e-15, zero weight decay; maximum parameter discrepancy 9.54e-7; no out-of-tolerance value. Scope is captured first-step inputs. |
| Native backward isolation | TS-T301 PASS: raster_backward_full_tilelist_simd returns varying native gradients before PyTorch transforms; SIMD sums followed by relaxed CAS additions. For one edge-normal component on triangle 51522, 48 masked pixels (25 nonzero) repeated contributions bitwise, 12 Metal totals fell within float32 summation-order range. Supports rounding mechanism for this bounded entry, not proof for all gradients or actual atomic arrival order. |
| Private native host build | 13 imports, Python 3.11.16/PyTorch 2.4.0; embedded Metal matches local source. Rebuild SHA-256 a66e72fe8bcf0ca1c8f4ddc0734429214a880cd53e7983485ec2516d4194338f. No GPU execution from rebuild. |
| Prior diagnostic tools | Contributor tracing (first-K accepted contributions, actual alpha×pre-transmittance, omitted/background accounting), RGB attribution, per-vertex appearance, preservation-aware fitting, parent-equivalent optical subdivision, independent child insertion and sorting validated in bounded experiments. Not equivalent to production adoption or demonstrated reconstruction gains. |
| Held-out baseline/resume | Training-only initialization registered 255 cameras, 132,065 points; 37 held-out localized independently. Completed 3000-step training; 35 saved tensors restored exactly in experimental wrapper; exact subsequent trajectory not established. |

## Outstanding numerical and performance limits

Historical TS-T302 screen (INCOMPLETE, followed by TS-T303/305 bounded confirmations): four original/four SIMD ten-step continuations from step 2500. Eight candidate medians outside prespecified original min–max screen (two loss steps, three Adam moments, three development-camera PSNRs). Six parameter-group RMS displacement medians inside original spans; maximum PSNR shortfall about 0.000006 dB. Small control sample and exact-range criterion warrant review, not proof of degradation or equivalence. No final-view selection. Exploratory medians 162.00→148.15 ms (8.5%), peak RSS approximately 2.40–2.46 GB original vs 2.42–2.47 GB candidate. Earlier 50-step test 170.91–171.99→153.91 ms also unresolved. Need prospectively defined practical margin, larger independent controls and confirmation; retain prior screen result. Fixed-state tolerances: gradient atol 1e-6, rtol 1e-5; forward/optimizer atol 2e-6, rtol 2e-5. Do not silently relax.

TS-T300 INCOMPLETE: historical archive exact wrapper/Objective-C++ bytes and archived Git blobs found, but no matching source paths in 34 examined commit trees. Upstream typed settings class structurally identical and upstream wrapper carries Apache and Gaussian Splatting notices. File authorship/redistribution not established for native host/embedded Metal or local wrapper. SIMD generator's provenance does not clear its native input. Obtain authorization/history or independently specified compliant replacement; no unaudited public source. Clean public GPU build, inference qualification, training qualification and integration remain open. Production unchanged in latest report.

## Immutable model references

| Artifact | Identity or metrics |
|---|---|
| Original source | state dictionary SHA-256 601084c074ad01e3b29ac26989f96ff927b11223879b3516d5a85a6d0ab6f917; historical output/9a168a98-9-approx-importance-v2/point_cloud/iteration_3000 |
| Approved refined | 276,454 triangles; SHA-256 66af1c72ce026aac93e6a20d4c98af4e5a875bf2a1561aa2b146a721745a08bd; historical pruning_diagnostics/refinement_late_lr_sweep/late_lr_0.10/annealed_residual/best_psnr/point_cloud/iteration_3000 |
| Held-out evaluated | 142,192 pre-prune triangles; PSNR 25.67064 dB, SSIM .82988, LPIPS .26269, MAE .03150, detail MAE .09345, fine-band relative error .74645, edge amplitude ratio .54858, two-sided profile MAE .09211 |
| Held-out resume | 127,907 post-prune triangles; full optimizer state, distinct from evaluated snapshot; historically ~4.54 MiB exact reconstruction patch |

Resolve current locations and remaining protected hashes using local manifests and the version map; do not guess. Prior fixed training-camera PSNR 23.969/25.770/26.518 at 1K/2K/3K; detail MAE .10234/.09091/.08596 and fine error .83216/.76579/.71815. Training improvement is not proof of held-out gains. Stock capture/restore omitted key triangle tensors and had incompatible restore signature; full versioned production resume still requires structural-event, interruption and corruption qualification.

## Rejected or bounded research

Do not repeat global sharpening, global translation, local subpixel correction, broad opacity adjustment, area-only suppression, sparse uniform/DC or per-vertex appearance fitting, preservation-aware sparse fitting, parent-slot subdivision or independent native child sparse fitting unchanged. These tested interventions failed established adoption gates; they do not rule out broader joint training, improved objectives or training-time subdivision. The independent child initialization/sorting capability remains useful. Area alone is not a reliable importance metric. The 29-camera original-trained diagnostics are not held-out evaluation. First-K traces are not strongest-K traces. Preserve negatives and controls in the ledger.

## Evidence navigation

- [December 8 backward isolation report](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/9052813a6b4e8d85d9461b0c254e379063fc7535/docs/reports/2026-12-08_SIMD_BACKWARD_ISOLATION.md) — numerical controls, provenance, commands.
- [December 7 first divergence report](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d215d886b5e4ef603f1191381795959235b826b6/docs/reports/2026-12-07_SIMD_FIRST_DIVERGENCE.md).
- [Published SIMD qualification note](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/docs/METAL_SIMD_QUALIFICATION_2026-12-07.md).
- [Experiment ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/EXPERIMENT_LEDGER.md), [register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/TESTING_VERSION_REGISTER.md), [JSON map](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/TESTING_VERSION_MAP.json).
- Historical local reports referenced by ledger (including held-out, attribution and subdivision reports) may not be published; worker must verify archive paths and evidence before claiming independent reproduction.
- [Decisions on all 20 proposals](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/reports/2026-12-14_TRIANGLE_SPLATTING_RESEARCH_DECISIONS.md)
- [Technology assessment](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/2a504762f551705d9ba7fff35c596e93fa910587/docs/reports/2026-12-11_TRIANGLE_SPLATTING_TECHNOLOGY_ASSESSMENT.md) and [survey](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/c5cefd65397da33aab885b1a94605798d314786b/docs/reports/2026-12-11_TRIANGLE_SPLATTING_TECHNOLOGY_RESEARCH.md).
