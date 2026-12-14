# TS-T340 · Stock image loss acceleration screen

December 14, 2026 Pacific. Custom SSIM reduced median isolated image loss and backward time by 38.53% and 38.65%. Packed SSIM missed timing and memory gates. Measure custom SSIM over complete training updates in fresh processes.

Stock, packed and custom SSIM paths evaluated 0.8 × L1 + 0.2 × (1 − SSIM), including loss and input gradient. All candidates used the same two 780×520 saved Bonsai frames and constant target. The timed interval includes the synchronized forward and backward call. Warmups and correctness checks sit outside timing. Each arm uses 100 measured draws. Times below are milliseconds.

| Candidate | Pair | Stock median | Candidate median | Stock p95 | Candidate p95 | Median savings | Stable controls | Pair gates |
|---|---:|---:|---:|---:|---:|---:|---|---|
| fused | 1 | 21.520 | 23.121 | 21.602 | 23.212 | -7.44% | pass | miss |
| fused | 2 | 21.586 | 23.153 | 21.703 | 23.323 | -7.26% | pass | miss |
| custom | 1 | 21.680 | 13.327 | 21.735 | 13.483 | 38.53% | pass | pass |
| custom | 2 | 21.704 | 13.314 | 21.822 | 13.414 | 38.65% | pass | pass |

The packed arms raised the process high-water driver allocation by about 1,024 MiB. This allocation persisted into all custom and matched stock arms, so custom’s measured driver increment describes warm allocator behavior only. The custom weighted loss and image-gradient maximum absolute deviations were 9.388e−7 and 4.475e−10 across checked draws. All 896 correctness checks passed. The GPU worker took 32.37 seconds with all readiness readings at 0%.

Maximum observed growth relative to both stock controls in each comparison. fused RSS 9.188 MiB, driver 1024.078 MiB. custom RSS 2.375 MiB, driver 0.000 MiB.

The original launch was declined by automatic review before worker execution because the command overrode the home directory. The [revised launcher](profile/image_loss_v2.py) uses only explicit task-specific cache locations. The measurements, numerical gates and resource safeguards were preserved. Fresh CPU rehearsal passed before the approved benchmark.

The [independent verification](verify/attempt-01-review.json) reports exact input identities, error checks, timing and memory decisions. This benchmark measures the image loss and gradient only. Use a matched complete training window for any throughput or model-quality qualification.
