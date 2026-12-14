# Bounded standalone public Metal forward plan

December 11, 2026 Pacific. This is an implementation plan for the public inference track. The renderer/build worker independently reproduced the 20 TS-T308 CPU tests on `574bf04964f2ece7e84e45e78b095088d85bec22` in 0.024 seconds. A separate registration and source review precede new native implementation.

## TS-T312 implementation status

The independently authored candidate exists in the campaign worktree at `Testing/TS-T312_public-metal-forward/`. CPU passed 20 oracle tests across 45 invocations and 25 extra canaries with maximum absolute image difference 5.96e-8. Audit the existing implementation and advance to offline shader build, artifact identity, native execution and independent confirmation. [Campaign checkpoint](26-2026-12-11_TRIANGLE_SPLATTING_CAMPAIGN_CHECKPOINT.md)

## Implementation contract

Implement a standalone arm64 Objective-C++ host, an offline-compiled Metal compute shader and a Python standard-library fixture driver. Start with the [TS-T300 behavior contract](12-2026-12-10_TS-T300_PUBLIC_RENDERER_CONTRACT.md) and [TS-T308 oracle and fixtures](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T308_cpu-renderer-oracle/FIXTURES.md). Use an original, versioned checked wire format between the fixture driver and native process. Validate sizes, counts, finite input and checked buffer arithmetic before allocation. CPU host code performs double-precision projection, validates the projected geometry and packs wound edge data. Sort by binary32 camera-centroid depth and original input index. One Metal thread per pixel evaluates coverage and composites over the ordered primitives, using precise power and separate float32 operations at the threshold boundaries. Read back complete planar RGB and alpha buffers. Record host and GPU execution separately.

Keep the first candidate within the oracle's caps of 262,144 pixels, 4,096 primitives and 8,388,608 pixel–primitive pairs. Explicitly define and test the packed float32 geometry envelope. Preserve the contract's projected-area, edge-distance and RGB-overflow checks, even when packing limits lead to an additional explicit rejection.

Use a clean checkout of the reviewed candidate. Build inputs consist of the newly authored host, shader, fixture adapter and build instructions, with pinned Apple SDK and system frameworks. Use the behavior contract and synthetic fixtures as specifications. Verify resolved compilation inputs and artifact paths. Historical wrappers, host code, embedded shaders, build scripts, derived kernels, binaries, generators, templates and caches remain quarantined. Preserve file-level provenance and license evidence for each candidate source and dependency. Record SDK/compiler versions and accepted noncontracting math options alongside the offline IR and metallib digests, following [Apple’s offline shader build documentation](https://developer.apple.com/documentation/metal/building-a-shader-library-by-precompiling-source-files).

## Boundary cases from independent review

Project using the oracle's double-precision summation behavior. A naive double affine sum can lose the residual in a cancellation case. The oracle culls exactly zero signed area and rounds centroid depth once to binary32. Introduce an explicit packing-range rejection when finite double geometry collapses or changes winding in binary32. A 512×128 viewport, identity view, clip x/y scales 2⁻²⁷ and clip translations 1/512 and 1/128 provide a useful fixture. With vertices (−1,−1,1), (1,−1,1), (0,1,1), the oracle alpha at (256,64) is 0.4736068249. All binary32 packed screen vertices collapse to that pixel.

Qualify alpha cutoff at partial coverage as well as full coverage, including noninteger sigma. At half coverage, test opacity immediately below, equal to, and immediately above binary32(2/255). Preserve the separate binary32 rounding of the coverage, alpha product, transmittance update, each RGB product and each accumulator addition. Exercise both sides and equality for cutoff, early stop, near-plane and signed edge decisions. Use recorded branch/order canaries for the discrete checks and keep geometric overflow, packing-range rejection and RGB accumulation failures distinct.

## Acceptance matrix

| Gate | Required evidence |
|---|---|
| Clean build | Independent review of the source allowlist and dependency paths, arm64 host build, offline shader build and SHA-256 for both loaded artifacts |
| Native execution | Metal device and pipeline identity, successful command-buffer completion, explicit native backend and complete GPU output readback |
| Parity | Full planes for all 20 fixtures, exact order and threshold decisions, exact analytic background/layout; freeze tolerances on remaining values before observing GPU output. Candidate starting bounds are atol 2e-6 / rtol 2e-5, subject to verifier review. |
| Overflow | Exact and beyond-cap inputs, nonfinite and degenerate input, finite projected geometry overflow, RGB accumulation overflow, buffer and command failure; distinguish the packing envelope from oracle math errors |
| Fallback and rollback | Exercise explicit bounded CPU mode and forced Metal unavailability. Verify backend identity and error paths. Exercise opt-in rollback through the relevant entry point and verify protected original renderer bytes. |
| Independent confirmation | Rebuild from the candidate commit and reproduce the fixtures and failure checks under a separate verifier |

A 780×520 image has 405,600 pixels and exceeds this endpoint's pixel cap before primitive count is considered. A separate representative qualification needs a scalable device buffer and ordering strategy, an original scene adapter and an approved comparable reference. Exercise at least five development views at two resolutions and a moving-camera sequence. Use fresh GPU lease windows for the 100- and 300-render blocks and record synchronized median/p95 and memory trend. Carry the 50 ms goal to that comparable workload. Legacy auxiliaries, differentiable backward, training and release promotion have independent acceptance decisions.
