# TS-T332 · Adaptive native renderer selection

December 14, 2026 Pacific. Existing campaign base bbfc250. Owner requested density-aware selection. TS-T331 rejected unconditional tiling. This is a new prospective, private diagnostic against the frozen TS-T328 dense renderer and TS-T330 tiled renderer, using their existing compiled modules. No app, production, trainer, final views, private datasets or sibling edits. The lead owns gates and publications. Profile owns selection and harness. Renderer owns build and GPU slot. Quality verifies independently.

## Fixed policy

Decide per frame without GPU readback or past timings. If scene count is below 64 choose dense. Otherwise project once for the decision, using the unchanged native projection, and estimate work by the sum of clipped 16×16 tile rectangle memberships, inclusive floor/ceil pixel bounds. Choose tiled only with at least 64 projected records and at most 65,536 references and at most one quarter of the tile count times projected count. Otherwise choose dense. Count every selector cost including any duplicated projection inside the timer. Never truncate. Reject invalid documents through the original checks. No post hoc changes or tuning on earlier frames.

## Held-out fixtures and controls

Freeze the source and six fresh cameras including zoom changes, seed 332202612, scene identities and CPU oracle before GPU work. Four new 640×400 six-pose cycles in order. Use a small 24-triangle scene, 192 sparse triangles, 120 broad overlapping layers covering the viewport, and a 128-triangle mid-size scene whose projected coverage crosses the decision boundary as zoom changes. Require all dense, all tiled, all dense and both routes respectively. No reuse of measured TS-T331 poses or scenes. Check the exact 64-record, 25% and 65,536 reference boundaries on CPU including neighbors.

Before timing compare every frame to unmodified dense Metal, byte-exact RGBA, ordered tile offsets and IDs against independent enumeration for tiled draws, CPU within one 8-bit code and exact policy agreement. No unexpected fallback. Check all route changes and outputs during timing. Stop on correctness, identity, resource or safety failure. Never retry a completed comparison.

## Measurements

Within each workload use dense 1, adaptive 1, adaptive 2, dense 2. Each arm has 12 warmups and 300 synchronized draws. Include route decision, projection, binning, buffer cost, execution and readback. Hash after timing, retain raw per-frame samples privately. Score nested first 100 and full 300 separately. Require sparse and changing workloads to reduce median at least 5% and exceed absolute dense median spread in both pairs. Small and broad controls require median no worse than 105% of dense. Require linear p95 within 105% and sampled peak RSS and driver growth within 64 MiB of both matched and first dense for every window. Report 50/33.33/16.67 ms counts. Any miss rejects adoption. Preserve adverse evidence. A pass supports wider testing only.

Use Testing/run.py and confined physical TS-T332 caches. One GiB actual local files, 300 s build, 500 s readiness, 240 s worker. Require the exclusive project lock and GPU-only policy strictly below 35% over four spaced and eight consecutive immediate readings. Preserve all deferrals. No process monitoring or interference with Splat-Apple. Rollback leaves the dense app untouched.
