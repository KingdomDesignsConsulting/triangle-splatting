# TS-T317 · The half-power fix passes its target and misses two other cutoffs

December 14, 2026 Pacific. **Overall synthetic parity FAIL.** On Apple M4, replacing the power operation with square root only for exact binary32 sigma 0.5 restored the skip, skip, blend behavior. Runtime-source Metal passed all 20 original tests across 45 invocations, 25 canaries and forced unavailability. Maximum absolute difference in the original oracle comparisons was 5.960464477539063e-8. The original tolerances and exact zero checks stayed in effect.

| Added controls | CPU | Metal runtime |
|---|---:|---:|
| Original three opacity words at sigma 0.5 | 3/3 | 3/3 |
| Eight normalized distances at sigma 0.5, three opacity words each | 24/24 | 24/24 |
| Four other exponents, three opacity words each | 12/12 | 10/12 |

At normalized distance 0.5, two inputs still contributed red at the inclusive threshold word 3b808081 when the oracle required exact zero. Both actual trace words were 070c6045 instead of 050c5d1f. The failing binary32 sigma and opacity pairs were 3effffff with 3bb5baae, and 3f400000 with 3bd81d1a. The former exponent immediately precedes 0.5 and the latter equals 0.75. Both use the retained power path. These measurements expose residual non-half failures. Without a direct comparison to the original shader on these two packets they cannot establish whether the candidate introduced those failures.

Keep the exact cutoff and do not promote this candidate. Next, run the same two packets and their adjacent controls through the preserved original and capture powered coverage and product bits before deciding on a broader change. Offline artifacts, source clearance, representative workloads and release qualification remain open.

## Reproduction record

The first attempt stopped before dispatch. The owner changed the readiness policy to GPU utilization only with both thresholds strictly below 35 percent. Attempt 02 passed on the first spaced window at 10, 10, 21 and 18 percent, then 0, 2, 0, 2, 0, 2, 2 and 15 percent. Controller completion and numerical parity were recorded separately. All input hashes revalidated. All jobs exited and the GPU lease was released. No installation, production modification or historical overwrite occurred.

The physical checkout used the existing triangle_splatting Python and caches confined to TS-T317. This historical attempt name is sealed.

    t=Testing/TS-T317_half-power-parity
    host="$PWD/$t/fixture/Testing/TS-T312_public-metal-forward/build/half/forward"
    export TS317_LT35_PINS=c5bf2ea504e508dcf8c12adaaff36050ec989844b94b23429ccd00abd1656e19
    python -B Testing/run.py "$t/controller_lt35.py" --host "$host" --run attempt-02

| Evidence | SHA-256 |
|---|---|
| Frozen protocol | 89ae1afe7d0d77c5d35c8228b11c6fda0a9d1e46dfb4436e051bf4a4198f0237 |
| Controller | 33c639b8ff667f469f34b56b3c7b95b8fea51b12b6d526425d37f123b72e3463 |
| Readiness adapter | 5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303 |
| CPU receipt | 0923cedbfe851a22decd522a0f674eb0d7cc473fdf975fc3fb174019a913d97f |
| Runtime receipt | 76be9e54478efc11043ef1cb8448c88725f54ce7db8c793b1d3d8723bf3d5a41 |
| Controller receipt | f91612b1d9aaabce4de1ce38270466fffa637df727074b7ca9f582f6e95c1f83 |
