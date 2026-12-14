# TS-T316 · Independent same-host replication

December 14, 2026 Pacific. Continuation of the [two-view screen](RESULT.md) at d2063c3 on the existing campaign branch. The [frozen protocol](PROTOCOL.md) applies with the [GPU-only 35% policy](../TS-T315_stock-round-attribution/READINESS.md). Retain the original evidence. No training or final views.

A non-author [rebuilt the private module](rebuild-03.md) in a fresh directory on the same M4. Generated source, setup and binary matched byte for byte. The build log included Xcode event-stream and cache lookup warnings. The replica runner changed only the build directory, script name and manifest digest. Another worker verified CPU results, bindings and independent receipt arithmetic. This did not exercise a public installation or second device.

The first [parity attempt](verify-02/parity-02-readback.json) deferred before dispatch. The [next run](parity-03/parity-receipt.json) passed all eleven synthetic checks. The lead compared both complete camera records to parity-01. Images, ordered lists, ranges and 2,048 sampled contribution traces per view matched exactly across original, SIMD and rectangle for 615,743 and 761,172 associations. The [independent review](verify-02/parity-03-readback.json) cleared the timing dependency. Timing-02 deferred during the immediate gate without measurements.

Historical commands used the private triangle_splatting interpreter from the physical checkout with confined caches. Do not reuse sealed names.

```sh
p=Testing/TS-T316_conservative-rectangle-emission
r="$p/run_rectangle_replica03.py"
python -B Testing/run.py "$r" preflight
python -B Testing/run.py "$r" parity --run parity-03
python -B Testing/run.py "$r" timing --run timing-03 --parity-run parity-03 --parity-sha256 4c3cde614ee85ab262635b2da32bbfb104d0b6caed1d571e9e100cc5b5f5f012
```

## Paired timing PASS · 20 FPS still open

The [deferred timing record](verify-02/timing-02-readback.json) is separate from the [successful repeat](timing-03/timing-receipt.json). The lead and [independent verifier](verify-02/timing-03-readback.json) recomputed all four paired checks from 160 synchronized full-forward samples. Timing summary SHA-256 6eb4febf389100a3fb773cdd6654aaeae160cdd636aa08462b586bad5880b3b6. Each arm used five warmups and 20 measured draws at 780×520. All values below are milliseconds except the percentage reduction.

| Camera | First arm | SIMD median | Rectangle median | Reduction | SIMD p95 | Rectangle p95 |
|---|---|---:|---:|---:|---:|---:|
| DSCF5811 | SIMD | 58.78 | 47.76 | 18.74% | 60.40 | 49.36 |
| DSCF5811 | Rectangle | 58.43 | 50.05 | 14.34% | 75.57 | 52.38 |
| DSCF5634 | SIMD | 66.98 | 52.45 | 21.70% | 69.06 | 53.47 |
| DSCF5634 | Rectangle | 66.93 | 52.50 | 21.57% | 69.30 | 54.33 |

All paired gains exceeded 5% and the camera's SIMD median spread. Each p95 improved. Peak sampled RSS grew by at most 7.42 MiB, with unchanged driver and tensor maxima within pairs. Only one of four candidate medians met 50 ms. In separate three-draw instrumentation the candidate wrapper reported median list construction of 1.93/2.12 ms and rasterization of 11.33/15.83 ms respectively. These partial measurements cannot attribute the whole frame. Profile the complete forward path on broader workloads before choosing another change. No public, training or sustained frame-rate qualification.
