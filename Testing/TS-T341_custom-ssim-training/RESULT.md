# TS-T341 · Custom SSIM full-step training screen

December 14, 2026 Pacific. Custom SSIM reduced median full-step time by 5.66% and 3.12%. The second pair missed the 5% gate. Loss, p95 and memory checks passed. Isolate inactive normal and distortion paths and training tile-list construction before selecting the next full-step acceleration candidate.

Each arm used a fresh process and the same step-3,061 checkpoint. The four processes held the project GPU lock sequentially and passed separate readiness checks. They ran 48 stock-schedule updates, saved 3,109 and were verified independently. The first eight updates are excluded from timing. RSS is the worker peak and driver allocation is sampled immediately after Adam. Driver sampling may miss transient peaks.

| Arm | Median update ms | Linear p95 ms | Updates/s | Peak RSS MiB | Sampled driver peak MiB |
|---|---:|---:|---:|---:|---:|
| A1 | 161.190 | 172.580 | 6.133 | 2409.188 | 2490.391 |
| C1 | 152.072 | 157.969 | 6.521 | 2378.953 | 2490.422 |
| C2 | 155.609 | 163.946 | 6.383 | 2403.688 | 2490.422 |
| A2 | 160.623 | 166.143 | 6.183 | 2396.484 | 2490.391 |

The stock median spread was 0.567 ms. The largest sampled driver growth was 32 KiB and the largest RSS growth was 7.21 MiB. Both first-step losses differed by 1.393e−6. The maximum matched trajectory loss differences were 1.548e−5 and 1.589e−5, inside 5e−5. Each process used the expected SSIM graph in all 48 updates, preserved the 206-camera queue and resumed from an exact restore of 35 tensors. The second custom arm retained a 95% readiness deferral before qualifying on a fresh window.

The fixed gate requires 5% median savings in both pairs, with the paired saving larger than stock median drift, p95 within 105% of stock, and sampled memory within 128 MiB of both stock controls. Timing claims are specific to these 48 Bonsai development updates. Reconstruction quality and longer training remain open. Diagnostic checkpoint use is limited to this experiment.

[Independent review](verify/attempt-01-paired.json) preserves loss, timings, sampled memory, dispatch trace and checkpoint checks. The [protocol](PROTOCOL.md) froze the comparison before launch.
