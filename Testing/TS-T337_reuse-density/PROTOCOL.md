# TS-T337 · Projection reuse across densities

December 14, 2026 Pacific. Follow [TS-T336](../TS-T336_projection-reuse/RESULT.md) with its [unchanged candidate](../TS-T336_projection-reuse/profile/Reuse.swift). Test a single validated projection per frame using identical route thresholds, bounds, depth order, fallback and shader logic. Diagnostic only. No cross-frame cache, production changes, training, final views or sibling access.

## Controls

Seed 337202612, 640×400, six fresh poses per scene. In order test small (24 triangles, dense), sparse (192, tiled), broad (120 full viewport layers, dense with 120,000 references). Verify complete coverage and no truncation. Apply this design separately to each workload. Freeze source, CPU oracle, boundaries, binary and inputs before GPU use. Start with a separate conditioning round in the same order as round zero. Run 12 additional rounds. Rotate D A R left by the zero-based round modulo three for pair 1. Reverse this sequence for pair 2. Each of 78 blocks has six warmups then 24 measured draws in identical pose order. Preserve all samples. Preserve the first 24 measured draws per arm separately as the startup window with median and p95. Startup is descriptive and includes ordering effects. For steady timing pool only the 12 additional rounds by arm after removing the first six draws of each block for timing only. Include all warmups and conditioning in peak memory including 160 and 390 raw draws for the 100 and 288 windows.

- D always renders dense.
- A uses the original adaptive selector with the small-scene fast path. D and A link the unmodified TS-T330 modules.
- R projects once and uses these same ordered records for route selection and drawing. Validate malformed input, boundary choices and capacity handling before GPU execution.

Time total synchronized calls including projection, selection, list creation, execution and readback where applicable. Check hashes, decisions and sampled memory outside timing. No kernel modifications. Individual command submission, wait and GPU counters are unavailable from this interface.

## Interpretation fixed before measurement

Report first 100 and full 288 median, linear p95, counts within 50, 33.33 and 16.67 ms and peak memory including warmups and initial readings. Compare R with A to test reuse and R with D for context. For each metric require both paired differences to agree in sign and each to exceed the absolute spread of the two relevant baseline controls. Withhold direction if control spread exceeds 5% of the smaller baseline value. Report full 48-sample results by pose. Startup and first 100 are descriptive. Do not pool different scenes or infer a driver mechanism.

Require stable D and A median and p95 controls for each scene and no R median or p95 regression over 5% against either matched control in any full 288 pair. Sparse R must reduce median versus D by at least 5% and beyond D spread in both pairs. For a wider reuse benefit require a directional gain versus A in median or p95 on at least one of these new workloads. Record individual outcomes even if a control drifts. No promotion authority.

Require all 12 CPU boundaries, 18 exact Metal images against dense for each adaptive path, independently ordered tile lists, CPU within one code, no unexpected fallback, exact outputs and decisions on all 7,020 draws and one projection for every reuse draw. Sampled peak RSS and driver allocation must each stay within 64 MiB of both first and matched dense, and for R also first and matched A. Keep adverse evidence. No repeat of completed measurements.

## Execution

Lead owns gates, profile owns Swift harness, renderer owns the single worker and quality independently verifies. Use Testing/run.py, confined TS-T337 scratch, 1 GiB files, 4 MiB raw report, build 300 s, readiness 500 s, worker 240 s. Hold the project lock. Require four spaced GPU samples and eight consecutive immediate samples strictly below 35%. Preserve deferrals. No process watching. Stop on safety or identity failure.
