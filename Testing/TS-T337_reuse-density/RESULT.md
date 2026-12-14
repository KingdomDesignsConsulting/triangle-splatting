# TS-T337 · Projection reuse across scene densities

December 14, 2026 Pacific. **MISS for advancement** under the [registered protocol](PROTOCOL.md) at a7b9f53. Reuse missed the wider timing gates. Sparse median time fell 3.09% and 4.27% versus adaptive. Broad p95 rose 10.64% in one matched adaptive comparison. Broad medians rose 1.43% and 4.60% versus adaptive, both beyond control spread. Small adaptive median drift reached 15.24% and one reuse median exceeded that control by 11.83%. Sparse adaptive p95 drift reached 7.37%. Broad dense p95 drift reached 8.94%. Broad reuse median exceeded dense by 7.68% in pair two and p95 exceeded dense by 5.84% and 9.86%. These misses block advancement. Drift prevents attributing the flagged differences to projection reuse. The compact receipt’s PASS covers execution and memory only.

## Implementation

The [candidate](../TS-T336_projection-reuse/profile/Reuse.swift) constructs an immutable ProjectedDraw from a validated scene and dimensions. Selection, encoding and defensive dense fallback share its ordered records. The next draw starts fresh. The original [dense](../TS-T328_native-viewer/Sources/TriangleMetal/MetalRenderer.swift) and [tiled](../TS-T330_native-ordered-tiles/renderer/TiledRenderer.swift) shaders and ordered list algorithm are unchanged. The [harness](profile/main.swift) checks the actual projection count, decision, route, list and image outside the timer.

D uses dense Metal. A follows the adaptive policy. It skips the extra projection below 64 input triangles. R uses the candidate. The controls link the TS-T330 modules. R compiles alongside the harness and clears list state on dense draws. These are end-to-end comparisons. Compiler boundaries and state management limit attribution to projection cost alone.

## Timings

Three fresh synthetic scenes share six new 640×400 poses, seed 337202612. Small uses 24 triangles and stays dense, sparse uses 192 and selects tiles, broad uses 120 layers covering the viewport and stays dense with 120,000 references. Score each separately. The first round uses D1 A1 R1 R2 A2 D2. Twelve subsequent rounds rotate the first three paths by round modulo three and reverse that order for the second pair. All 234 blocks contain six warmups and 24 measured draws. Include selection, list construction, execution and synchronized readback. The first 100 are nested in 288. Each pose has 48 steady samples per arm. Each cell gives median / linear p95 in milliseconds.

| Arm | Startup 24 | First 100 | Steady 288 | Pose 0 | Pose 1 | Pose 2 | Pose 3 | Pose 4 | Pose 5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| small D1 | 0.647 / 0.746 | 0.386 / 0.487 | 0.474 / 0.606 | 0.457 / 0.590 | 0.498 / 0.598 | 0.457 / 0.611 | 0.462 / 0.590 | 0.503 / 0.640 | 0.469 / 0.583 |
| small A1 | 0.383 / 0.409 | 0.393 / 0.417 | 0.412 / 0.588 | 0.410 / 0.546 | 0.405 / 0.566 | 0.416 / 0.577 | 0.396 / 0.533 | 0.424 / 0.634 | 0.415 / 0.646 |
| small R1 | 0.386 / 0.404 | 0.387 / 0.500 | 0.461 / 0.590 | 0.410 / 0.584 | 0.461 / 0.601 | 0.477 / 0.590 | 0.417 / 0.575 | 0.500 / 0.610 | 0.452 / 0.587 |
| small R2 | 0.384 / 0.406 | 0.391 / 0.477 | 0.482 / 0.576 | 0.488 / 0.562 | 0.491 / 0.538 | 0.490 / 0.586 | 0.478 / 0.576 | 0.502 / 0.596 | 0.466 / 0.526 |
| small A2 | 0.392 / 0.422 | 0.389 / 0.475 | 0.475 / 0.597 | 0.484 / 0.598 | 0.455 / 0.589 | 0.479 / 0.579 | 0.450 / 0.590 | 0.472 / 0.624 | 0.477 / 0.588 |
| small D2 | 0.381 / 0.465 | 0.390 / 0.447 | 0.481 / 0.591 | 0.485 / 0.586 | 0.489 / 0.592 | 0.484 / 0.571 | 0.480 / 0.592 | 0.506 / 0.612 | 0.475 / 0.581 |
| sparse D1 | 1.735 / 1.888 | 1.024 / 1.120 | 1.065 / 1.750 | 1.080 / 1.746 | 1.056 / 1.734 | 1.081 / 1.834 | 1.033 / 1.697 | 1.060 / 1.706 | 1.052 / 1.758 |
| sparse A1 | 0.392 / 0.483 | 0.338 / 0.368 | 0.355 / 0.504 | 0.356 / 0.431 | 0.348 / 0.437 | 0.357 / 0.595 | 0.354 / 0.664 | 0.355 / 0.780 | 0.356 / 0.496 |
| sparse R1 | 0.368 / 0.464 | 0.331 / 0.357 | 0.344 / 0.434 | 0.345 / 0.391 | 0.343 / 0.423 | 0.352 / 0.477 | 0.344 / 0.432 | 0.342 / 0.400 | 0.343 / 0.486 |
| sparse R2 | 0.404 / 0.435 | 0.333 / 0.367 | 0.334 / 0.378 | 0.336 / 0.373 | 0.329 / 0.358 | 0.339 / 0.380 | 0.332 / 0.365 | 0.337 / 0.388 | 0.336 / 0.384 |
| sparse A2 | 0.373 / 0.388 | 0.337 / 0.364 | 0.349 / 0.470 | 0.349 / 0.415 | 0.344 / 0.396 | 0.352 / 0.518 | 0.349 / 0.519 | 0.350 / 0.452 | 0.353 / 0.503 |
| sparse D2 | 1.054 / 1.193 | 1.026 / 1.102 | 1.062 / 1.735 | 1.085 / 1.747 | 1.062 / 1.685 | 1.076 / 1.715 | 1.054 / 1.702 | 1.060 / 1.764 | 1.050 / 1.765 |
| broad D1 | 0.871 / 0.903 | 0.895 / 1.144 | 0.917 / 1.130 | 0.928 / 1.108 | 0.892 / 1.067 | 0.928 / 1.082 | 0.928 / 1.073 | 0.876 / 1.135 | 0.935 / 1.183 |
| broad A1 | 0.926 / 1.426 | 0.939 / 1.257 | 0.924 / 1.169 | 0.935 / 1.196 | 0.876 / 1.116 | 0.952 / 1.135 | 0.929 / 1.132 | 0.879 / 1.036 | 0.944 / 1.746 |
| broad R1 | 1.036 / 3.261 | 0.927 / 1.309 | 0.937 / 1.196 | 0.972 / 1.219 | 0.887 / 1.115 | 0.942 / 1.153 | 0.933 / 1.164 | 0.881 / 1.189 | 0.958 / 1.196 |
| broad R2 | 0.966 / 2.750 | 0.974 / 1.447 | 0.975 / 1.353 | 0.996 / 1.563 | 0.924 / 1.362 | 0.985 / 1.229 | 0.976 / 1.176 | 0.944 / 1.158 | 0.986 / 1.741 |
| broad A2 | 0.983 / 3.293 | 0.931 / 1.456 | 0.932 / 1.223 | 0.967 / 1.215 | 0.910 / 1.137 | 0.943 / 1.289 | 0.920 / 1.224 | 0.865 / 1.099 | 0.958 / 1.353 |
| broad D2 | 0.893 / 0.911 | 0.896 / 1.269 | 0.905 / 1.231 | 0.923 / 1.230 | 0.866 / 1.098 | 0.905 / 1.059 | 0.897 / 1.237 | 0.854 / 1.047 | 0.919 / 1.275 |

Positive savings mean lower frame time with R. The final column requires both reductions to exceed the absolute control spread and drift no higher than 5%. Only the full steady windows decide advancement. A gain on one metric cannot offset a failed stability or regression check.

| Control | Metric | Spread µs | Drift | Pair 1 savings | Pair 2 savings | Directional gain |
|---|---|---:|---:|---:|---:|---|
| small A | median | 62.79 | 15.24% | -11.83% | -1.51% | no |
| small A | p95 | 9.94 | 1.69% | -0.41% | 3.55% | no |
| small D | median | 6.33 | 1.33% | 2.88% | -0.26% | no |
| small D | p95 | 15.13 | 2.56% | 2.63% | 2.45% | no |
| sparse A | median | 5.94 | 1.70% | 3.09% | 4.27% | yes |
| sparse A | p95 | 34.61 | 7.37% | 13.88% | 19.51% | no |
| sparse D | median | 2.65 | 0.25% | 67.69% | 68.54% | yes |
| sparse D | p95 | 15.21 | 0.88% | 75.18% | 78.21% | yes |
| broad A | median | 8.04 | 0.87% | -1.43% | -4.60% | no |
| broad A | p95 | 54.05 | 4.63% | -2.37% | -10.64% | no |
| broad D | median | 11.98 | 1.32% | -2.16% | -7.68% | no |
| broad D | p95 | 101.04 | 8.94% | -5.84% | -9.86% | no |

## Correctness and resources

Both adaptive paths matched all 18 dense outputs byte for byte. All six tiled lists per path matched ordered enumeration. Maximum CPU deviation was 1 on an 8-bit scale. No unexpected fallback. All 7020 hashes and routes, 4680 decisions and 2340 single projections passed. All 12 boundary tests passed and eight malformed inputs were rejected. Peak sampled growth was 0.141 MiB across RSS and driver allocation with 64 MiB allowed. Startup and warmups count for memory. The GPU gate recorded 0, 0, 0, 0 percent then 0, 0, 0, 0, 0, 0, 0, 0 percent under the project lock. Worker time 7.905 s.

The [build manifest](renderer/benchmark-01/manifest.json) pins the build for render337 --phase cpu and controller-gated --phase parity. See the [CPU review](quality/cpu-review.json), [compact data and frame budgets](renderer/parity-01-compact.json) and [independent verification](quality/parity-01-review.json). Private report SHA-256 e14742245cb38deff493de8f7a96687feb02eb335f582d37d40a35198662c1ac.

Test a shared encoder implementation with identical compiler boundaries for both controls and reuse. Isolate dense dispatch and list cleanup on fresh broad and small scenes before changing thresholds. Retain the dense viewer and all earlier misses. No release, training or production qualification.
