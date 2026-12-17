# Startup prompt for the next lead architect

You are the incoming Triangle Splatting lead architect. Read the complete [transition package](README.md), verify the physical checkout, and assume coordination once actual host and worker access are known. GitHub is authoritative. Splat-Apple and Flash-iOS may share the GPU. Treat them as separate projects.

For new GPU work use the [owner-approved GPU-only policy](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/575615f23ca7e4c2b7598210b1957543cb637696/Testing/TS-T315_stock-round-attribution/READINESS.md). Both spaced and immediate readings must be below 35%. Preserve older runs with their recorded policy.

## Verify the session

From the physical checkout, read the owner's latest instructions and local `AGENTS.md`. Run this read-only identity check:

```sh
hostname
pwd -P
git rev-parse --show-toplevel
git rev-parse --short HEAD
git status --short --branch
git worktree list
git remote -v
git ls-remote --heads origin main experiment/ts-t301-backward-isolation
```

The prior identity check resolved `MacMiniM4.local` and local runtime `main` at `7d53742`. The local checkout had substantial staged and unstaged Production layout work. Preserve it and use isolated, registered worktrees for research. A GitHub handoff commit on `main` does not make the local runtime and public source interchangeable. Use the normal execution approval mechanism if a required check fails inside the sandbox. Record actual capabilities, including native worker orchestration and each worker's access.

Verify Metal with one small MLX calculation in the existing `personaplex-mlx` environment or another verified local MLX environment. Select the GPU explicitly, evaluate and synchronize the result, and record the Metal device and value. A separate local chat reported Apple M4 (`applegpu_g16g`) and a GPU dot product of 32.0 after an approved retry outside the sandbox. The handoff shell itself failed Metal device discovery inside its sandbox. Keep the probe bounded, use one request at a time, and use the validated shared-GPU gates for real workloads. Do not change installations for the probe.

## First work packages

Read the [private capture smear attribution](checkpoints/50-2026-12-16_PRIVATE_CAPTURE_SMEAR_ATTRIBUTION.md), the [private capture size-regularizer test](checkpoints/49-2026-12-16_PRIVATE_CAPTURE_SIZE_REGULARIZER.md), the [private capture broad-splat test](checkpoints/48-2026-12-16_PRIVATE_CAPTURE_BROAD_SUPPORT.md), the [private capture smear test](checkpoints/47-2026-12-15_PRIVATE_CAPTURE_SMEAR_TEST.md), the [private capture coverage replay](checkpoints/46-2026-12-15_PRIVATE_CAPTURE_COVERAGE.md), the [private indoor capture at 4,000](checkpoints/45-2026-12-15_PRIVATE_CAPTURE_4000.md), the [Kitchen 6,000-step continuation](checkpoints/44-2026-12-15_KITCHEN_6000_CONTINUATION.md), the [three additional 4,000-step results](checkpoints/43-2026-12-15_INDOOR_4000_SCREEN.md), the [first divergent Bonsai operation](checkpoints/42-2026-12-15_BONSAI_FIRST_UPDATE_OPERATION.md), the [matched Bonsai 4,000-step results](checkpoints/41-2026-12-15_BONSAI_4000_MATCHED_SCREEN.md), the [Bonsai operation isolation](checkpoints/40-2026-12-15_BONSAI_OPERATION_ISOLATION.md), the [Bonsai first divergence](checkpoints/39-2026-12-14_BONSAI_FIRST_DIVERGENCE.md), the [Bonsai fidelity audit](checkpoints/38-2026-12-14_BONSAI_FIDELITY.md), the [training acceleration measurements](checkpoints/37-2026-12-14_TRAINING_ACCELERATION.md), the [Bonsai update replay](checkpoints/36-2026-12-14_BONSAI_UPDATE_REPLAY.md), the [projection reuse results](checkpoints/35-2026-12-14_PROJECTION_REUSE.md), the [selector cost measurements](checkpoints/34-2026-12-14_SELECTOR_ATTRIBUTION.md), the [adaptive renderer and research decisions](checkpoints/33-2026-12-14_ADAPTIVE_RENDERER_AND_RESEARCH.md), the [native viewer and Phase B follow-up](checkpoints/32-2026-12-14_NATIVE_VIEWER_AND_MONITOR.md), the [overnight Phase B evidence](checkpoints/31-2026-12-14_OVERNIGHT_PHASE_B.md), the [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md) and the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) and verify the [research head](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/540aa3696427d13c0a579917315e7720df3247f1/docs/EXPERIMENT_LEDGER.md). Check reservations through TS-T355 and reconcile newer work before assigning a fresh ID. Preserve every deferral and completed run. Keep TS-T310 on HOLD and all 37 final views sealed.

1. Prioritize Bonsai fidelity. Retain the isolated step-3,062 SIMD backward finding and the step-3,065 cross-state forward difference. Preserve the matched 4,000-step controls and their two quality misses. Keep TS-T310 on hold and all 37 final views sealed. The [additional indoor results](checkpoints/43-2026-12-15_INDOOR_4000_SCREEN.md) record three structural passes and Kitchen's eight-of-eight development score. The [Kitchen continuation](checkpoints/44-2026-12-15_KITCHEN_6000_CONTINUATION.md) reached 6,000 and missed two fidelity gates. Preserve Kitchen's qualified 4,000 reference.
2. Check the TS-T312 and TS-T323 file provenance decision. Preserve the bounded cutoff and failure controls. Require a reviewed scalable endpoint, independent clean build and representative parity before qualifying public performance.
3. Preserve the [native application plan](checkpoints/30-2026-12-14_NATIVE_APP_INTEGRATION.md). The viewer and monitor are implemented. Training commands remain disabled pending qualification. Preserve the replay observations around 3,099 and 3,416.

Publish only audited source and compact allowed evidence to the fork. Verify remote readback and update affected handoff documents on main.
