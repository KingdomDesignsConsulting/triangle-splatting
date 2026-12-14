# TS-T339 · Stock training stage profile

December 14, 2026 Pacific. Stock Bonsai training sustained 6.18 updates per second. Basic profiling measured 91.23 ms backward, 63.98 ms forward with loss and 5.63 ms optimizer per update. Measure the existing packed and custom SSIM forward and image-gradient paths against stock as TS-T340.

## Full training updates

Three 48-step runs from the pinned 3,061 checkpoint. Each performed 48 Adam updates, restored 35 tensors exactly, matched the camera order and saved 3,109 with 206 cameras pending. Exclude the first eight steps from these totals. The uninstrumented row reports time between actual training step records. Profile timings include synchronization. Values are milliseconds except updates per second.

| Mode | Wall median | Wall p95 | Updates per second | Profile median | Forward and loss | Backward | Optimizer |
|---|---:|---:|---:|---:|---:|---:|---:|
| none | 160.75 | 166.15 | 6.18 | — | — | — | — |
| basic | 162.36 | 168.50 | 6.12 | 161.68 | 63.98 | 91.23 | 5.63 |
| deep | 178.52 | 189.27 | 5.53 | 177.82 | 79.63 | 91.98 | 5.63 |

Basic and deep added 1.08% and 11.90% to the 40-update wall window. Profile stages and nested renderer counters overlap. Use the uninstrumented throughput as the baseline. A stage timing cannot be subtracted directly from throughput to predict a speedup.

The basic run retained a deferred 95% GPU sample. Every dispatched worker passed the existing 35% gates. Both profiled runs matched the uninstrumented camera order. Their maximum logged loss differences were 1.48e−5 and 9.20e−6. These three sequential executions measure attribution. Further trials are required to qualify optimizer equivalence.

## Deep timing

Median and linear p95 across ten steady samples, every fourth step, with stage synchronization on all updates. See the [measurement note](MEASUREMENT-NOTE.md).

| Stage | Median ms | p95 ms |
|---|---:|---:|
| `backward_ms` | 91.54 | 94.85 |
| `render_ms` | 56.62 | 82.49 |
| `ssim_image_loss_ms` | 10.59 | 10.87 |
| `render_stats_update_ms` | 7.43 | 9.53 |
| `optimizer_ms` | 5.65 | 5.83 |
| `normal_dist_loss_ms` | 1.47 | 1.54 |
| `size_loss_ms` | 1.43 | 1.53 |
| `pixel_loss_ms` | 0.89 | 1.09 |
| `opacity_loss_ms` | 0.34 | 0.41 |

[Compact measurements](train/attempt-01-compact.json) preserve the other counters, per-camera workload and GPU readiness evidence. Independent reviews of the [unprofiled](verify/attempt-01-none-review.json), [basic](verify/attempt-01-basic-review.json) and [deep](verify/attempt-01-deep-review.json) runs recomputed the timing and checked the initial checkpoint identity and saved receipts. The [CPU image-loss comparison](profile/ssim_cpu01.json) checked 14 saved Bonsai frames and 11 synthetic inputs. None of these measurements changes the TS-T338 repeatability decision or qualifies training toward 6,000 steps.
