# TS-T316 · Conservative rectangle emission

December 14, 2026 Pacific. **PASS for this two-camera screen.** See the [protocol](PROTOCOL.md), [amended runner and commands](worker-readiness-gpu35.md), [parity readback](parity-01/parity-receipt.json) and [timing samples](timing-01/timing-receipt.json). The 35% GPU-only amendment governed both launches.

The CPU reference and candidate passed 104 cases and three budget checks, plus candidate tail, density and limit tests. The retained first private build assumed every source triangle was in the sorted order. Build 02 handles the actual valid subset while checking the source ID domain and final cursors. Its manifest SHA-256 is b3dd9f771f31918178bba3d3805ad4289858bc9172dcca733cc0a46b7f294680. Host checks were included in timing. Build 01 recorded Xcode filesystem event and cache lookup warnings. Build 02 completed without them.

Native parity passed eleven synthetic cases and two capacity rejections. Original, SIMD and rectangle matched every ordered ID and range, full RGB and sampled trace arrays on 615,743 and 761,172 associations. Sampled 2,048 pixels per camera at capacity 64. Trace-to-render error was zero in five channels. Parity summary 7a411735b212b1605d9ec0e7f449f6db5a2f15b3646cb4ec3dfc3afa77e1908c was reviewed before a separate timing lease.

| Camera and order | SIMD median ms | Rectangle median ms | Reduction | SIMD p95 ms | Rectangle p95 ms |
|---|---:|---:|---:|---:|---:|
| DSCF5811 SIMD first | 59.43 | 48.33 | 18.68% | 61.66 | 50.42 |
| DSCF5811 rectangle first | 58.34 | 49.21 | 15.65% | 60.89 | 50.99 |
| DSCF5634 SIMD first | 67.51 | 53.55 | 20.69% | 70.80 | 55.59 |
| DSCF5634 rectangle first | 71.62 | 53.71 | 25.00% | 85.02 | 55.10 |

The lead recomputed all four comparisons from 160 synchronized samples, 20 per arm per block after five warmups. Every median gain exceeded 5% and the within-camera SIMD spread (1.09 and 4.11 ms). Every p95 fell. Peak sampled driver and tensor bytes were unchanged within each pair. Largest paired RSS growth was 6.39 MiB. No thermal warning was recorded at either check. Separate three-draw diagnostics showed wrapper build medians falling from 12.74 to 1.87 ms and 17.61 to 2.16 ms respectively. Full timing summary SHA-256 117ecae69ab7017ecdc28657795d9b094e7249aa22e9f6fd1eee775884dc4a9a.

Keep derivatives and binaries private. Require an independent clean rebuild, broader predeclared workloads, dense and out-of-capacity cases, fallback and sustained timing before promotion. No training speed or release conclusion.
