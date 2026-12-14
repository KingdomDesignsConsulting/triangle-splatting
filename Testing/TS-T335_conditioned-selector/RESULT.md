# TS-T335 · Conditioned selector controls

December 14, 2026 Pacific. **PASS for diagnostic execution** under the [registered protocol](PROTOCOL.md). Extra projection increased aggregate p95 in both pairs. Neither dense pose showed a consistent additional cost from the prior route. Dense control drift was 0.74% at the median and 1.12% at p95. Adaptive median time fell 24.33% and 25.12% while p95 rose 2.29% and 1.94%, inside the 5% limit. Adding projection alone raised aggregate p95 by 26.90 and 51.99 µs. The full selector before dense raised it by 30.51 and 43.39 µs. The additional membership calculation showed no consistent aggregate effect. No individual dense pose showed a directional p95 effect. Projection is a candidate for reuse. These data cannot establish the cause of TS-T332’s earlier misses.

## Measurements

The [Swift harness](profile/main.swift) used unchanged TS-T330 modules and the TS-T332 policy. One new 128-triangle synthetic scene, seed 335202612, six new 640×400 views. Poses 1 and 4 use dense after a tiled pose under adaptive selection. A separate startup round uses the unrotated order. Each of 12 subsequent rounds rotates D P S A left by its zero-based index modulo four for pair 1 and reverses that order for pair 2. Each of the 104 blocks contains six warmups and 24 measured draws. Warmups enter only the memory and correctness checks. Timings include execution and readback. Image hashes, decision checks and memory samples follow the timer.

D renders dense. P adds a redundant projection to D. S runs the entire selector including projection before always rendering dense. A follows the selector. The rows separate startup and pool the remaining blocks by arm. The receipt preserves execution order. Each cell shows median / p95 in milliseconds. The first 100 are nested in the full 288. Each target pose contributed 48 measured draws.

| Arm | Startup 24 | First 100 | Full 288 | Pose 1 | Pose 4 |
|---|---:|---:|---:|---:|---:|
| D1 | 1.779 / 2.187 | 1.121 / 1.403 | 1.130 / 1.436 | 1.370 / 1.463 | 1.373 / 1.468 |
| P1 | 1.679 / 2.212 | 1.130 / 1.462 | 1.140 / 1.463 | 1.399 / 1.474 | 1.404 / 1.480 |
| S1 | 1.170 / 1.466 | 1.141 / 1.405 | 1.136 / 1.466 | 1.377 / 1.475 | 1.392 / 1.478 |
| A1 | 0.885 / 1.425 | 0.856 / 1.473 | 0.855 / 1.469 | 1.389 / 1.478 | 1.415 / 1.477 |
| A2 | 0.833 / 1.422 | 0.835 / 1.448 | 0.840 / 1.447 | 1.371 / 1.470 | 1.374 / 1.478 |
| S2 | 1.121 / 1.396 | 1.137 / 1.473 | 1.124 / 1.463 | 1.387 / 1.467 | 1.383 / 1.483 |
| P2 | 1.115 / 1.377 | 1.149 / 1.443 | 1.140 / 1.472 | 1.393 / 1.481 | 1.384 / 1.486 |
| D2 | 1.137 / 1.385 | 1.094 / 1.421 | 1.122 / 1.420 | 1.375 / 1.437 | 1.388 / 1.446 |

The opening D1 block had a p95 of 2.187 ms compared with 1.436 ms after conditioning. D2 started later and measured 1.385 ms at startup and 1.420 ms after conditioning. Startup order limits direct comparisons. All 2,304 steady draws met 16.67 ms for this synthetic workload.

## Paired differences

Microseconds for first / second pair, positive means slower. Arrows require both differences to exceed absolute dense spread in the same direction. Drift above 5% suppresses attribution. The first 100 are descriptive. Startup covers one block per arm and includes order effects. These are differences of statistics from separate runs. They do not directly measure isolated CPU or GPU stages.

| Sample | Metric | D spread | P−D | S−P | S−D | A−D | A−S |
|---|---|---:|---:|---:|---:|---:|---:|
| 100 | median | 26.79 | 8.88 / 54.75 | 10.96 / -12.33 | 19.83 / 42.42 | -264.73 / -259.06 ↓ | -284.56 / -301.48 ↓ |
| 100 | p95 | 17.82 | 58.77 / 22.08 ↑ | -57.02 / 29.30 | 1.75 / 51.38 | 69.23 / 26.65 ↑ | 67.48 / -24.73 |
| 288 | median | 8.31 | 9.58 / 18.58 ↑ | -3.96 / -16.77 | 5.62 / 1.81 | -274.90 / -281.81 ↓ | -280.52 / -283.63 ↓ |
| 288 | p95 | 15.89 | 26.90 / 51.99 ↑ | 3.60 / -8.61 | 30.51 / 43.39 ↑ | 32.82 / 27.54 ↑ | 2.31 / -15.84 |
| pose1 | median | 4.92 | 29.31 / 18.23 ↑ | -21.90 / -6.29 ↓ | 7.42 / 11.94 ↑ | 19.04 / -3.62 | 11.62 / -15.56 |
| pose1 | p95 | 26.28 | 11.55 / 43.87 | 0.27 / -13.94 | 11.81 / 29.93 | 15.20 / 33.49 | 3.38 / 3.56 |
| pose4 | median | 15.04 | 31.15 / -3.67 | -11.71 / -1.23 | 19.44 / -4.90 | 42.77 / -13.54 | 23.33 / -8.65 |
| pose4 | p95 | 21.70 | 12.59 / 39.93 | -2.68 / -2.52 | 9.90 / 37.41 | 9.83 / 32.22 | -0.07 / -5.19 |

A−S compares different renderer mixes across all poses. Only on dense targets does it compare identical current paths following different prior work, including verification and resource state. The comparison cannot identify individual GPU, driver or wait costs. No threshold changes or adoption. Preserve [TS-T333’s drift finding](../TS-T333_selector-attribution/RESULT.md) and TS-T332’s five timing misses and keep the app dense. Test reusing one projection for selection and rendering on fresh scenes with separate startup and steady measurements.

## Verification

All 12 boundaries passed. All six frames matched dense Metal byte for byte, CPU difference at most 1 on an 8-bit scale. All four ordered lists matched. No unexpected fallback. Verified 3120 routes and outputs, 780 extra projection counts and 1560 decisions. Largest sampled increase in RSS or driver allocation was 0.125 MiB against a 64 MiB limit.

Readiness samples were 0, 0, 0, 0 percent followed by 0, 0, 0, 0, 0, 0, 0, 0 percent under the project lock. Worker ran 4.763 s. Use render335 --phase cpu first and --phase parity only under the GPU controller. The [build manifest](renderer/benchmark-01/manifest.json), [CPU audit](quality/cpu-review.json), [compact metrics including frame budgets](renderer/parity-01-compact.json) and [independent review](quality/parity-01-review.json) preserve the evidence. Raw private report SHA-256 368ece182def569b3c61abaf03ff8788df07ae031db3ecf1462154267f69bbdc.
