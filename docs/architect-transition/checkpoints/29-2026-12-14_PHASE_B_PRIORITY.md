# Phase B takes priority · December 14, 2026 Pacific

The owner requested a stronger initial push on real-time Metal rendering. [Active roadmap](../04-ADAPTIVE-PHASES-ROADMAP.md) · [Prior checkpoint](28-2026-12-14_STOCK_REPLAY_AND_METAL.md) · [Rebuild, timing and independent receipts](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/92fe7aad8d49a5868b71c4550fff1b5b1c303143/Testing/TS-T316_conservative-rectangle-emission/REPLICATION.md)

## Decision

Give Phase B first access to engineering and GPU capacity. Keep Phase A queued for the paired stock observations around 3,099 and 3,416. Do not open TS-T310 or the 37 final views. Revisit priorities after the representative rendering screen or if evidence changes the opportunity.

## TS-T316 independent replication

A non-author reproduced the private binary byte for byte on the same M4. Parity-02 and timing-02 deferred under the GPU-only policy. Parity-03 matched both original camera records exactly. Timing-03 cut median latency by 14.34–21.70% across four paired blocks. A second worker and the lead recomputed all timing gates. Candidate medians were 47.76 and 50.05 ms on DSCF5811, 52.45 and 52.50 ms on DSCF5634. Only one cleared 50 ms. Keep the candidate private. No sustained performance or production claim. The lease was released. Historical evidence, runtime and protected baselines remain in place.

## Next Phase B work

From the physical checkout, verify the sealed receipts before designing the next protocol.

```sh
p=Testing/TS-T316_conservative-rectangle-emission
shasum -a 256 "$p/parity-03/evaluation/summary.json" "$p/timing-03/evaluation/summary.json"
```

Expect 4c3cde614ee85ab262635b2da32bbfb104d0b6caed1d571e9e100cc5b5f5f012 then 6eb4febf389100a3fb773cdd6654aaeae160cdd636aa08462b586bad5880b3b6. Stop on mismatch. Reconcile the live register through TS-T317 before allocating a new ID. Predeclare at least five development views, two supported resolutions, motion, dense and fallback cases. Retain the reference workload at 780×520. Separate the 50 ms target from relative SIMD improvement. Measure setup, sorting, list construction, rasterization and synchronization alongside separate plain full-forward blocks. The partial wrapper timings leave much of the frame unattributed. Select one bottleneck from the measurements. Keep TS-T317 negative controls and source clearance on the public path.
