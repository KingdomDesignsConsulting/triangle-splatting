# TS-T331 · Density sensitivity of ordered tiles

December 14, 2026 Pacific. **MISS** for the unconditional switch in the [protocol](PROTOCOL.md). The desktop app retains its original renderer. The benchmark links the [same TS-T330 modules](../TS-T330_native-ordered-tiles/renderer/modules-01/manifest.json) and reuses its tile cap, camera cycle and scoring gates.

## Correctness

All 24 dense and candidate images matched byte for byte. 21 also matched CPU exactly and the largest CPU difference was 1 on the 8-bit scale. The independent verifier confirmed 55 preflight file identities and all CPU cases. All 4,992 warmup and timed outputs were checked after synchronization. The six sparse and six demo reference frames were also checked against TS-T330. No private scenes, training steps or final views entered this comparison.

| Scene | Triangles | Ordered references across six poses | Route |
|---|---:|---:|---|
| Sparse | 256 small | 905–1,120 | Tiled |
| Demo | 30 | 3,458–5,149 | Tiled |
| Mixed | 32 broad and 224 small | 32,790–32,981 | Tiled |
| Overflow | 128 broad | 128,000 | Explicit dense fallback |

## Timing and resource screen

Each workload ran dense 1, candidate 1, candidate 2 and dense 2. Times are milliseconds for synchronized rendering including projection and readback. The first 100 are nested within the full 300 draws after 12 warmups. Linear p95. Gain is percentage reduction in the paired median. The last column lists failed checks or PASS. A negative gain means the candidate took longer.

| Scene | Frames | Pair | Dense median | Dense p95 | Candidate median | Candidate p95 | Gain | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| sparse | 100 | 1 | 1.336 | 1.589 | 0.339 | 0.369 | 74.60% | PASS |
| sparse | 100 | 2 | 1.331 | 1.498 | 0.341 | 0.383 | 74.37% | PASS |
| sparse | 300 | 1 | 1.334 | 1.583 | 0.339 | 0.420 | 74.57% | PASS |
| sparse | 300 | 2 | 1.332 | 1.570 | 0.344 | 0.405 | 74.17% | PASS |
| demo | 100 | 1 | 0.469 | 0.544 | 0.538 | 0.711 | -14.75% | median, tail |
| demo | 100 | 2 | 0.658 | 0.767 | 0.418 | 0.542 | 36.59% | PASS |
| demo | 300 | 1 | 0.467 | 0.612 | 0.544 | 0.755 | -16.41% | median, tail |
| demo | 300 | 2 | 0.657 | 0.810 | 0.498 | 0.597 | 24.21% | median |
| mixed | 100 | 1 | 2.774 | 3.311 | 1.293 | 1.466 | 53.40% | PASS |
| mixed | 100 | 2 | 2.751 | 3.284 | 1.311 | 1.719 | 52.35% | PASS |
| mixed | 300 | 1 | 2.763 | 3.531 | 1.309 | 1.738 | 52.61% | PASS |
| mixed | 300 | 2 | 2.826 | 3.625 | 1.300 | 1.727 | 53.98% | PASS |
| overflow | 100 | 1 | 1.079 | 1.910 | 0.959 | 1.073 | 11.06% | median |
| overflow | 100 | 2 | 0.890 | 1.290 | 0.952 | 1.163 | -7.04% | median |
| overflow | 300 | 1 | 0.959 | 1.750 | 0.958 | 1.092 | 0.12% | median |
| overflow | 300 | 2 | 0.941 | 1.249 | 0.938 | 1.603 | 0.28% | median, tail |

The median check requires both 5% gain and a difference exceeding the control spread. Sampled RSS and driver growth reached 15794176 and 0 bytes at most. Sampled peaks include the initial and warmup observations. See the [independent review](quality/parity-01-review.json) and [compact measurements](renderer/parity-01-compact.json) for per-window results.

## Decision

Keep the original dense viewer. Nine of sixteen comparisons passed. Sparse and mixed passed every gate. The first 300-frame demo comparison regressed by 16.41% and the second improvement fell below the control spread. The overflow route recovered exact results but missed both full-window median checks and one tail check. All memory gates passed. No retries, conditional selection or training changes. A future routing policy needs independent data and a new protocol.

## Evidence and reproduction

The [benchmark source](profile/main.swift), [link command](renderer/benchmark-01/manifest.json) and [CPU verification](quality/cpu-review.json) bind the four workloads to the TS-T330 renderer. The operator ran the optimized render331 executable with `--phase cpu` to freeze identities. Only after the 35% project gates and lease did the controller run `--phase parity` to execute the correctness screen followed by the timing matrix. The GPU worker exited normally. The lead and independent verifier recomputed the decisions and compared the frame hashes with the per-pose references.

Report SHA-256 4ac15fbf4fab2cc13fec8b7e948e171435728223eb74a48772124ce5e7251e31. Controller result 6ae87da7f6fa14bcab59245bc44a696d34fde47b3a1a6e6893dafc777bab91c6. This diagnostic uses the host's default Metal device. The result does not predict full reconstruction throughput or window latency.
