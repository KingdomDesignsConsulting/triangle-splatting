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

Read the [overnight Phase B evidence](checkpoints/31-2026-12-14_OVERNIGHT_PHASE_B.md), the [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md) and the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) and verify the [research head](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/5295937d22032696eaa53f2c5e94bf8b3aef4434/docs/EXPERIMENT_LEDGER.md). Check reservations through TS-T327 and reconcile newer work before assigning a fresh ID. Preserve every deferral and completed run. Keep TS-T310 on HOLD and all 37 final views sealed.

1. Prioritize Phase B real-time Metal rendering. Review TS-T318 through TS-T327 results and any open leases before launching further work. Follow the [active roadmap](04-ADAPTIVE-PHASES-ROADMAP.md). Preserve the same GPU-only policy and all numerical gates.
2. Check the TS-T312 and TS-T323 file provenance decision. Preserve the bounded cutoff and failure controls. Require a reviewed scalable endpoint, independent clean build and representative parity before qualifying public performance.
3. After Phase B is complete, start [native Apple application integration](checkpoints/30-2026-12-14_NATIVE_APP_INTEGRATION.md) before resuming Phase A. Preserve the Phase A observations planned around 3,099 and 3,416.

Publish only audited source and compact allowed evidence to the fork. Verify remote readback and update affected handoff documents on main.
