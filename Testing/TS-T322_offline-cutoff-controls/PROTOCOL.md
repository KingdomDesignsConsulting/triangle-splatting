# TS-T322 · Fractional coverage controls and offline Metal

Private diagnostic for the public inference track. December 14, 2026 Pacific, campaign base b64c935. Preserve [TS-T312](../TS-T312_public-metal-forward/cutoff-RESULT.md) and [TS-T317](../TS-T317_half-power-parity/attempt-02-report.md). Determine whether the unchanged shader already makes the two non-half branch errors observed with TS-T317. Compare runtime and offline artifacts separately. Do not alter coverage math or thresholds.

## Inputs and test

Use d=0.5 with the historical triangle and packet encoding. Eleven binary32 sigma × opacity pairs, inclusive hex endpoints

| Sigma | Opacity range | Count |
|---|---|---:|
| 3f000000 | 3bb5baad–3bb5baaf | 3 |
| 3effffff | 3bb5baad–3bb5bab0 | 4 |
| 3f400000 | 3bd81d19–3bd81d1c | 4 |

Reproduce the original three replay and six historical non-half payloads and their TS-T317 outcomes against the frozen runtime receipt 76be9e54478efc11043ef1cb8448c88725f54ce7db8c793b1d3d8723bf3d5a41. The two new low neighbors bracket the prior misses. Use TS-T308 oracle and host CPU comparisons. Pin the TS-T312 host, instrumented probe and TS-T317 host before launch. Compare runtime-source GPU outputs for all three. Require exact original versus probe RGBA words and trace per packet for attributing powered coverage, normalized distance, opacity, product, cutoff and branch. Independently round binary32 products from captured fields and verify the inclusive threshold 3b808081. Require exact branch and reference zeros and the existing 2e-6 absolute or 2e-5 relative plane tolerance. Retain every outcome.

For each prior miss distinguish shared original failure, candidate-specific failure, or inconclusive when prior replay, endpoint or probe identity disagrees. A successful diagnostic can expose a numerical failure. Preserve failed results. Do not generalize eleven packets to an arbitrary power error bound.

## Offline and operations

Check the installed Apple toolchain without installation or system changes. If available, pin executable, flags, SDK, allowlisted original and diagnostic source identities, intermediate and metallib digests. Exercise the original and probe on the same packets via verified offline artifacts. Record any unavailable path separately. Never silently substitute runtime compilation. No permission to distribute source or binaries. These cases do not complete the full fixture suite, clean independent build, dependency and file-level provenance or promotion gates.

Run under physical Testing/TS-T322_offline-cutoff-controls via Testing/run.py and confined caches. Allow 150 s per build, 512 MiB local evidence, 500 s readiness and 240 s worker per fresh gated attempt. Use the [35% GPU-only policy](../TS-T315_stock-round-attribution/READINESS.md) and exclusive TS-T307 lease. No overlapping project GPU work. Stop on unexpected errors, identity drift or incomplete output. Preserve deferrals, missing paths and compiler logs. No training, scene or final camera access.
