# TS-T325 · Isolated offline rebuild

December 14, 2026 Pacific. [Protocol](PROTOCOL.md). Apple M4. The verifier operated TS-T323 and did not write its shader. This is a separate rebuild from isolated allowlisted inputs on the same machine. It does not establish reproducibility from a public checkout.

## Build evidence

The operator staged six inputs, including the TS-T312 host, TS-T323 compensated header, unchanged shader, fixture adapter and TS-T308 oracle pair. A fresh arm64 host and offline Metal library matched TS-T323 byte for byte. The dependency inventories contain 1,687 host and 65 shader entries. The link audit counted 45 Apple SDK inputs and 285 compiler runtime members. The lead rehashed all 31 preflight files before authorizing GPU work.

| Artifact | SHA-256 |
|---|---|
| Host | d9919d3d2672e1ac17e820817538cacfc6d1a5c92b1f972573547d331dfc5631 |
| AIR | 34d427a31e0e1856e19bf45e5625d8cb33310251948eb5c0b7f32a590b8753b5 |
| Offline library | 2b69f7c89913072e37eee6f75559fac365e1fc4a535cb23bdb90a20c9cb8230f |
| Build receipt | 5b576f0dfe79cabab7821ec3b1ec56ab0148646d8c5ecf8017cb901a3c8ad9fa |
| CPU receipt | 497a87909768d06d337e55ee06bef1a6b2d7966b86d07186bfc475e335127d16 |

AIR differs from TS-T323 (11,168 vs 11,440 bytes). The operator decoded 1,410 lines in each with Apple metal-opt. Only the source filename and file metadata differed. Replacing the two paths yielded identical text with SHA-256 2bbde0043e8e4f67ad22d9399df24e48fdd9f6e64aa9b3f8b44b2f549ae5be7f. Preserve both originals.

## Offline decision

PASS within the bounded contract. The lead verified CPU vs offline Metal hashes for all 32 successful primary RGBA and trace results. Maximum absolute difference vs TS-T308 oracle was 5.960464477539063e-8. All 13 expected errors matched. The 25 additional canaries had 17 matching traces and eight expected errors. All 53 tagged controls matched expected RGBA and trace words and the historical results. Forced unavailability passed.

An empty 512×512 scene and a 64×32 scene with 4,096 near-rejected primitives reached the exact pixel and pair limits with correct nonblack background, zero alpha and expected trace. Neither exercises dense visible geometry. Bad magic, zero width, nonfinite opacity, zero sigma, missing library and malformed library all failed without producing pixels.

[Build](build-01/build.json) · [Dependency audit](audit.json) · [AIR comparison](air_readback.json) · [Offline receipt](offline-01-compact.json). Summary SHA-256 05e29a3641c441a6229b826101f2493b9ea930fd001347d36c010312c3b76fe7. The project lock serialized the run and all 12 GPU readings were 0%. Preserve the [provenance hold](../TS-T312_public-metal-forward/REVIEW.md) including the replacement header. No source or binary distribution.

Recorded offline invocation after fresh staging, build, CPU and preflight with private controls and confined caches.

```sh
p=Testing/TS-T325_clean-metal-fixture
export TS325_PIN=823a1ce90582b1435337e1a519161783f02626cc90156fe4ba31b7cb1171d572
python -B Testing/run.py "$p/controller325.py" offline --run offline-01
```
