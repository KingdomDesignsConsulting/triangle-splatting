# TS-T320 · Exact colors, one performance failure

December 14, 2026 Pacific. [Frozen protocol](PROTOCOL.md) at fc8959e0. See [host build](build/BUILD.md), [independent build checks](verify/build-review.json), [parity](verify/parity-01-review.json), [compact results](timing-01/compact.json) and [independent timing](verify/timing-01-review.json).

**Relative performance FAIL.** Keep the TS-T319 tile path with eager color as control. The fused path is experimental. No release or training inference. The host build logged Xcode event and cache warnings. A CPU test caught a reversed-block ordering bug in the assessment adapter. The corrected runner passed 18 tests before the first GPU launch.

The candidate evaluated spherical harmonic colors after unchanged normalization. All 56 synthetic cases, 7 guards and 9,952,344 real color words matched. All 12 cases matched on lists, sampled traces, raw native tensors and edge pixels. The camera-change sequence matched. No real fallback.

The lead and independent verifier recalculated all 24 paired blocks from 960 synchronized samples. Each cell shows the two block results in order, with times in ms.

| Camera and size | Control median | Candidate median | Candidate p95 | Median reduction |
|---|---:|---:|---:|---:|
| DSCF5811_780x520 | 46.25 / 45.44 | 37.12 / 37.90 | 43.74 / 46.24 | 19.73% / 16.60% |
| DSCF5634_780x520 | 49.05 / 47.70 | 39.62 / 40.57 | 44.20 / 43.04 | 19.23% / 14.94% |
| DSCF5566_780x520 | 44.68 / 45.08 | 35.88 / 38.29 | 39.81 / 39.58 | 19.68% / 15.07% |
| DSCF5618_780x520 | 50.76 / 48.03 | 37.58 / 38.09 | 40.73 / 42.66 | 25.97% / 20.70% |
| DSCF5697_780x520 | 47.62 / 52.58 | 42.54 / 42.95 | 49.94 / 46.97 | 10.67% / 18.32% |
| DSCF5776_780x520 | 49.00 / 46.76 | 37.68 / 36.48 | 47.05 / 39.32 | 23.10% / 22.00% |
| DSCF5811_585x390 | 42.64 / 38.97 | 34.21 / 35.59 | 37.69 / 50.03 | 19.78% / 8.66% |
| DSCF5634_585x390 | 44.31 / 45.46 | 35.37 / 35.01 | 39.18 / 37.89 | 20.18% / 22.98% |
| DSCF5566_585x390 | 45.35 / 46.97 | 33.57 / 35.03 | 35.13 / 40.69 | 25.97% / 25.42% |
| DSCF5618_585x390 | 48.22 / 46.30 | 36.63 / 38.03 | 42.41 / 40.81 | 24.05% / 17.86% |
| DSCF5697_585x390 | 49.31 / 49.69 | 42.21 / 36.40 | 52.33 / 44.24 | 14.40% / 26.74% |
| DSCF5776_585x390 | 44.84 / 45.71 | 35.49 / 33.35 | 37.12 / 36.10 | 20.85% / 27.05% |

All reference-size relative comparisons passed. Every full-size candidate median and p95 met 50 ms. At reduced size, 12 medians and 10 p95 values met 50 ms. No candidate median met 33.33 ms. DSCF5811 at 585×390 in the second block improved by 3.374 ms against 3.676 ms eager spread and p95 rose from 41.960 to 50.029 ms (+19.23%). Both criteria failed. Peak sampled RSS growth was 4,882,432 bytes and driver growth zero. No thermal warnings recorded. Separately instrumented full-size color evaluation fell from 9.52–11.69 to 1.14–1.29 ms. The cause of the tail regression is unresolved. Preserve it and test longer blocks with independent builds.

Sealed commands from the physical checkout using triangle_splatting Python with confined caches

```sh
r=Testing/TS-T320_fused-sh-color/run_color.py
python -B Testing/run.py "$r" parity --run parity-01
python -B Testing/run.py "$r" timing --run timing-01 --parity-run parity-01 --parity-sha256 243ddccdb81bf05818fdac4b6dda9e16a6b770ac16f378c9c7c54609cd4a9612 --review-sha256 8a1e0a2aa25a9412b4d6608d108c42bcb8438d8e4e70e67d9a5a872b07d32c4b
```

Runner 02b9f330f6ed25dbb2a1d5387f2efefb5dffd68de7096af8682fa63e5af4b0a5. Timing e647f607967c49c31c5b3b4159904ba912ba13fe4aa59b90edd5e67ca1886a64.
