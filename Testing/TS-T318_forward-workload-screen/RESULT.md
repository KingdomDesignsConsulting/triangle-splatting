# TS-T318 · Relative speed passed, 50 ms target missed

December 14, 2026 Pacific. [Frozen design](PROTOCOL.md) at 9adf194. Private M4 forward rendering only. See [compact measurements](timing-02/compact.json), [correctness review](verify/parity-01-review.json), [timing deferral](verify/timing-01-deferral.json) and [independent timing readback](verify/timing-02-review.json).

Original, SIMD and rectangle paths matched on all 12 workloads including ordered IDs, tile ranges, full RGB and 2,048 sampled traces per workload. The two six-view cycles at each size matched across all three arms. Both dense capacity tests correctly used SIMD fallback. No real workload needed it. Peak associations reached 846,974 on DSCF5697 at 780×520. Peak individual tile count was 3,395 on DSCF5618 at 585×390.

The first timing attempt deferred before rendering. The independent reviewer and lead recomputed all 24 paired comparisons from 960 synchronized samples on the second attempt. Relative gates passed throughout. Sampled peak RSS growth was at most 4,702,208 bytes and driver growth zero. Timing below is for the rectangle path in milliseconds, in paired block order. Reduction compares each median with the corresponding SIMD median.

| Camera and size | Median 1 / 2 | p95 1 / 2 | Reduction 1 / 2 |
|---|---:|---:|---:|
| DSCF5811_780x520 | 61.71 / 59.40 | 74.67 / 65.91 | 10.18% / 15.91% |
| DSCF5634_780x520 | 57.56 / 58.33 | 68.25 / 61.92 | 29.07% / 21.83% |
| DSCF5566_780x520 | 56.24 / 54.95 | 59.52 / 59.89 | 15.66% / 18.47% |
| DSCF5618_780x520 | 58.72 / 58.39 | 62.51 / 63.14 | 22.30% / 20.62% |
| DSCF5697_780x520 | 61.14 / 58.83 | 63.39 / 60.30 | 17.11% / 20.53% |
| DSCF5776_780x520 | 49.85 / 49.31 | 51.18 / 51.51 | 22.57% / 24.26% |
| DSCF5811_585x390 | 45.90 / 45.11 | 48.02 / 46.44 | 11.97% / 11.81% |
| DSCF5634_585x390 | 50.81 / 49.14 | 52.71 / 54.53 | 13.21% / 15.25% |
| DSCF5566_585x390 | 46.45 / 46.87 | 49.16 / 50.11 | 12.51% / 12.40% |
| DSCF5618_585x390 | 50.02 / 51.44 | 55.61 / 55.13 | 15.04% / 13.16% |
| DSCF5697_585x390 | 51.90 / 52.05 | 54.49 / 54.43 | 14.44% / 14.70% |
| DSCF5776_585x390 | 41.85 / 43.77 | 48.49 / 45.42 | 19.50% / 19.36% |

Only DSCF5776 met 50 ms in both full-size blocks. Two of twelve reference medians and zero p95 values met the budget. At 585×390 seven medians and five p95 values met it. Absolute performance failed at both sizes. The GPU is shared. Launch gates alone do not establish exclusive performance during rendering. The paired results are specific to this session.

On the two slowest full-size cases, DSCF5811 and DSCF5697, separate diagnostic median raster wrapper times were 12.54 and 18.92 ms against 2.67 and 2.35 ms for list construction. Color setup was also substantial at 12.32 and 9.63 ms. These synchronized diagnostics overlap other counters and cannot be summed into plain time. Test thread-to-tile assignment first because raster cost is substantial and arithmetic can stay fixed. Retain color evaluation for a separate study.

## Reproduction record

Private runner e06ec7d4d816e94526da0ab5d450971d3db394c878a387e3c618739ab38ff083. Twelve CPU tests passed after correcting the mock assertion in the test harness. The first log is retained. From the physical checkout using the triangle_splatting interpreter and confined caches, the sealed successful attempts used these commands.

```sh
p=Testing/TS-T318_forward-workload-screen
python -B Testing/run.py "$p/run_forward.py" parity --run parity-01
python -B Testing/run.py "$p/run_forward.py" timing --run timing-02 --parity-run parity-01 --parity-sha256 600660579d42a711d7290bf82707c48e9a2e0abaaa0c4224e4159509c5e1a321 --review-sha256 705c17286cd66e09c2d964dc167292ff69b8f3c7bd7a7a52f71915625208cef5
```

Timing summary SHA-256 cccf7a7d8cacff6fb2d9f9e0288ee6119c9f7def125428299f8fa5778f167d9a. Preserve existing names. No release or training qualification.
