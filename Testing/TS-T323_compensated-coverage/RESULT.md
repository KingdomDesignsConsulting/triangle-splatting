# TS-T323 · Compensated powered coverage passes the bounded controls

December 14, 2026 Pacific. [Protocol](PROTOCOL.md) at 2d04092. The [build record](build/BUILD.md) preserves the 48 initial CPU edge and tie misses, the offline compile failure and the subsequent corrections. The private implementation uses paired binary32 values, explicit residuals and generic dyadic tie handling. It preserves the original CPU admission, geometry, shader entry and final cutoff. Final CPU mirror passed 9,553 cases per seed, including shared deterministic controls. This is empirical evidence, not a proof of correctly rounded power over all inputs.

Both [runtime](runtime-01-compact.json) and [offline](offline-01-compact.json) Metal passed on M4. Each exercised 20 tests across 45 invocations with 13 expected errors, 25 canaries, forced unavailability and 53 additional tagged controls (42 distinct payloads). Every extra RGBA word and branch matched exactly, including the four previously incorrect blends. Primary maximum absolute difference was 5.960464477539063e-8. The lead checked identical retained primary statistics, canary records and raw extra results across modes. The [runtime review](verify/runtime-01-review.json) and [offline review](verify/offline-01-review.json) inspected receipts independently. The retained primary statistics alone cannot establish cross-mode bit identity for every pixel.

The corrected Blend.h has SHA-256 88050df6541d32a2a0651685d10cc9655076df693cce48e62d1f44a7db7fd460. The offline library has SHA-256 2b69f7c89913072e37eee6f75559fac365e1fc4a535cb23bdb90a20c9cb8230f. Keep sources and binaries private. Independent isolated rebuild, provenance, clean public checkout, representative scaling, resource limits and rollback remain separate. No production edits, final views or release.

Historical attempts from the physical checkout with confined caches and triangle_splatting Python

```sh
p=Testing/TS-T323_compensated-coverage
export TS323_PIN=9d092847906a1ed31c65fe70fcc66cab7f9ac3ca79b30ecc0cc85eb954f7276d
python -B Testing/run.py "$p/controller323.py" runtime --run runtime-01
python -B Testing/run.py "$p/controller323.py" offline --run offline-01
```

Summary SHA-256 runtime e2e5adfc43f0561165e61a1b89ba9c82dfe880b6813265a678f9cc1e3e5224dc and offline d5008c3748f4204a27ba8e60aa06ca793ee6ce3e30607241438d562601454b89.
