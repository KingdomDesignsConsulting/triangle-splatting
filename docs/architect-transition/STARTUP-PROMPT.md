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

The next quality task is TS-T315. Freeze the controller and scorer against the [current checkpoint](checkpoints/27-2026-12-13_ARCHITECT_CAMPAIGN.md) and its linked protocol. Start with the CPU plan below. The first saved-state diagnostic and two-camera stage profile are complete. Preserve their attempt-01 directories. Keep TS-T310 on HOLD and the final 37 views sealed.

```sh
conda activate triangle_splatting
base=Testing/TS-T309_4k-structural-resume-bridge
python -B Testing/run.py "$base/horizon.py" plan --nominal-iterations 4000 --until 4000 \
  --checkpoint-step 3315 3570 3825 --resume "$base/campaign-4000-20261211/continuous-attempt-01/resume_3061.pt"
```

1. Verify the published register, host reservations through TS-T315 and current branch heads. Use fresh confined caches and the existing execution approval mechanism. Never run the TS-T309 training command for a TS-T315 attempt. The old launcher confines writes to its own ID.
2. Test the new TS-T315 controller and scoring adapter on CPU, including rejection paths. Pin all inputs and obtain independent review before scheduling. Preserve separate readiness and execution budgets and qualifying samples for each GPU phase. Compare all sampled intervals to the sealed 3,000 state. Require a reproduced miss and agreement between lineages for a common interval.
3. Use the TS-T313 evidence to scope a conservative rectangle emission test. Check current reservations and allocate a fresh ID before implementing. Keep the private path isolated.
4. Isolate the fractional cutoff mismatch on TS-T312 before changing math. Review TS-T312 against the latest diagnostic result and the [bounded plan](checkpoints/23-2026-12-11_BOUNDED_PUBLIC_METAL_PLAN.md). Resolve file-level provenance and the offline toolchain before clean qualification. Runtime-source evidence alone cannot qualify the build.

Publish only audited source and compact allowed evidence to the fork. Verify remote readback and update affected handoff documents on main.
