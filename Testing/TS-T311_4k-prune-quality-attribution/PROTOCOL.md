# TS-T311 Bonsai 4K prune quality attribution

Frozen December 11, 2026 Pacific against research commit `574bf04964f2ece7e84e45e78b095088d85bec22`. The outcome of TS-T309 was HOLD and the original quality gates still govern advancement to TS-T310. TS-T311 diagnoses the missed gates using saved states and zero optimizer updates.

## Question and controls

Test whether the DSCF5566 quality loss already crosses the original −0.25 dB camera floor at 4,000 pre-prune, appears on pruning, or is distributed across both intervals. Read the answer independently for both lineages and report disagreement. For the detail gate, report the original all-camera aggregation for each interval and the pre- and post-prune totals against the shared 3,000 baseline. A pre-prune crossing is a diagnostic observation. It cannot qualify the post-prune training state.

| Exact state | Population | SHA-256 |
|---|---:|---|
| Shared 3,000 post-prune | 127,919 | `c3e247650ac8dc84c7245a03c0d5e3d606c6196e3bc80d63fe356e21d7fbbc4f` |
| Continuous 4,000 pre-prune | 127,919 | `02567e51c31ffb1a3086a6a13d30d9f8843f353dc36ed5dcbf0d0b0224260c71` |
| Continuous 4,000 post-prune | 123,690 | `a108461f626cbaab48ed4d9cc91a74ddda50d424a4ae78c9fe7e066a04f50c8f` |
| Resumed 4,000 pre-prune | 127,919 | `6c7091bc5d61de5b35578aea3d469758ea4ed7aed7186eba99e6d4a15465c96f` |
| Resumed 4,000 post-prune | 123,671 | `27cb69e96cb9b2a34952a7a5224964eb472eabcd18ba2f4d5506b76c4fe5ba39` |

Verify the checkpoint sidecars and bytes before loading with `weights_only=True`. Pre-prune files are read-only rendering inputs with no optimizer payload. Verify the underlying TS-T309 evaluation plans, receipts, source, split, camera map, images, offline weights and original Metal engine. Independently replay the 4,000 prune mask on CPU. Require byte-exact ordered survivor render parameters, stable scalar settings and equivalent rebuilt point indexing before interpreting a same-engine pre/post difference as the effect of the prune operation.

Use all 12 frozen development cameras at 780×520 and the exact TS-T309 camera construction, background and metrics. Read only training image pixels and the training-only COLMAP map. The 255 training / 37 final split stays frozen. Reproduce the prior endpoint metrics on all 12 cameras before interpreting the new contrast. The diagnostic replay tolerances are absolute 0.001 dB PSNR and 0.0001 for each other metric. These diagnose renderer/measurement reproducibility and leave the TS-T309 advancement gates intact.

## Analysis and decision

Report the baseline, both pre-prune states, both post-prune states and paired camera metrics. For each lineage and DSCF5566, calculate signed RGB pixel squared-error differences for 3,000 post→4,000 pre and 4,000 pre→post using a fixed grid of six columns and five rows, 130×104 pixels each. Store the five float images and target locally. Report the leading positive tiles with pixel bounds and signed contribution to full-frame MSE, alongside both whole-frame interval changes. The tile and stage totals must close numerically. A positive value worsens error. Rank by signed contributions; these diagnostics do not change the camera inventory, masks or quality gates.

The diagnostic passes execution only after all five states, all 12 cameras, both endpoint receipt comparisons and spatial accounting finish. Invalid inputs, missing metrics, replay mismatch or incomplete render halt causal interpretation. No training launch follows from completion alone. A candidate training or pruning intervention requires a separate registration, matched controls and fresh prospective outcomes. TS-T310 remains on HOLD pending its existing prerequisites.

## Execution

Use the existing physical research runtime and the dedicated research worktree. From the physical project root with the verified `triangle_splatting` interpreter active:

```sh
env KMP_SHM_DISABLE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -B Testing/run.py Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T311_4k-prune-quality-attribution/verify_prune_witness.py
env KMP_SHM_DISABLE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -B Testing/run.py Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T311_4k-prune-quality-attribution/evaluate_prune_quality.py --preflight
python -B Testing/run.py Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T311_4k-prune-quality-attribution/run_diagnostic.py --run diagnostic-attempt-01
```

Use a fresh run name on retry. The controller holds the existing Triangle Splatting lease, watches Splat-Apple, requires four readings spaced by at least 30 seconds and invokes the existing eight-consecutive-samples GPU gate. Readiness has a 500-second wall budget with a 150-second render reservation. The worker exits on contention or its budget. Deferrals are resource outcomes. Allow parallel CPU review only when it does not disturb a shared GPU workload. Keep raw checkpoints, logs, images and traces inside the physical checkout. The training worker owns the evaluator, the architect owns the controller and decision, and the independent verifier owns receipt and checkpoint readback.
