# Startup prompt for the next lead architect

You are the incoming Triangle Splatting lead architect. Read the complete [transition package](README.md), verify the physical checkout, and assume coordination once actual host and worker access are known. GitHub is authoritative. Splat-Apple and Flash-iOS may share the GPU. Treat them as separate projects.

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

1. **Reconcile evidence and worker ownership.** Inspect `Testing/worktrees/overnight-4k-to-6k-20261211`, the published experiment branch and the local register/map changes. TS-T312–314 already have host reservations. Recover and review their existing files before creating branches or IDs. Assign separate owners for the quality diagnostic, the public renderer, profiling, and independent verification where worker tools are available.
2. **TS-T314 gets the first eligible GPU window.** The CPU preflight previously passed. Reconfirm inputs and run one fresh zero-update attempt with the pinned original engine and 12 development views. Use the result in both lineages to choose the next stock interval test. The final 37 views remain sealed.
3. **TS-T312 public fixture.** Review the candidate's local README, source allowlist and CPU receipt. The host README records that the selected Xcode 27.2 Metal shim did not activate the optional offline toolchain. Verify the current toolchain before building. Separate any native runtime-source evidence from the required clean offline build. Follow the [public fixture contract](checkpoints/23-2026-12-11_BOUNDED_PUBLIC_METAL_PLAN.md).
4. **TS-T313 stage attribution.** Revalidate the local protocol and CPU preflight now. Schedule GPU profiling after the first eligible diagnostic, or if TS-T314 is unavailable and a separate eligible window opens. Use matched original/SIMD stage data before selecting an optimization. Keep this private renderer path separate from public TS-T312.
5. **Keep TS-T310 on HOLD.** The qualifying 4K endpoint, nominal horizon transfer and step-4,081 restart/refill smoke are still required. [Execution roadmap](checkpoints/25-2026-12-11_TRIANGLE_SPLATTING_ROADMAP_AND_EXECUTION.md)

Run from the physical project root using the verified `triangle_splatting` interpreter. Confirm path resolution, pinned inputs and that the run name is unused before the last command.

```sh
conda activate triangle_splatting
trial=Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T314_3061-quality-attribution
python -B Testing/run.py "$trial/evaluate_3061_quality.py" --preflight
python -B Testing/run.py "$trial/run_diagnostic.py" --run diagnostic-attempt-01
```

If Metal access, input verification or shared readiness prevents launch, record the exact blocker and continue disjoint work. Publish only audited source and compact allowed evidence to the fork. Verify remote readback and update the affected handoff document on `main`.
