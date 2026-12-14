# TS-T336 · Single projection adaptive rendering

December 14, 2026 Pacific. **PASS for wider testing only** under the [registered protocol](PROTOCOL.md) at 2ae9566. Reuse reduced p95 by 0.50% and 0.72% versus the original adaptive path. Median changes were inconclusive. Median time versus A rose 2.40% in one pair and fell 0.98% in the other. Against dense, median time fell 28.86% and 30.63%. All control drift stayed below 1%.

## Implementation

The [candidate](profile/Reuse.swift) constructs an immutable ProjectedDraw from a validated scene and dimensions. Selection, encoding and defensive dense fallback share its ordered records. The next draw starts fresh. The original [dense](../TS-T328_native-viewer/Sources/TriangleMetal/MetalRenderer.swift) and [tiled](../TS-T330_native-ordered-tiles/renderer/TiledRenderer.swift) shaders and ordered list algorithm are unchanged. The [harness](profile/main.swift) checks the actual projection count, decision, route, list and image outside the timer.

D uses dense Metal. A selects the path then projects again for rendering. R uses the candidate. The controls link the TS-T330 modules. R compiles alongside the harness and clears list state on dense draws. These are end-to-end comparisons. Compiler boundaries and state management limit attribution to projection cost alone.

## Timings

One fresh synthetic 128-triangle scene, seed 336202612. Six 640×400 poses alternate between tiled and dense in the sequence T D T T D T. The first round uses D1 A1 R1 R2 A2 D2. Twelve subsequent rounds rotate the first three paths by round modulo three and reverse that order for the second pair. All 78 blocks contain six warmups and 24 measured draws. Include selection, list construction, execution and synchronized readback. The first 100 are nested in 288. Each pose has 48 steady samples per arm. Each cell gives median / linear p95 in milliseconds.

| Arm | Startup 24 | First 100 | Steady 288 | Pose 0 | Pose 1 | Pose 2 | Pose 3 | Pose 4 | Pose 5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D1 | 1.946 / 2.557 | 1.767 / 2.350 | 1.760 / 2.354 | 1.534 / 1.648 | 2.345 / 2.406 | 1.603 / 1.693 | 1.780 / 1.860 | 2.244 / 2.317 | 1.670 / 1.725 |
| A1 | 1.267 / 2.359 | 1.198 / 2.340 | 1.223 / 2.357 | 0.895 / 0.967 | 2.343 / 2.426 | 1.014 / 1.079 | 1.276 / 1.344 | 2.245 / 2.316 | 1.085 / 1.120 |
| R1 | 1.168 / 2.321 | 1.252 / 2.327 | 1.252 / 2.345 | 0.879 / 0.933 | 2.334 / 2.404 | 1.003 / 1.137 | 1.278 / 1.362 | 2.228 / 2.310 | 1.086 / 1.240 |
| R2 | 1.190 / 2.336 | 1.231 / 2.339 | 1.222 / 2.339 | 0.880 / 0.923 | 2.335 / 2.382 | 1.005 / 1.058 | 1.272 / 1.314 | 2.230 / 2.265 | 1.078 / 1.175 |
| A2 | 1.175 / 2.347 | 1.207 / 2.360 | 1.234 / 2.356 | 0.885 / 0.925 | 2.349 / 2.425 | 1.010 / 1.071 | 1.273 / 1.365 | 2.243 / 2.289 | 1.087 / 1.198 |
| D2 | 1.723 / 2.353 | 1.763 / 2.369 | 1.761 / 2.363 | 1.532 / 1.617 | 2.345 / 2.412 | 1.603 / 1.655 | 1.780 / 1.838 | 2.243 / 2.339 | 1.672 / 1.710 |

Positive savings mean lower frame time with R. The final column requires both reductions to exceed the absolute control spread and drift no higher than 5%. Only the full steady windows decide advancement.

| Control | Metric | Spread µs | Drift | Pair 1 savings | Pair 2 savings | Directional gain |
|---|---|---:|---:|---:|---:|---|
| A | median | 11.11 | 0.91% | -2.40% | 0.98% | no |
| A | p95 | 0.38 | 0.02% | 0.50% | 0.72% | yes |
| D | median | 1.17 | 0.07% | 28.86% | 30.63% | yes |
| D | p95 | 9.01 | 0.38% | 0.40% | 1.01% | yes |

## Correctness and resources

Both adaptive paths matched all six dense outputs byte for byte. All four tiled lists per path matched ordered enumeration. Maximum CPU deviation was 1 on an 8-bit scale. No unexpected fallback. All 2340 hashes and routes, 1560 decisions and 780 single projections passed. All 12 boundary tests passed and eight malformed inputs were rejected. Peak sampled growth was 0.156 MiB across RSS and driver allocation with 64 MiB allowed. Startup and warmups count for memory. The GPU gate recorded 0, 0, 0, 0 percent then 0, 0, 0, 0, 0, 0, 0, 0 percent under the project lock. Worker time 4.868 s.

The [build manifest](renderer/benchmark-01/manifest.json) pins the build for render336 --phase cpu and controller-gated --phase parity. See the [CPU review](quality/cpu-review.json), [compact data and frame budgets](renderer/parity-01-compact.json) and [independent verification](quality/parity-01-review.json). Private report SHA-256 6589c808ca9b5401011956dac605048de9bab40a5ca0e6424579ba9f0dfd72d8.

Test the frozen candidate on small, sparse and broad scenes. Retain the dense viewer and all earlier misses. No release, training or production qualification.
