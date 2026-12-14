# Checkpoint 33 · Adaptive Metal rendering and technology research

December 14, 2026 Pacific. The owner prioritized adaptive renderer selection within Phase B while sharing the GPU with Splat-Apple. Continue from [checkpoint 32](32-2026-12-14_NATIVE_VIEWER_AND_MONITOR.md). The lead registered [TS-T332](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/048dfc1ebb0623410921fa9c7e03b97bb0d16a63/Testing/TS-T332_adaptive-native-renderer/PROTOCOL.md) before measurement, profile froze the Swift harness and fixtures, renderer ran one gated worker and quality independently verified the result.

## Decision

[TS-T332 results](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/048dfc1ebb0623410921fa9c7e03b97bb0d16a63/Testing/TS-T332_adaptive-native-renderer/RESULT.md) support keeping the dense viewer. All 24 images matched. Adaptive routing passed 11 of 16 comparisons. Changing views missed all four p95 gates and broad overlap missed one median gate. The new synthetic scenes exercised a small scene, sparse triangles, broad layers and a changing camera. The 12 CPU boundary tests passed. Every one of 4,992 synchronized draws including warmups passed route and hash checks. No truncation or memory gate miss.

For 300 measured frames in each pair, sparse median time fell 77.56% and 77.87%. Changing median time fell 14.62% and 15.67% while p95 rose about 6% in each pair. Broad pair two took 11.41% longer at the median. Both dense baselines and selector cost matter. Preserve all timing misses including TS-T331. No replay or threshold tuning.

Isolate selection and repeated projection costs on fresh mixed-density poses with paired dense controls before changing the renderer. The slowest changing frames clustered on dense poses. Test the same pose with differing route history and a dense path that pays selector cost. Separate CPU projection, list building, command submission, GPU time and wait where available. Keep uninstrumented total time as the decision metric. Predeclare drift controls, order, capacity, memory and image gates before measuring. Larger representative scenes and display latency remain open.

## Research and safeguards

The [December 11 findings and decisions](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/048dfc1ebb0623410921fa9c7e03b97bb0d16a63/docs/reports/2026-12-14_TRIANGLE_SPLATTING_RESEARCH_DECISIONS.md) now map all twenty proposals to the [active roadmap](../04-ADAPTIVE-PHASES-ROADMAP.md). The first priority remains measured renderer costs. Preserve the survey and assessment as historical evidence. No external performance qualification or reuse clearance. Keep TS-T300 quarantined, TS-T310 on HOLD and TS-T312/323 provenance gates in force. Preserve the 255 development and 37 sealed final split. The signed local viewer and monitor remain read-only. Trainer controls, publishing, clean build qualification and distribution require separate evidence.

## Resume

```sh
git ls-remote --heads origin main experiment/ts-t301-backward-isolation
git status --short --branch
git worktree list
codesign --verify --strict "Testing/TS-T329_native-monitor/app-01/Triangle Studio.app"
```

Reconcile the [ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/048dfc1ebb0623410921fa9c7e03b97bb0d16a63/docs/EXPERIMENT_LEDGER.md) and [register](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/048dfc1ebb0623410921fa9c7e03b97bb0d16a63/docs/TESTING_VERSION_REGISTER.md) before reserving any new ID. Runtime main remains at 7d53742 with pre-existing changes, overnight detached at 2a50476 and SIMD at c6c7fae. Five protected hashes, 279 links, TS-T311 receipts and TS-T313 pins verified. Keep raw evidence private. Check leases before any run. Require exclusive project lock, four spaced and eight immediate GPU readings strictly below 35%. This run observed 0, 6, 0, 0 percent then eight zeros. These are readiness samples only. GPU released. No recurring job, sibling interaction, production changes or training.
