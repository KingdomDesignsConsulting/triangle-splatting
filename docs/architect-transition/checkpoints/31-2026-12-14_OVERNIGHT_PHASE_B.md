# Overnight Phase B checkpoint

December 14, 2026 Pacific. The private prepared renderer met the 30 FPS time budget on the six-pose workload. Phase B remains open. Continue the owner's sequence in [checkpoint 30](30-2026-12-14_NATIVE_APP_INTEGRATION.md). Native integration follows full Phase B closeout, ahead of the next Phase A campaign.

## Private inference

Apple M4, 276,454 triangles, sealed inference scene. Full-size means 780×520 in this benchmark. Each motion arm repeats DSCF5811, DSCF5634, DSCF5566, DSCF5618, DSCF5697 and DSCF5776. Timing includes synchronized forward execution. It excludes display, input handling, navigation and training.

| Evidence | Outcome |
|---|---|
| [TS-T318](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T318_forward-workload-screen/RESULT.md) | The rectangle optimization passed the relative screen on 12 cases. Only two full-size medians and no full-size p95s met 50 ms. |
| [TS-T319](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T319_tile-major-raster/RESULT.md) | Tile-major dispatch met 50 ms on all 12 full-size medians and 11 p95s. |
| [TS-T320](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T320_fused-sh-color/RESULT.md) | Fused color passed 23 of 24 comparisons. Retain the failed reduced-size result. |
| [TS-T321](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T321_sustained-forward/RESULT.md) | Independent rebuild. Optimized motion median 32.412 and 32.341 ms, p95 34.564 and 34.274 ms. All 600 within 50 ms and 468 within 33.33 ms. |
| [TS-T324](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T324_prepared-inference-scene/RESULT.md) | Prepared scene. Both sustained tests passed. Motion medians 29.833 and 29.761 ms, p95 31.279 and 31.286 ms. All 600 within 33.33 ms. No frame met 16.67 ms. |

Use contemporaneous controls for attribution. TS-T324 unprepared motion missed 33.33 ms on 54 frames. Preparation saved 6.39% and 7.34% on paired medians. It retained 61,925,696 bytes and cost 67.057 ms once, with an estimated 31-frame crossover. Charging setup to the first 100 frames reduced mean time by 4.15%. Driver and tensor deltas returned to zero on invalidation while RSS remained 30,244,864 bytes above pre-setup idle. Check repeated load and release, alternate scenes and continuous camera movement before wider adoption. Keep the original paths available.

## Standalone renderer

[TS-T322](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T322_offline-cutoff-controls/RESULT.md) reproduced four incorrect blends on both original and instrumented paths. [TS-T323](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T323_compensated-coverage/RESULT.md) corrected the targeted cases. Runtime and offline Metal passed the 20-test suite, 25 canaries and 53 tagged probes. This covers 42 distinct additional payloads. It does not prove correctly rounded power over all inputs.

[TS-T325](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T325_clean-metal-fixture/RESULT.md) reproduced identical host and offline library binaries in isolated staging. Intermediate AIR differed in path metadata. The fresh CPU and Metal results agreed byte for byte on all 32 primary successful images and traces. Exact cap tests used empty or fully rejected geometry. The installed Metal toolchain worked by direct invocation despite failed standard lookup. No installation changes.

[TS-T326](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T326_metal-failure-rollback/RESULT.md) covered nine simulated failures. Each returned no pixels and the expected error. Separate explicit CPU and fresh offline Metal draws recovered exact outputs. In-process handling remains open.

[TS-T327](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T327_ordered-tile-screen/RESULT.md) preserved the ordered inside and skip decisions on 2,571,299 dense CPU comparisons. The sparse synthetic screen selected 0.217% of all pixel and primitive pairs. This ratio is workload-specific. It does not predict GPU speed. The bounded Metal endpoint still cannot accept the representative workload.

## Remaining decisions

1. Resolve the [source review](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/Testing/TS-T312_public-metal-forward/REVIEW.md) with the owner for each candidate, including the origin of the compensated sum in Forward.mm and the replacement Blend.h. Record contributors, retained third-party material, terms and notices. Keep historical TS-T300 sources quarantined. Rebuild from an audited clean checkout before public qualification.
2. For the scalable path, preserve the bounded reference and create an independently reviewed adapter for projected geometry and ordering. Register a new experiment before execution. Require exact sorted IDs, complete branch decisions including skipped layers, transparent pixels and overflow behavior. Compare CPU dense, CPU tiled and Metal on the same packets before increasing the envelope. Reject over-cap lists before allocation. Stop at the first unexplained mismatch.
3. Require comparable full images and traces on at least five approved development cameras at two sizes and a moving sequence. Repeat synchronized 100 and 300 frame windows, device memory and thermal checks, load and release cycles, forced failure, bounded fallback and rollback with independent reproduction. Evaluate the remaining gap to 16.67 ms from measured costs. Keep the 37 final views sealed.
4. Review the entire [roadmap](../04-ADAPTIVE-PHASES-ROADMAP.md) for closeout. Begin [native Apple application integration](30-2026-12-14_NATIVE_APP_INTEGRATION.md) only after that decision. Keep TS-T310 on HOLD and the Phase A observation points queued.

## Continuity

[Research ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/docs/EXPERIMENT_LEDGER.md) through TS-T327. Check remote heads and reservations before assigning another ID. Runtime main remained at 7d53742 with pre-existing changes. Preserve the detached campaign checkout at 2a50476 and the separate SIMD worktree. All new research stayed under Testing. The profile, renderer and quality specialists used serialized GPU access with four spaced readings and eight consecutive immediate readings strictly below 35%. The lease was free after the final run. No sibling project changes, production edits, source publication, model promotion or app implementation.
