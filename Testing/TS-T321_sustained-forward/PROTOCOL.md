# TS-T321 · Sustained forward comparisons on independent builds

December 14, 2026 Pacific. Private M4 inference research from fc8959e0 and the [TS-T320 results](../TS-T320_fused-sh-color/RESULT.md). No training, final views, app FPS, redistribution or integration. TS-T320 failed one reduced-size block. This different workload does not replace or reverse its verdict.

## Frozen questions

Do the raster and color changes retain their benefits over longer blocks of synchronized frames? Can they meet 50 ms at the median and p95 throughout a sequence of training cameras and at the fixed view where the color path missed its spread and p95 criteria? Report 33.33 ms separately. Single-device evidence only.

Use a non-author rebuild from the frozen private inputs for TS-T316 rectangle, TS-T319 row control and tile dispatch, TS-T320 precise color. Permit adaptation of build paths only. Verify generated source, compiler settings, embedded kernels, module names, digests and fresh absolute module paths with no prior imports. Original references and all protected historical evidence remain unchanged. Require [TS-T319](../TS-T319_tile-major-raster/PROTOCOL.md) and [TS-T320](../TS-T320_fused-sh-color/PROTOCOL.md) exactness against sealed results across all 12 cases, edge pixels, traces, raw color values, motion, synthetic and fallback tests. Bind TS-T320 parity 243ddccdb81bf05818fdac4b6dda9e16a6b770ac16f378c9c7c54609cd4a9612 and timing e647f607967c49c31c5b3b4159904ba912ba13fe4aa59b90edd5e67ca1886a64. Require independent parity review before timing.

## Two separate timed phases

* Small. Fixed DSCF5811 at 585×390. This is the prior adverse case.
* Motion. Cycle DSCF5811, DSCF5634, DSCF5566, DSCF5618, DSCF5697 and DSCF5776 at 780×520 in that order. Start each measured block at DSCF5811. This tests camera changes, not interpolated poses or a live app.

All arms use the fresh rectangle builder. A uses row-major raster and eager color. B uses tile-major raster and eager color. C uses tile-major raster and fused color. Compare in order ABC then CBA, separately under a new lease for each workload. After 12 warmups per arm per block measure 300 plain synchronized full-forward draws. Preserve all 1,800 durations per workload. Include the first 100 as a nested window, not an independent replicate. Log thermal readings, route, frame order and memory including 0, 100, 200 and 300. Compare exact RGB against sealed hashes outside timed regions on a prespecified sample covering every camera per block. Verify fused call counts and no actual fallback.

Compare A→B and B→C independently for the first 100 and all 300 within each paired block. Require median reduction ≥5% and greater than the absolute difference between comparator medians for that workload and window. Require linear p95 regression ≤5%, sampled peak driver and RSS growth each ≤64 MiB. Report each gate, tensor allocations, per-camera motion results, memory trend and budget attainment separately. All blocks and windows must pass for an across-workload relative claim. Never pool favorable and adverse blocks. Retain failures. Do not infer application FPS or qualification for other scenes.

Use physical TS-T321, confined caches and the existing triangle_splatting interpreter via Testing/run.py. Limit 150 seconds per build, 500 seconds readiness and 240 seconds worker per phase, 1 GiB local evidence total. Use the [GPU-only 35% policy](../TS-T315_stock-round-attribution/READINESS.md) and TS-T307 exclusive lock for each launch. Stop on unexpected fallback, invalid input or timing, nonfinite values, output drift, incomplete receipts or budget violation. Preserve readiness deferrals. Each completed workload stands regardless of outcome. After a pure performance miss, the other separately planned workload can proceed if correctness and safety remain intact.
