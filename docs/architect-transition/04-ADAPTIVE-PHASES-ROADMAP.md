# Adaptive phases roadmap

Reviewed December 14, 2026 Pacific. The [execution roadmap](checkpoints/25-2026-12-11_TRIANGLE_SPLATTING_ROADMAP_AND_EXECUTION.md) preserves the measured milestones, roles and gates. The [native viewer and Phase B follow-up](checkpoints/32-2026-12-14_NATIVE_VIEWER_AND_MONITOR.md) updates current scheduling. The [technical state](02-CURRENT-TECHNICAL-STATE.md), [overnight Phase B evidence](checkpoints/31-2026-12-14_OVERNIGHT_PHASE_B.md) and [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md) govern current priorities. See also the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md).

## Owner sequence · native integration followed by Phase B

The owner moved native integration first on December 14. TS-T328 and TS-T329 completed the supported read-only scope. Continue Phase B now. Keep the [native plan](checkpoints/30-2026-12-14_NATIVE_APP_INTEGRATION.md) for separately gated trainer controls, checkpoint recovery and live publishing. Phase A remains queued. Keep all 37 final views sealed.

1. **Representative forward measurements.** TS-T318 passed the relative comparison but missed the 50 ms budget. TS-T319 met all reference median budgets and missed one p95. TS-T320 reduced color cost and passed the reference-size comparisons, but failed one reduced-size comparison. Preserve all three outcomes.
2. **Sustained measurements.** TS-T321 met the 50 ms budget on six changing poses but missed 33.33 ms on 132 of 600 optimized frames. TS-T324 met 33.33 ms on all 600 prepared motion frames, with 31.279 and 31.286 ms p95. No draw met 16.67 ms. Keep 20, 30 and 60 FPS decisions workload-specific. Measure app presentation separately.
3. **Numerical and release work.** TS-T322 reproduced four cutoff errors. TS-T323 passed the bounded controls. TS-T325 reproduced the isolated host and offline library. TS-T326 passed nine simulated CLI failure and recovery checks. TS-T327 passed synthetic CPU tile selection. Require file-level clearance, a clean checkout, whole-frame and trace parity, scalable representative tests, resource stability, independent verification and rollback before promotion.
4. **Phase closeout.** Review every remaining Phase B work item against its declared scope. A single benchmark cannot close this phase. Document unresolved work explicitly and retain every adverse result. Continue optimizing one measured cost at a time.

| Track | Next evidence | Decision gate |
|---|---|---|
| Phase B rendering | TS-T331 passed image checks and missed seven of sixteen timing comparisons. Retain the dense viewer. Verify larger representative workloads on the scalable path. | Require exact ordering and images, timing margins, memory, capacity handling and fallback. No training inference. |
| Public renderer | Resolve source provenance, verify a clean checkout and qualify scalable ordered rendering on representative scenes | Validate the bounded contract before representative scenes, sustained performance, fallback and integration. Keep TS-T300 quarantine. |
| Native Apple application | Retain the Swift consumer and macOS viewer. Qualify trainer control and preview publication independently. | Use qualified components and test document, preview and training lifecycle separately. |
| Phase A Bonsai quality | Stock samples around 3,099 and 3,416 | Separate changes on DSCF5566 updates from intervening drift in both lineages. Keep pruning fixed. |
| 4K to 6K | Compare the evidence-selected 4K intervention against a matched stock control | TS-T310 stays HOLD until a peer-bound 4K quality/resource GO and verified 4,081 restart/refill smoke. |
| Training and resume | Matched original/SIMD controls covering topology, SH and refill, plus interruption/corruption checks | Independently qualify training behavior, exact saved-state recovery and entry-point compatibility. |
| Broader reconstruction and coverage | Equal-budget adaptive allocation and comparable indoor/outdoor workloads | Demonstrate reproducible quality, performance and memory gains before broader qualification. Keep final views for confirmatory evaluation. |

1. Verify the physical checkout, worker capabilities, remote and local evidence, register, dirty state and protected artifacts. [Startup](STARTUP-PROMPT.md)
2. Respect the current owner sequence above. Serialize GPU runs under the GPU-only 35% policy.
3. Advance each track when its gate clears. Keep inference, differentiable training, structural resume and reconstruction qualification distinct. Measure 20/30/60 renderer FPS targets on comparable workloads.
4. Publish the source identity, verdict, evidence scope, next command and stop condition. Reorder work when new evidence changes the next decision.
