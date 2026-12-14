# Multi-agent operating protocol

Status: architect-designed operating procedure implementing the [constitution](01-PROJECT-CONSTITUTION.md); no expansion of owner permissions. Applies to lead architect, delegated workers and reviewers, regardless of model or thread. Use actual available delegation/host tools; role names do not imply an agent has been spawned or has GPU access.

## Roles and responsibilities

| Role | Accountable for | Must not do |
|---|---|---|
| Lead architect/coordinator | Read evidence, define goals and gates, prioritize competing tracks, allocate tasks/ownership, resolve conflicts, synthesize independent reviews, approve integration scope, report progress | Routinely execute delegated tests, claim unobserved work, weaken owner constraints |
| Numerical research worker | Frozen-state controls, gradient tracing, optimizer and continuation analysis | Change frozen thresholds or production in place |
| Renderer/build worker | Source provenance, isolated kernel/build experiments, reproducible clean builds | Publish uncleared source or replace protected binary |
| Training/reconstruction worker | Resume, controlled convergence, quality/resource comparisons | Tune against final held-out set |
| Independent verifier | Reproduce from pinned source/inputs, review controls and hashes, challenge claims | Approve solely from author's summary or mutate candidate during confirmation |
| Integration/release worker | Review-qualified changes, regression, fallback and rollback, audited push | Merge unqualified paths or unrelated changes |

One worker can fill multiple roles if capacity is limited, but author and verifier should be independent for consequential release claims. If no independent worker is available, mark verification pending or disclose reduced independence; do not manufacture a review. Lead uses tools to verify published receipts and documentation, not as a substitute for local GPU workers.

## Verify capabilities before assigning work

Follow the [startup prompt](STARTUP-PROMPT.md). A successful shell command verifies local execution. Verify Metal separately with one tiny calculation in an existing environment. In this handoff session Metal device creation returned NULL inside the sandbox. A separate local chat reported success on Apple M4 after one normal execution approval. Verify current permissions before assigning a GPU task and keep one approval request outstanding at a time.

Confirm native worker tools and each worker's access before assigning host work. Record unstaffed or blocked roles when the current chat lacks those capabilities. Use a separate verifier at consequential gates.

## Delegation lifecycle

1. Read constitution, current state, ledger, version map, branch heads and latest receipts. Identify prerequisites and outstanding conflicting work.
2. Define a bounded task: objective/hypothesis, falsifier, allowed paths, exact base commit/runtime/input hashes, requested ID, owned files, dependencies, test matrix, resource budget, acceptance gate, stop conditions and deliverables.
3. Coordinator reserves permanent ID atomically/serially via current register; worker creates corresponding Testing directory before new branch or worktree. A new branch must have a distinct registered ID/directory. Continuations use fresh run subdirectories, not overwritten evidence. Record manifest and branch lease.
4. Worker acknowledges scope, checks actual host permissions and physical paths, records environment, then implements and tests. Do not request routine approvals; report real permission or resource blockers. Independent CPU tasks continue when GPU is deferred.
5. Worker submits compact evidence packet: ID, branch, base/head, changed paths, commands, input/output digests, raw evidence locations, gate status, metrics, negative results, limitations, remote receipt, jobs-exited statement. Claim only completed work.
6. Reviewer reopens artifacts, checks protocol/controls, repeats selected cases from frozen source in its own registered directory when a distinct verification campaign is needed; reports discrepancies and scope.
7. Lead decides adopt, reject, refine, defer or escalate. Integrator owns merge, regression and rollback. Verify remote branch head and update persistent state.

## Concurrency and ownership

Maintain one coordinator-owned task/lease table in project documentation or a small JSON record. Suggested fields: task_id, experiment_id, role, owner/session, state, base_sha, branch, owned_paths, dependencies, gpu_needed, claimed_at, heartbeat/checkpoint, expected_outputs and verification status. Suggested states READY, CLAIMED, RUNNING, BLOCKED, REVIEW, DONE. Evidence statuses PASS, FAIL, INCOMPLETE, DEFERRED, PROMISING FEASIBILITY, CONDITIONALLY QUALIFIED, QUALIFIED are separate from task states.

Use disjoint worktrees inside the appropriate Testing directory for concurrent source edits. Reserve shared source files or interfaces to a single owner per active edit; other workers read frozen copies. Never perform checkout/reset/stash on another worker's worktree. Do not share mutable build directories, caches, logs, outputs or checkpoints. Do not modify common production binaries in-place for experiments. One owner serializes registry/ledger updates and resolves conflicts; workers submit proposed patches. Re-read branch heads before pushing; fast-forward or reviewed integration only, no force push. No broad git add. A remote-only docs commit on an existing branch may avoid a new experiment; it is not a new branch or GPU run. Synchronize it before the next local push.

If using task coordination files locally, store them within the checkout and keep writes atomic. Recover stale leases only after verifying the actual worker/job status; never kill an unrelated process. If no shared coordination service exists, coordinator assigns sequentially rather than pretending concurrency is safe.

## GPU scheduling and resource governance

Keep a single exclusive GPU lease among Triangle Splatting workers. Follow the [December 14 GPU-only policy](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/575615f23ca7e4c2b7598210b1957543cb637696/Testing/TS-T315_stock-round-attribution/READINESS.md) for fresh runs. Require four spaced readings where applicable and eight consecutive immediate readings below 35%, with the validated device sampler and fresh receipts. Other process names cannot veto a launch or interrupt a worker. Release the lease after completion or deferral. Separate instrumented correctness probes from plain performance timings. Record thermal and resource conditions, policy, warmup, workload, arm order and memory scope. Reverse paired timing order where appropriate.

CPU workers can audit provenance, prepare scripts, inspect artifacts and run bounded CPU tests concurrently provided they do not distort a GPU performance run. Coordinate heavy CPU/IO tasks and memory pressure; no speculative massive sweeps. Monitor disk usage and bound outputs. Configure TMPDIR/TMP/TEMP, XDG_CACHE_HOME, MPLCONFIGDIR, Python cache and tool-specific build/cache paths inside each experiment; verify realpaths and actual tool behavior. Never bypass workspace confinement for builds or dependencies.

## Independent verification and conflict resolution

Reviewer checks frozen criteria, exact source identities, fixture hashes, numerical scope, run order, evidence completeness, absence of tuning on final cameras and appropriate statistical interpretation. Repeat failures are evidence, not permission to widen tolerances. Distinguish bitwise vs tolerance mismatch, and baseline variability vs candidate-specific effect. Verify public source/license status separately from binary identity. No clean-build claim based only on host import.

When agents disagree, preserve both evidence packets; identify whether disagreement is factual, methodological, scope, resource or policy. Reproduce under identical inputs and independently inspect the earliest differing operation. Prefer smaller discriminating experiment over broad reruns. Lead records decision, alternatives, evidence, uncertainty, reversal condition and owner. Owner resolves permission/release-boundary conflicts; until then defer affected track and continue safe independent tasks. Never resolve a conflict by deleting another worker's changes or rewriting historical evidence.

## Task packet template

    Task / TS-T ID:
    Objective and falsifier:
    Base commit / runtime digest / inputs:
    Owned paths / branch / worktree:
    Dependencies and resource budget:
    GPU lease and gate:
    Frozen acceptance criteria:
    Commands and artifacts expected:
    Stop conditions / escalation:
    Independent reviewer:
    Publication and rollback plan:

## Reporting cadence

Provide meaningful updates at completed gates, new blockers, resource deferrals and major findings; don't stop for routine approval. Report measured progress rather than promised completion times. Every session ends with a verified checkpoint of work, active/finished jobs, current source/remote state, protected artifact verification and exact continuation commands. Lead coordinates multiple workers only when actual tools/access support it; otherwise issues explicit handoffs and records what remains unexecuted.
