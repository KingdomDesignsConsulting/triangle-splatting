# Architect checkpoint · December 14, 2026 Pacific

[Experiment ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/docs/EXPERIMENT_LEDGER.md) · [Register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/docs/TESTING_VERSION_REGISTER.md) · [Map](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/docs/TESTING_VERSION_MAP.json) · [Previous checkpoint](27-2026-12-13_ARCHITECT_CAMPAIGN.md)

## Quality priority

[TS-T315](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T315_stock-round-attribution/RESULT.md) completed two stock 939-step replays from the sealed step-3,061 states. Each matched its historical camera schedule. The continuous run preceded confirmation and its independently verified pre-prune miss authorized the resumed arm. Reference metrics replayed exactly on 12 development cameras. Both independent reviewers checked the same saved results. No final views were used.

DSCF5566 first missed the −0.25 dB floor by 3,315 in both runs (−0.31206 and −0.31253 dB). The [signed grid comparison](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T315_stock-round-attribution/interval-readback.json) shows similar spatial changes. The largest deterioration followed between 3,315 and 3,570. Neither returned above the floor at subsequent samples. The pre-prune 4,000 deficits were −0.50601 and −0.51532 dB. The final prune cost less than 0.004 dB in each run. Keep stock pruning. TS-T310 stays on HOLD pending the existing quality, resource and restart gates.

From the physical checkout, verify the [training receipts](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T315_stock-round-attribution/continuous-train-02-receipt.json) and [resumed receipt](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T315_stock-round-attribution/resumed-train-02-receipt.json) before inspecting the two local step logs.

```sh
for arm in continuous resumed
do
  grep '"camera": "DSCF5566"' "Testing/TS-T315_stock-round-attribution/$arm-train-02/training/steps.jsonl" | cut -d, -f1-2
done
```

Expect 3,099, 3,416, 3,766 and 3,947 twice. Stop on any mismatch. Confirm live reservations before allocating the next unused ID (TS-T318 at publication). Freeze stock samples bracketing the first two visits and between them, with round anchors, both lineages and the same development cameras. Test whether the loss appears on the camera's own update or during intervening updates. Separate the first crossing from the largest decline. If the arms disagree, report that directly. No camera-specific tuning or intervention is authorized by attribution alone.

## Private forward experiments

[TS-T316](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T316_conservative-rectangle-emission/RESULT.md) matched exact ordered membership, images and sampled traces for two 780×520 training cameras. The rectangle path reduced median full-forward time by 15.65–25.00% against SIMD across four paired comparisons. All p95 and memory checks passed on lead recomputation. Next require a separate clean rebuild, broader representative measurements, capacity rejection and fallback checks. Keep the implementation private and the original renderer available. No training or release qualification follows.

[TS-T312](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T312_public-metal-forward/cutoff-RESULT.md) isolated a one-ULP difference at powered coverage. [TS-T317](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T317_half-power-parity/attempt-02-report.md) passed all 27 half-power controls with the isolated square-root change. Two of twelve other controls blended instead of skipping. Reject general parity. Compare those two packets and adjacent controls on the original shader before attributing the failures. Keep source quarantine, exact zero checks and offline qualification gates. Offline Metal Toolchain access remains unresolved.

## Execution and custody

Native specialist orchestration worked. Quality operated the replay controller, the performance specialist verified replay data and operated TS-T316, and the renderer specialist checked scoring and operated TS-T312 and TS-T317. The lead coordinated GPU slots, scoring, receipt checks and publication. Apple M4 native workloads ran through the approved local execution path. The [35% GPU-only rule](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/d2063c3e6661a01def82b2247f1cb5707ddaaf1c/Testing/TS-T315_stock-round-attribution/READINESS.md) supersedes earlier process checks. Preserve historical deferrals and use fresh run directories. The project lease was free at close.

Local runtime 7d53742 retained its existing staged and unstaged changes. The detached campaign checkout at 2a50476 and SIMD checkout at c6c7fae remain distinct from published research d2063c3e6661a01def82b2247f1cb5707ddaaf1c. Five protected checkpoints, legacy aliases, profiling inputs and TS-T311 receipts reverified. Raw outputs and private builds remain local under the registered Testing directories. GitHub contains compact evidence. No production change, baseline replacement, installation or release.
