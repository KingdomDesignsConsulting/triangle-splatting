# TS-T321 · Independent builds and sustained comparisons

[Protocol](PROTOCOL.md) frozen December 14, 2026 Pacific. Private inference on one Mac mini M4. A is the rebuilt row-major control with rectangle lists, B uses tile-major dispatch and C adds fused color. The [independent build](build/build-review.json) reproduced all four module binaries and the [reviewer](verify/build-review.json) verified fresh physical loads. A sandbox shared-memory failure before the first rectangle compile was retained. The approved retry used a fresh build.

The first parity attempt [deferred](verify/parity-01-deferral.json). The [second](verify/parity-02-incomplete.json) stopped before dispatch when the harness compared a resolved SIMD reference path against a compatibility link. The revised [preflight](verify/preflight-02-review.json) requires both the canonical destination and original digest, including when a different file has identical bytes. The [third attempt](parity-03/compact.json) passed all inherited exactness and routing checks across 12 cases and 72 motion checks. [Independent parity review](verify/parity-03-review.json).

## Relative PASS · 30 FPS tails still open

For each arm the first 100 frames are nested in the 300. Values show ABC and CBA block results respectively. Times are milliseconds. Counts represent measured frames per block under or equal to each budget. Small is fixed DSCF5811 at 585×390. Motion cycles six discrete poses at 780×520. The lead rechecked 3,600 samples, individual block files and decisions.

| Test | Arm | Frames | Median | p95 | ≤50 ms | ≤33.33 ms |
|---|---|---:|---:|---:|---:|---:|
| small | A | 100 | 42.35 / 45.761 | 45.359 / 48.767 | 99 / 96 | 0 / 0 |
| small | A | 300 | 42.733 / 45.261 | 47.04 / 49.013 | 298 / 294 | 0 / 0 |
| small | B | 100 | 38.658 / 40.325 | 41.119 / 44.967 | 100 / 99 | 0 / 0 |
| small | B | 300 | 38.538 / 40.211 | 41.436 / 44.967 | 300 / 294 | 0 / 0 |
| small | C | 100 | 30.648 / 30.532 | 33.432 / 32.834 | 100 / 100 | 94 / 97 |
| small | C | 300 | 30.303 / 31.355 | 32.848 / 33.915 | 300 / 299 | 294 / 268 |
| motion | A | 100 | 47.287 / 46.769 | 50.728 / 50.16 | 84 / 93 | 0 / 0 |
| motion | A | 300 | 47.4 / 46.871 | 50.84 / 50.182 | 249 / 276 | 0 / 0 |
| motion | B | 100 | 40.009 / 39.578 | 42.003 / 41.532 | 100 / 100 | 0 / 0 |
| motion | B | 300 | 39.992 / 39.975 | 42.016 / 41.941 | 300 / 300 | 0 / 0 |
| motion | C | 100 | 32.204 / 32.042 | 33.967 / 34.054 | 100 / 100 | 85 / 88 |
| motion | C | 300 | 32.412 / 32.341 | 34.564 / 34.274 | 300 / 300 | 224 / 244 |

Both A→B and B→C passed the relative speed, spread, p95 and memory criteria in both windows and workloads. For the full motion blocks B reduced latency by 15.63% and 14.71% against A. C reduced it by another 18.95% and 19.10% against B. C met 50 ms on all 600 measured motion frames, 33.33 ms on 468. DSCF5697 was slowest by median. Maximum paired sampled RSS growth was 11,468,800 bytes on motion and 2,637,824 on small. No peak driver growth. The final tensor reading includes a live frame absent at sample zero. No thermal warnings were recorded.

[Fixed measurements](small-01/compact.json) · [Fixed readback](verify/small-01-review.json) · [Motion measurements](motion-01/compact.json) · [Motion readback](verify/motion-01-review.json). TS-T320's reduced-size failure stands. These are distinct workloads. Do not claim sustained 30 FPS at p95, application FPS, multi-scene generality or permission to release. Next test exact camera-independent preparation with its setup and memory cost charged.

## Historical commands

Use confined caches, physical checkout and triangle_splatting interpreter. The successful attempts used runner 48d6753bd21f3914f230d41b79026e9abf8b756492df563eee7bf1fcc073e441. Preserve all names. Each phase had its own GPU lease and fresh gates.

```sh
r=Testing/TS-T321_sustained-forward/run_sustained_v2.py
python -B Testing/run.py "$r" parity --run parity-03
parity=25056f66654f7ce0f531e89017c983dd792928a76e9d324a73e693c70dbc06a5
review=23edbd606b2d4da2acb242dc2fee541e56eeb22196eaeaa28651dc2edb989b81
python -B Testing/run.py "$r" small --run small-01 --parity-run parity-03 --parity-sha256 "$parity" --review-sha256 "$review"
python -B Testing/run.py "$r" motion --run motion-01 --parity-run parity-03 --parity-sha256 "$parity" --review-sha256 "$review"
```
