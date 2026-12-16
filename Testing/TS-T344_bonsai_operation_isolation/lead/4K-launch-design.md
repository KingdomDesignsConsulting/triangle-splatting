# Proposed launch contract for the 4,000-step screen

This draft complements [4K-qualification.md](4K-qualification.md). It does not register or authorize a campaign. Start only after separate short-screen review, registration, source and receipt pins, independent CPU preflight and an explicit GPU decision. Use a fresh physical experiment directory for every new controller, receipt and cache. Keep all historical files read-only.

## Trial boundaries

Freeze four independent restores per lineage in stock 1, edge 1, edge 2, stock 2 order. Begin with continuous. Review its complete training and score evidence before allowing resumed. Complete every comparison in the registered order unless a safety, binding, resource or predeclared stop condition intervenes. Preserve deferrals separately and never select a better rerun.

Proposed future commands use a pinned Python interpreter, the project launcher and separately reviewed wrappers. These names are placeholders.

```sh
"$python" -B Testing/run.py "$experiment/train/controller.py" rehearse "$dry_id" --lineage "$lineage"
"$python" -B Testing/run.py "$experiment/train/controller.py" launch "$train_id" --lineage "$lineage" --mode "$mode" --replicate "$n"
"$python" -B Testing/run.py "$experiment/score/score.py" launch "$score_id" --training-run "$train_id" --receipt-sha256 "$receipt" --review-sha256 "$review"
```

Each worker requires the TS-T307 project lock, fresh GPU-only qualification with four readings 30 seconds apart and eight consecutive immediate readings all below 35%, a 500 s readiness limit, and a watchdog of 570 s for training or 300 s for scoring. Reserve and check a combined 2 GiB per lineage including failed attempts. Recheck capacity before each launch. Keep scratch and caches local. Rehearsal must verify the actual device binding and stop before the GPU gate.

## Binding and evidence

- Reuse pinned TS-T338 training helpers (`dccd7449…`) for preflight, camera reference, observed Adam and trace checks. Bind the original engine, recipe, source digests, split and the exact lineage-specific step-3,061 payload. Pass `run --nominal-iterations 4000 --until 4000 --resume <sealed 3061>` through TS-T309 horizon under the controller with explicit dataset, split, fresh output, stability, cache and wall limit. The terminal save already emits both sides of pruning. Adapt interval-dependent receipt checks to this reduced save set.
- Scope the pinned adapter (`3963a91e…`) to the isolated training namespace before the launcher copies it. Save mode, coefficient, boost, adapter SHA and every scheduled objective call in an additional sealed receipt. The stock binding alone cannot distinguish candidate checkpoints. Keep all qualifying draws free of TS-T344 observation copies. Validate 35 restored tensors, 255 training views, 939 matched draws and objective calls, 938 Adam updates ending at 3,999, no terminal Adam, finite state and exact sampler. Require the TS-T311 independent prune witness, including keep mask, exact gathers, buffer resets, terminal counters and repacking.
- Use only the pinned TS-T315 development scorer dependencies (`eaccf9b5…`) via a reduced TS-T338 score wrapper (`443fe3cb…` as reference). Verify all artifact seals, the original runtime and the exact 12-view image manifest before rendering. Under no-grad score only 3,000, 3,061, pre-prune 4,000 and post-prune 4,000. Recompute the eight gates against 3,000 using the archived comparator. Omit interval-specific classification requiring unavailable intermediate states. Never invoke general test-set evaluation, training proxies for similarity, or open the 37 sealed views.
- Retain all per-view deltas and tolerance violations. Verify identical 3,000 and 3,061 identities and frozen numeric limits at common anchors. Check stock against historical stock, then stock against stock and edge against edge within each lineage. Report structural differences separately. Compare each edge run against its paired stock and the observed repeat spread. Different objectives and distinct lineage inputs cannot establish replay equivalence. Drift outside repeatability limits blocks qualification. Distinguish pre-prune change from final pruning, and treat a gain within replay variation as unresolved. A post-prune quality miss remains a miss even if the matched stock performs worse.

No horizon extension, production change or release is part of this design.
