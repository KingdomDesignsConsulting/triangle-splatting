# Adaptive phases roadmap

Reviewed December 13, 2026 Pacific. The [execution roadmap](checkpoints/25-2026-12-11_TRIANGLE_SPLATTING_ROADMAP_AND_EXECUTION.md) preserves the measured milestones, roles and gates. The [technical state](02-CURRENT-TECHNICAL-STATE.md) and [campaign checkpoint](checkpoints/26-2026-12-11_TRIANGLE_SPLATTING_CAMPAIGN_CHECKPOINT.md) govern current priorities.

| Track | Next evidence | Decision gate |
|---|---|---|
| Bonsai quality | TS-T314, two sealed step-3,061 states across 12 development views and zero optimizer updates | Localize the DSCF5566 miss, then freeze a stock interval test. Keep stock pruning fixed. |
| 4K to 6K | Compare the evidence-selected 4K intervention against a matched stock control | TS-T310 stays HOLD until a peer-bound 4K quality/resource GO and verified 4,081 restart/refill smoke. |
| Public renderer | TS-T312 clean host and offline shader, actual M4 fixture output and independent readback | Validate the bounded contract before representative scenes, sustained performance, fallback and integration. Keep TS-T300 quarantine. |
| Performance | TS-T313 original and SIMD builder stage profile | Select one measured bottleneck and verify ordered membership, output parity, full-forward speed and memory. |
| Training and resume | Matched original/SIMD controls covering topology, SH and refill, plus interruption/corruption checks | Independently qualify training behavior, exact saved-state recovery and entry-point compatibility. |
| Broader reconstruction and coverage | Equal-budget adaptive allocation and comparable indoor/outdoor workloads | Demonstrate reproducible quality, performance and memory gains before broader qualification. Keep final views for confirmatory evaluation. |

1. Verify the physical checkout, worker capabilities, remote and local evidence, register, dirty state and protected artifacts. [Startup](STARTUP-PROMPT.md)
2. Give TS-T314 the first eligible GPU window. Prepare TS-T312 build/source review and TS-T313 CPU preflight concurrently where worker access permits. Serialize GPU runs.
3. Advance each track when its gate clears. Keep inference, differentiable training, structural resume and reconstruction qualification distinct. Measure 20/30/60 renderer FPS targets on comparable workloads.
4. Publish the source identity, verdict, evidence scope, next command and stop condition. Reorder work when new evidence changes the next decision.
