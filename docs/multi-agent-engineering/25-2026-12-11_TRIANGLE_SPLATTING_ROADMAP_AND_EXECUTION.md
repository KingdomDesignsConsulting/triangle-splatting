# Triangle Splatting roadmap and execution plan

December 11, 2026 Pacific. Evidence baseline [`024013c`](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/024013ca055bda56fcd74ab2fb663f2dcea23308) on `experiment/ts-t301-backward-isolation`. Start the ready work in the current session. GPU access and observed results determine when dependent work can start. The architecture handoff sets the priorities. The constitution and succession protocol govern experimentation, publication and promotion. [Project constitution](01-PROJECT-CONSTITUTION.md) · [Succession protocol](05-CONTEXT-CONTINUITY-PROTOCOL.md)

## Current decisions

- **Diagnose the 4,000-step quality miss before another long training run.** Both Bonsai lineages reached 4,000. Detail MAE reductions were 3.97% and 4.29% against a 5% gate. DSCF5566 lost 0.505 and 0.519 dB against a 0.25 dB maximum loss. TS-T311 independently verified that the ordered surviving render parameters match bit for bit across the 4,000-step prune. The last attempt deferred before rendering after six windows flagged Splat-Apple activity. The open question is how much of the image error was already present before pruning. [TS-T311 closeout](24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md)
- **Build public Metal inference in parallel.** TS-T308 passed all 20 bounded RGB/alpha CPU fixtures. The first native milestone is an independently authored, clean-build Metal forward path that reproduces those fixtures and explicit numerical boundary cases. TS-T300 records unresolved historical source provenance. The existing private renderer supplies private reference evidence. [Public Metal plan](23-2026-12-11_BOUNDED_PUBLIC_METAL_PLAN.md) · [Source disposition](12-2026-12-10_TS-T300_PUBLIC_RENDERER_CONTRACT.md)
- **Keep TS-T310 on HOLD.** The 6,000-step protocol and six CPU launcher checks are complete. A new 4,000-step quality and resource decision must bind the eligible peer lineage. The live 4,000 boundary transfer and step-4,081 atomic restart/refill smoke precede a full 6,000-step study. [Overnight closeout](22-2026-12-11_4K_TO_6K_OVERNIGHT_CLOSEOUT.md) · [TS-T310 protocol](../../Testing/TS-T310_6k-continuation-protocol/PROTOCOL.md)

## Completion of previously established goals

Each engineering goal has five milestones worth 20 percentage points each. The score counts completed evidence milestones. The milestones vary in effort and calendar time. A bounded result earns credit for that exact scope. The earlier goals and their rationale are preserved in the [historical roadmap](04-ADAPTIVE-PHASES-ROADMAP.md).

| Previous goal | Complete | Milestones with evidence | Milestones still to earn |
|---|---:|---|---|
| Reproducible public Metal inference | **40%** | 1. Audited the historical source and documented an independent behavior contract. 2. Independently reproduced the bounded RGB/alpha oracle, 20/20 fixtures. | 3. Clean build and live Metal parity on fixtures. 4. Representative scene parity and sustained resource tests. 5. Independent reproduction and opt-in integration with fallback and rollback. |
| Reliable opt-in Apple Silicon training | **40%** | 1. Bounded fixed-state gradient and optimizer parity with numerical controls. 2. TS-T303 and TS-T305 each passed 16/16 matched blocks over their 10- and 50-update windows, including the longer window's real camera refill. | 3. Matched original/SIMD checks across live topology changes. 4. Reproduced convergence, throughput and memory across scenes. 5. Independently qualified opt-in trainer through ordinary entry points. |
| Reliable checkpoint and resume | **60%** | 1. Versioned complete saved-state format and CPU proof. 2. Exact 35-tensor live post-prune restore and sampler refill. 3. Multi-block TS-T307 atomic restart and TS-T309 bridge evidence on the original backend. | 4. Live recovery coverage across structural/SH schedules, interruption and corruption. 5. Supported entry-point integration, older checkpoint compatibility and independent rollback/recovery. |
| Faster forward rendering with preserved semantics | **40%** | 1. Private candidate forward and order parity on development views. 2. Repeated synchronized fixed-view improvement, including 108.57 → 67.80 ms over 300 renders. | 3. Current workload profiling and optimization with unchanged output decisions. 4. Reproduce ≤50 ms on a comparable workload with resource and parity evidence. 5. Integrate a qualified path with representative stability and rollback evidence. |
| Faster backward pass and full training iteration | **20%** | 1. Bounded accumulation analysis and exploratory paired full-step timing, 162.00 → 148.15 ms in one study. | 2. Reproducible stage-level and full-step baseline. 3. Measured gain from one targeted change with numerical parity. 4. Reproduced time-to-quality and memory benefit through structural events. 5. Independent adoption decision for the opt-in trainer. |
| Better reconstruction from 3,000 through 6,000 steps | **40%** | 1. Frozen 255 training/37 final Bonsai baseline with training-only initialization. 2. Two verifiable 4,000-step lineages and a prospectively defined quality comparison. | 3. Independently pass the frozen post-prune 4,000 quality and resource gate. 4. Pass the live restart/refill smoke and complete the controlled 6,000 study. 5. Demonstrate a replacement-quality and resource advantage in confirmatory evaluation after selection is frozen. |
| Adaptive triangle allocation and better quality per triangle | **40%** | 1. Bounded contributor attribution tooling. 2. Bounded independent child insertion and depth ordering. | 3. Train-time candidate through a structural event. 4. Equal-population or equal-compute quality/resource win with matched controls. 5. Reproduced gain on additional scenes with a release decision. |
| Generalization across scenes | **20%** | 1. A pinned Bonsai benchmark and split with measurable development and final evaluation scope. | 2. Frozen splits and baselines on at least two additional scenes. 3. Cross-scene inference parity and memory stability. 4. Cross-scene training and resume qualification through structural events. 5. Independent confirmation of quality and resource claims at the stated scope. |

The earlier work spans different backends and workloads. Keep the receipt attached to each claim when changing qualification scope. [Technical evidence](02-CURRENT-TECHNICAL-STATE.md) · [Private SIMD forward benchmark](../METAL_SIMD_QUALIFICATION_2026-12-07.md) · [TS-T303 training confirmation](16-2026-12-10_TS-T303_CONFIRMATION_RESULTS.md) · [TS-T305 training confirmation](18-2026-12-10_TS-T305_LONGER_WINDOW_RESULTS.md) · [TS-T307 and TS-T309 outcomes](22-2026-12-11_4K_TO_6K_OVERNIGHT_CLOSEOUT.md)

### Historical frame-rate targets

The measured 67.80 ms synchronized forward median corresponds to **14.75 renderer FPS** on the private fixed 780×520 Bonsai view. Target attainment divides 14.75 FPS by the target. These are single-workload throughput ratios. App frame rate and public-renderer performance need separate measurements. [Benchmark](../METAL_SIMD_QUALIFICATION_2026-12-07.md)

| Target | Frame budget | Throughput attainment | Latency reduction still needed from 67.80 ms |
|---|---:|---:|---:|
| 20 FPS | 50.00 ms | **74%** | 26.3% |
| 30 FPS | 33.33 ms | **49%** | 50.8% |
| 60 FPS | 16.67 ms | **25%** | 75.4% |

Reaching 4,000 is about **67%** of the 6,000-step count. The 40% reconstruction score above measures qualification milestones. The stock 4,000-step result remains on HOLD.

## Roadmap

### Short term · current session and first eligible GPU window

1. **Finish TS-T311.** Render five sealed states across the same 12 development cameras. Reproduce the earlier endpoint metrics before using either pre/post comparison. In both lineages, quantify the 3,000 post → 4,000 pre and 4,000 pre → post effects. Identify the DSCF5566 regions driving the loss and report DSCF5644 as the secondary regression.
2. **Pick the next 4,000-step experiment from those results.** If the decline is already present pre-prune, study the training interval with the original prune held fixed. If the prune crosses the quality boundary in both matched comparisons, design one contribution-aware retention hypothesis with a matched triangle budget. If attribution is mixed or inconsistent, seek one smaller discriminating control first.
3. **Prepare the first public Metal candidate.** Register an isolated experiment after a live register check. Freeze the source allowlist, toolchain, geometry envelope, CPU oracle and numerical expectations. Build and run a bounded native fixture smoke when the GPU is available. The CPU oracle caps images at 262,144 pixels. A 780×520 Bonsai view has 405,600 pixels and belongs to representative qualification.
4. **Prepare performance and resume follow-ups on CPU.** Collect comparable baseline inputs, separate stage profiling from end-to-end timing, and inventory which structural/failure cases already have receipts. Keep design work moving during GPU deferrals.

### Medium term · start each follow-up as its gate passes

1. **Recover 4,000-step quality and earn the 6,000 launch decision.** Execute a matched control and evidence-selected intervention with prospective replication. Require a qualifying sealed post-prune endpoint. For TS-T310, verify the transfer into the nominal-6001 recipe and run the restored step-4,081 smoke, including the real refill. Then run matched 4,000/5,000/6,000 comparisons as resource forecasts and the smoke permit.
2. **Qualify public opt-in inference on representative scenes.** Progress from fixture parity to a scalable primitive/order path and approved original-reference comparison. Test at least five development views at two resolutions plus a moving-camera sequence. Verify dispatch, fallback, rollback, p95 and memory stability in an independent clean checkout.
3. **Qualify resume and SIMD training through structural events.** Exercise actual topology changes, SH transitions, sampler/RNG restoration and interruption recovery. Rerun original-repeat and candidate comparisons from sealed states. Extend the workload to a contrasting indoor and outdoor scene once their data, splits and budgets are pinned.
4. **Make one targeted performance improvement at a time.** Profile forward and backward with their respective synchronized and full-step baselines. Choose the bottleneck with the best measured opportunity and verify parity, latency, memory and training quality after the change. The next comparable forward milestone is a reproducible **≤50 ms**.

### Long term · after those qualification gates

- **Deliver a reliable opt-in Apple Silicon renderer and differentiable trainer.** Promote verified inference and training through their own entry points with preserved compatibility, repeatable installation, backend reporting, fallback and rollback. Cover multiple scenes, sustained sessions, and interruption/restart.
- **Improve reconstruction per triangle, per byte, and per minute.** Validate learned geometry, appearance, and contribution-aware pruning or subdivision on fresh matched studies. Use the 37 sealed final Bonsai views for confirmatory assessment after development selection. Pursue 10,000 steps only if the controlled 6,000 study earns it.
- **Progress from 20 to 30 and 60 renderer FPS on defined workloads.** Retain common scenes, image sizes, camera motion, memory budgets and quality constraints. Track p95 and memory health along with medians. Add broader hardware coverage as release claims expand.

## Short- and medium-term execution plan

### Sub-agent assignments

These roles are proposed for execution. The architect assigns and tracks each actual owner when work starts. Authors and independent verifiers are separate at each consequential acceptance gate.

| Role | Owned scope | Handoff to the architect |
|---|---|---|
| Lead architect | Priorities, permanent TS IDs, branch/worktree leases, frozen decisions and shared GPU slots | Compact decision, verified GitHub head and exact continuation command |
| Training and reconstruction worker | TS-T311 local runs, quality decomposition, then the selected 4,000-step intervention and TS-T310 study | Per-camera metrics, lineage and population evidence, protected checkpoint hashes, run status and resource use |
| Renderer and build worker | Independently authored standalone forward path and later scalable inference harness in its own registered worktree | Source allowlist, build/dependency manifest, SDK and artifact digests, fixture and representative run evidence |
| Numerical and performance worker | CPU comparison design, then a separate registered profiling/optimization or structural SIMD study | Stage profiles, controlled latency and memory deltas, numerical equivalence and full-step evidence |
| Resume and integration worker | The scoped checkpoint fault and compatibility suite, then qualified entry-point wiring and rollback | Restore and interruption receipts, fallback and legacy compatibility evidence, review-ready integration patch |
| Independent verifier | Read-only review of frozen inputs and source, arithmetic/receipt readback, independent GPU repeat or fresh build where needed | Independent PASS, FAIL or INCOMPLETE with digests, tested scope and a falsifying observation if applicable |

### Short execution

| Work package | Owner and order | Inputs and acceptance | Stop or handoff |
|---|---|---|---|
| TS-T311 CPU readiness | Training worker, then verifier. Run immediately from the physical checkout. | Pinned TS-T309 runtime and plans, the shared 3,000 state and 4,000 pre/post checkpoints for both lineages. Verify the original engine and exact survivor rows. Current witness is already PASS. | Resolve any input or control mismatch against the frozen receipt before launch. |
| TS-T311 Metal attribution | Training worker, first eligible GPU slot. Verifier checks outputs afterward. | 5 states × 12 cameras with the same original Metal renderer. Endpoint replay must be within 0.001 dB PSNR and 0.0001 absolute for every other recorded metric. Complete all rows and the signed 5×6 DSCF5566 tile accounting. Record the leading positive RGB MSE contributions per interval. | Defer if readiness expires. Invalidate attribution on replay failure or missing outputs. Publish compact results with all camera values and explicit support for the decision. |
| Public Metal fixture candidate | Renderer/build worker starts CPU work in parallel. Verifier reviews the source list, fixture protocol and acceptance before GPU. | Register one isolated arm64 host and offline Metal shader implementing the TS-T300 contract. Pin the TS-T308 fixtures, checked sizes and the geometry packing envelope. Require full RGB/alpha comparisons, branch/order canaries, overflow/rejection behavior and explicit backend selection. Freeze numerical tolerances before GPU observation. | Report host, shader and GPU stages individually. Keep the historical source quarantine. Stop at the bounded fixture scope and log candidate-specific rejection cases. |
| Freeze the next experiment | Training worker and numerical worker submit evidence and a narrow hypothesis. Lead registers; verifier challenges controls. | Decide from both lineages and all 12 cameras. Summarize which interval drives scalar and spatial error and whether a proposed change distinguishes itself from original repeat variation. Freeze inputs, matched arms, repeat count, allowable time/space/memory and acceptance criteria before observing new outcomes. | If localization fails or lineages disagree materially, add the smallest controlled comparison. A completed diagnostic alone cannot advance TS-T310. |

### Medium execution

| Work package | Owner and dependency | Required evidence and decision |
|---|---|---|
| 4,000-step quality intervention | Training worker after verified TS-T311; verifier independently scores the run. | Pair the stock control and one evidence-selected intervention from pinned states. Use the selected matched compute or population budget, the same 12 development cameras and the frozen quality gates below. Advance only on a verified post-prune PASS plus resource review. |
| 4,081 smoke and 6,000 study | Training and resume workers after 4,000 GO. Independent verifier checks the peer and horizon binding first. | Obtain the exact quality-GO receipt expected by TS-T310. Prove the 4,000-step nominal-horizon transfer, regenerate the boundary from the approved step-3,061 state under the approved nominal-6001 recipe, and verify atomic save/reload through the actual 4,081 refill. On smoke PASS, freeze and run the full controlled 6,000 study with 5,000 and 6,000 structural events and normal-loss activation recorded. |
| Public representative inference | Renderer/build worker after bounded Metal fixture PASS and source review. | Use a scalable workload path, approved comparator, and at least five development views at two resolutions plus moving-camera input. Verify native selection, fallback, rollback, memory trend and paired synchronized 100/300-render blocks. Independent clean build and execution precede opt-in integration. |
| Structural resume and SIMD evidence | Resume worker owns restore and fault cases. Numerical worker owns matched SIMD arms in a distinct run directory or worktree. | Test exact state load, interrupted generation recovery, corrupt/older checkpoints, and original-repeat versus candidate within frozen quality and resource scopes. Add live prune/SH/refill coverage. Expand to contrasting scenes after their baselines are approved. Keep new evidence campaign-bound and retain the TS-T302 result. |
| Measured acceleration | Numerical and performance worker after comparable baselines; verifier repeats before integration. | Separate projected/setup, binning, ordering, compositing, backward and host/readback timing where measurable. Select one demonstrated bottleneck. Use uninstrumented accepted timing runs for median/p95, memory trend and full-step or time-to-quality. Preserve ordering, gradient and nondeterminism controls. |
| Integration | Resume and integration worker after each track qualifies. | Verify production entry points, compatibility, opt-in behavior, backend reporting, fallback and rollback from audited source. Record each accepted scope and any deferred claim on GitHub. |

The existing comparable 4,000-step gate requires ≥5% detail MAE reduction, ≥3% fine-band relative-error reduction, detail improvement on ≥8 of 12 development views, mean PSNR loss ≤0.05 dB and worst-camera PSNR loss ≤0.25 dB. Mean SSIM loss is limited to 0.001, mean LPIPS increase to 0.002 and worst-camera detail MAE increase to 10%. Report synchronized training time, peak RSS, measured Metal allocation and triangle population. Freeze explicit resource ceilings in the new intervention protocol. [Frozen quality basis](21-2026-12-11_4K_TO_6K_PREREGISTRATION_DRAFT.md) · [Observed gate decisions](../../Testing/TS-T310_6k-continuation-protocol/overnight-decision.json)

### Scheduling, isolation and closeout

- **First eligible GPU work is TS-T311.** The public renderer worker can implement and test CPU fixtures in parallel. After TS-T311, schedule the bounded fixture smoke or the next registered training control by which result will decide the next engineering step. TS-T310 waits for its prerequisites.
- **Use one shared GPU window at a time.** Keep four spaced samples where required and eight immediate consecutive readings below 30%. Watch Splat-Apple and other concurrent compute. The TS-T311 controller budgets 500 seconds for an attempt, including a 150-second evaluator reservation. Preserve aborted or deferred output in a fresh run directory and release the lease. Retime on a fresh window for performance claims.
- **Use the permanent register for new work.** At the evidence baseline the next available entry is TS-T312. Recheck the live map, then reserve before writing code or opening an experiment branch. Use disjoint worktrees under `Testing/worktrees/` and fresh named run subfolders. Each worker reports a base SHA, owned paths, input digests, budget, acceptance and stop condition. [Operating protocol](03-MULTI-AGENT-OPERATING-PROTOCOL.md) · [Live version map](../TESTING_VERSION_MAP.json)
- **Close each work package with reproducible evidence.** Record PASS, FAIL, INCOMPLETE or DEFERRED, exact commands, digests, quality/performance/resource findings, branch head, active jobs and next decision. Keep private datasets, checkpoints, images and full traces under the physical checkout. Publish audited source and compact evidence to the fork and verify readback.

### Schedule from measured work

| Work | Start | Timing basis |
|---|---|---|
| CPU preflight and public Metal fixture preparation | Same session, in parallel | Use existing TS-T311 preflight, TS-T308 fixture results, and the reviewed public Metal plan. |
| TS-T311 attribution | First eligible GPU window | Four readiness samples 30 seconds apart, followed by the immediate GPU gate in the evaluator. The controller budgets 8 minutes 20 seconds per attempt, including up to 2 minutes 30 seconds for the evaluator. This is a controller budget. Actual render time is pending. |
| Next 4,000-step experiment | Freeze the next design as soon as TS-T311 distinguishes the cause. Use the next eligible GPU window for the first ready arm. | TS-T309 ran 939 steps in about 160 seconds per arm. Use a pilot with the actual intervention to update training time, then budget checkpointing, evaluation and independent verification separately. |
| TS-T310 and representative renderer qualification | Start each authorized test when its preceding gate passes | Forecast remaining training from the live smoke and measured checkpoint/evaluation costs. Use measured clean-build and fixture execution for comparable renderer scheduling. Track GPU queue time separately. |

[TS-T311 controller](../../Testing/TS-T311_4k-prune-quality-attribution/run_diagnostic.py) · [TS-T309 measured runtimes](../../Testing/TS-T310_6k-continuation-protocol/overnight-decision.json)

### First runnable work package

Run from the physical checkout. Use a fresh unused run name for each retry. The first two commands are CPU preflight. The third obtains the existing shared-GPU readiness window and launches the registered diagnosis.

```sh
conda activate triangle_splatting
trial=Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T311_4k-prune-quality-attribution
env KMP_SHM_DISABLE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -B Testing/run.py "$trial/verify_prune_witness.py"
env KMP_SHM_DISABLE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -B Testing/run.py "$trial/evaluate_prune_quality.py" --preflight
python -B Testing/run.py "$trial/run_diagnostic.py" --run diagnostic-attempt-02
```

The TS-T310 GPU entry point requires a genuine 4,000-step quality-GO receipt from the approved peer lineage. The renderer and quality intervention will receive executable commands when their registered protocols and frozen inputs exist. [TS-T311 protocol](../../Testing/TS-T311_4k-prune-quality-attribution/PROTOCOL.md) · [TS-T310 launcher](../../Testing/TS-T310_6k-continuation-protocol/extended_horizon.py)
