# Adaptive phases roadmap

Reviewed December 14, 2026 Pacific. The [execution roadmap](checkpoints/25-2026-12-11_TRIANGLE_SPLATTING_ROADMAP_AND_EXECUTION.md) preserves the measured milestones, roles and gates. The [technical state](02-CURRENT-TECHNICAL-STATE.md) and [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) govern current priorities.

| Track | Next evidence | Decision gate |
|---|---|---|
| Bonsai quality | Stock samples around 3,099 and 3,416 | Separate changes on DSCF5566 updates from intervening drift in both lineages. Keep pruning fixed. |
| 4K to 6K | Compare the evidence-selected 4K intervention against a matched stock control | TS-T310 stays HOLD until a peer-bound 4K quality/resource GO and verified 4,081 restart/refill smoke. |
| Public renderer | Original shader controls for both TS-T317 failures, corrected fixture replay, clean offline shader and independent readback | Validate the bounded contract before representative scenes, sustained performance, fallback and integration. Keep TS-T300 quarantine. |
| Performance | Independent TS-T316 clean replication and broader input coverage | Require exact ordering and images, timing margins, memory, capacity handling and fallback. No training inference. |
| Training and resume | Matched original/SIMD controls covering topology, SH and refill, plus interruption/corruption checks | Independently qualify training behavior, exact saved-state recovery and entry-point compatibility. |
| Broader reconstruction and coverage | Equal-budget adaptive allocation and comparable indoor/outdoor workloads | Demonstrate reproducible quality, performance and memory gains before broader qualification. Keep final views for confirmatory evaluation. |

1. Verify the physical checkout, worker capabilities, remote and local evidence, register, dirty state and protected artifacts. [Startup](STARTUP-PROMPT.md)
2. Follow the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) for paired stock diagnostics, rectangle replication and cutoff controls. Serialize GPU runs.
3. Advance each track when its gate clears. Keep inference, differentiable training, structural resume and reconstruction qualification distinct. Measure 20/30/60 renderer FPS targets on comparable workloads.
4. Publish the source identity, verdict, evidence scope, next command and stop condition. Reorder work when new evidence changes the next decision.
