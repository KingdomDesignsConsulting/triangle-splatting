# TS-T318 · Broader private forward screen

Frozen December 14, 2026 Pacific on experiment/ts-t301-backward-isolation from 92fe7aad8d49a5868b71c4550fff1b5b1c303143. Phase B has priority. Private Metal experiment on M4. Keep build derivatives, source under review and raw outputs local. No production changes, training or final camera use.

## Questions and controls

Does TS-T316 retain exact forward behavior, improve latency over SIMD within its resource bounds and meet a 50 ms median on every selected 780×520 workload? Decide these separately. An adverse block counts, including a slow reference or capacity fallback. Neither the small study nor a fast median establishes sustained application FPS.

Use the [independent rebuild](../TS-T316_conservative-rectangle-emission/REPLICATION.md) build-03 aab409687a72a9baab93f9981a81950ab41c38c57306f07e77c21b378b8d6772, manifest 54e9960a762c81ac8a98b754ca6e65ca4d93ee80a3e85792e47e4da9a5f63f4b and private runner b5a6ee9d73329f796732dec4a67836480f28e75cfd5f35c186d2860d3082081b as reference. Recheck all TS-T313 input pins, original and SIMD binaries, 276,454-triangle refined checkpoint, cameras and training split. Freeze the new runner by digest before launch.

In order, use DSCF5811, DSCF5634, DSCF5566, DSCF5618, DSCF5697 and DSCF5776 at 780×520 then 585×390. First two preserve the replicated anchors. Other training views expand camera coverage. Keep poses and FoV, scale raster dimensions only. Confirm train membership. No image loading from the 37 final views.

## Correctness first

* Repeat TS-T316 synthetic ordered membership tests including empty, ties or unordered ranks where present, SIMD tails and 4,096 dense entries. Require both excess cases (4,097 per tile and excessive total associations) rejected and explicit fallback to the unchanged SIMD path matching original ordered outputs. Unexpected errors must propagate. Record fallback separately and exclude it from candidate credit.
* Compare original, SIMD and rectangle exactly on full RGB, int32 ranges, ordered IDs and contribution traces sampled at 2,048 pixels per case with capacity 64. Verify original association counts 615,743 and 761,172 on the two reference anchors. Require all twelve cases. Repeat full RGB comparisons while cycling through the six cameras twice per resolution. This tests discrete motion, not a sustained flythrough.
* Stop on identity drift, numerical discrepancy, nonfinite values or incomplete output. Require independently reviewed parity summary bound to the timing run. A real-workload fallback blocks a general speed pass.

## Timing and attribution

Use [TS-T316 criteria](../TS-T316_conservative-rectangle-emission/PROTOCOL.md) on every workload. Compare SIMD then rectangle and rectangle then SIMD. Five warmups and twenty synchronized uninstrumented full-forward draws per arm per block with exact output checks. Keep all 960 observations. Each paired median must fall by at least 5% and by more than that workload's absolute SIMD median spread. Linear p95 may rise by at most 5%. Sampled peak driver and RSS growth each at most 64 MiB. Record tensor memory, thermal readings and run order. Score both resolutions separately. The primary 20 FPS budget requires every one of the twelve reference-size rectangle block medians ≤50 ms. Report p95 against 50 ms separately. Do not pool cases or count the smaller resolution toward the primary goal.

Collect three separate instrumented draws per arm per workload. Capture setup, sorting, list construction, rasterization, synchronization and output work where measurable. Distinguish nested or overlapping spans from additive segments. Prioritize the slowest reference-size cases by worse block median. Select a single measured opportunity for follow-up. Do not change thresholds or repeat completed comparisons to select a favorable result.

## Operations

Use physical Testing/TS-T318_forward-workload-screen for fresh attempts and confined caches. Use the existing triangle_splatting interpreter via Testing/run.py. Follow [GPU-only readiness](../TS-T315_stock-round-attribution/READINESS.md) and reserve the TS-T307 exclusive lock separately for parity and timing. Four samples 30 seconds apart, then eight consecutive one-second readings below 35% within 40 samples. Bound each attempt to 500 seconds readiness and 240 seconds worker time. Keep local evidence below 1 GiB. Preserve deferrals, failures and receipts. No process-name filters or intervention in sibling projects. The lead clears each GPU phase after review.
