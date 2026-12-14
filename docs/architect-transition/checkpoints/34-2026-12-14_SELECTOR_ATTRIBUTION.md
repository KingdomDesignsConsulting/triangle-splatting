# Checkpoint 34 · Selector cost measurements

December 14, 2026 Pacific. Continue Phase B after [checkpoint 33](33-2026-12-14_ADAPTIVE_RENDERER_AND_RESEARCH.md). The lead registered [TS-T333](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/Testing/TS-T333_selector-attribution/PROTOCOL.md) at 74e6628 and the [TS-T335 protocol](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/Testing/TS-T335_conditioned-selector/PROTOCOL.md) at 87997b7. Profile froze the Swift harnesses. Renderer ran the three Metal workers sequentially with separate readiness checks. Quality verified all three independently.

## Evidence and decision

[TS-T333](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/Testing/TS-T333_selector-attribution/RESULT.md) verified 2,496 draws but dense control drift reached 8.21% for the median and 29.34% for p95. No attribution.

[TS-T334](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/Testing/TS-T334_interleaved-selector/RESULT.md) (registered at cf5b21c) rotated short blocks over 12 rounds. All 2,880 draws passed image and route checks. Adaptive medians improved 23.49% and 22.27%. Dense p95 drift reached 38.15%. All 15 slowest D1 samples were in its first measured block. No samples were removed.

[TS-T335](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/Testing/TS-T335_conditioned-selector/RESULT.md) separated startup prospectively and used six new camera poses and a fresh synthetic scene. All 3,120 draws including warmups passed route and image checks. The paired controls kept the camera sequence fixed and varied extra projection, selection and preceding renderer work. Extra projection increased aggregate p95 in both pairs. Neither dense pose showed a consistent additional cost from the prior route.

Dense control drift was 0.74% at the median and 1.12% at p95. Adaptive median time fell 24.33% and 25.12% while p95 rose 2.29% and 1.94%, inside the 5% limit. Adding projection alone raised aggregate p95 by 26.90 and 51.99 µs. The full selector before dense raised it by 30.51 and 43.39 µs. The additional membership calculation showed no consistent aggregate effect. No individual dense pose showed a directional p95 effect. Projection is a candidate for reuse. These data cannot establish the cause of TS-T332’s earlier misses.

Test reusing one projection for selection and rendering on fresh scenes with separate startup and steady measurements. Preserve all TS-T331 and TS-T332 misses. This diagnostic cannot qualify promotion. Keep the signed viewer dense and monitoring read-only. No training, product or sibling changes. Keep the [research decisions](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/docs/reports/2026-12-14_TRIANGLE_SPLATTING_RESEARCH_DECISIONS.md) tied to measured costs. Preserve TS-T300 quarantine, TS-T310 HOLD, TS-T312/323 provenance checks, the 255 development views and all 37 sealed final views.

## Resume

```sh
git ls-remote --heads origin main experiment/ts-t301-backward-isolation
git status --short --branch
git worktree list
codesign --verify --strict "Testing/TS-T329_native-monitor/app-01/Triangle Studio.app"
```

Reconcile the [ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/docs/EXPERIMENT_LEDGER.md) and [register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8dbf0b48ae9aa5dd0c033dc0b2f14e081a8f84e6/docs/TESTING_VERSION_REGISTER.md) before reserving a new experiment. The runtime checkout remains at 7d53742 with prior changes, overnight detached at 2a50476 and SIMD at c6c7fae. Five protected hashes, 279 aliases, TS-T311 receipts and TS-T313 inputs verified. Raw evidence stays local. Check leases and hold the project lock for four spaced and eight immediate GPU readings strictly below 35% before execution. GPU released. No recurring job.
