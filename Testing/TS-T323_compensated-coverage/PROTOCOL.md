# TS-T323 · Compensated powered coverage

December 14, 2026 Pacific. Existing private fixture track from a462db1. [Prior controls](../TS-T322_offline-cutoff-controls/RESULT.md) exposed four false blends with both runtime and offline compilation. Both prior non-half misses were shared. Test a single general replacement of positive powered coverage for the bounded kernel. Preserve original host, CPU admission, packing, winding, projection, normalized distance, opacity multiplication, threshold, ordering, trace and accumulator. No host decision table, per-packet overrides, tolerance changes, retrospective exclusions or production edits. Public release remains blocked pending independent clearance and qualification.

## Hypothesis and checks

Use an independently authored compensated binary32 log and exponential evaluation on the GPU side of the shared header only. Normalize by exponent, use a near-one logarithm series, reduce the exponential argument and track rounding residuals. Preserve endpoint behavior for zero and one, domain 0≤x≤1 and finite positive exponent. Avoid contraction except explicit residual computation. Pin the implementation, actual flags and input identities before dispatch. Check an equivalent CPU computation against high precision across frozen random values, near-boundaries and extremes before GPU use. Preserve differences and limit claims to direct observations. Do not claim universal correctly rounded power or a scalable renderer.

Compare both runtime and offline candidates with the original unchanged host, shader entry and driver tests. Use the TS-T308 oracle and all TS-T312 fixtures (20 tests, 45 invocations, 25 extra canaries and forced unavailable path). Require backend, artifact and device identity, command completion, original expected rejections, exact zeros, exact branch and order checks and unchanged 2e-6 absolute or 2e-5 relative bounds. Require every additional tagged occurrence below with hashes and individual outcomes. Overlap is intentional.

* All 39 [TS-T317 controls](../TS-T317_half-power-parity/PROTOCOL.md).
* All 11 [TS-T322 packets](../TS-T322_offline-cutoff-controls/PROTOCOL.md). Prior summary SHA-256 runtime 3ccb49511dab1be2a26eed4954a039780d23f4b3d3155beaecaad41d0428ea47 and offline f29428b262a6e6504b3d2f86b149a3112af66ce6d137c89766759b876c45b073.
* At distance 0.5 and sigma word 3f400000 include opacity words 3bd81d17, 3bd81d18 and 3bd81d1d. These extend both ends of the prior range.

A mismatch fails the affected scope. Separate inability to execute from numerical outcomes. Preserve all outcomes. Even a full pass is bounded to these fixtures.

## Limits

Physical Testing/TS-T323_compensated-coverage only, caches and builds confined, run through Testing/run.py with the existing interpreter. Use TS-T322 pinned installed Apple compiler, linker and SDK without system changes. 512 MiB total, 150 s per build, 500 s readiness and 240 s per native worker. Separate runtime and offline leases with the [GPU-only 35% policy](../TS-T315_stock-round-attribution/READINESS.md). No heavy CPU or I/O during other timing blocks. No final images or training. Stop on identity mismatch, unreviewed source changes, incomplete output or budget violation.
