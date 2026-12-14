# Triangle Splatting roadmap and execution plan

Updated December 13, 2026 Pacific. The original execution baseline was [`024013c`](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/024013ca055bda56fcd74ab2fb663f2dcea23308) on `experiment/ts-t301-backward-isolation`. Start the ready work in the current session. GPU access and observed results determine when dependent work can start. The architecture handoff sets the priorities. The constitution and succession protocol govern experimentation, publication and promotion. [Project constitution](../01-PROJECT-CONSTITUTION.md) · [Succession protocol](../05-CONTEXT-CONTINUITY-PROTOCOL.md)

## Current decisions

- **TS-T314 is first for the GPU.** TS-T311 attempt 03 reproduced the endpoints. Both failed gates were present before the final prune and about 99.3% of DSCF5566 excess MSE was already present. Use two saved step-3,061 states to locate the loss around the first refill. Keep stock pruning fixed. [TS-T311 result](24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md)
- **Advance TS-T312 and TS-T313 in parallel on CPU.** TS-T312 passed CPU fixture and packing checks. TS-T313 passed CPU preflight for matched original/SIMD tile-list profiling. Schedule their GPU stages separately. [Campaign checkpoint](26-2026-12-11_TRIANGLE_SPLATTING_CAMPAIGN_CHECKPOINT.md)
- **TS-T310 remains on HOLD.** It needs a peer-bound 4,000-step quality/resource GO, live nominal-6001 boundary transfer and step-4,081 atomic restart/refill smoke. [TS-T310 protocol](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T310_6k-continuation-protocol/PROTOCOL.md)

## Completion of previously established goals

Each engineering goal has five milestones worth 20 percentage points each. The score counts completed evidence milestones. The milestones vary in effort and calendar time. A bounded result earns credit for that exact scope. The earlier goals and their rationale are preserved in the [historical roadmap](../04-ADAPTIVE-PHASES-ROADMAP.md).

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

The earlier work spans different backends and workloads. Keep the receipt attached to each claim when changing qualification scope. [Technical evidence](../02-CURRENT-TECHNICAL-STATE.md) · [Private SIMD forward benchmark](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/docs/METAL_SIMD_QUALIFICATION_2026-12-07.md) · [TS-T303 training confirmation](16-2026-12-10_TS-T303_CONFIRMATION_RESULTS.md) · [TS-T305 training confirmation](18-2026-12-10_TS-T305_LONGER_WINDOW_RESULTS.md) · [TS-T307 and TS-T309 outcomes](22-2026-12-11_4K_TO_6K_OVERNIGHT_CLOSEOUT.md)

### Historical frame-rate targets

The measured 67.80 ms synchronized forward median corresponds to **14.75 renderer FPS** on the private fixed 780×520 Bonsai view. Target attainment divides 14.75 FPS by the target. These are single-workload throughput ratios. App frame rate and public-renderer performance need separate measurements. [Benchmark](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/docs/METAL_SIMD_QUALIFICATION_2026-12-07.md)

| Target | Frame budget | Throughput attainment | Latency reduction still needed from 67.80 ms |
|---|---:|---:|---:|
| 20 FPS | 50.00 ms | **74%** | 26.3% |
| 30 FPS | 33.33 ms | **49%** | 50.8% |
| 60 FPS | 16.67 ms | **25%** | 75.4% |

Reaching 4,000 is about **67%** of the 6,000-step count. The 40% reconstruction score above measures qualification milestones. The stock 4,000-step result remains on HOLD.

## Roadmap

### Short term · current session and first eligible GPU window

1. Run TS-T314 and independently resolve whether both lineages cross the DSCF5566 floor by step 3,061.
2. Freeze the next stock interval test from its result. If both miss by 3,061, use observations at 3,030 and 3,060 on a replay through 3,061. If both clear, observe the next full camera-round endpoints at 3,315, 3,570 and 3,825, with a replayed 4,000 endpoint. Treat mixed results as inconclusive for a common interval.
3. Review and qualify TS-T312's bounded native fixture, including offline shader output and independent readback. A 780×520 Bonsai view exceeds the fixture cap and belongs to later representative qualification.
4. Prepare TS-T313 for a separate eligible GPU slot. Reuse existing stage timers and freeze the paired full-forward and memory comparisons before choosing a tile-list change.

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

| Work | Owner and evidence |
|---|---|
| TS-T314 attribution | Training and reconstruction worker validates the sealed states, reproduces anchor-view PSNR to 0.001 dB, then reports all 12 views and both interval decompositions. The verifier checks camera/lineage identities and both floor decisions. |
| TS-T312 clean fixture | Renderer/build worker freezes source and toolchain identity, then records host/offline artifact digests, complete native RGB/alpha, branch/order canaries and failure behavior. The verifier repeats in a separate clean build. |
| TS-T313 stage profile | Numerical/performance worker pairs original and SIMD profiling and reports build stages, synchronized forward time and memory scope. Review the stage data before registering a candidate. |

### Medium execution

| Work package | Owner and dependency | Required evidence and decision |
|---|---|---|
| 4,000-step quality intervention | Training worker after TS-T314 and the selected stock control; verifier independently scores the run. | Pair the stock control and one evidence-selected intervention from pinned states. Use the selected matched compute or population budget, the same 12 development cameras and the frozen quality gates below. Advance only on a verified post-prune PASS plus resource review. |
| 4,081 smoke and 6,000 study | Training and resume workers after 4,000 GO. Independent verifier checks the peer and horizon binding first. | Obtain the exact quality-GO receipt expected by TS-T310. Prove the 4,000-step nominal-horizon transfer, regenerate the boundary from the approved step-3,061 state under the approved nominal-6001 recipe, and verify atomic save/reload through the actual 4,081 refill. On smoke PASS, freeze and run the full controlled 6,000 study with 5,000 and 6,000 structural events and normal-loss activation recorded. |
| Public representative inference | Renderer/build worker after bounded Metal fixture PASS and source review. | Use a scalable workload path, approved comparator, and at least five development views at two resolutions plus moving-camera input. Verify native selection, fallback, rollback, memory trend and paired synchronized 100/300-render blocks. Independent clean build and execution precede opt-in integration. |
| Structural resume and SIMD evidence | Resume worker owns restore and fault cases. Numerical worker owns matched SIMD arms in a distinct run directory or worktree. | Test exact state load, interrupted generation recovery, corrupt/older checkpoints, and original-repeat versus candidate within frozen quality and resource scopes. Add live prune/SH/refill coverage. Expand to contrasting scenes after their baselines are approved. Keep new evidence campaign-bound and retain the TS-T302 result. |
| Measured acceleration | Numerical and performance worker after comparable baselines; verifier repeats before integration. | Separate projected/setup, binning, ordering, compositing, backward and host/readback timing where measurable. Select one demonstrated bottleneck. Use uninstrumented accepted timing runs for median/p95, memory trend and full-step or time-to-quality. Preserve ordering, gradient and nondeterminism controls. |
| Integration | Resume and integration worker after each track qualifies. | Verify production entry points, compatibility, opt-in behavior, backend reporting, fallback and rollback from audited source. Record each accepted scope and any deferred claim on GitHub. |

The existing comparable 4,000-step gate requires ≥5% detail MAE reduction, ≥3% fine-band relative-error reduction, detail improvement on ≥8 of 12 development views, mean PSNR loss ≤0.05 dB and worst-camera PSNR loss ≤0.25 dB. Mean SSIM loss is limited to 0.001, mean LPIPS increase to 0.002 and worst-camera detail MAE increase to 10%. Report synchronized training time, peak RSS, measured Metal allocation and triangle population. Freeze explicit resource ceilings in the new intervention protocol. [Frozen quality basis](21-2026-12-11_4K_TO_6K_PREREGISTRATION_DRAFT.md) · [Observed gate decisions](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T310_6k-continuation-protocol/overnight-decision.json)

### Scheduling, isolation and closeout

Use one shared GPU window at a time. Preserve the four spaced samples where required and eight immediate consecutive readings below 30%. Follow the existing readiness controllers and allow deferral on contention. Separate queue time from evaluator time. TS-T311 attempt 03 took 42.27 seconds including its immediate gate. TS-T309 ran 939 steps in about 160 seconds per arm. Estimate future timings from their own pilot and account separately for checkpointing, evaluation and verification.

Check the host register because TS-T312 through TS-T314 are already reserved. Use disjoint registered worktrees and fresh run directories. Record exact commands, digests, quality/performance/resource evidence, publication state and the next decision. Keep raw private outputs within the physical checkout.

[First runnable work package](../STARTUP-PROMPT.md#first-work-packages) · [TS-T309 timing and gate receipts](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T310_6k-continuation-protocol/overnight-decision.json)
