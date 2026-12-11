# Triangle Splatting — Technology Research Deep Dive

Date: 2026-12-11. Status: external research survey and proposed engineering backlog; not an experiment receipt or release decision. Platform: Mac mini M4, 24 GB unified memory, Metal. Repository snapshot checked for publication: 9dacaf05939d58241ce0005df8840df30462464e.

## Executive summary

The opportunities fall into three categories: faster execution of the current differentiable model, fewer primitives or iterations to reach equivalent quality, and native hardware rasterization of triangle-compatible representations. HiGS and SprintGS are particularly interesting recent research leads; SplatX Metal is the most directly platform-relevant reference. Triangle Splatting+ is a longer-term representation alternative.

Subjective research relevance (not measured speedup): HiGS 10/10; SprintGS 10/10; Triangle Splatting+ 9/10; FastGS 9/10; Metal workload optimization 9/10; Elastic Triangle Splatting 8/10; DiffSoup 8/10; gsplat development branch 8/10; Faster-GS 8/10; TileGS 7/10.

**Project integration:** This survey does not supersede the [constitution](../multi-agent-engineering/01-PROJECT-CONSTITUTION.md), [continuity protocol](../multi-agent-engineering/05-CONTEXT-CONTINUITY-PROTOCOL.md), or [current roadmap](../multi-agent-engineering/25-2026-12-11_TRIANGLE_SPLATTING_ROADMAP_AND_EXECUTION.md). Finish TS-T311 attribution of the 4K quality miss; retain TS-T310 on HOLD until its quality and restart gates are met. Continue independently authored public Metal inference under TS-T300 provenance constraints. Existing SIMD and forward improvements must be inventoried before proposing duplicates. No external source is cleared for incorporation by this survey.

## 1. High-priority research

### HiGS — Hierarchical Architecture for Fast Differentiable 3D Gaussian Splatting

November 24, 2026, NVIDIA Research. Extends the May rendering architecture. Separates spatial partitioning from GPU work scheduling, mitigating dense-tile tail latency. Reported 6.6x training acceleration versus gsplat on Garden, with 30,000 steps in 61 seconds on RTX PRO 6000 Blackwell. These are authors' results, not M4 measurements.

Transfer candidates:
- Coarse macro-tiles and smaller rendering tiles; segmented depth sorting.
- Bounded batches for dense regions and independent backward processing.
- Optimizer fusion into backward projection, reduced optimizer-state traffic and deferred appearance updates.
- Preserve depth/compositing order, full gradient support and completion of all gradient contributions before parameter updates.

Proposed hierarchical triangle rasterization: isolate dense-tile scheduling first, then sorting and backward batching. Measure load distribution, tail latency, total work and full-step performance. Rendering implementation is described as available via gsplat; training implementation was listed as forthcoming in the survey.

Sources: [NVIDIA project](https://research.nvidia.com/labs/sil/projects/higs/), [training paper](https://arxiv.org/abs/2611.31918), [gsplat](https://github.com/nerfstudio-project/gsplat).

### SprintGS — Eliminating Redundancy for Fast 3D Gaussian Splatting Training

November 25, 2026. Reported 2.15x standard and 1.81x high-quality training acceleration over FastGS.

| Technique | Triangle adaptation |
|---|---|
| Scheduled tile culling | Limit negligible soft-edge contributions; treat approximations as algorithm changes |
| Fused loss and gradient | Avoid redundant image-sized buffers while preserving the objective |
| Shuffle-efficient backward | Metal SIMD-group reductions before global atomics |
| Convergence-aware pruning | Remove persistently low-contribution triangles |
| Annealed approximation | Restore exact coverage before final qualification |

Prioritize fused loss/gradient and communication reduction if profiling identifies these bottlenecks. SIMD reductions already have bounded project evidence; target the remaining bottlenecks rather than repeat existing tests.

Source: [SprintGS paper](https://arxiv.org/abs/2611.33796).

### SplatX Metal — native Apple Silicon reference

[SplatX Metal](https://github.com/PoSTMEDIA-AI/splatx-metal) describes a native Metal/C++/Swift Gaussian training pipeline without Python or CUDA at runtime. Repository-reported host-mediated iteration 335 ms versus GPU-resident 91 ms (3.68x). Reported M4 24 GB results:

| Scene | Steps | Time | Test PSNR |
|---|---:|---:|---:|
| Garden | 7,000 | 14.9 min | 26.015 dB |
| Bicycle | 7,000 | 8.3 min | 23.535 dB |
| Garden | 30,000 | 65.7 min | 26.78 dB |

Audit GPU radix sort, fused projection and Adam, persistent allocation arena, GPU-resident orchestration and independent backward fixtures against stored forward references. Repository declares Apache 2.0 and documents provenance; verify file-level licenses and dependency terms before any incorporation. Gaussian metrics are not directly comparable with our triangle workloads.

### FastGS — Training 3D Gaussian Splatting in 100 Seconds

CVPR 2026 Highlight / Compute Gold Star. Reported 2–7x speedups across Gaussian backbones via multi-view-aware densification and targeted pruning. Repository declares MIT.

Adapt multi-view contribution estimates, persistent reconstruction error prioritization, adaptive primitive budgets and redundant overlap removal. Compare against the current strategy with frozen initialization, camera order and equal population or compute. This is particularly relevant to TS-T311 if prune attribution supports a retention intervention; do not prejudge the evidence or repeat rejected sparse interventions unchanged.

Sources: [GitHub](https://github.com/fastgs/FastGS), [project](https://fastgs.github.io/).

### Triangle Splatting+ — differentiable rendering with opaque triangles

Direct successor research direction; original work cited as 2025, not necessarily a new December 2026 publication. Shared vertices and opaque final triangles enable depth-tested standard mesh rendering rather than independently blended soft triangles. Project offers reconstructed scenes including Garden 43 MB, Bicycle 51 MB, Truck 30 MB.

Potential benefits: indexed vertex buffers, hardware depth rejection, reduced transparency overdraw, standard mesh export, RealityKit/game-engine integration, editing and physics. Investigate as an independent representation/backend; preserve the existing soft-triangle trainer until quality and convergence are demonstrated. Opaque inference does not imply equivalent differentiable training.

Source: [Triangle Splatting+](https://trianglesplatting2.github.io/).

### Elastic Triangle Splatting

August 2026 preprint, TUM researchers. Elastic differentiable kernel adds gradient support on both sides of triangle boundaries and an adaptive boundary value. Authors report improved shape reconstruction and most novel-view synthesis benchmarks under controlled comparisons.

Potential benefits: vertex convergence, thin structures, edge fidelity, placement and recovery from initialization. Compare at 300, 1,000, 3,000 and (only after current gates permit) 6,000 steps. Measure time to quality rather than iteration speed alone; use development views, preserve final split.

Source: [MCML publication](https://mcml.ai/publications/sqc26/).

### DiffSoup — Direct Differentiable Rasterization of Triangle Soup

CVPR 2026, University of Tokyo and ETH Zürich. Textured triangles and binary opacity with stochastic masking in training; depth-tested rendering in inference. Authors demonstrate consumer rendering on M3 Pro MacBook Pro and iPhone 15. Released trainer is CUDA-tested and viewer OpenGL, not a ready-made Metal trainer.

Investigate stochastic opacity masking, barycentric texture coordinates, differentiable edge gradients, compact neural textures and lightweight appearance networks. Triangle Splatting SLAM includes an experimental DiffSoup backend with preliminary cleaner-mesh reports. Treat as longer-term alternative.

Sources: [GitHub](https://github.com/kenji-tojo/diffsoup), [project](https://kenji-tojo.github.io/publications/diffsoup/), [TS-SLAM](https://github.com/nmjfry/ts-slam).

## 2. Additional GitHub leads

| Repository | Research relevance |
|---|---|
| [msplat](https://github.com/rayanht/msplat) | Native Metal projection, sorting, rasterization, SSIM, backward and optimization. Authors claim ~70-second training on M4 Max; verify conditions before comparing. |
| [gsplat](https://github.com/nerfstudio-project/gsplat) | 1.6 development work in 2026: sparse rasterization, active tiles, tighter intersections, FP16 and appearance gradients. Audit exact commits and capabilities. |
| [Faster-GS](https://github.com/duEuler/3D-FAST-faster-gaussian-splatting) | CVPR 2026; authors report ~2–5x training speedup and lower memory. Investigate memory-efficient differentiation. |
| [gsplat-mlx](https://github.com/RobotFlow-Labs/gsplat-mlx) | Metal-backed differentiable pipeline, autograd and numerical validation. |
| [GSPROF](https://github.com/HAPPYPMN/gsprof) | September 2026 workload profiling: primitive counts, tile associations, memory traffic, pixel work. |
| [Advanced3DGS](https://github.com/3DAgentWorld/Advanced3DGS) | Unified research benchmark framework for comparing optimization strategies. |

These are external leads, not approved dependencies. Pin source revisions and review licenses before a subsequent experiment.

## 3. Apple GPU and Metal developments

### Metal 4 / 4.1

2026 developer materials describe cooperative tensors, quantized operations, inline neural networks and fused tensor computation. Potential applications include neural textures and appearance models. Newer neural accelerator features emphasize M5/A19; do not presume M4 support or equivalent acceleration. Check feature availability on the installed SDK/device. MetalFX denoising is a preview option, not training parity.

Sources: [WWDC26 custom ML operations](https://developer.apple.com/videos/play/wwdc2026/330/), [WWDC26 neural rendering](https://developer.apple.com/videos/play/wwdc2026/359/).

### Tile-based graphics

Apple tile-local rasterization, programmable blending and tile shaders may avoid intermediate system-memory round trips. Explore hybrid graphics forward and compute differentiation, preserving depth order and soft-boundary semantics. Hardware tile memory is distinct from software compute tiling. Native opaque triangles are a different representation from blended soft primitives.

### SIMD and kernel optimization

| Candidate | Investigation |
|---|---|
| Threadgroup sizes | Compare 32/64/128/256 where supported; query execution width and limits |
| SIMD reductions | Replace compatible atomic additions; verify accumulation order |
| Register pressure | Split overly large fused kernels where profiling supports it |
| Shared memory | Minimize unnecessary threadgroup allocations |
| Specialization | Function constants for common configurations |
| Mixed precision | FP16 storage with FP32 accumulation; test geometry precision separately |
| Layout | Structure-of-arrays versus packed structures |
| Divergence | Separate light/heavy workloads |

Fusion can worsen occupancy or spills. Use shader-cost graphs and SIMD heat maps supported on M3 and later, subject to device/tool support. Separate diagnostic profiling from ordinary timing.

Source: [Apple GPU performance guidance](https://developer.apple.com/documentation/xcode/optimizing-gpu-performance).

## 4. Further rasterization and training optimizations

### TileGS

September 3, 2026. Reorganizes per-tile primitive lists into depth-local ranges. Authors report 1.44x raster kernel improvement but only 1.07x whole-frame improvement versus gsplat on RTX 4090. This demonstrates the importance of end-to-end metrics and Amdahl's law. Source: [TileGS paper](https://arxiv.org/abs/2609.03613).

### AccuTile-inspired intersection

gsplat's 2026 tighter Gaussian-to-tile intersection work suggests triangle-specific bounding-box rejection, conservative edge-function checks, expanded soft-boundary support, subtile rejection and compact association lists. Never discard valid forward contributions or gradients; exact culling and approximation require separate qualification.

### GPU-resident optimizer and pipeline

Target architecture: camera/parameters → projection/visibility → tile intersection/compaction → depth sorting → forward → fused loss/image gradients → backward → gradient reduction → Adam/updates → periodic metrics/checkpoint. Keep state resident where useful; avoid host waits and needless copies, but preserve dependencies, bounded dispatch, cancellation/recovery, full optimizer state and correct update ordering. Shared vertices require completed reductions before updates.

## 5. Proposed research backlog

TS-R labels below are survey-local references only, **not permanent experiment IDs or registered work**. Allocate actual TS-T identifiers and Testing directories via the live register before implementation or branch creation.

| Ref | Candidate | Potential | Risk |
|---|---|---|---|
| TS-R01 | SplatX Metal architecture audit | Very high | Low |
| TS-R02 | GPU workload instrumentation | High | Low |
| TS-R03 | Conservative triangle-tile intersection | High | Low–medium |
| TS-R04 | SIMD gradient reduction follow-up | High | Medium |
| TS-R05 | Fused loss/image gradients | High | Medium |
| TS-R06 | Persistent allocation arena | High | Medium |
| TS-R07 | Remove unnecessary CPU synchronization | Very high | Medium |
| TS-R08 | Fuse optimizer/backward projection | Very high | Medium–high |
| TS-R09 | Hierarchical macro-tile scheduling | Very high | High |
| TS-R10 | Bounded dense-tile batches | High | Medium–high |
| TS-R11 | Multi-view-aware densification | Very high | Medium |
| TS-R12 | Convergence-aware pruning | High | Medium |
| TS-R13 | Elastic triangle kernel | High | Medium–high |
| TS-R14 | FP16 appearance/geometry storage | Medium–high | Medium |
| TS-R15 | Sparse appearance updates | Medium–high | Medium |
| TS-R16 | Hardware triangle rasterization | Very high | High |
| TS-R17 | Opaque Triangle Splatting+ backend | Very high | High |
| TS-R18 | DiffSoup stochastic rasterization | High | High |
| TS-R19 | Metal 4 command orchestration | Medium–high | Medium |
| TS-R20 | Inline neural appearance | Exploratory | High |

## 6. Roadmap and assignments

Short term: baseline instrumentation and external architecture audit; select one measured bottleneck for conservative work elimination or backward/loss optimization. Preserve the current 4K attribution and public Metal inference priorities. Medium term: device-resident execution, persistent allocation pools, hierarchical scheduling, sparse optimizer and evidence-selected densification; evaluate elastic kernel for convergence. Long term: independently qualified hardware-compatible renderer, opaque or semi-connected triangles, portable mesh export and native training without CUDA. Original Triangle Splatting researchers report >2,400 FPS at 1280×720 on Garden using a conventional mesh renderer; not an Apple benchmark ([original project](https://trianglesplatting.github.io/)).

| Proposed role | Responsibility |
|---|---|
| Architect | Dependencies, registration, gates, integration |
| Metal specialist | SIMD, allocation, command orchestration |
| Rasterization specialist | HiGS, TileGS, conservative intersections |
| Training specialist | SprintGS, FastGS, optimizer |
| Mathematical specialist | Elastic kernel, gradient correctness |
| Graphics specialist | Triangle Splatting+, hardware rasterization |
| Independent QA | Parity, performance, stability, qualification |
| Research specialist | Upstream papers, releases and GitHub changes |

No agents are assigned or launched by this report. Coordinate GPU leases, never run competing timing tests. Splat-Apple is an unrelated workload; honor the constitution's spaced checks and eight immediate utilization samples below 30%, defer on contention rather than kill unrelated jobs.

## 7. Benchmark and qualification

Metrics: end-to-end wall time, median/p95 iteration and synchronized forward latency, time to target PSNR, SSIM/LPIPS, detail/fine-band error, peak unified memory, active triangles, tile associations, pixel-triangle evaluations, gradient atomics, CPU/GPU synchronization, GPU active time, thermal state and resource health. Record source and inputs, camera sequence, resolution, seeds, precision, device/toolchain and full checkpoint state.

Illustrative ladder: 100-step numerical smoke, 300-step timing, 1K early convergence, 3K structural/memory stability, 6K full qualification only after current gates permit. Not a replacement for experiment-specific prospective protocols. A proposed 5% repeatable full-step speed improvement is an initial value threshold, not an approved gate. Require existing numerical tolerances, memory stability, checkpoint recovery, fallback/rollback and independent verification. Algorithm changes need quality-versus-time comparisons, not strict trajectory equality. Preserve the established reconstruction gates and frozen 255/37 Bonsai split; final views are not a tuning set. Retrieve applicable SSIM/LPIPS tolerances before running.

Current roadmap notes private synchronized fixed-view 108.57 → 67.80 ms (14.75 renderer FPS) and exploratory paired full-step 162.00 → 148.15 ms; do not conflate these with app FPS or public backend measurements. Next comparable forward goal is ≤50 ms, followed by 33.33 and 16.67 ms on defined workloads.

## 8. Source-reported performance context

| Research | Reported acceleration |
|---|---:|
| HiGS | 6.6x |
| SplatX Metal | 3.68x |
| FastGS | 2–7x across backbones |
| SprintGS | 2.15x standard / 1.81x high quality |
| Faster-GS | ~2–5x |
| TileGS | 1.44x kernel / 1.07x entire frame |

Different workloads, hardware, quality targets and baselines. Not additive, directly comparable, or forecasts for our M4.

## 9. Next actions and limitations

Start with a read-only comparison of SplatX Metal and the recent papers against the current implementation, identify missing optimizations and choose one by measured bottleneck. Coordinate with the existing roadmap, not a parallel unregistered experiment. A 48-hour technology watch is suggested, not created.

This report preserves the December 11 conversation's public-source survey in Markdown, with repository-policy context added at publication. Source links are retained from that survey; the publication pass did not independently reverify each external claim or source revision. No external performance claims have been reproduced. No line-by-line comparison against the current project implementation was performed. No code, experiment ledger, register, production artifacts or checkpoint was changed. Proposed priorities, risk ratings, candidate labels and acceptance suggestions are editorial recommendations rather than approved decisions. Public-source provenance and licensing remain separate gates.
