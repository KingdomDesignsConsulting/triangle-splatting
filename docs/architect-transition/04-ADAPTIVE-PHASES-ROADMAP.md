# Adaptive phases roadmap

Reviewed December 14, 2026 Pacific. The [execution roadmap](checkpoints/25-2026-12-11_TRIANGLE_SPLATTING_ROADMAP_AND_EXECUTION.md) preserves the measured milestones, roles and gates. The [technical state](02-CURRENT-TECHNICAL-STATE.md) and [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md) govern current priorities. See also the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md).

## Initial priority · Phase B before Phase A

The owner raised real-time Metal rendering (Phase B) ahead of reconstruction quality (Phase A) on December 14. Give the renderer the first available engineering and GPU slots. Keep Phase A ready for paired stock observations around 3,099 and 3,416. It can use spare capacity when it will not delay a ready renderer run. Revisit the balance after the representative rendering screen or sooner if a blocker changes the opportunity. Keep all qualification gates intact.

1. **Two-view replication passed.** The independently rebuilt TS-T316 candidate matched ordered lists, images and sampled traces. Only one of four repeat medians met 50 ms.
2. **Test the 20 FPS budget.** Freeze a broader camera set before measurement. Cover at least five development views at two resolutions plus camera motion, dense tiles and out-of-capacity fallback. Report synchronized renderer medians against 50 ms at the declared reference workload, p95, memory growth and parity per workload. Keep fallback results separate. A fast view alone cannot establish sustained 20 FPS.
3. **Choose the next optimization from measured cost.** Profile the slowest representative cases. Change one dominant cost at a time and repeat uninstrumented measurements. Track 33.33 ms and 16.67 ms as the subsequent 30 and 60 renderer FPS budgets. Measure application frame rate separately.
4. **Keep the public renderer moving.** Reproduce both TS-T317 failures against the original shader. Require file-level clearance, offline build, independent parity, sustained stability and rollback before opt-in integration. Private timing earns no public or training qualification.

| Track | Next evidence | Decision gate |
|---|---|---|
| Phase B rendering | Freeze broader 20 FPS tests and profile full-frame cost on slower views. | Require exact ordering and images, timing margins, memory, capacity handling and fallback. No training inference. |
| Public renderer | Original shader controls for both TS-T317 failures, corrected fixture replay, clean offline shader and independent readback | Validate the bounded contract before representative scenes, sustained performance, fallback and integration. Keep TS-T300 quarantine. |
| Phase A Bonsai quality | Stock samples around 3,099 and 3,416 | Separate changes on DSCF5566 updates from intervening drift in both lineages. Keep pruning fixed. |
| 4K to 6K | Compare the evidence-selected 4K intervention against a matched stock control | TS-T310 stays HOLD until a peer-bound 4K quality/resource GO and verified 4,081 restart/refill smoke. |
| Training and resume | Matched original/SIMD controls covering topology, SH and refill, plus interruption/corruption checks | Independently qualify training behavior, exact saved-state recovery and entry-point compatibility. |
| Broader reconstruction and coverage | Equal-budget adaptive allocation and comparable indoor/outdoor workloads | Demonstrate reproducible quality, performance and memory gains before broader qualification. Keep final views for confirmatory evaluation. |

1. Verify the physical checkout, worker capabilities, remote and local evidence, register, dirty state and protected artifacts. [Startup](STARTUP-PROMPT.md)
2. Follow the [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md) for current execution order. Serialize GPU runs.
3. Advance each track when its gate clears. Keep inference, differentiable training, structural resume and reconstruction qualification distinct. Measure 20/30/60 renderer FPS targets on comparable workloads.
4. Publish the source identity, verdict, evidence scope, next command and stop condition. Reorder work when new evidence changes the next decision.
