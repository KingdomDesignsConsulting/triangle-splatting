# TS-T315 · Stock camera-round attribution

Frozen December 13, 2026 Pacific on experiment/ts-t301-backward-isolation after [TS-T314 readback](../TS-T314_3061-quality-attribution/readback.json). Parents TS-T309 and TS-T314. This diagnostic tests whether the DSCF5566 floor miss recurs at a sampled round boundary after step 3,061. Both prior lineages cleared at 3,061 by less than 0.011 dB. Five other development cameras were below the floor at that point and recovered by the pre-prune endpoint. Do not assume monotone behavior.

## Primary replay and falsifier

Use the continuous TS-T309 nominal-4000 step-3061 state first, chosen by role before replay. Require SHA-256 21a87dd375ef97371f9c44e6b410fac19de9904f206ae0d09b7caff2a4f33014 and its [pinned sidecar and controls](../TS-T314_3061-quality-attribution/evaluate_3061_quality.py). Recheck TS-T314 evaluation c587809450d8f5ce99cebe44f857a20f467c9d9374718bd6296fdc112662e20a and TS-T311 evaluation 28045e2154004da06eacbcbe026e48db603e989d3c55544c36167c281ae3a9a5. Bind the exact runtime, original engine, split, dataset, LPIPS weights, sealed 3,000 post-prune reference and development map as in TS-T311. Keep all 37 final views sealed.

Run 939 stock iterations in one process with unchanged original renderer, optimizer, learning rates, schedule, sampling and pruning. Require exact 35-tensor restore and queue/loop/RNG checks. Match every iteration and camera against the TS-T309 continuous extension steps_complete.json (e3f73391bb25643643145f54747f62658fde2fb5c98be4965a56252e324e9ee0). Save completed states at 3,315, 3,570 and 3,825, then both sides of the stock 4,000 prune. Verify 127,919 triangles before pruning, last camera DSCF5834, 80 pending and six Adam counters at 3,996. Verify the terminal skip and survivor mapping. Preserve all checkpoints, sidecars and hashes even if the observed trajectory differs.

Use the original TS-T311 metrics and same 12 development views at 780×520. Require replay of the sealed 3,000 and 3,061 reference metrics and exact DSCF5566 target before interpreting new states. Report per-view changes from 3,000 and between adjacent samples, detail MAE, fine error and signed MSE on the frozen 6×5 grid. Primary outcome is the earliest sampled DSCF5566 delta strictly below −0.25 dB versus post-prune 3,000, through pre-prune 4,000. Equality clears. Report every recovery. If pre-prune 4,000 clears, mark the persistent endpoint miss unreproduced even if a transient miss occurs. Report post-prune separately. A sampled crossing cannot identify the exact update or cause.

Confirm a reproduced miss in the resumed lineage with the same protocol from b6875981d60d0912f7afe4b40b4e2898cc5a2033e4e5c098f2ac0ce5d4458fa7 and its own historical trace (48cbc61d7d76435796c03b873eac070f806d5c4e849bdb4e155e3e96789c709e). Require matching first observed interval and pre-prune miss for a common interval. Otherwise retain both as inconclusive for a shared intervention. No intervention, TS-T310 GO, timing or release decision follows from this diagnostic alone.

## Launch safeguards

One arm at a time, fresh named directories below physical Testing/TS-T315_stock-round-attribution. Use TS-T307 shared lock, process checks and fresh four spaced and eight immediate readings below 30% separately for training and scoring. Bound readiness to 500 seconds per phase, training to 570 seconds, evaluation to 300 seconds and local output to 2 GiB per arm. Record wall time, peak RSS, MPS tensor/driver observations and population. Stop on interference, timeout, pin mismatch, nonfinite values, schedule mismatch or incomplete receipts. Preserve deferrals. Independent readback precedes any confirmation arm.

CPU plan from the physical root with triangle_splatting Python and experiment-local caches

```sh
base=Testing/TS-T309_4k-structural-resume-bridge
python -B Testing/run.py "$base/horizon.py" plan --nominal-iterations 4000 --until 4000 \
  --checkpoint-step 3315 3570 3825 --resume "$base/campaign-4000-20261211/continuous-attempt-01/resume_3061.pt"
```

The historical launcher restricts outputs and cache to TS-T309. Before GPU launch review a TS-T315-specific controller and scoring adapter with pinned source, run and checkpoint bindings. Preserve the historical launcher unchanged. Test wrong ID, alias, stale gate, wrong state and incomplete result rejection before scheduling.
