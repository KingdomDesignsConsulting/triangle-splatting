# Adaptive Phases roadmap

Snapshot 2026-12-09. This is an evidence-directed plan, not a linear promise or allocation of IDs. Read [current technical state](02-CURRENT-TECHNICAL-STATE.md) before selecting work. All new experiments/branches require their own versioned Testing directories; next ID observed TS-T303, verify live register before allocating. Existing TS-T300 and TS-T302 may be continued within their assigned folders if no new branch is created.

## End states

Near term: public, reproducible Metal renderer; independently qualified SIMD inference; defensible training qualification; safe fallback. Medium term: measured backward and forward acceleration, reliable checkpoint/resume. Long term: reliable Apple Silicon trainers and renderer with improved reconstruction, adaptive representation allocation and broader scene validation. 20/30/60 FPS and reduced training time are aspirations under fixed comparable workloads.

## Concurrent tracks and gates

| Track | Current evidence | Next discriminator | Gate / branch decision |
|---|---|---|---|
| A. Provenance/public build | TS-T300 incomplete; private host build passed, native rights unresolved | Trace file origin/authorization; compare documented API; if blocked, design compliant independently specified replacement | No uncleared code published; clean public build + actual GPU tests before public release |
| B. Numerical training | TS-T297/298/301 passed bounded scope; TS-T302 screen flagged 8 medians | Freeze practically meaningful equivalence margins, enlarge original controls and use fresh confirmation runs | Qualify only if candidate variation and quality within justified bounds; otherwise isolate cause/retain original |
| C. Inference | Sustained 37.35–37.55% gain, fixed-state forward exact | Use audited clean-built binary, representative GPU parity, memory and fallback tests | Adopt inference-only if independent scope qualifies, even if training open |
| D. Backward acceleration | Bounded native rounding mechanism established | Profile actual gradient stages; compare grouped/local reductions or reuse only where measured | Independent gradients, controlled training and full-iteration speedup; deterministic diagnostic not automatically production |
| E. Forward acceleration | Sustained SIMD 67.80 ms (~14.75 renderer FPS) | Reprofile candidate sorting, buffer allocation, sync/readback and other measured stages | 50 ms requires ~26.3% further reduction from 67.80 ms; no ordering/fidelity compromise |
| F. Reliable resume | 35 tensor exact restoration; stock incomplete | Versioned atomic checkpoint, structural-event and corruption tests, ordinary trajectory envelope | Exact saved-state recovery and defensible continuation, historical inference compatibility |
| G. Reconstruction | 255/37 baseline, training still improving at 3K; sparse interventions rejected | Controlled 4K then 6K continuation with schedule audit; broader joint optimization | Frozen development selection, confirmatory final assessment; quality/resource advantage |
| H. Adaptive representation | Validated independent child insertion/sort; sparse fitting failed | Train-time coordinated subdivision, contribution/residual-aware pruning and equal-budget densification | Quality per triangle/time/memory improvement, broader scenes after single-scene success |

## Adaptive execution phases

### Phase 0 — Orient and protect (mandatory every session)
Verify root/realpaths, AGENTS.md, register, source/branch/dirty state, protected hashes, existing jobs and GPU availability. Reconcile public and local evidence; delegate ownership. No cleanup campaign.

### Phase 1 — Remove highest-leverage blockers (parallel CPU work, serialized GPU)
A: continue TS-T300; gather history and attribution, identify what may legally be published. If unresolved, specify replacement from authorized interfaces and independently verify contracts; do not assume archived bytes grant rights.
B: continue TS-T302; review exact-range screen and small sample, define practical quality margin with scientific rationale before new observations. Use independent original controls across frozen workloads and continuation windows; keep old tolerances and results. TS-T301 supports rounding for a bounded entry; do not repeat it unless needed to distinguish a new mechanism. If variation causes material quality loss or nonfinite behavior, localize earliest candidate-specific discrepancy.
F: CPU-only resume contract review may proceed without GPU if source ownership disjoint.

### Phase 2 — Establish independent release paths
A→C: audited publication, clean clone under assigned Testing ID, pinned recursive dependencies, compatibility links, compile/load actual source, synthetic and representative GPU execution, no reliance on installed reference binary. Confirm inference isolation and fallback, sustained parity, memory and synchronized speed.
B→training: fresh confirmatory comparison using frozen protocol. Include multiple controls, per-loss/gradient metrics missing from ten-step screen, convergence on development views, meaningful performance and memory. Reject or refine if not supported.
If A remains blocked, local research may proceed privately with rights and workspace constraints, but no public release or source upload. A private build is not a substitute for public build qualification.

### Phase 3 — Integrate qualified scope and measure
If inference qualifies, integrate explicit inference path with original training fallback; if both qualify, integrate both. If neither, preserve isolated candidate. Independent reviewer verifies actual regression and rollback. Profile qualified paths or explicitly labeled experimental candidate where production adoption is blocked; distinguish those evidence bases. Rank bottlenecks by measured latency, potential benefit, risk, memory and confidence.

### Phase 4 — Competing optimization campaigns
D and E compete for the next GPU lease; choose the largest measurable expected benefit with manageable risk and fastest discriminating test. Grouped gradient reduction may improve throughput and repeatability but test both independently. Use persistent buffers, reduced allocation/readback, sorting or reuse only if profiling supports. Reprofile after every accepted change. Prefer full iteration and synchronized forward measures over kernel-only improvements. Stop negative arms promptly and preserve results. No arbitrary requirement to hit 20 FPS in a session.

### Phase 5 — Reliable training and quality research
F: qualify versioned resume before extended continuation: model/Adam/sampler/structural/RNG state, atomic publication, before/after pruning/densify/SH changes, corruption/interruption, independent reload. G: use complete post-prune resume (not evaluated pre-prune state), audit learning-rate/structural schedules; 4K→6K→10K only when evidence warrants. Study broad geometry/appearance/optical optimization and multiscale detail objectives under comparable budgets. H: use validated child infrastructure in training with surrounding parameters trainable; control population and compute budget, compare pruning by actual contribution and sensitivity, not area alone. Confirm quality/resource benefit on additional scenes before general claims.

### Phase 6 — Closeout and loop
Verify source/remote state, protected hashes, aliases, no external writes or orphaned jobs. Record accepted/rejected/deferred results, exact continuation commands, updated technical state and open decisions. Return to Phase 0 when evidence changes. No artificial completion by passing unrun gates.

## Decision matrix for lead

At each gate ask: What changed in evidence? What decision does this experiment enable? What is the smallest test that could reverse the decision? Is another track unblocked? Does work need GPU or can CPU workers prepare it? Are rights, source identity, ownership, storage and numerical criteria clear? Prioritize by blocking dependency, scientific value, expected performance/quality benefit, risk and resource cost. No hidden numerical scores necessary; document reasons.

Suggested decision record: date, track, evidence commit/IDs, alternatives, decision (adopt/reject/refine/defer/escalate), rationale, confidence/limitations, next experiment and stop criterion. A valid negative result advances knowledge. Update the roadmap when evidence changes; do not change the constitution without authorization.
