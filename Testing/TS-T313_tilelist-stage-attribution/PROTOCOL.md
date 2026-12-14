# TS-T313 · Original and SIMD tile-list stage attribution

Freeze the stage comparison before a new GPU observation. This measurement separates repeated bounding-box work from host synchronization in the existing private renderer. The December 7 forward result was 67.80 ms SIMD versus 108.57 ms original on DSCF5634. The corresponding historical SIMD training receipts lack the candidate's own native builder timing. Resolve that gap before selecting an optimization. TS-T311 retains first claim on an eligible GPU window.

## Fixed comparison

| Item | Requirement |
|---|---|
| Workload | The historical refined reference state and the low/high workload endpoints from TS-T265. Use DSCF5811 and DSCF5634 at 780×520. Both are verified training views. Reconstruct the two cameras from digest-bound historical metadata with blank image tensors, so the diagnostic opens no photographs. Require the historical list sizes of 615,743 and 761,172. |
| Original and SIMD | The original native renderer supplies both arms. The SIMD arm dispatches only list construction to the existing isolated SIMD binary. The binaries, historical fixture and reference checkpoint digests are verified in CPU preflight. |
| Plain timings | Two blocks per camera, original then SIMD followed by SIMD then original. Five warmups and 20 synchronized renders per arm and block. Keep deep profiling off. The existing sustained runner checks sample RGB and captures RSS, MPS tensor memory and MPS driver allocations. Tail samples describe this small diagnostic. |
| Stage attribution | Three separate diagnostic renders per arm and camera with synchronized stage instrumentation. The runner resets original and SIMD counters and reads each native extension directly after synchronization. For every diagnostic pair, require exact image RGB, tile ranges and ordered candidate IDs from the same camera. |
| Scope | The retained binary and fixture are read-only. No rebuild, replacement, training, final-view quality selection or production promotion. |

The diagnostic records GPU projection/count and fill timestamps, CPU count readback wall time, prefix and range upload, list allocation, renderer stage wall times, and separate raster-device timing. Null GPU timings represent absent or zero native timestamps for the nonempty workload. The host count readback can include queued GPU work. Compare that wall interval with the GPU span as overlapping evidence. The two must never be added as independent costs. Use independently timed blocks for any whole-path comparison.

Report the raw paired timings, stages, verified camera matrix digests, and observed per-tile candidate distribution. Compare whether reliable attributable cost and repeat-block agreement favor conservative emission or a separate GPU prefix/synchronization study. If either key stage remains unavailable or noisy, preserve the uncertainty and collect a narrower diagnostic. Any next optimization requires its own proposed change and acceptance criteria. Full production benefit calls for an independent representative rerun.

Run from the physical checkout with the existing Triangle Splatting environment. Use a new name for every attempt.

```sh
conda activate triangle_splatting
runner=Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T313_tilelist-stage-attribution/profile_tilelist.py
python -B Testing/run.py "$runner" --preflight
python -B Testing/run.py "$runner" --run profile-attempt-01
```

The controller shares the TS-T307 lease, waits under the existing four spaced checks and requires eight immediate checks below 30 percent. It watches Splat-Apple before and during the worker and can defer within a 500-second readiness budget. The worker reserves up to 150 seconds. Raw output stays in the matching physical `Testing/TS-T313_tilelist-stage-attribution` directory.
