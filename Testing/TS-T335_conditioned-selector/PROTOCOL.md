# TS-T335 · Conditioned selector controls

December 14, 2026 Pacific. Follow [TS-T334](../TS-T334_interleaved-selector/RESULT.md). Its first dense block contained all 15 draws at or above that arm’s p95. Prospectively separate startup from steady timing. Diagnostic only. Keep the dense application, frozen TS-T330 modules, TS-T332 selector, capacity limits and synchronization. No production, training, final views or sibling access.

## Controls

Fresh changing scene, 128 triangles, seed 335202612, 640×400, six fresh poses in tiled, dense, tiled, tiled, dense, tiled order. Freeze source, CPU oracle, boundaries, binary and inputs before GPU use. Start with a separate conditioning round in the same order as round zero. Run 12 additional rounds. Rotate D P S A left by the zero-based round modulo four for pair 1. Reverse this sequence for pair 2. Each of 104 blocks has six warmups then 24 measured draws in identical pose order. Preserve all samples. Preserve the first 24 measured draws per arm separately as the startup window with median and p95. Startup is descriptive and includes ordering effects. For steady timing pool only the 12 additional rounds by arm after removing the first six draws of each block for timing only. Include all warmups and conditioning in peak memory including 160 and 390 raw draws for the 100 and 288 windows.

- D always renders dense.
- P adds one extra projection before dense. Consume the record count.
- S runs the entire selector and always renders dense. Check the decision independently.
- A uses the same selector to choose the actual path.

Time total synchronized calls including projection, selection, list creation, execution and readback where applicable. Check hashes, decisions and sampled memory outside timing. No kernel modifications. Individual command submission, wait and GPU counters are unavailable from this interface.

## Interpretation fixed before measurement

Report first 100 and full 288 median, linear p95, counts within 50, 33.33 and 16.67 ms and peak memory including warmups and initial readings. Compare P−D, S−P, S−D and A−D. For each dense target pose (1 and 4, zero based) compare full 48-sample medians and p95 including A−S. A and S pay identical selector costs on these targets. Only A follows a tiled draw. This contrast includes prior workload and resource state and cannot prove a particular driver mechanism.

For each statistic treat a contrast as directional only if both paired differences have the same sign and each exceeds the absolute spread of the two D controls for that statistic. Flag baseline drift above 5% of the smaller D value. Withhold attribution on flagged statistics. Report inconclusive contrasts. Use 288-frame aggregate and dense target poses for decisions. First 100 are descriptive. Never merge poses to claim a mechanism. Preserve the TS-T332 5% tail limit as a comparison, with no promotion authority.

Require all 12 CPU boundaries, six exact Metal images against dense, independent ordered tile checks, CPU within one code, no unexpected fallback and exact output and decision checks on all 3,120 draws. Sampled peak RSS and driver allocation must each stay within 64 MiB of both first and matched dense. Correctness or resource misses fail the diagnostic. Timing uncertainty remains evidence. No repeat of completed measurements.

## Execution

Lead owns gates, profile owns Swift harness, renderer owns the single worker and quality independently verifies. Use Testing/run.py, confined TS-T335 scratch, 1 GiB files, build 300 s, readiness 500 s, worker 240 s. Hold the project lock. Require four spaced GPU samples and eight consecutive immediate samples strictly below 35%. Preserve deferrals. No process watching. Stop on safety or identity failure.
