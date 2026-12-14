# Experiment ledger

| Date | Experiment | Result |
|---|---|---|
| 2026-12-14 | [TS-T327, Conservative ordered tile screen](../Testing/TS-T327_ordered-tile-screen/PROTOCOL.md) | Private CPU-only candidate selection and synthetic sparse capacity. |
| 2026-12-14 | [TS-T326, Standalone Metal error handling and explicit rollback](../Testing/TS-T326_metal-failure-rollback/PROTOCOL.md) | Pending TS-T325 offline pass. Private fault injection and explicit CPU recovery. |
| 2026-12-14 | [TS-T325, Isolated offline rebuild and boundary controls](../Testing/TS-T325_clean-metal-fixture/PROTOCOL.md) | Fresh allowlisted source staging and offline verification. |
| 2026-12-14 | [TS-T324, Prepared immutable inference scene](../Testing/TS-T324_prepared-inference-scene/PROTOCOL.md) | Test camera-independent preparation with full outputs and memory charged. |
| 2026-12-14 | [TS-T323, Compensated powered coverage](../Testing/TS-T323_compensated-coverage/PROTOCOL.md) | [Compensated power](../Testing/TS-T323_compensated-coverage/RESULT.md) passed both Metal modes and 53 tagged extra checks. |
| 2026-12-14 | [TS-T322, Fractional coverage and offline Metal controls](../Testing/TS-T322_offline-cutoff-controls/PROTOCOL.md) | [Cutoff comparison](../Testing/TS-T322_offline-cutoff-controls/RESULT.md) matched probes across compilation modes. Four false blends in eleven cases. |
| 2026-12-14 | [TS-T321, Sustained private forward comparisons](../Testing/TS-T321_sustained-forward/PROTOCOL.md) | [Independent builds](../Testing/TS-T321_sustained-forward/RESULT.md) passed both sustained relative comparisons. Motion medians 32.41/32.34 ms. 30 FPS tail target open. |
| 2026-12-14 | [TS-T320, Fused spherical harmonic color evaluation](../Testing/TS-T320_fused-sh-color/PROTOCOL.md) | [Color fusion](../Testing/TS-T320_fused-sh-color/RESULT.md) exact, 23 of 24 relative blocks passed. DSCF5811 reduced block 2 failed spread and p95. |
| 2026-12-14 | [TS-T319, Tile-major raster dispatch](../Testing/TS-T319_tile-major-raster/PROTOCOL.md) | [Tile-major](../Testing/TS-T319_tile-major-raster/RESULT.md) passed all 24 paired comparisons. Reference p95 missed 50 ms in one block. |
| 2026-12-14 | [TS-T318, Broader private forward workload screen](../Testing/TS-T318_forward-workload-screen/PROTOCOL.md) | [Results](../Testing/TS-T318_forward-workload-screen/RESULT.md) matched all views and passed 24 relative comparisons. Only 2/12 full-size medians reached 50 ms. |
| 2026-12-14 | [TS-T317, half-power parity](../Testing/TS-T317_half-power-parity/PROTOCOL.md) | [Runtime FAIL](../Testing/TS-T317_half-power-parity/attempt-02-report.md). All 27 half-power cases passed. Two other exponents failed exact zero. |
| 2026-12-14 | [TS-T316, conservative emission](../Testing/TS-T316_conservative-rectangle-emission/PROTOCOL.md) | [Original](../Testing/TS-T316_conservative-rectangle-emission/RESULT.md) and [replica](../Testing/TS-T316_conservative-rectangle-emission/REPLICATION.md) matched exact outputs. Paired median reductions 15.7–25.0% and 14.3–21.7%. No promotion. |
| 2026-12-13 | [TS-T315, stock round attribution](../Testing/TS-T315_stock-round-attribution/PROTOCOL.md) | [Both replays](../Testing/TS-T315_stock-round-attribution/RESULT.md) first missed at 3315. Largest decline to 3570. Keep pruning fixed and TS-T310 held. |
| 2026-12-11 | [TS-T311, Bonsai 4K prune attribution](multi-agent-engineering/24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md) | Attempt 03 completed the Metal replay and independent verification. Both quality misses precede stock pruning. TS-T310 remains on HOLD. |
| 2026-12-11 | [TS-T312, standalone Metal fixture endpoint](../Testing/TS-T312_public-metal-forward/REVIEW.md) | [Cutoff readback](../Testing/TS-T312_public-metal-forward/cutoff-RESULT.md) localized the false blend to one ULP of powered coverage. Offline build blocked. |
| 2026-12-11 | [TS-T313, tile-list stage attribution](../Testing/TS-T313_tilelist-stage-attribution/PROTOCOL.md) | Six diagnostic pairs matched. SIMD medians 61.73 and 69.04 ms. [Independent readback](../Testing/TS-T313_tilelist-stage-attribution/readback.json) |
| 2026-12-11 | [TS-T314, step-3061 quality attribution](../Testing/TS-T314_3061-quality-attribution/PROTOCOL.md) | 24 development renders passed independent readback. Both lineages cleared the DSCF5566 floor at 3061. |
| 2026-12-08 | [Backward numerical isolation, TS-T297–TS-T302](reports/2026-12-08_SIMD_BACKWARD_ISOLATION.md) | Fixed-state parity passed. Bounded native rounding reproduced. The ten-step screen triggered review and public source provenance remains open. |
| 2026-12-07 | [TS-T296–TS-T300, first training divergence and Metal source audit](reports/2026-12-07_SIMD_FIRST_DIVERGENCE.md) | Shared-state forward parity reproduced. CPU Adam replay and private Metal host build passed. Training qualification and public source clearance remain open. |
| 2026-12-07 | [Fork migration and expanded SIMD qualification](reports/2026-12-07_FORK_AND_SIMD.md) | Sustained rendering passed. Matched training showed lower step latency and unresolved parameter drift. |
| 2026-12-07 | [Initial isolated SIMD qualification](reports/Testing/dec07_simd_qualification_v1/completed/REPORT.md) | Synthetic, gradient and paired quiet timing results. |
| 2026-12-04 | [Held-out Bonsai baseline and resume](reports/diagnostics/dec04_heldout/REPORT.md) | Training-only reconstruction and resumable baseline validated. |

Older evidence remains in the [research report collection](reports/) and [archive index](ARCHIVE_INDEX.md).
