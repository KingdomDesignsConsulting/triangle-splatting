# Technology research decisions · December 14, 2026

The [December 11 research survey](2026-12-11_TRIANGLE_SPLATTING_TECHNOLOGY_RESEARCH.md) proposed twenty leads. The [engineering assessment](2026-12-11_TRIANGLE_SPLATTING_TECHNOLOGY_ASSESSMENT.md) reviewed selected sources and identified the tile builder as the first performance question. The active [architect roadmap](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/main/docs/architect-transition/04-ADAPTIVE-PHASES-ROADMAP.md) controls scheduling. Retain the older December 9 and December 11 roadmap snapshots as history.

Research references do not reserve experiment numbers. Use the [register](../TESTING_VERSION_REGISTER.md) before implementation. External benchmarks remain unreplicated. These decisions concern local engineering evidence and do not grant code reuse rights. The later owner instruction replaces the survey's 30% recommendation with the [GPU-only 35% policy](../../Testing/TS-T315_stock-round-attribution/READINESS.md). No other project is a benchmark input.

## Immediate decisions

| Research reference | Evidence and status | Next decision |
|---|---|---|
| TS-R01 · SplatX Metal architecture | Initial source review in the assessment. Device residency, scan, sort and parity fixtures are useful comparison points. | Inventory remaining host transfers before adopting any design. Preserve attribution and file-specific review. |
| TS-R02 · GPU workload instrumentation | [TS-T313](../../Testing/TS-T313_tilelist-stage-attribution/readback.json) and [TS-T318](../../Testing/TS-T318_forward-workload-screen/RESULT.md) provide baseline and view-specific measurements. | Separate sort, count, prefix, upload, fill, raster and allocation. Relate per-tile occupancy and skipped work to slow frames. Keep missing counters unknown. Time full calls separately. |
| TS-R03 · Conservative intersection | [TS-T316](../../Testing/TS-T316_conservative-rectangle-emission/RESULT.md) verified private rectangle emission. [TS-T327](../../Testing/TS-T327_ordered-tile-screen/RESULT.md) tested tighter edge rejection on CPU. [TS-T330](../../Testing/TS-T330_native-ordered-tiles/RESULT.md) and [TS-T331](../../Testing/TS-T331_native-density-screen/RESULT.md) evaluated ordered native bounds. | [TS-T332](../../Testing/TS-T332_adaptive-native-renderer/RESULT.md) passed image checks and missed five timing gates. [TS-T333](../../Testing/TS-T333_selector-attribution/RESULT.md) Dense control drift blocked aggregate attribution. Neither dense pose showed a consistent median effect. [TS-T334](../../Testing/TS-T334_interleaved-selector/RESULT.md) Adaptive median time fell 23.49% and 22.27% on the new mixed scene. Neither extra projection, selection nor previous route had a consistent measurable median cost on the two dense poses. [TS-T335](../../Testing/TS-T335_conditioned-selector/RESULT.md) Extra projection increased aggregate p95 in both pairs. Neither dense pose showed a consistent additional cost from the prior route. [TS-T336](../../Testing/TS-T336_projection-reuse/RESULT.md) Reuse reduced p95 by 0.50% and 0.72% versus the original adaptive path. Median changes were inconclusive. [TS-T337](../../Testing/TS-T337_reuse-density/RESULT.md) Reuse missed the wider timing gates. Sparse median time fell 3.09% and 4.27% versus adaptive. Broad p95 rose 10.64% in one matched adaptive comparison. Test a shared encoder implementation with identical compiler boundaries for both controls and reuse. Isolate dense dispatch and list cleanup on fresh broad and small scenes before changing thresholds. Preserve depth ties, ordered IDs, fallback and byte parity. Tighter device-side edge rejection still needs its own proof. |
| TS-R07 · CPU synchronization | The assessment identified count readback as a candidate cost. The new Swift viewer still waits for completion and reads RGBA. | Profile waiting separately from queued GPU work. Only test device prefix allocation or asynchronous presentation when the measured cost justifies it. Maintain a synchronized reference. |

## Performance candidates requiring evidence

| Research reference | Trigger | Required comparison |
|---|---|---|
| TS-R04 · SIMD gradient reduction | A residual backward bottleneck beyond the TS-T297–305 work | Compare against existing SIMD reductions, validate gradient and topology behavior and time full training steps. |
| TS-R05 · Fused loss and gradients | Loss remains material after profiling | Compare the same L1 and SSIM objective against the best local packed or custom path. Preserve padding, normalization, regularizers and image gradients. |
| TS-R06 · Persistent allocation arena | Repeated allocation or buffer churn dominates | [TS-T324](../../Testing/TS-T324_prepared-inference-scene/RESULT.md) amortized immutable attributes. A pool still needs separate setup, memory pressure, invalidation and repeated release tests. |
| TS-R08 · Optimizer and backward fusion | Optimizer traffic dominates and restart baselines hold | Test update order, optimizer moments, exact state restore, topology change and full-step time. |
| TS-R09 · Hierarchical macro-tiles | Heavy tiles predict slow frames after counting build cost | Test a single scheduling change with order and synchronization checks. Separate locality benefits from binning overhead. |
| TS-R10 · Bounded dense-tile batches | Dense tails remain after simpler routing | Check transmittance, early termination and tie ordering across batch boundaries. Test overflow and measure p95 and memory. |
| TS-R14 · Half precision storage | Bandwidth or working set limits throughput | Start with appearance alone. Keep geometry and sort keys FP32 until separately qualified. Test storage error, order and training stability. |
| TS-R15 · Sparse appearance updates | Visibility and update sparsity support an optimizer change | Compare matched training budgets, skipped moments, checkpoint semantics and time to target quality. |
| TS-R19 · Metal 4 orchestration | Command submission dominates on supported hardware | Test supported features individually with capability checks, baseline fallback and full-call timing. |

## Reconstruction and representation candidates

| Research reference | Disposition | Gate |
|---|---|---|
| TS-R11 · Multi-view densification | Phase A queue | Require repeated residuals across development views. Compare equal triangle and elapsed budgets. |
| TS-R12 · Convergence-aware pruning | Defer as a first intervention. [TS-T311](../multi-agent-engineering/24-2026-12-11_TS-T311_PRUNE_ATTRIBUTION.md) and [TS-T315](../../Testing/TS-T315_stock-round-attribution/RESULT.md) place the miss before final pruning. | Keep stock pruning fixed while localizing the decline. Reopen retention only on removal-specific evidence. |
| TS-R13 · Elastic triangle kernel | Conditional on boundary or placement evidence | Validate edge derivatives and compare time to the frozen detail target. This changes the learning algorithm. |
| TS-R16 · Hardware rasterization | Separate inference feasibility study | Specify compatible scenes, compositing and export semantics. Measure image error and memory on matching views. |
| TS-R17 · Opaque Triangle Splatting+ | Separate representation study | Compare opaque or shared-vertex geometry against equivalent-quality scenes, including conversion and mesh export. |
| TS-R18 · DiffSoup stochastic rendering | Separate representation study | Measure stochastic variance, temporal stability, transparency error and time to quality before considering integration. |
| TS-R20 · Neural appearance | Exploratory | Require a demonstrated appearance limitation, a simple baseline, supported devices and a portable fallback. |

## Qualification

Measure synchronized frame time and display latency separately. Include route selection, list construction and readback in renderer comparisons. For training use step time, time to target quality, numerical checks, memory, thermal behavior and checkpoint recovery. Keep the 255 development and 37 final split. Retrieve the applicable quality tolerances before interventions. The illustrative research ladder grants no 6K authorization. TS-T310 stays on HOLD. No research watch was started.
