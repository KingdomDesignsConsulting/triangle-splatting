# TS-T314 Bonsai step-3,061 quality attribution

TS-T311 replay showed that both lineages already missed the 4,000-step quality gates before pruning. The next time boundary with sealed checkpoints is step 3,061, the first updated state after the camera queue refilled. Render those two saved states to test whether the DSCF5566 PSNR loss was already below the −0.25 dB floor by that point. This diagnostic performs zero optimizer updates.

## Frozen inputs and checks

- Use the continuous and resumed step-3,061 payloads from the completed TS-T309 bridge. Verify the previously pinned payloads and both sidecars, their nominal-4,000-step binding, the 127,919-triangle population, and the identical post-refill camera queues.
- Reuse TS-T311's pinned original Metal evaluation code and the 12 development views at 780×520 from the frozen training-only camera map. Read the TS-T311 sealed step-3,000 post-prune and step-4,000 pre-prune endpoints for both lineages. Require its exact receipt and saved DSCF5566 RGB digest. Keep the final 37 views sealed.
- Render both lineages on all 12 development views with the original engine, its offline LPIPS VGG weights, and the unchanged metric definitions. For DSCF5592 and DSCF5750 in each lineage, require the previously reported TS-T309 step-3,061 bridge PSNR within 0.001 dB. The bridge's DSCF5828 result is at 390×260.
- Use one shared GPU lease and the existing slow and immediate readiness gates. Defer on contention or expired readiness. An incomplete or failed PSNR replay invalidates diagnostic interpretation.

## Readout and decision

Report both lineages for steps 3,000 post-prune → 3,061, 3,061 → 4,000 pre-prune, and the total. Include all 12 camera metrics and DSCF5566's additive signed squared-error changes across the frozen 6-column, 5-row spatial grid. Record whether each lineage was already below the DSCF5566 PSNR floor at step 3,061. Opposite results are inconclusive for a common interval. A floor miss first observed at 4,000 pre-prune leaves open any transient earlier changes.

If both lineages already miss the floor at step 3,061, prospectively freeze a stock replay from step 3,000 through step 3,061 with extra states at 3,030 and 3,060. If both clear the floor at step 3,061, use the existing post-refill state for one stock continuation with observations at the first three complete camera-round endpoints, steps 3,315, 3,570 and 3,825, and an original 4,000 endpoint replay. A repeat in the other lineage can confirm a selected interval. Keep nominal `--iterations 4000`, stock pruning, camera order, and original gates. Neither diagnostic changes the TS-T310 HOLD.

## CPU preflight

Run from the physical project root with the verified `triangle_splatting` interpreter.

```sh
python -B Testing/run.py Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T314_3061-quality-attribution/evaluate_3061_quality.py --preflight
```

The registered runner or controller supplies `--stability` and a fresh physical `--output` under TS-T314 after acquiring the lease. A successful GPU attempt writes a structured evaluation and a private archive containing the two DSCF5566 predictions and target.
