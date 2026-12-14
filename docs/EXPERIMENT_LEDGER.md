# Experiment ledger

| Date | Experiment | Result |
|---|---|---|
| 2026-12-11 | [TS-T311, Bonsai 4K prune attribution](multi-agent-engineering/24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md) | Attempt 03 completed the Metal replay and independent verification. Both quality misses precede stock pruning. TS-T310 remains on HOLD. |
| 2026-12-11 | [TS-T312, standalone Metal fixture endpoint](../Testing/TS-T312_public-metal-forward/REVIEW.md) | CPU qualification passed within frozen fixtures, including packing guard. Native GPU execution and offline artifact pending. |
| 2026-12-11 | [TS-T313, tile-list stage attribution](../Testing/TS-T313_tilelist-stage-attribution/PROTOCOL.md) | CPU preflight passed. Matched timing and stage measurements pending. |
| 2026-12-11 | [TS-T314, step-3061 quality attribution](../Testing/TS-T314_3061-quality-attribution/PROTOCOL.md) | CPU preflight passed. Two existing intermediate states are frozen for a gated 24-render comparison. |
| 2026-12-08 | [Backward numerical isolation, TS-T297–TS-T302](reports/2026-12-08_SIMD_BACKWARD_ISOLATION.md) | Fixed-state parity passed. Bounded native rounding reproduced. The ten-step screen triggered review and public source provenance remains open. |
| 2026-12-07 | [TS-T296–TS-T300, first training divergence and Metal source audit](reports/2026-12-07_SIMD_FIRST_DIVERGENCE.md) | Shared-state forward parity reproduced. CPU Adam replay and private Metal host build passed. Training qualification and public source clearance remain open. |
| 2026-12-07 | [Fork migration and expanded SIMD qualification](reports/2026-12-07_FORK_AND_SIMD.md) | Sustained rendering passed. Matched training showed lower step latency and unresolved parameter drift. |
| 2026-12-07 | [Initial isolated SIMD qualification](reports/Testing/dec07_simd_qualification_v1/completed/REPORT.md) | Synthetic, gradient and paired quiet timing results. |
| 2026-12-04 | [Held-out Bonsai baseline and resume](reports/diagnostics/dec04_heldout/REPORT.md) | Training-only reconstruction and resumable baseline validated. |

Older evidence remains in the [research report collection](reports/) and [archive index](ARCHIVE_INDEX.md).
