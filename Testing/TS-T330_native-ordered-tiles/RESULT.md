# TS-T330 · Native ordered tile results

December 14, 2026 Pacific. **PASS** against the [frozen protocol](PROTOCOL.md). New Swift benchmark using the TS-T328 engine, no app changes. Ordered tile lists restrict candidate visits while retaining the original per-pixel shader bounds and blending. The source is split between the [candidate](renderer/TiledRenderer.swift) and the [consumer](profile/main.swift).

## Correctness

Independent CPU checks repeated the frozen baseline and all 35 fixture identities. A separate enumeration verified 1,429,171 tile memberships in 62 cases, including 65,535, 65,536 and 65,537 entries. The lead and verifier checked the 41 preflight file identities. The device suite matched all 35 baseline RGBA images exactly. Maximum CPU-to-device difference was 1 byte levels per channel. The explicit fallback case required 66,000 references, exceeding 65,536. It took the original path with no truncated lists.

The 640×400 sparse poses used 1120, 1030, 907, 905, 1024, 1047 entries respectively across 1,000 tiles. These 256 synthetic triangles have deliberately small footprints. The demo and the 321×201 resolution were correctness cases only.

## Synchronized render time

Elapsed milliseconds include projection, optional CPU tile construction, uploads, device completion and readback. All outputs were hashed after timing. Order was dense 1, tiled 1, tiled 2, dense 2. Each arm used 12 warmups followed by 300 draws. First 100 results are nested. Linear p95 and median are shown below. The budget column counts tiled frames within 50, 33.33 and 16.67 ms in that order.

| Frames | Pair | Dense median | Dense p95 | Tiled median | Tiled p95 | Median gain | Budget counts | Gate |
|---|---|---:|---:|---:|---:|---:|---|---|
| 100 | 1 | 2.338 | 3.042 | 0.405 | 0.638 | 82.69% | 100 / 100 / 100 | PASS |
| 100 | 2 | 2.271 | 2.922 | 0.408 | 0.666 | 82.03% | 100 / 100 / 100 | PASS |
| 300 | 1 | 2.333 | 3.086 | 0.396 | 0.617 | 83.02% | 300 / 300 / 300 | PASS |
| 300 | 2 | 2.287 | 3.053 | 0.406 | 0.723 | 82.24% | 300 / 300 / 300 | PASS |

Maximum sampled RSS and driver growth across comparisons were -16384 and 0 bytes respectively. Samples include warmups, the initial state and per-frame observations. They are not continuous high-water measurements.

[Compact measurement](renderer/parity-01-compact.json) · [Independent verification](quality/parity-01-review.json). All 1,248 frame hashes matched their fixture reference. Across the 35 comparisons, 30 CPU images were exact and five were within one 8-bit level.

## Reproduction and review

The [module build](renderer/modules-01/manifest.json), [CPU tests](renderer/test-01/manifest.json), [CPU audit](quality/cpu-review.json) and [benchmark build](renderer/benchmark-01/manifest.json) record inputs and tool invocations. ROOT denotes the authorized checkout. DEVELOPER is the selected Xcode developer directory. The module build uses Swift 5 mode, arm64 macOS 14 target, optimization and whole-module compilation. Keep caches and scratch confined to new test directories. The app library source at 8f7c2a55 was read from the isolated campaign worktree. For a fresh checkout resolve those paths to [TS-T328](../TS-T328_native-viewer) at the same revision. The standalone offline shader syntax check and runtime Metal library serve different purposes. The latter is used for measurements.

The local controller first binds the CPU fixture manifest. It requires the existing project lock, four spaced utilization samples and eight consecutive immediate samples strictly below 35%. It rechecks the exact binary and artifact set before and after execution. After readiness the worker calls the optimized benchmark with the parity argument. This runs correctness before timing. Historical command shapes follow. Never reuse prior output directories.

```sh
exe=Testing/TS-T330_native-ordered-tiles/renderer/benchmark-01/render330
"$exe" --phase cpu
# Only through the approved GPU controller after fresh readiness
"$exe" --phase parity
```

Report SHA-256 c10c1264ed414b783a8407df255edf51d238151162c60f2cb1d1899ec9329a9e. No raw benchmark binary or private data is published. Same M4 host as TS-T329. The benchmark queried the default Metal device without separately recording its name. Preserve the original app as rollback. Advance the candidate to a mixed-density screen. Only a sparse fixture was timed. This cannot demonstrate sustained application performance, representative large-scene rendering, or equivalence to the historical training renderer.
