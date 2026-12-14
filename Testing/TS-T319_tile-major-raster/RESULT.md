# TS-T319 · Tile-major dispatch passed the private screen

December 14, 2026 Pacific on M4 at 26812f9. See [protocol](PROTOCOL.md), [host builds](build/BUILD.md), [build review](verify/build-review.json), [parity review](verify/parity-01-review.json), [paired measurements](timing-01/compact.json) and [independent arithmetic](verify/timing-01-review.json). The build began from 9adf194. The registered protocol and preflight were checked before GPU work. Host build warnings included Xcode filesystem events and cache location. No installations.

Only thread assignment and safety checks changed. All 2,464,294 CPU pixels across 104 shapes mapped once. All twelve workloads matched the original and rebuilt control byte for byte on every native output, edge slices, RGB, ordered lists and sampled traces. Camera cycling matched across all arms. Neither real workload size used fallback. The lead rechecked output hashes and all 960 sample calculations. Rebuilt control and candidate both used TS-T316 rectangle emission.

Paired times in ms are listed in execution block order. All median, spread, p95 regression and memory gates passed. Peak paired RSS increase was 671,744 bytes. Driver maxima were unchanged.

| Camera and size | Control median | Candidate median | Candidate p95 | Median reduction |
|---|---:|---:|---:|---:|
| DSCF5811_780x520 | 48.16 / 47.85 | 42.10 / 42.13 | 43.62 / 44.98 | 12.58% / 11.95% |
| DSCF5634_780x520 | 52.86 / 52.46 | 44.06 / 43.94 | 46.36 / 45.35 | 16.64% / 16.24% |
| DSCF5566_780x520 | 49.97 / 53.17 | 45.34 / 45.86 | 47.81 / 49.90 | 9.25% / 13.74% |
| DSCF5618_780x520 | 54.90 / 53.82 | 46.41 / 43.12 | 48.80 / 47.56 | 15.46% / 19.88% |
| DSCF5697_780x520 | 55.60 / 54.32 | 44.37 / 46.39 | 48.93 / 50.11 | 20.19% / 14.60% |
| DSCF5776_780x520 | 47.31 / 45.61 | 40.79 / 42.76 | 42.35 / 44.90 | 13.78% / 6.23% |
| DSCF5811_585x390 | 42.92 / 44.84 | 39.03 / 37.44 | 41.98 / 40.41 | 9.06% / 16.51% |
| DSCF5634_585x390 | 45.36 / 45.65 | 41.51 / 40.04 | 42.75 / 42.41 | 8.48% / 12.29% |
| DSCF5566_585x390 | 44.40 / 46.93 | 37.81 / 39.36 | 39.06 / 40.98 | 14.84% / 16.13% |
| DSCF5618_585x390 | 50.06 / 50.16 | 41.21 / 38.69 | 45.02 / 42.70 | 17.68% / 22.86% |
| DSCF5697_585x390 | 49.91 / 50.35 | 45.37 / 44.15 | 48.98 / 47.91 | 9.09% / 12.32% |
| DSCF5776_585x390 | 41.45 / 43.30 | 37.57 / 40.46 | 39.28 / 43.94 | 9.37% / 6.58% |

At 780×520 all twelve medians met 50 ms. DSCF5697 block two p95 was 50.108 ms and missed. At 585×390 every block met both. No sustained or application frame-rate claim. The within-run comparison controls the claim. Do not multiply gains across different sessions. Separate diagnostics showed reference-size native raster medians falling from 8.81–16.93 to 4.58–7.17 ms. Color setup at 8.84–9.97 ms warrants a separate study. Keep the combined private path for controlled research. Require independent rebuild, broader stability and clearance before promotion.

Historical commands used triangle_splatting Python and confined caches. Preserve both runs.

```sh
r=Testing/TS-T319_tile-major-raster/run_tile.py
python -B Testing/run.py "$r" parity --run parity-01
python -B Testing/run.py "$r" timing --run timing-01 --parity-run parity-01 --parity-sha256 5fa74f56b8d0723b1defec4c5549c354fd101959223d6cb6e6a4adb147975c28 --review-sha256 e0b23dc3099860664b9643953d56cd0d49a3726102b7cb9f4031e484caa88682
```

Runner SHA-256 2540a135f3142c19cac070e3685384d932301409e6dbb7faef4e5e6eb63609bb. Timing summary 586f6bb72eaced583e5b17605ede34439cc89f80fa69f890e38bebd5b0c0c57f.
