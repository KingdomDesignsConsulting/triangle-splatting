# TS-T323 CPU development and offline Metal build

December 14, 2026 Pacific. Base a462db1d16df9a2c5f76c8f8a99d85e0d3458b55. Private controlled experiment only. The existing TS-T312 host, its CPU path, the shader entry point and all coverage inputs and downstream blend decisions were preserved. The sole source change is the Metal definition of powered coverage in a private copy of the shared header.

## Numerical evidence

The first development mirror used paired floats, explicit fused multiply-add residuals, a degree-19 odd series for the reduced logarithm and degree-13 exponential. At seed 323 both sets of 4,096 random cases passed. One of 513 boundary cases missed by one binary32 step when taking the square root of the predecessor of one. Another 47 of 848 deliberately exact halfway squares missed by one step. All misses are retained. The generator was fixed before this first run, but its dataset hashes were computed during evaluation. This was development evidence.

Before refining, the exact inputs were frozen at SHA-256 9934844cf3fffbde4c25e177947b5a759c505e1e1eaff69f33114b912f04830c, including a prospective seed 1323. For each seed the two random sets cover uniform positive finite input words within the domain and a focused distribution over unit-interval bases and log-uniform exponents from 2⁻⁸ to 2⁸. The same 513 edge and 848 halfway cases are intentionally repeated across seeds. Distinct random draws are the only prospective extension.

The refinement preserves the residual through the last addition to one. It also detects exactly representable dyadic powers whose reduced odd numerator fits in 25 bits, including halfway values. Integer roots must square back exactly, and the final bit shift uses nearest-even rounding. Other inputs retain compensated evaluation. Subnormal outputs are rounded in units of the smallest binary32 value. There is no lookup table or packet-dependent routing.

| CPU mirror | Edge | Halfway | Random words | Focused random |
|---|---:|---:|---:|---:|
| Development 01, seed 323 | 512/513 | 801/848 | 4096/4096 | 4096/4096 |
| Refined 02, both seeds individually | 513/513 | 848/848 | 4096/4096 | 4096/4096 |
| Final 03, both seeds individually | 513/513 | 848/848 | 4096/4096 | 4096/4096 |

The final compiled mirror matched the 90-digit decimal reference rounded to binary32 and host binary64 power rounded to binary32 on each 9,553-case set. All outputs fell within the unit interval. The reference handles exact endpoints, and returns zero directly for nontrivial bases with exponents above 10¹⁰, where even the predecessor of one underflows. The shared CPU arithmetic verifies these sampled inputs only. Different GPU division, denormal handling and rounding remain possible. No universal rounding or throughput claim follows.

## Build and scope

The first Metal compile rejected the namespace qualifier on the language builtin as_type. The failed header, unchanged entry point, digests and compiler diagnostics are preserved under offline-01. Removing only that qualifier in the shared arithmetic and adjusting the mirror import produced byte-identical CPU mirror binaries for revisions 02 and 03. Both frozen sets were rechecked. The final compile and link completed in 0.073 seconds with empty logs. Metal and AIR-LLD version 32023.922 and the macOS SDK settings matched the TS-T322 pins. The original shader entry included the new local header directly. Flags were -std=metal3.1 -fno-fast-math -ffp-contract=off with the pinned SDK. The artifact header and render_pixels entry were checked. No GPU work was run by the builder.

All steps used the existing triangle_splatting interpreter via Testing/run.py and redirected HOME, CFFIXED_USER_HOME, temporary folders, Python, Clang and framework caches into the private build/cache. The build occupied approximately 11 MiB. Preserve the original directories and private source. Historical commands for the final build after generating the private input files were

    p=Testing/TS-T323_compensated-coverage/build
    python -B Testing/run.py "$p/mirror03.py" cpu-03 algorithm-03.in
    python -B Testing/run.py "$p/confirm.py" cpu-03 323
    python -B Testing/run.py "$p/confirm.py" cpu-03 1323
    python -B Testing/run.py "$p/offline.py" cpu-03 algorithm-03.in

| Record | SHA-256 |
|---|---|
| Manifest | a16021a8a0ddbf70dcbb76c72dd0f274d87c9326f176a3561ff49af404e1a756 |
| Development screen | bbdbe178d1d96d08d040e63195e629699bb9284fb4b50897b272a702ea89a1fd |
| Initial compiler log | 92ae6b0c6d602f8fdc21c7debf77a0ee7253b735816460a301203604f8f4102a |
| Final CPU seed 323 | 385df122ceced604df5605e7ae95c39038af2cae1fa9db6e1e969c813cc323b0 |
| Final CPU seed 1323 | d06276fd25fe607cbee6c7f8cd9eefaf3be8b0570d6d484a50982ba0351c4ed2 |
| Final header | 88050df6541d32a2a0651685d10cc9655076df693cce48e62d1f44a7db7fd460 |
| Shader entry source | 7f757488db38400715c24bae6eff8d41409f9fece84b7270e1c9a3b81832d8bd |
| AIR | 6e0876f9df7b6d6fa2415eaa93364497ced5c062944d82e6c171d32f63502d53 |
| Metallib | 2b69f7c89913072e37eee6f75559fac365e1fc4a535cb23bdb90a20c9cb8230f |
| Host | d9919d3d2672e1ac17e820817538cacfc6d1a5c92b1f972573547d331dfc5631 |
