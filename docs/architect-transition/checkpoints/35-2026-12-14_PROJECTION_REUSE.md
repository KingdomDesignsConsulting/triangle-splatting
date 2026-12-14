# Checkpoint 35 · Projection reuse

December 14, 2026 Pacific. Continue Phase B after [checkpoint 34](34-2026-12-14_SELECTOR_ATTRIBUTION.md). The lead registered the [protocol](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/Testing/TS-T337_reuse-density/PROTOCOL.md) at a7b9f53. Profile implemented the candidate and harnesses. Renderer ran two separate gated workers. Quality verified both independently.

## Evidence

[TS-T336](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/Testing/TS-T336_projection-reuse/RESULT.md), registered at 2ae9566, compared dense, original adaptive and projection reuse on a new 128-triangle mixed scene. Reuse reduced p95 by 0.50% and 0.72% versus adaptive. Median time rose 2.40% in one pair and fell 0.98% in the other. This qualified the candidate for wider testing. The candidate projects once per frame and uses the same ordered records for selection and rendering. The two adaptive paths matched all six dense images exactly. All 2,340 draws passed route and output checks, including 780 single projections. Shaders and list construction matched the reference source. The controls use external modules while the candidate compiles with the harness. Interpret end-to-end timings accordingly.

[TS-T337](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/Testing/TS-T337_reuse-density/RESULT.md) used the identical candidate on 18 new views across small, sparse and broad scenes. All 7,020 draws passed image and routing checks. Each of 2,340 reuse draws projected once. Reuse missed the wider timing gates. Sparse median time fell 3.09% and 4.27% versus adaptive. Broad p95 rose 10.64% in one matched adaptive comparison. Small adaptive median drift reached 15.24% and one reuse median exceeded that control by 11.83%. Sparse adaptive p95 drift reached 7.37%. Broad dense p95 drift reached 8.94%. Broad reuse median exceeded dense by 7.68% in pair two and p95 exceeded dense by 5.84% and 9.86%. These misses block advancement. Drift prevents attributing the flagged differences to projection reuse. The compact receipt’s PASS covers execution and memory only.

Test a shared encoder implementation with identical compiler boundaries for both controls and reuse. Isolate dense dispatch and list cleanup on fresh broad and small scenes before changing thresholds. Preserve earlier timing misses and the [research decisions](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/reports/2026-12-14_TRIANGLE_SPLATTING_RESEARCH_DECISIONS.md). Keep the signed viewer dense and the monitor read-only. TS-T300 quarantine, TS-T310 HOLD, TS-T312/323 provenance checks and the split of 255 development and 37 sealed final views remain in force.

## Resume

```sh
git ls-remote --heads origin main experiment/ts-t301-backward-isolation
git status --short --branch
git worktree list
codesign --verify --strict "Testing/TS-T329_native-monitor/app-01/Triangle Studio.app"
```

Reconcile the [ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/EXPERIMENT_LEDGER.md) and [register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/e7bfe46ca2e843c1195b2c4cf703e381cd236fae/docs/TESTING_VERSION_REGISTER.md) before assigning any ID. Runtime main remains at 7d53742 with prior changes, overnight detached at 2a50476 and SIMD at c6c7fae. Five protected hashes, 279 aliases, TS-T311 receipts and TS-T313 inputs verified. Keep raw data local. Confirm the lease, take the project lock and require four spaced and eight immediate GPU readings strictly below 35%. GPU released. No recurring job, production or sibling edits.
