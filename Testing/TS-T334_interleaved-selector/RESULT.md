# TS-T334 · Interleaved selector controls

December 14, 2026 Pacific. **PASS for diagnostic execution** under the [registered protocol](PROTOCOL.md). Adaptive median time fell 23.49% and 22.27% on the new mixed scene. Neither extra projection, selection nor previous route had a consistent measurable median cost on the two dense poses. Dense median drift fell to 2.09%. Dense p95 differed by 38.15%, so the slow-frame cause remains unresolved. Both adaptive p95 measurements fell within 105% of matched dense. In an exploratory check, all 15 slowest measured D1 draws occurred in its first 24-draw block. This localizes the baseline disturbance in time without identifying the cause. Every sample remains in the registered analysis.

## Measurements

The [Swift harness](profile/main.swift) used unchanged TS-T330 modules and the TS-T332 policy. One new 128-triangle synthetic scene, seed 334202612, six new 640×400 views. Poses 1 and 4 use dense after a tiled pose under adaptive selection. Each of 12 rounds rotates D P S A left by its zero-based index modulo four for pair 1 and reverses that order for pair 2. Each of the 96 blocks contains six warmups and 24 measured draws. Warmups enter only the memory and correctness checks. Timings include execution and readback. Image hashes, decision checks and memory samples follow the timer.

D renders dense. P adds a redundant projection to D. S runs the entire selector including projection before always rendering dense. A follows the selector. The rows pool all blocks by arm. The receipt preserves execution order. Each cell shows median / p95 in milliseconds. The first 100 are nested in the full 288. Each target pose contributed 48 measured draws.

| Arm | First 100 | Full 288 | Pose 1 | Pose 4 |
|---|---:|---:|---:|---:|
| D1 | 1.224 / 2.536 | 1.127 / 1.983 | 1.431 / 2.658 | 1.372 / 2.485 |
| P1 | 1.188 / 1.640 | 1.147 / 1.464 | 1.413 / 1.688 | 1.357 / 1.553 |
| S1 | 1.139 / 1.447 | 1.126 / 1.448 | 1.417 / 1.506 | 1.347 / 1.442 |
| A1 | 0.851 / 1.440 | 0.863 / 1.442 | 1.422 / 1.512 | 1.351 / 1.442 |
| A2 | 0.835 / 1.437 | 0.858 / 1.446 | 1.427 / 1.504 | 1.333 / 1.443 |
| S2 | 1.134 / 1.444 | 1.118 / 1.448 | 1.426 / 1.493 | 1.353 / 1.450 |
| P2 | 1.107 / 1.435 | 1.119 / 1.448 | 1.424 / 1.511 | 1.357 / 1.444 |
| D2 | 1.095 / 1.426 | 1.104 / 1.436 | 1.408 / 1.498 | 1.338 / 1.437 |

## Paired differences

Microseconds for first / second pair, positive means slower. Arrows require both differences to exceed absolute dense spread in the same direction. Drift above 5% suppresses attribution. The first 100 are descriptive. These are differences of statistics from separate runs. They do not directly measure isolated CPU or GPU stages.

| Sample | Metric | D spread | P−D | S−P | S−D | A−D | A−S |
|---|---|---:|---:|---:|---:|---:|---:|
| 100 | median | 128.71 drift | -36.23 / 12.17 | -48.38 / 26.17 | -84.60 / 38.33 | -372.81 / -259.98 | -288.21 / -298.31 |
| 100 | p95 | 1109.62 drift | -895.97 / 8.07 | -192.67 / 9.92 | -1088.65 / 17.99 | -1096.08 / 10.22 | -7.44 / -7.77 |
| 288 | median | 23.13 | 19.65 / 14.27 | -21.61 / -0.40 | -1.96 / 13.87 | -264.88 / -245.94 ↓ | -262.92 / -259.81 ↓ |
| 288 | p95 | 547.70 drift | -519.66 / 12.61 | -16.07 / -0.14 | -535.73 / 12.48 | -541.28 / 10.91 | -5.56 / -1.57 |
| pose1 | median | 22.73 | -17.67 / 15.37 | 3.67 / 2.04 | -14.00 / 17.42 | -8.94 / 18.44 | 5.06 / 1.02 |
| pose1 | p95 | 1159.91 drift | -970.35 / 12.61 | -181.97 / -17.76 | -1152.33 / -5.15 | -1145.97 / 5.58 | 6.35 / 10.73 |
| pose4 | median | 33.62 | -14.33 / 19.19 | -10.15 / -4.31 | -24.48 / 14.87 | -20.98 / -5.13 | 3.50 / -20.00 |
| pose4 | p95 | 1048.29 drift | -931.85 / 7.06 | -111.19 / 6.16 | -1043.03 / 13.21 | -1043.39 / 6.45 | -0.36 / -6.76 |

A−S compares different renderer mixes across all poses. Only on dense targets does it compare identical current paths following different prior work, including verification and resource state. The comparison cannot identify individual GPU, driver or wait costs. No threshold changes or adoption. Preserve [TS-T333’s drift finding](../TS-T333_selector-attribution/RESULT.md) and TS-T332’s five timing misses and keep the app dense. Separate startup and steady-state costs prospectively on new inputs before changing the selector.

## Verification

All 12 boundaries passed. All six frames matched dense Metal byte for byte, CPU difference at most 1 on an 8-bit scale. All four ordered lists matched. No unexpected fallback. Verified 2880 routes and outputs, 720 extra projection counts and 1440 decisions. Largest sampled increase in RSS or driver allocation was 0.125 MiB against a 64 MiB limit.

Readiness samples were 0, 0, 0, 0 percent followed by 0, 0, 0, 0, 0, 0, 0, 0 percent under the project lock. Worker ran 4.401 s. Use render334 --phase cpu first and --phase parity only under the GPU controller. The [build manifest](renderer/benchmark-01/manifest.json), [CPU audit](quality/cpu-review.json), [compact metrics including frame budgets](renderer/parity-01-compact.json) and [independent review](quality/parity-01-review.json) preserve the evidence. Raw private report SHA-256 5c70be9413fa07407b061f0602b1e4b8706d42099e0e7fb5f3c6922bb83fef50.
