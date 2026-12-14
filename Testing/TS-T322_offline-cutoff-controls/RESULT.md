# TS-T322 · Both compilation paths reproduced four false blends

December 14, 2026 Pacific. [Attribution protocol](PROTOCOL.md) at a462db1. Bounded synthetic inputs only. **Numerical FAIL.** The two non-half errors observed in TS-T317 also occur with the original shader. The lower bracketing control at sigma 0.75 exposed an additional error.

The standard tool search had failed. The installed Apple Metal 32023.922 and AIR-LLD 32023.922 tools were available by direct path on the mounted toolchain. The pinned MacOSX 27.2 SDK and original strict flags produced both libraries without installation. [Tool and artifact review](verify/build-review.json) · [CPU check](verify/cpu-review.json). File-level provenance, independent clean build and release gates remain separate.

All 33 CPU responses matched. Runtime-source [measurements](runtime-01-compact.json) and [independent check](verify/runtime-01-review.json) matched offline [measurements](offline-01-compact.json) and [independent check](verify/offline-01-review.json) on all eleven packet hashes, endpoints, traces and intermediate fields. The probe matched the unmodified endpoint. The lead also checked all original and probe records. Powered coverage was one binary32 step high in these eleven cases. Four products reached the inclusive 3b808081 cutoff when the reference required zero.

| Sigma word | Opacity word | Original runtime and offline | Half-power runtime |
|---|---|---|---|
| 3f000000 | 3bb5baae | False blend | Correct skip |
| 3effffff | 3bb5baae | False blend | False blend |
| 3f400000 | 3bd81d19 | False blend | False blend |
| 3f400000 | 3bd81d1a | False blend | False blend |

The original and probe passed 7/11 each. The half variant passed 8/11 on runtime. This does not bound error away from these inputs. Preserve the original cutoff and test one generic compensated power path.

Sealed commands in the existing triangle_splatting environment with confined caches

```sh
p=Testing/TS-T322_offline-cutoff-controls
export TS322_PIN=045b0b7d5b7bcb61784dfd2ce155eb8752026a058ee9ae5624da631c350ffcff
python -B Testing/run.py "$p/controller322.py" runtime --run runtime-01
python -B Testing/run.py "$p/controller322.py" offline --run offline-01
```

Summary SHA-256 runtime 3ccb49511dab1be2a26eed4954a039780d23f4b3d3155beaecaad41d0428ea47 and offline f29428b262a6e6504b3d2f86b149a3112af66ce6d137c89766759b876c45b073.
