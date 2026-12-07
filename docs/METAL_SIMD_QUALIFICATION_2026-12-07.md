# Metal SIMD qualification, December 7, 2026

The public layout branch preserves the upstream source and uses repository-relative compatibility links. A fresh clone resolved all nine links and recursively initialized the rasterizer, GLM, and simple-knn submodules. The Apple Silicon renderer and its clean-install build qualification remain pending.

An isolated tile-list candidate passed exact forward and candidate-order checks on five additional Bonsai training cameras at two resolutions. Sampled contributor arrays agreed. The maximum candidate gradient difference was 1.08e-8 with an absolute tolerance of 1e-6 and a relative tolerance of 1e-5.

| Consecutive renders per arm | Original median | SIMD median | Reduction |
|---:|---:|---:|---:|
| 100 | 109.55 ms | 68.63 ms | 37.35% |
| 300 | 108.57 ms | 67.80 ms | 37.55% |

These figures cover one fixed 780×520 camera and synchronized full forward passes. The second block reversed the arm order. Sampled output RGB matched exactly and reported MPS driver memory stayed constant after warmup.

A 50-step matched training comparison measured original medians of 171.99 and 170.91 ms and an SIMD median of 153.91 ms. Camera order and optimizer counters matched. An original-versus-original repeat and the SIMD comparison both exceeded the predefined loss and parameter tolerances. The production candidate remains unqualified pending short-window controls that locate the first parameter drift.
