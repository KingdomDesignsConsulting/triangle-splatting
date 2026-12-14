# Experiment ledger

| Date | Experiment | Result |
|---|---|---|
| 2026-12-14 | [TS-T317, half-power parity](../Testing/TS-T317_half-power-parity/PROTOCOL.md) | Preserve the cutoff branch and all existing tests. |
| 2026-12-14 | [TS-T316, conservative emission](../Testing/TS-T316_conservative-rectangle-emission/PROTOCOL.md) | Verify exact list and output order before timing. |
| 2026-12-13 | [TS-T315, stock round attribution](../Testing/TS-T315_stock-round-attribution/PROTOCOL.md) | CPU plan passed for 3315, 3570, 3825 and 4000. GPU replay pending. TS-T310 remains held. |
| 2026-12-11 | [TS-T311, Bonsai 4K prune attribution](multi-agent-engineering/24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md) | Attempt 03 completed the Metal replay and independent verification. Both quality misses precede stock pruning. TS-T310 remains on HOLD. |
| 2026-12-11 | [TS-T312, standalone Metal fixture endpoint](../Testing/TS-T312_public-metal-forward/REVIEW.md) | CPU reproduced. Runtime-source canary failed at the fractional alpha cutoff. Offline shader build blocked. |
| 2026-12-11 | [TS-T313, tile-list stage attribution](../Testing/TS-T313_tilelist-stage-attribution/PROTOCOL.md) | Six diagnostic pairs matched. SIMD medians 61.73 and 69.04 ms. [Independent readback](../Testing/TS-T313_tilelist-stage-attribution/readback.json) |
| 2026-12-11 | [TS-T314, step-3061 quality attribution](../Testing/TS-T314_3061-quality-attribution/PROTOCOL.md) | 24 development renders passed independent readback. Both lineages cleared the DSCF5566 floor at 3061. |
| 2026-12-08 | [Backward numerical isolation, TS-T297–TS-T302](reports/2026-12-08_SIMD_BACKWARD_ISOLATION.md) | Fixed-state parity passed. Bounded native rounding reproduced. The ten-step screen triggered review and public source provenance remains open. |
| 2026-12-07 | [TS-T296–TS-T300, first training divergence and Metal source audit](reports/2026-12-07_SIMD_FIRST_DIVERGENCE.md) | Shared-state forward parity reproduced. CPU Adam replay and private Metal host build passed. Training qualification and public source clearance remain open. |
| 2026-12-07 | [Fork migration and expanded SIMD qualification](reports/2026-12-07_FORK_AND_SIMD.md) | Sustained rendering passed. Matched training showed lower step latency and unresolved parameter drift. |
| 2026-12-07 | [Initial isolated SIMD qualification](reports/Testing/dec07_simd_qualification_v1/completed/REPORT.md) | Synthetic, gradient and paired quiet timing results. |
| 2026-12-04 | [Held-out Bonsai baseline and resume](reports/diagnostics/dec04_heldout/REPORT.md) | Training-only reconstruction and resumable baseline validated. |

Older evidence remains in the [research report collection](reports/) and [archive index](ARCHIVE_INDEX.md).
