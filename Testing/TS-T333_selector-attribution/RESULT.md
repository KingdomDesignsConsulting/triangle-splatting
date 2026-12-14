# TS-T333 · Selector cost attribution

December 14, 2026 Pacific. **PASS for diagnostic execution** under the [registered protocol](PROTOCOL.md). Dense control drift blocked aggregate attribution. Neither dense pose showed a consistent median effect. The two 300-frame dense controls differed by 8.21% at the median and 29.34% at p95. Both adaptive p95 values came within 105% of their matched controls. Dense pose p95 drift exceeded 48% on both targets. The selector and prior route effects changed sign between pairs.

## Measurements

The [Swift harness](profile/main.swift) used unchanged TS-T330 modules and the TS-T332 policy. One new 128-triangle synthetic scene, seed 333202612, six new 640×400 views. Poses 1 and 4 use dense after a tiled pose under adaptive selection. Each arm starts with 12 warmups. Timings include execution and readback. Image hashes, decision checks and memory samples follow the timer.

D renders dense. P adds a redundant projection to D. S runs the entire selector including projection before always rendering dense. A follows the selector. Arms ran in the order below. Each cell shows median / p95 in milliseconds. The first 100 are nested in the full 300. Each target pose contributed 50 measured draws.

| Arm | First 100 | Full 300 | Pose 1 | Pose 4 |
|---|---:|---:|---:|---:|
| D1 | 1.436 / 2.178 | 1.166 / 1.802 | 1.440 / 2.230 | 1.369 / 2.061 |
| P1 | 1.075 / 1.400 | 1.078 / 1.401 | 1.386 / 1.441 | 1.326 / 1.377 |
| S1 | 1.090 / 1.423 | 1.087 / 1.420 | 1.395 / 1.486 | 1.340 / 1.431 |
| A1 | 0.842 / 1.406 | 0.842 / 1.406 | 1.393 / 1.436 | 1.329 / 1.388 |
| A2 | 0.836 / 1.410 | 0.833 / 1.410 | 1.390 / 1.467 | 1.329 / 1.395 |
| S2 | 1.095 / 1.395 | 1.087 / 1.398 | 1.385 / 1.436 | 1.325 / 1.394 |
| P2 | 1.087 / 1.451 | 1.089 / 1.425 | 1.391 / 1.480 | 1.331 / 1.464 |
| D2 | 1.075 / 1.402 | 1.077 / 1.393 | 1.376 / 1.443 | 1.316 / 1.389 |

## Paired differences

Microseconds for first / second pair, positive means slower. Arrows require both differences to exceed absolute dense spread in the same direction. Drift above 5% suppresses attribution. The first 100 are descriptive. These are differences of statistics from separate runs. They do not directly measure isolated CPU or GPU stages.

| Sample | Metric | D spread | P−D | S−P | S−D | A−D | A−S |
|---|---|---:|---:|---:|---:|---:|---:|
| 100 | median | 360.27 drift | -360.56 / 12.02 | 14.71 / 7.44 | -345.85 / 19.46 | -593.33 / -239.40 | -247.48 / -258.85 |
| 100 | p95 | 776.42 drift | -778.44 / 48.93 | 23.77 / -55.13 | -754.67 / -6.20 | -771.78 / 8.03 | -17.11 / 14.23 |
| 300 | median | 88.42 drift | -88.29 / 11.77 | 9.17 / -1.92 | -79.13 / 9.85 | -323.56 / -244.48 | -244.44 / -254.33 |
| 300 | p95 | 408.78 drift | -401.23 / 31.29 | 19.55 / -26.97 | -381.68 / 4.33 | -396.35 / 16.82 | -14.67 / 12.50 |
| pose1 | median | 64.19 | -54.67 / 14.81 | 9.00 / -5.79 | -45.67 / 9.02 | -47.69 / 14.06 | -2.02 / 5.04 |
| pose1 | p95 | 787.38 drift | -788.69 / 36.86 | 44.82 / -43.79 | -743.87 / -6.93 | -794.00 / 24.48 | -50.13 / 31.41 |
| pose4 | median | 52.71 | -43.42 / 14.73 | 14.21 / -5.73 | -29.21 / 9.00 | -40.44 / 13.23 | -11.23 / 4.23 |
| pose4 | p95 | 672.45 drift | -683.89 / 75.03 | 53.94 / -69.41 | -629.95 / 5.62 | -673.57 / 6.33 | -43.62 / 0.71 |

A−S compares different renderer mixes across all poses. Only on dense targets does it compare identical current paths following different prior work, including verification and resource state. The comparison cannot identify individual GPU, driver or wait costs. No threshold changes or adoption. Preserve TS-T332’s five timing misses and keep the app dense. Use short counterbalanced blocks on fresh poses to reduce timing drift.

## Verification

All 12 boundaries passed. All six frames matched dense Metal byte for byte, CPU difference at most 1 code values. All four ordered lists matched. No unexpected fallback. Verified 2496 routes and outputs, 624 extra projection counts and 1248 decisions. Largest sampled increase in RSS or driver allocation was 0.000 MiB against a 64 MiB limit.

Readiness samples were 0, 0, 0, 0 percent followed by 0, 0, 0, 0, 0, 0, 0, 0 percent under the project lock. Worker ran 3.765 s. Use render333 --phase cpu first and --phase parity only under the GPU controller. The [build manifest](renderer/benchmark-01/manifest.json), [CPU audit](quality/cpu-review.json), [compact metrics including frame budgets](renderer/parity-01-compact.json) and [independent review](quality/parity-01-review.json) preserve the evidence. Raw private report SHA-256 ab83d5a9d7c6bd95ba17e52553856eb38da1af8d1130bcce5882e273a447e89e.
