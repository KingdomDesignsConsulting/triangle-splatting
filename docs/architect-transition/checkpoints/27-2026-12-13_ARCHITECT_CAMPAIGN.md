# Architect campaign checkpoint · December 13, 2026 Pacific

[Research evidence at 7c2b594](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/docs/EXPERIMENT_LEDGER.md) · [Register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/docs/TESTING_VERSION_REGISTER.md) · [Map](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/docs/TESTING_VERSION_MAP.json)

## TS-T314 passed independent diagnostic readback

A fresh original-engine run rendered two saved step-3,061 states on all 12 development cameras with zero updates. Three readiness windows deferred before launch. The fourth passed at 0/3/7/5%, then 10/3/13/0/4/4/3/5%. Evaluation took 31.375 s including the immediate gate. The largest absolute bridge discrepancy was 5.821e−7 dB against 0.001 dB allowed. The verifier checked both seals, camera and engine identities, 1,224 metric deltas, and the signed tile sums from raw pixels. This is an independent CPU readback of one GPU attempt.

| DSCF5566 change | Continuous | Resumed |
|---|---:|---:|
| 3,000 post-prune to 3,061 | −0.239229 dB | −0.240598 dB |
| 3,061 to 4,000 pre-prune | −0.262028 dB | −0.275457 dB |
| 3,000 to 4,000 pre-prune | −0.501257 dB | −0.516055 dB |
| Excess MSE already present at 3,061 | 46.29% | 45.15% |

Both cleared the −0.25 dB DSCF5566 floor narrowly at 3,061. The largest positive error contribution shifted from x260–390, y416–520 to x260–390, y312–416 in both runs. Five other views were already below that floor and later recovered, including DSCF5776 at −1.2032/−1.1974 dB. The full quality gate remains unmet. The interval is sampled and can include transient crossings.

**Decision** Keep stock pruning fixed. TS-T315 uses the continuous lineage first and checks 3,315, 3,570, 3,825 and both sides of 4,000. Confirm a reproduced miss in the resumed lineage before calling an interval common. The CPU plan passed. A campaign-bound controller, scorer and negative tests must precede GPU training. TS-T309 restricts writes to its own tree. Do not repurpose its output directory. TS-T310 still requires a peer-bound 4K quality/resource GO, nominal-6001 transfer and step-4,081 restart/refill smoke.

[All development views](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T314_3061-quality-attribution/worker-report.json) · [Independent readback](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T314_3061-quality-attribution/readback.json) · [Stock protocol and exact CPU command](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T315_stock-round-attribution/PROTOCOL.md) · [CPU plan and trace pins](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T315_stock-round-attribution/cpu-plan-receipt.json)

## TS-T313 private forward profile

The profiler ran the approved refined model at 780×520. The original renderer handled rasterization in both arms. Only the list builder changed. Each camera ran original then SIMD, then SIMD then original, five warmups and 20 synchronized draws per arm per block. The table pools 40 plain samples per arm and uses the nearest-rank p95. Stage medians come from three separate instrumented draws per arm and camera.

| Camera | Original median / p95 (ms) | SIMD median / p95 (ms) | SIMD GPU count / fill (ms) | Ordered IDs |
|---|---:|---:|---:|---:|
| DSCF5811 | 90.16 / 95.47 | 61.73 / 73.86 | 5.25 / 6.84 | 615,743 |
| DSCF5634 | 108.73 / 111.88 | 69.04 / 73.55 | 7.35 / 9.83 | 761,172 |

All six paired instrumented draws matched full RGB, tile ranges and ordered IDs exactly. Timed draws checked RGB at 1, 10 and 20. Sampled driver allocation was constant within each camera. No thermal warnings were recorded. The host count readback (5.46 and 7.55 ms) overlaps GPU count. CPU prefix statistics cost about 0.03 ms. The second DSCF5811 SIMD block had an interpolated p95 of 84.52 ms. No paired tensors were retained for offline replay. The short blocks establish a diagnostic baseline only.

**Decision** Test conservative rectangle emission to reduce repeated count and fill work. Preserve exact ordered membership, retain the existing path as fallback, and require repeatable full-forward improvement against SIMD with memory and tail checks. A prefix-only change has little measured headroom. On DSCF5634 even the 17.18 ms combined count and fill medians are smaller than the 19.04 ms gap to 50 ms. Profile remaining forward work separately. Register before implementing a candidate. No public renderer or training claim.

[Stage measurements](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T313_tilelist-stage-attribution/compact.json) · [Independent timing review](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T313_tilelist-stage-attribution/readback.json) · [Protocol and commands](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T313_tilelist-stage-attribution/PROTOCOL.md)

## TS-T312 runtime-source parity failed

The isolated arm64 host and CPU receipt reproduced byte for byte. Xcode 27.2 (27B52) and SDK 27.2 returned a missing Metal Toolchain error even with execution approval. No installation or offline shader artifact. The separately gated runtime-source backend reached the fractional half-coverage test after 45 oracle invocations. At sigma 0.5 it returned binary32(1/255) in red instead of exact zero. The controller recorded INCOMPLETE on verifier exit 1. Preserve the numerical failure and unchanged tolerances. The aborted report did not retain per-call device identity or which of two adjacent inputs failed.

The independent reviewer confirmed the ambiguity. Capture device and pipeline identity, geometry, powered coverage, product and cutoff bits, branch traces and full planes at all three neighbors before changing math. Compare with the unchanged endpoint under a fresh gate. File-level origin and license review remain open. Only the review and compact evidence were published for TS-T312. Keep the native candidate and historical TS-T300 code local.

[Build and provenance](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T312_public-metal-forward/REVIEW.md) · [Runtime evidence and command](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T312_public-metal-forward/runtime-readback.md) · [Independent failure review](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/7c2b594f45a4ad33a33c5cc24adef394a88f7f98/Testing/TS-T312_public-metal-forward/readback.md)

## Host, ownership and independent checks

The lead read all 28 handoff files at 5a22c71 and verified the fork's research head 81e09cf. The overnight worktree remains detached at 2a50476. The intervening fork research change added checkpoint 26. The lead preserved that document, the existing worktree edits and the dirty 7d53742 runtime on main. The SIMD worktree remained at c6c7fae. Research commit [36b239c](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/36b239c3852a232e94f3cb8d53930193572a97c1) reconciles 314 unique registrations, TS-T311 independent readback, TS-T312 review and the pinned TS-T313 and TS-T314 diagnostics. Its source blobs matched the host on fetch. Fetch current remote heads before integrating further local edits.

The Apple M4 has 24 GiB unified memory. MLX discovery failed in the sandbox. With normal execution approval, explicit GPU vector matmul, evaluation and default GPU stream synchronization returned 32.0 on applegpu_g16g. The three native specialists independently confirmed local shell and path access. The lead retained registry, scheduling and publication ownership. Quality owns TS-T314, renderer owns TS-T312 and independently checks TS-T314, profile owns TS-T313. The private runtime used Python 3.11.16 and PyTorch 2.4.0. Each real GPU controller uses the shared TS-T307 lock, four spaced samples and eight consecutive immediate readings below 30%. Check other shared jobs separately.

All five migration-protected hashes and the historical aliases matched the retained migration plan. All eight profile inputs matched, including original engine 3e97595e and candidate ccc73c92. TS-T311 attempt 03 matched its seven independent receipt hashes. The approved 276,454-triangle model remains unchanged. No final views, Production edits, source clearance, release or TS-T310 authorization.

## Camera history

Both TS-T309 step logs agree on every training camera from 3,001 through 4,000. The first refill selects DSCF5584 at 3,061. DSCF5566 occurs at 3,099, 3,416, 3,766 and 3,947. The SHA-256 of the ordered JSON array of [iteration, camera stem] pairs with no whitespace is `62ee54d12da1074423dcfb9b6948cfa16ab07a200caf12b24c9f2455ff7f79bb`. Compare a replay against the matching slice before interpreting quality. Camera order alone cannot establish causation.

## Closeout

The renderer worker checked TS-T314, quality checked TS-T313 and profile checked TS-T312. These were independent receipt and source checks without additional GPU dispatches. The TS-T314 postflight matched its preflight after a sandbox shared-memory error. TS-T315 plan mode also needed a retry after a sandbox OpenMP error. GitHub research readback matched the updated host registry and ledger through TS-T315. The next candidate is TS-T316 subject to a live check.

The three attempt-01 directories under physical Testing/TS-T312_public-metal-forward, TS-T313_tilelist-stage-attribution and TS-T314_3061-quality-attribution used roughly 10.3 MiB combined. Local build, cache, worker, plan-01 and verifier directories are separate. Raw images, binaries, model bytes and training traces remain private. All jobs exited and the shared lock was verified free. No stable path changed. Roll back by leaving experimental scripts unused and retaining the original renderer and approved model. See the [startup prompt](../STARTUP-PROMPT.md) for the next CPU command and stop conditions.
