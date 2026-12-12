# Triangle Splatting campaign checkpoint

December 11, 2026 Pacific. Research branch baseline [2a50476](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/2a504762f551705d9ba7fff35c596e93fa910587).

## Verified result

TS-T311 attempt 03 replayed five pinned states across 12 Bonsai development views, with zero endpoint metric differences on independent readback. The evaluator took 42.27 seconds including the immediate GPU gate. Attempts 01 and 02 deferred before evaluation during shared GPU readiness checks.

| Pre-prune result | Continuous | Resumed |
|---|---:|---:|
| DSCF5566 PSNR loss from 3,000 | 0.5013 dB | 0.5161 dB |
| Detail MAE reduction | 4.034% | 4.352% |
| Share of DSCF5566 excess MSE already present | 99.27% | 99.30% |

The largest positive DSCF5566 pre-prune tile contribution in both lineages was x260–390, y312–416. Both failed quality gates were present before the final prune. Keep stock pruning fixed in the next quality comparison. TS-T310 remains on hold.

Raw evidence stayed under the local TS-T311 diagnostic attempt directory. The independently verified evaluation JSON digest was `28045e2154004da06eacbcbe026e48db603e989d3c55544c36167c281ae3a9a5`. The protected final views remained sealed.

## Follow-ups in the host worktree

| Experiment | Verified stopping point |
|---|---|
| TS-T312 | Independently authored standalone Metal fixture endpoint. CPU passed 20 oracle tests across 45 invocations and 25 additional canaries after adding a guard for coverage changes caused by float32 packing. Maximum absolute image difference 5.96e-8. GPU and offline shader artifact are pending. |
| TS-T313 | Pinned CPU preflight passed for matched stage attribution of original and SIMD builders. GPU profiling is pending. |
| TS-T314 | Implemented a 24-render comparison of two sealed step-3,061 states across the same 12 development views. CPU preflight passed. This isolates whether the loss has appeared by the first camera-queue refill, without optimizer updates. |

The later GPU request was interrupted before TS-T312 or TS-T313 launched. The host became unavailable during publication. This checkpoint records the observed results. The compact TS-T311 receipt, updated experiment register, and TS-T312 through TS-T314 source need synchronization from the host worktree. Incorporate this docs commit before pushing the local changes.

From the project root after reconnecting the worktree, the prepared quality diagnostic uses:

```sh
python -B Testing/run.py \
  Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T314_3061-quality-attribution/run_diagnostic.py \
  --run diagnostic-attempt-01
```
