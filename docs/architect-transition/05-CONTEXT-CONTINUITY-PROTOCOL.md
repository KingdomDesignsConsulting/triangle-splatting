# Context continuity and lead-architect succession

Status: standing continuity procedure. The repository is the durable memory of the project; a conversation, model instance, worker summary or shared chat link is not a substitute for source/evidence. Future leads should be able to resume from these files without rediscovering rejected research or repeating qualified work.

## Read order on succession

Start with the [index](README.md) and [startup prompt](STARTUP-PROMPT.md).

1. Confirm this is Triangle Splatting, not Splat-Apple. Read the owner's latest instructions and local AGENTS.md. Resolve the authorized checkout.
2. Read [constitution](01-PROJECT-CONSTITUTION.md) for non-negotiable boundaries and release authority.
3. Read [current technical state](02-CURRENT-TECHNICAL-STATE.md) and compare its evidence snapshot to actual local and remote heads.
4. Read [experiment ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/12bb8709ff5b51a51a6a6dfdbcde65f88d314696/docs/EXPERIMENT_LEDGER.md), [Testing register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/12bb8709ff5b51a51a6a6dfdbcde65f88d314696/docs/TESTING_VERSION_REGISTER.md), [JSON map](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/12bb8709ff5b51a51a6a6dfdbcde65f88d314696/docs/TESTING_VERSION_MAP.json) and [maintenance](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/12bb8709ff5b51a51a6a6dfdbcde65f88d314696/docs/TESTING_VERSION_MAINTENANCE.md).
5. Reopen latest relevant reports, manifests, raw summaries and exact source identities. Verify missing local inputs via archive-aware references; do not fabricate missing artifacts.
6. Read [operating protocol](03-MULTI-AGENT-OPERATING-PROTOCOL.md) and [adaptive roadmap](04-ADAPTIVE-PHASES-ROADMAP.md). Recover active tasks, ownership leases, blockers and next safe work.
7. Verify dirty state, worktrees, protected binaries/checkpoints and actual resource access. Reconcile discrepancies before writing or assigning IDs.

## Persistent decision register

These decisions survive a change of lead. Record subsequent amendments below or in a linked append-only decision log; never erase superseded evidence.

| ID | Decision | Reason / scope | Authority or evidence |
|---|---|---|---|
| ADR-001 | GitHub authoritative; no Google Drive development workspace | Prior storage constraints; audited public fork preserves upstream relationship | Owner direction; c3b6e9c |
| ADR-002 | Separate Triangle Splatting from Splat-Apple; strict checkout confinement | Prevent cross-project changes and external project writes | Owner direction; constitution |
| ADR-003 | Permanent TS-T IDs and versioned Testing directory for every new experiment/branch | Stable references, reproducible paths and worker isolation | Owner direction; f685b17 and register |
| ADR-004 | Preserve reorganized Production layout, relative aliases, archives, protected checkpoints | Avoid loss and breakage of historical reproduction | Root layout and migration receipts; f685b17 |
| ADR-005 | Idle GPU gate and exclusive timing lease | Control contention; defer rather than terminate unrelated jobs | Existing validated monitor; owner/project safeguards |
| ADR-006 | Independent inference/training qualification with fallback | Forward parity does not imply training equivalence | Architect decision; d215d88, 9052813 |
| ADR-007 | Do not require bitwise training trajectory as universal release criterion; use justified prospective envelope and practical quality margins | Original also varies; bounded rounding mechanism; screen remains unresolved | Architect decision, not blanket waiver; TS-T296–302 |
| ADR-008 | Public source clearance is independent of successful private build | Native provenance incomplete; preserve licenses/attribution or replace compliantly | TS-T300, release constitution |
| ADR-009 | Frozen 255/37 protocol; no final-view tuning | Avoid leakage and overstated generalization | Held-out baseline protocol |
| ADR-010 | Do not rerun rejected sparse interventions unchanged; reuse validated diagnostic/child infrastructure for broader training | Negative results distinguish implementation validity from research value | Prior ledger/report history |
| ADR-011 | Lead delegates, coordinates and verifies; independent review before consequential promotion | Prevent duplicated work and unsupported claims | Owner role instruction; operating protocol |
| ADR-012 | Retain TS-T300 quarantine and keep the independent public inference path gated on source clearance or compliant replacement | The investigated upstream Metal draft contains neither disputed blob | [December 9 succession checkpoint](checkpoints/06-2026-12-09_LEAD-SUCCESSION-CHECKPOINT.md#adr-012--public-renderer-source-clearance-and-inference) |
| ADR-013 | Keep TS-T302 open and require campaign-bound receipts before fresh training confirmation | The historical evaluator reads fixed arm directories and the original control-span screen remains descriptive | [December 9 succession checkpoint](checkpoints/06-2026-12-09_LEAD-SUCCESSION-CHECKPOINT.md#adr-013--fresh-simd-training-evidence) |
| ADR-014 | Gate 4K same-schedule continuation on independently verified post-prune checkpoint and run history | Public inference save and terminal optimizer behavior differ from the required resume contract | [December 9 succession checkpoint](checkpoints/06-2026-12-09_LEAD-SUCCESSION-CHECKPOINT.md#adr-014--resume-and-reconstruction) |

| ADR-015 | Keep stock pruning fixed while localizing the Bonsai quality miss | Both failed gates were present before final pruning | [TS-T311 result](checkpoints/24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md) |
| ADR-016 | Hold TS-T310 pending peer-bound quality/resource GO and live restart | Both 4K lineages missed the frozen gates | [Campaign checkpoint](checkpoints/26-2026-12-11_TRIANGLE_SPLATTING_CAMPAIGN_CHECKPOINT.md) |
| ADR-017 | Maintain this complete package at `docs/multi-agent-engineering/` on the fork's `main` | Owner directed a stable path and future per-file updates | [Handoff index](README.md) |
| ADR-018 | Rename the durable handoff path to `docs/architect-transition/` and collect dated documents in `checkpoints/` | Owner requested parity with other projects. This supersedes the path in ADR-017. | [Handoff index](README.md) |
| ADR-019 | Preserve stock pruning and observe round endpoints before intervention | Both DSCF5566 trajectories cleared narrowly at 3,061. Other views recovered from transient misses. | [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) |
| ADR-020 | Use GPU utilization alone below 35% for new runs | December 14, 2026 owner instructions supersede the 30% threshold and competing process watch. Spacing, streak length and the shared project lease remain. | [Implementation 575615f](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/575615f23ca7e4c2b7598210b1957543cb637696/Testing/TS-T315_stock-round-attribution/READINESS.md) |
| ADR-021 | Preserve stock pruning and investigate within-round changes | Both lineages first missed at 3,315, then lost more by 3,570. TS-T316 passed only a two-camera screen. TS-T317 failed general parity. | [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) |
| ADR-022 | Give real-time rendering first access to engineering and GPU capacity | Owner direction on December 14. Keep quality work queued and reconsider after representative rendering measurements. | [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md) |
| ADR-023 | Complete Phase B, then begin native Apple application integration | December 14 owner direction. Keep the macOS project independent of sibling workspaces and qualify training separately. | [native Apple application integration](checkpoints/30-2026-12-14_NATIVE_APP_INTEGRATION.md) |
| ADR-024 | Keep sustained private performance and standalone Metal correctness separate | December 14. Neither track independently qualifies a native application engine. Preserve the adverse trials and release holds. | [overnight Phase B evidence](checkpoints/31-2026-12-14_OVERNIGHT_PHASE_B.md) |
| ADR-025 | Advance native integration, then continue Phase B | Later December 14 owner instruction supersedes ADR-023 scheduling. Read-only viewing and monitoring passed. Keep all trainer and distribution safeguards. | [native viewer and Phase B follow-up](checkpoints/32-2026-12-14_NATIVE_VIEWER_AND_MONITOR.md) |
| ADR-026 | Keep Phase B adaptive rendering experimental | TS-T332 recorded a performance miss. All 24 images matched. Adaptive routing passed 11 of 16 comparisons. Changing views missed all four p95 gates and broad overlap missed one median gate. Isolate selection and repeated projection costs on fresh mixed-density poses with paired dense controls before changing the renderer. | [adaptive renderer and research decisions](checkpoints/33-2026-12-14_ADAPTIVE_RENDERER_AND_RESEARCH.md) |
| ADR-027 | Retain the dense default after TS-T335 | Extra projection increased aggregate p95 in both pairs. Neither dense pose showed a consistent additional cost from the prior route. Test reusing one projection for selection and rendering on fresh scenes with separate startup and steady measurements. | [selector cost measurements](checkpoints/34-2026-12-14_SELECTOR_ATTRIBUTION.md) |
| ADR-028 | Keep projection reuse experimental after TS-T337 | Reuse missed the wider timing gates. Sparse median time fell 3.09% and 4.27% versus adaptive. Broad p95 rose 10.64% in one matched adaptive comparison. Test a shared encoder implementation with identical compiler boundaries for both controls and reuse. Isolate dense dispatch and list cleanup on fresh broad and small scenes before changing thresholds. | [projection reuse results](checkpoints/35-2026-12-14_PROJECTION_REUSE.md) |
| ADR-029 | Prioritize Bonsai continuation evidence | Continuous replay completed and missed repeatability. DSCF5566 was below the quality floor at 3,098 and improved at both sampled visits. Resumed and TS-T310 remain on hold. Compare identical short stock replays through step 3,065, isolating the first numerical divergence before using another full replay to select a 4K intervention. | [Bonsai update replay](checkpoints/36-2026-12-14_BONSAI_UPDATE_REPLAY.md) |
| ADR-030 | Prioritize training engine acceleration | Custom SSIM reduced median full-step time by 5.66% and 3.12%. The second pair missed the 5% gate. Loss, p95 and memory checks passed. Isolate inactive normal and distortion paths and training tile-list construction before selecting the next full-step acceleration candidate. | [training acceleration measurements](checkpoints/37-2026-12-14_TRAINING_ACCELERATION.md) |
| ADR-031 | Prioritize Bonsai photorealism | Step 3,825 gave the best average detail scores in both lineages. Both lineages missed the worst-camera quality floor. The signed-edge objective passed CPU image-gradient checks. Verify short stock repeats around the first divergence and measure one matched signed-edge objective candidate with unchanged stock pruning. | [Bonsai fidelity audit](checkpoints/38-2026-12-14_BONSAI_FIDELITY.md) |
| ADR-032 | Require a fixed-state Bonsai diagnostic before signed-edge training | Stock states differed bitwise after 3,062 and one vertex coordinate exceeded tolerance at 3,065. Signed-edge adapter passed CPU checks. GPU candidate stayed pending. Compare repeated forward RGB and pre-Adam gradients on a fixed step-3,064 state before launching signed-edge training. | [Bonsai first divergence](checkpoints/39-2026-12-14_BONSAI_FIRST_DIVERGENCE.md) |

ADR-006/007/011 are operating architectural decisions, not authorization to weaken release constraints. Permanent policy amendments need explicit owner authorization; include date, prior/new rule, rationale and commit. Preserve contradictory or superseded findings with links.

## Session handoff packet

Every worker and outgoing lead writes a durable report in the checkout; publish audited compact contents to GitHub. Include:

    Date/time and role:
    Repository / branch / base and head SHA:
    Local runtime and native digest (if different from public source):
    Assigned TS-T IDs and physical project-relative paths:
    Task/branch ownership and active leases:
    Completed work and exact scope:
    Tests actually run / environment / commands / input hashes:
    Measured results and original acceptance criteria:
    PASS / FAIL / INCOMPLETE / DEFERRED / qualification scope:
    Rejected hypotheses and limitations:
    Protected checkpoint / binary / alias verification:
    Remote commit verification and unpushed changes:
    Local-only evidence and restoration requirements:
    Jobs still active (normally none) / GPU state / storage growth:
    Blockers, permission requirements and owner decisions:
    Next discriminating experiment / exact continuation command:
    Suggested independent reviewer and rollback:

Attach actual evidence references and link to the experiment manifest. Separate observations, worker reports, independently reproduced facts, inferences and proposals. Do not represent GitHub existence as proof of local test execution or private artifact backup.

## Persistent state maintenance

- Constitution: only update on explicit authorized policy changes; do not mix transient metrics.
- Technical state: update after consequential milestones with as-of date, source SHA, evidence scope, qualified/rejected/blocked state and immutable artifact identities. Never silently claim a later local commit is public.
- Ledger/register/map: update for every new experiment and branch before publication; allocate next unused ID centrally. Preserve historical paths, hashes and approximate date confidence.
- Roadmap: revise priorities and gates based on findings; retain negative results and decision rationale.
- Operating protocol: improve coordination with explicit review; don't weaken safety/owner boundaries.
- Continuity: append decisions and link closeout packets. Store project-relative paths in public records; private input locations/credentials remain local. Verify remote publication and avoid unrelated edits.

## Onboarding or recovery after context loss

New lead first reports the last independently verifiable milestone, open blockers, existing worker ownership and next action. Use a source-specific question only if an essential detail is genuinely missing after reading records. If branches diverge, inspect ancestry and coordinate with owners rather than resetting. If GPU or local source inaccessible, delegate to a worker with actual access; do not claim a test ran or promise background work. Continue independent CPU work and mark blocked gates. Do not restart the full roadmap or reassign existing IDs.

Use the [overnight Phase B evidence](checkpoints/31-2026-12-14_OVERNIGHT_PHASE_B.md), the [Phase B checkpoint](checkpoints/29-2026-12-14_PHASE_B_PRIORITY.md), the [December 14 campaign checkpoint](checkpoints/28-2026-12-14_STOCK_REPLAY_AND_METAL.md) and [first work packages](STARTUP-PROMPT.md#first-work-packages). Publish individual package updates to the same path on the fork’s `main` and pin the commit for a reproducible handoff.
