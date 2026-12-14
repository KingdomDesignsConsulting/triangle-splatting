# TS-T332 · Adaptive native renderer selection

December 14, 2026 Pacific. **MISS** under the [registered protocol](PROTOCOL.md) at 8340b9c. All 24 images matched. Adaptive routing passed 11 of 16 comparisons. Changing views missed all four p95 gates and broad overlap missed one median gate. Isolate selection and repeated projection costs on fresh mixed-density poses with paired dense controls before changing the renderer.

## Method

The [Swift harness](profile/main.swift) reuses the TS-T330 modules, including the original dense path. The selector counts projected 16×16 tile references on CPU. Below 64 triangles or projected records it chooses dense. Otherwise it tiles only at or below both 65,536 references and 25% of possible memberships. Each synchronized draw includes the decision and any repeated projection, rendering, list work and RGBA readback. Hash and memory checks follow the timer. This measures neither presentation nor training.

The [build manifest](renderer/benchmark-01/manifest.json) pins inputs and toolchain. Use render332 --phase cpu before gated render332 --phase parity. The [independent CPU audit](quality/cpu-review.json) covered 12 boundary cases and six new poses on each of four 640×400 synthetic scenes. Seed 332202612. Small (24) and broad (120) chose dense, sparse (192) chose tiles. The changing scene (128) used tiled, dense, tiled, tiled, dense, tiled. Each broad view had 120,000 references. No list was truncated.

All 24/24 outputs matched dense Metal byte for byte. Maximum CPU difference was 1 code values. All 10 tiled lists matched ordered enumeration. Zero unexpected fallbacks. Verified 4992 hashes and routes including warmups. One project lock, GPU-only gate below 35%, four spaced observations and eight consecutive immediate samples. Worker time 7.601 seconds.

## Paired timings in milliseconds

Each workload ran dense 1, adaptive 1, adaptive 2, dense 2. The first 100 draws are a subset of 300 after 12 warmups per arm. Positive gain means faster. Counts show adaptive frames meeting 50, 33.33 and 16.67 ms respectively. Dense counts and full precision are in the [compact receipt](renderer/parity-01-compact.json).

| Scene | Frames | Pair | Median dense → adaptive | p95 dense → adaptive | Gain | Counts | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| small | 100 | 1 | 0.516 → 0.526 | 0.732 → 0.610 | -1.87% | 100/100/100 | pass |
| small | 100 | 2 | 0.521 → 0.518 | 0.608 → 0.580 | 0.56% | 100/100/100 | pass |
| small | 300 | 1 | 0.512 → 0.516 | 0.596 → 0.585 | -0.79% | 300/300/300 | pass |
| small | 300 | 2 | 0.514 → 0.512 | 0.588 → 0.558 | 0.29% | 300/300/300 | pass |
| sparse | 100 | 1 | 1.721 → 0.400 | 1.798 → 0.421 | 76.74% | 100/100/100 | pass |
| sparse | 100 | 2 | 1.724 → 0.385 | 1.829 → 0.440 | 77.66% | 100/100/100 | pass |
| sparse | 300 | 1 | 1.723 → 0.386 | 1.801 → 0.420 | 77.56% | 300/300/300 | pass |
| sparse | 300 | 2 | 1.732 → 0.383 | 1.824 → 0.431 | 77.87% | 300/300/300 | pass |
| broad | 100 | 1 | 1.528 → 1.557 | 1.622 → 1.686 | -1.86% | 100/100/100 | pass |
| broad | 100 | 2 | 1.596 → 1.539 | 1.768 → 1.653 | 3.59% | 100/100/100 | pass |
| broad | 300 | 1 | 1.530 → 1.536 | 1.642 → 1.658 | -0.35% | 300/300/300 | pass |
| broad | 300 | 2 | 1.380 → 1.538 | 1.771 → 1.642 | -11.41% | 300/300/300 | median |
| changing | 100 | 1 | 1.086 → 0.946 | 1.467 → 1.582 | 12.88% | 100/100/100 | tail |
| changing | 100 | 2 | 1.072 → 0.934 | 1.484 → 1.580 | 12.94% | 100/100/100 | tail |
| changing | 300 | 1 | 1.087 → 0.928 | 1.479 → 1.567 | 14.62% | 300/300/300 | tail |
| changing | 300 | 2 | 1.101 → 0.929 | 1.482 → 1.571 | 15.67% | 300/300/300 | tail |

Sparse and changing require at least 5% median improvement exceeding absolute dense spread. Control medians and all p95 values may regress at most 5%. Maximum sampled peak increases relative to the lower of first and matched dense were 0.203 MiB RSS and 0.000 MiB driver allocation, with 64 MiB allowed per metric. Every comparison must pass.

## Exploratory follow-up

In each 300-frame changing arm, take the 15 slowest draws by elapsed time. In adaptive arms 1 and 2 respectively, 14 and 15 came from zero-based pose 1. The remaining draw was pose 4. Both poses used dense after selection. Pose 1 also accounted for 13 and 14 of the slowest 15 draws in dense arms 1 and 2. On pose 1 the adaptive medians were 1.548 and 1.556 ms against 1.451 and 1.470 ms. A route switch, extra projection and inherent pose cost remain confounded. Broad dense medians also differed by 0.150 ms across arms. These observations explain the next diagnostic, without changing the registered verdict.

[Independent review](quality/parity-01-review.json) and lead recomputation used the private raw report SHA-256 ea5a2e8d925feb1bc1c14b69abdc771eb3a803946db68d389a7678b90b44414f. Preserve TS-T331’s seven timing misses and this complete screen. No retuning on these views. Keep the signed viewer dense. No production changes, new training permissions, public qualification or release.
