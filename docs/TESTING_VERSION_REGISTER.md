# Triangle Splatting Testing version register

**Architect-approved and assigned · December 7, 2026**

This register covers 353 experiment, run, and verification folders under Testing. It records each original and final project-relative path.

- **Version** is a permanent experiment ID. Future discoveries and experiments take the next unused ID, starting at `TS-T355`.
- **Current revision** records an explicit `v1`, `v2`, or similar suffix already present in the folder name. A dash means the folder has no such suffix.
- **Date** uses the run record when available, shown in America/Los_Angeles. Approximate dates come from named result files or matching logs. Undated rows require architect review. A folder's name can carry a campaign date while its recorded run occurred on another date.
- **Experiment** comes from the run name and the linked research reports. Run numbers, native build tags, and variant suffixes retain their existing meanings.

Of the 353 dated rows, 227 use run records or reports and 126 use file timestamps.

## Review sources

- [Testing guide](../Testing/README.md) and [experiment ledger](EXPERIMENT_LEDGER.md)
- [Refinement geometry investigation](reports/pruning_diagnostics/refinement_geometry_rasterization_investigation_2026-10-29.md) and [eight-camera attribution](reports/diagnostics/eight_camera_research_2026-11-16/REPORT.md)
- [Per-vertex appearance](reports/diagnostics/vertex_appearance_research/REPORT.md) and [native child rendering](reports/diagnostics/metal_native_child_sort_v1/REPORT.md)
- [Held-out baseline](reports/diagnostics/dec04_heldout/REPORT.md), [initial SIMD qualification](reports/Testing/dec07_simd_qualification_v1/completed/REPORT.md), and [fork and expanded SIMD handoff](reports/2026-12-07_FORK_AND_SIMD.md)

## Legacy Bonsai quality runs and baseline

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T001` | 2026-10-01 | Bonsai half-resolution first densify diagnostic | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-first-densify-diagnostic` | `Testing/triangle-local/Testing/QualityRuns/TS-T001_bonsai-halfres-first-densify-diagnostic` | Renamed | Approx. · matching profile log |
| `TS-T002` | 2026-10-01 | Bonsai half-resolution Metal 10000 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-10000` | `Testing/triangle-local/Testing/QualityRuns/TS-T002_bonsai-halfres-metal-10000` | Renamed | Approx. · cfg_args file date |
| `TS-T003` | 2026-10-01 | Bonsai half-resolution Metal 3000 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000` | `Testing/triangle-local/Testing/QualityRuns/TS-T003_bonsai-halfres-metal-3000` | Renamed | Approx. · cfg_args file date |
| `TS-T004` | 2026-10-01 | Bonsai half-resolution Metal 3000 no densify | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-no-densify` | `Testing/triangle-local/Testing/QualityRuns/TS-T004_bonsai-halfres-metal-3000-no-densify` | Renamed | Approx. · cfg_args file date |
| `TS-T005` | 2026-10-01 | Bonsai quarter-resolution Metal 3000 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-quarterres-metal-3000` | `Testing/triangle-local/Testing/QualityRuns/TS-T005_bonsai-quarterres-metal-3000` | Renamed | Approx. · cfg_args file date |
| `TS-T006` | 2026-10-01 | Bonsai quarter-resolution Metal 3000 evalfix | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-quarterres-metal-3000-evalfix` | `Testing/triangle-local/Testing/QualityRuns/TS-T006_bonsai-quarterres-metal-3000-evalfix` | Renamed | Approx. · cfg_args file date |
| `TS-T007` | 2026-10-02 | Bonsai half-resolution clone only scale 0p25 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-clone_only-scale-0p25` | `Testing/triangle-local/Testing/QualityRuns/TS-T007_bonsai-halfres-clone_only-scale-0p25` | Renamed | Approx. · cfg_args file date |
| `TS-T008` | 2026-10-02 | Bonsai half-resolution clone only scale 0p50 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-clone_only-scale-0p50` | `Testing/triangle-local/Testing/QualityRuns/TS-T008_bonsai-halfres-clone_only-scale-0p50` | Renamed | Approx. · cfg_args file date |
| `TS-T009` | 2026-10-02 | Bonsai half-resolution first densify clone only | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-first-densify-clone-only` | `Testing/triangle-local/Testing/QualityRuns/TS-T009_bonsai-halfres-first-densify-clone-only` | Renamed | Approx. · matching profile log |
| `TS-T010` | 2026-10-02 | Bonsai half-resolution first densify prune only | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-first-densify-prune-only` | `Testing/triangle-local/Testing/QualityRuns/TS-T010_bonsai-halfres-first-densify-prune-only` | Renamed | Approx. · matching profile log |
| `TS-T011` | 2026-10-02 | Bonsai half-resolution first densify split only | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-first-densify-split-only` | `Testing/triangle-local/Testing/QualityRuns/TS-T011_bonsai-halfres-first-densify-split-only` | Renamed | Approx. · matching profile log |
| `TS-T012` | 2026-10-02 | Bonsai half-resolution immediate post densify clone zero noise | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-immediate-post-densify-clone-zero-noise` | `Testing/triangle-local/Testing/QualityRuns/TS-T012_bonsai-halfres-immediate-post-densify-clone-zero-noise` | Renamed | Approx. · cfg_args file date |
| `TS-T013` | 2026-10-02 | Bonsai half-resolution immediate post densify clone only | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-immediate-post-densify-clone_only` | `Testing/triangle-local/Testing/QualityRuns/TS-T013_bonsai-halfres-immediate-post-densify-clone_only` | Renamed | Approx. · cfg_args file date |
| `TS-T014` | 2026-10-02 | Bonsai half-resolution immediate post densify mixed | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-immediate-post-densify-mixed` | `Testing/triangle-local/Testing/QualityRuns/TS-T014_bonsai-halfres-immediate-post-densify-mixed` | Renamed | Approx. · matching profile log |
| `TS-T015` | 2026-10-02 | Bonsai half-resolution immediate post densify split coincident | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-immediate-post-densify-split-coincident` | `Testing/triangle-local/Testing/QualityRuns/TS-T015_bonsai-halfres-immediate-post-densify-split-coincident` | Renamed | Approx. · cfg_args file date |
| `TS-T016` | 2026-10-02 | Bonsai half-resolution immediate post densify split only | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-immediate-post-densify-split_only` | `Testing/triangle-local/Testing/QualityRuns/TS-T016_bonsai-halfres-immediate-post-densify-split_only` | Renamed | Approx. · cfg_args file date |
| `TS-T017` | 2026-10-02 | Bonsai half-resolution Metal 3000 conservative densify | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-conservative-densify` | `Testing/triangle-local/Testing/QualityRuns/TS-T017_bonsai-halfres-metal-3000-conservative-densify` | Renamed | Approx. · matching profile log |
| `TS-T018` | 2026-10-02 | Bonsai half-resolution mixed clone0p25 split0p10 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-mixed-clone0p25-split0p10` | `Testing/triangle-local/Testing/QualityRuns/TS-T018_bonsai-halfres-mixed-clone0p25-split0p10` | Renamed | Approx. · cfg_args file date |
| `TS-T019` | 2026-10-02 | Bonsai half-resolution split only scale 0p10 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-split_only-scale-0p10` | `Testing/triangle-local/Testing/QualityRuns/TS-T019_bonsai-halfres-split_only-scale-0p10` | Renamed | Approx. · cfg_args file date |
| `TS-T020` | 2026-10-02 | Bonsai half-resolution split only scale 0p25 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-split_only-scale-0p25` | `Testing/triangle-local/Testing/QualityRuns/TS-T020_bonsai-halfres-split_only-scale-0p25` | Renamed | Approx. · cfg_args file date |
| `TS-T021` | 2026-10-02 | Bonsai half-resolution split only scale 0p50 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-split_only-scale-0p50` | `Testing/triangle-local/Testing/QualityRuns/TS-T021_bonsai-halfres-split_only-scale-0p50` | Renamed | Approx. · cfg_args file date |
| `TS-T022` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 1000 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-1000` | `Testing/triangle-local/Testing/QualityRuns/TS-T022_bonsai-halfres-metal-3000-single-densify-1000` | Renamed | Approx. · matching profile log |
| `TS-T023` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 1250 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-1250` | `Testing/triangle-local/Testing/QualityRuns/TS-T023_bonsai-halfres-metal-3000-single-densify-1250` | Renamed | Approx. · matching profile log |
| `TS-T024` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 1250 corrected | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-1250-corrected` | `Testing/triangle-local/Testing/QualityRuns/TS-T024_bonsai-halfres-metal-3000-single-densify-1250-corrected` | Renamed | Approx. · matching profile log |
| `TS-T025` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 1500 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-1500` | `Testing/triangle-local/Testing/QualityRuns/TS-T025_bonsai-halfres-metal-3000-single-densify-1500` | Renamed | Approx. · matching profile log |
| `TS-T026` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 1750 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-1750` | `Testing/triangle-local/Testing/QualityRuns/TS-T026_bonsai-halfres-metal-3000-single-densify-1750` | Renamed | Approx. · matching profile log |
| `TS-T027` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 2000 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-2000` | `Testing/triangle-local/Testing/QualityRuns/TS-T027_bonsai-halfres-metal-3000-single-densify-2000` | Renamed | Approx. · matching profile log |
| `TS-T028` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 2250 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-2250` | `Testing/triangle-local/Testing/QualityRuns/TS-T028_bonsai-halfres-metal-3000-single-densify-2250` | Renamed | Approx. · matching profile log |
| `TS-T029` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 2500 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-2500` | `Testing/triangle-local/Testing/QualityRuns/TS-T029_bonsai-halfres-metal-3000-single-densify-2500` | Renamed | Approx. · matching profile log |
| `TS-T030` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 750 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-750` | `Testing/triangle-local/Testing/QualityRuns/TS-T030_bonsai-halfres-metal-3000-single-densify-750` | Renamed | Approx. · matching profile log |
| `TS-T031` | 2026-10-03 | Bonsai half-resolution Metal 3000 single densify 875 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-875` | `Testing/triangle-local/Testing/QualityRuns/TS-T031_bonsai-halfres-metal-3000-single-densify-875` | Renamed | Approx. · matching profile log |
| `TS-T032` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 150pct displacement | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-150pct-displacement` | `Testing/triangle-local/Testing/QualityRuns/TS-T032_bonsai-halfres-3000-single-densify-1000-150pct-displacement` | Renamed | Approx. · matching profile log |
| `TS-T033` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 150pct displacement complete | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-150pct-displacement-complete` | `Testing/triangle-local/Testing/QualityRuns/TS-T033_bonsai-halfres-3000-single-densify-1000-150pct-displacement-complete` | Renamed | Approx. · matching profile log |
| `TS-T034` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 add shape 1p15 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-add-shape-1p15` | `Testing/triangle-local/Testing/QualityRuns/TS-T034_bonsai-halfres-3000-single-densify-1000-add-shape-1p15` | Renamed | Approx. · matching profile log |
| `TS-T035` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 add shape 1p15 defaults | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-add-shape-1p15-defaults` | `Testing/triangle-local/Testing/QualityRuns/TS-T035_bonsai-halfres-3000-single-densify-1000-add-shape-1p15-defaults` | Renamed | Approx. · matching profile log |
| `TS-T036` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 add shape 1p15 MPS | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-add-shape-1p15-mps` | `Testing/triangle-local/Testing/QualityRuns/TS-T036_bonsai-halfres-3000-single-densify-1000-add-shape-1p15-mps` | Renamed | Approx. · matching profile log |
| `TS-T037` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 add shape 1p45 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-add-shape-1p45` | `Testing/triangle-local/Testing/QualityRuns/TS-T037_bonsai-halfres-3000-single-densify-1000-add-shape-1p45` | Renamed | Approx. · matching profile log |
| `TS-T038` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 clone only | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-clone-only` | `Testing/triangle-local/Testing/QualityRuns/TS-T038_bonsai-halfres-3000-single-densify-1000-clone-only` | Renamed | Approx. · matching profile log |
| `TS-T039` | 2026-10-04 | Bonsai half-resolution 3000 single densify 1000 half displacement | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-3000-single-densify-1000-half-displacement` | `Testing/triangle-local/Testing/QualityRuns/TS-T039_bonsai-halfres-3000-single-densify-1000-half-displacement` | Renamed | Approx. · matching profile log |
| `TS-T040` | 2026-10-04 | Bonsai half-resolution Metal 3000 single densify 1000 replicate | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-single-densify-1000-replicate` | `Testing/triangle-local/Testing/QualityRuns/TS-T040_bonsai-halfres-metal-3000-single-densify-1000-replicate` | Renamed | Approx. · matching profile log |
| `TS-T041` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 145 displacement150pct | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape145-displacement150pct` | `Testing/triangle-local/Testing/QualityRuns/TS-T041_bonsai-halfres-metal-3000-densify1000-addshape145-displacement150pct` | Renamed | Approx. · matching profile log |
| `TS-T042` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 160 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape160` | `Testing/triangle-local/Testing/QualityRuns/TS-T042_bonsai-halfres-metal-3000-densify1000-addshape160` | Renamed | Approx. · matching profile log |
| `TS-T043` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 175 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape175` | `Testing/triangle-local/Testing/QualityRuns/TS-T043_bonsai-halfres-metal-3000-densify1000-addshape175` | Renamed | Approx. · matching profile log |
| `TS-T044` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 190 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape190` | `Testing/triangle-local/Testing/QualityRuns/TS-T044_bonsai-halfres-metal-3000-densify1000-addshape190` | Renamed | Approx. · matching profile log |
| `TS-T045` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 1975 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape1975` | `Testing/triangle-local/Testing/QualityRuns/TS-T045_bonsai-halfres-metal-3000-densify1000-addshape1975` | Renamed | Approx. · matching profile log |
| `TS-T046` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 205 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205` | `Testing/triangle-local/Testing/QualityRuns/TS-T046_bonsai-halfres-metal-3000-densify1000-addshape205` | Renamed | Approx. · matching profile log |
| `TS-T047` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 205 replicate | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-replicate` | `Testing/triangle-local/Testing/QualityRuns/TS-T047_bonsai-halfres-metal-3000-densify1000-addshape205-replicate` | Renamed | Approx. · matching profile log |
| `TS-T048` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 2125 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape2125` | `Testing/triangle-local/Testing/QualityRuns/TS-T048_bonsai-halfres-metal-3000-densify1000-addshape2125` | Renamed | Approx. · matching profile log |
| `TS-T049` | 2026-10-05 | Bonsai half-resolution Metal 3000 densify 1000 addshape 220 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape220` | `Testing/triangle-local/Testing/QualityRuns/TS-T049_bonsai-halfres-metal-3000-densify1000-addshape220` | Renamed | Approx. · matching profile log |
| `TS-T050` | 2026-10-06 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag1 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea1` | `Testing/triangle-local/Testing/QualityRuns/TS-T050_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea1` | Renamed | Approx. · matching profile log |
| `TS-T051` | 2026-10-06 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag3 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea3` | `Testing/triangle-local/Testing/QualityRuns/TS-T051_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea3` | Renamed | Approx. · matching profile log |
| `TS-T052` | 2026-10-06 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag3 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea3-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T052_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea3-postprune` | Renamed | Approx. · matching profile log |
| `TS-T053` | 2026-10-06 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag3 recovery validation | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea3-recovery-validation` | `Testing/triangle-local/Testing/QualityRuns/TS-T053_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea3-recovery-validation` | Renamed | Approx. · matching profile log |
| `TS-T054` | 2026-10-06 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag4 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea4-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T054_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea4-postprune` | Renamed | Approx. · matching profile log |
| `TS-T055` | 2026-10-07 | Bonsai half-resolution Metal 2050 densify 1000 addshape 205 finalarea 108 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-2050-densify1000-addshape205-finalarea108` | `Testing/triangle-local/Testing/QualityRuns/TS-T055_bonsai-halfres-metal-2050-densify1000-addshape205-finalarea108` | Renamed | Approx. · matching profile log |
| `TS-T056` | 2026-10-07 | Bonsai half-resolution Metal 2050 densify 1000 addshape 205 finalarea 114 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-2050-densify1000-addshape205-finalarea114` | `Testing/triangle-local/Testing/QualityRuns/TS-T056_bonsai-halfres-metal-2050-densify1000-addshape205-finalarea114` | Renamed | Approx. · matching profile log |
| `TS-T057` | 2026-10-07 | Bonsai half-resolution Metal 2050 densify 1000 addshape 205 finalarea 120 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-2050-densify1000-addshape205-finalarea120` | `Testing/triangle-local/Testing/QualityRuns/TS-T057_bonsai-halfres-metal-2050-densify1000-addshape205-finalarea120` | Renamed | Approx. · matching profile log |
| `TS-T058` | 2026-10-07 | Bonsai half-resolution Metal 2050 densify 1000 addshape 205 finalarea 144 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-2050-densify1000-addshape205-finalarea144` | `Testing/triangle-local/Testing/QualityRuns/TS-T058_bonsai-halfres-metal-2050-densify1000-addshape205-finalarea144` | Renamed | Approx. · matching profile log |
| `TS-T059` | 2026-10-07 | Bonsai half-resolution Metal 2050 densify 1000 addshape 205 finalarea 384 | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-2050-densify1000-addshape205-finalarea384` | `Testing/triangle-local/Testing/QualityRuns/TS-T059_bonsai-halfres-metal-2050-densify1000-addshape205-finalarea384` | Renamed | Approx. · matching profile log |
| `TS-T060` | 2026-10-07 | Bonsai half-resolution Metal 3000 densify 1000 addshape 205 finalarea 100 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea100-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T060_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea100-postprune` | Renamed | Approx. · matching profile log |
| `TS-T061` | 2026-10-07 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag12 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea12-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T061_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea12-postprune` | Renamed | Approx. · matching profile log |
| `TS-T062` | 2026-10-07 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag6 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea6-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T062_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea6-postprune` | Renamed | Approx. · matching profile log |
| `TS-T063` | 2026-10-07 | Bonsai half-resolution Metal 3000 densify 1000 addshape 205 finalarea 768 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea768-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T063_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea768-postprune` | Renamed | Approx. · matching profile log |
| `TS-T064` | 2026-10-07 | Bonsai half-resolution Metal 3000 densify 1000 add-shape tag 205 final-area tag96 postprune | — | `Testing/triangle-local/Testing/QualityRuns/bonsai-halfres-metal-3000-densify1000-addshape205-finalarea96-postprune` | `Testing/triangle-local/Testing/QualityRuns/TS-T064_bonsai-halfres-metal-3000-densify1000-addshape205-finalarea96-postprune` | Renamed | Approx. · matching profile log |
| `TS-T065` | 2026-10-07 | Legacy Bonsai baseline output (run 9a168a98-9) | — | `Testing/triangle-local/output/9a168a98-9` | `Testing/triangle-local/output/TS-T065_9a168a98-9` | Renamed | Approx. · cfg_args file date |

## Legacy Metal, normal, and SSIM profiling runs

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T066` | 2026-09-30 | Triangle normal backward detail 2 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-backward-detail-2` | `Testing/triangle-local/Testing/Resources/TS-T066_triangle-normal-backward-detail-2` | Renamed | Approx. · cfg_args file date |
| `TS-T067` | 2026-09-30 | Triangle normal custom 100 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-custom-100` | `Testing/triangle-local/Testing/Resources/TS-T067_triangle-normal-custom-100` | Renamed | Approx. · cfg_args file date |
| `TS-T068` | 2026-09-30 | Triangle normal custom 1000 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-custom-1000` | `Testing/triangle-local/Testing/Resources/TS-T068_triangle-normal-custom-1000` | Renamed | Approx. · cfg_args file date |
| `TS-T069` | 2026-09-30 | Triangle normal Metal 100 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-metal-100` | `Testing/triangle-local/Testing/Resources/TS-T069_triangle-normal-metal-100` | Renamed | Approx. · cfg_args file date |
| `TS-T070` | 2026-09-30 | Triangle normal Metal profile 2 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-metal-profile-2` | `Testing/triangle-local/Testing/Resources/TS-T070_triangle-normal-metal-profile-2` | Renamed | Approx. · cfg_args file date |
| `TS-T071` | 2026-09-30 | Triangle normal profile 2 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-profile-2` | `Testing/triangle-local/Testing/Resources/TS-T071_triangle-normal-profile-2` | Renamed | Approx. · cfg_args file date |
| `TS-T072` | 2026-09-30 | Triangle normal split profile 2 | — | `Testing/triangle-local/Testing/Resources/triangle-normal-split-profile-2` | `Testing/triangle-local/Testing/Resources/TS-T072_triangle-normal-split-profile-2` | Renamed | Approx. · cfg_args file date |
| `TS-T073` | 2026-09-30 | Triangle post normal profile 2 | — | `Testing/triangle-local/Testing/Resources/triangle-post-normal-profile-2` | `Testing/triangle-local/Testing/Resources/TS-T073_triangle-post-normal-profile-2` | Renamed | Approx. · cfg_args file date |
| `TS-T074` | 2026-09-30 | Triangle SSIM custom 100 | — | `Testing/triangle-local/Testing/Resources/triangle-ssim-custom-100` | `Testing/triangle-local/Testing/Resources/TS-T074_triangle-ssim-custom-100` | Renamed | Approx. · cfg_args file date |
| `TS-T075` | 2026-09-30 | Triangle SSIM custom 1000 | — | `Testing/triangle-local/Testing/Resources/triangle-ssim-custom-1000` | `Testing/triangle-local/Testing/Resources/TS-T075_triangle-ssim-custom-1000` | Renamed | Approx. · cfg_args file date |
| `TS-T076` | 2026-10-01 | Triangle normal Metal 100 fenced | — | `Testing/triangle-local/Testing/Resources/triangle-normal-metal-100-fenced` | `Testing/triangle-local/Testing/Resources/TS-T076_triangle-normal-metal-100-fenced` | Renamed | Approx. · cfg_args file date |
| `TS-T077` | 2026-10-01 | Triangle normal Metal 100 no post sync | — | `Testing/triangle-local/Testing/Resources/triangle-normal-metal-100-no-post-sync` | `Testing/triangle-local/Testing/Resources/TS-T077_triangle-normal-metal-100-no-post-sync` | Renamed | Approx. · cfg_args file date |
| `TS-T078` | 2026-10-01 | Triangle normal Metal 1000 fenced | — | `Testing/triangle-local/Testing/Resources/triangle-normal-metal-1000-fenced` | `Testing/triangle-local/Testing/Resources/TS-T078_triangle-normal-metal-1000-fenced` | Renamed | Approx. · cfg_args file date |
| `TS-T079` | 2026-10-01 | Triangle normal Metal 1000 no post sync | — | `Testing/triangle-local/Testing/Resources/triangle-normal-metal-1000-no-post-sync` | `Testing/triangle-local/Testing/Resources/TS-T079_triangle-normal-metal-1000-no-post-sync` | Renamed | Approx. · cfg_args file date |

## Refinement, pruning, and checkpoint genealogy

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T080` | 2026-10-18 | Genealogy audit | — | `Testing/ResearchRuns/genealogy_audit` | `Testing/ResearchRuns/TS-T080_genealogy_audit` | Renamed | Approx. · inventory.json file date |
| `TS-T081` | 2026-10-19 | Refinement lab and fixed validation split | — | `Testing/ResearchRuns/refinement_lab` | `Testing/ResearchRuns/TS-T081_refinement_lab` | Renamed | Approx. · summary.json file date |
| `TS-T082` | 2026-10-19 | Target visual quality comparison | — | `Testing/ResearchRuns/target_visual_quality_comparison` | `Testing/ResearchRuns/TS-T082_target_visual_quality_comparison` | Renamed | Approx. · quality_comparison.json file date |
| `TS-T083` | 2026-10-21 | 2,000-step annealed refinement | — | `Testing/ResearchRuns/refinement_annealed_2000` | `Testing/ResearchRuns/TS-T083_refinement_annealed_2000` | Renamed | Approx. · summary.json file date |
| `TS-T084` | 2026-10-22 | 2,000-step annealed refinement with late LR | — | `Testing/ResearchRuns/refinement_annealed_late_lr_2000` | `Testing/ResearchRuns/TS-T084_refinement_annealed_late_lr_2000` | Renamed | Approx. · summary.json file date |
| `TS-T085` | 2026-10-22 | Annealed residual arm of the late LR experiment | — | `Testing/ResearchRuns/refinement_annealed_late_lr_2000/annealed_residual` | `Testing/ResearchRuns/TS-T084_refinement_annealed_late_lr_2000/TS-T085_annealed_residual` | Renamed | Recorded in manifest.json |
| `TS-T086` | 2026-10-23 | Refinement detail diagnostics | — | `Testing/ResearchRuns/refinement_detail_diagnostics` | `Testing/ResearchRuns/TS-T086_refinement_detail_diagnostics` | Renamed | Approx. · summary.json file date |
| `TS-T087` | 2026-10-23 | Refinement late LR sweep | — | `Testing/ResearchRuns/refinement_late_lr_sweep` | `Testing/ResearchRuns/TS-T087_refinement_late_lr_sweep` | Renamed | Approx. · summary.json file date |
| `TS-T088` | 2026-10-23 | Late learning-rate sweep, 0.10 arm | — | `Testing/ResearchRuns/refinement_late_lr_sweep/late_lr_0.10` | `Testing/ResearchRuns/TS-T087_refinement_late_lr_sweep/TS-T088_late_lr_0.10` | Renamed | Approx. · annealed_residual/manifest.json file date |
| `TS-T089` | 2026-10-23 | Late learning-rate sweep, 0.50 arm | — | `Testing/ResearchRuns/refinement_late_lr_sweep/late_lr_0.50` | `Testing/ResearchRuns/TS-T087_refinement_late_lr_sweep/TS-T089_late_lr_0.50` | Renamed | Approx. · annealed_residual/manifest.json file date |
| `TS-T090` | 2026-10-23 | Refinement three checkpoint comparison | — | `Testing/ResearchRuns/refinement_three_checkpoint_comparison` | `Testing/ResearchRuns/TS-T090_refinement_three_checkpoint_comparison` | Renamed | Approx. · per_camera.csv file date |
| `TS-T091` | 2026-10-24 | Refinement placement diagnostic | v1 | `Testing/ResearchRuns/refinement_placement_diagnostic_v1` | `Testing/ResearchRuns/TS-T091_refinement_placement_diagnostic_v1` | Renamed | Approx. · summary.json file date |
| `TS-T092` | 2026-10-24 | Refinement supersampling 2x | v1 | `Testing/ResearchRuns/refinement_supersampling_2x_v1` | `Testing/ResearchRuns/TS-T092_refinement_supersampling_2x_v1` | Renamed | Approx. · summary.json file date |
| `TS-T093` | 2026-10-25 | Refinement capacity detail | v2 | `Testing/ResearchRuns/refinement_capacity_detail_v2` | `Testing/ResearchRuns/TS-T093_refinement_capacity_detail_v2` | Renamed | Recorded in summary.json |
| `TS-T094` | 2026-10-26 | Refinement alignment frequency | v1 | `Testing/ResearchRuns/refinement_alignment_frequency_v1` | `Testing/ResearchRuns/TS-T094_refinement_alignment_frequency_v1` | Renamed | Recorded in summary.json |
| `TS-T095` | 2026-10-26 | Refinement frequency probe | v1 | `Testing/ResearchRuns/refinement_frequency_probe_v1` | `Testing/ResearchRuns/TS-T095_refinement_frequency_probe_v1` | Renamed | Recorded in summary.json |
| `TS-T096` | 2026-10-26 | Refinement local alignment | v1 | `Testing/ResearchRuns/refinement_local_alignment_v1` | `Testing/ResearchRuns/TS-T096_refinement_local_alignment_v1` | Renamed | Recorded in summary.json |
| `TS-T097` | 2026-10-26 | Refinement opacity sigma | v1 | `Testing/ResearchRuns/refinement_opacity_sigma_v1` | `Testing/ResearchRuns/TS-T097_refinement_opacity_sigma_v1` | Renamed | Recorded in summary.json |
| `TS-T098` | 2026-10-26 | Refinement SH degree detail | v1 | `Testing/ResearchRuns/refinement_sh_degree_detail_v1` | `Testing/ResearchRuns/TS-T098_refinement_sh_degree_detail_v1` | Renamed | Recorded in summary.json |
| `TS-T099` | 2026-10-26 | Refinement spatial opacity | v1 | `Testing/ResearchRuns/refinement_spatial_opacity_v1` | `Testing/ResearchRuns/TS-T099_refinement_spatial_opacity_v1` | Renamed | Recorded in summary.json |
| `TS-T100` | 2026-10-27 | Refinement alpha bin paired audit | v1 | `Testing/ResearchRuns/refinement_alpha_bin_paired_audit_v1` | `Testing/ResearchRuns/TS-T100_refinement_alpha_bin_paired_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T101` | 2026-10-27 | Refinement alpha coverage | v1 | `Testing/ResearchRuns/refinement_alpha_coverage_v1` | `Testing/ResearchRuns/TS-T101_refinement_alpha_coverage_v1` | Renamed | Approx. · matching runtime log |
| `TS-T102` | 2026-10-27 | Refinement alpha coverage | v2 | `Testing/ResearchRuns/refinement_alpha_coverage_v2` | `Testing/ResearchRuns/TS-T102_refinement_alpha_coverage_v2` | Renamed | Recorded in summary.json |
| `TS-T103` | 2026-10-27 | Refinement alpha edge mechanism | v1 | `Testing/ResearchRuns/refinement_alpha_edge_mechanism_v1` | `Testing/ResearchRuns/TS-T103_refinement_alpha_edge_mechanism_v1` | Renamed | Recorded in summary.json |
| `TS-T104` | 2026-10-27 | Refinement alpha gradient matched | v1 | `Testing/ResearchRuns/refinement_alpha_gradient_matched_v1` | `Testing/ResearchRuns/TS-T104_refinement_alpha_gradient_matched_v1` | Renamed | Approx. · matching runtime log |
| `TS-T105` | 2026-10-27 | Refinement edge localization | v1 | `Testing/ResearchRuns/refinement_edge_localization_v1` | `Testing/ResearchRuns/TS-T105_refinement_edge_localization_v1` | Renamed | Recorded in summary.json |
| `TS-T106` | 2026-10-27 | Refinement edge multiscale attenuation | v1 | `Testing/ResearchRuns/refinement_edge_multiscale_attenuation_v1` | `Testing/ResearchRuns/TS-T106_refinement_edge_multiscale_attenuation_v1` | Renamed | Recorded in summary.json |
| `TS-T107` | 2026-10-27 | Refinement edge pr operating point | v1 | `Testing/ResearchRuns/refinement_edge_pr_operating_point_v1` | `Testing/ResearchRuns/TS-T107_refinement_edge_pr_operating_point_v1` | Renamed | Recorded in summary.json |
| `TS-T108` | 2026-10-27 | Refinement edge threshold sweep | v1 | `Testing/ResearchRuns/refinement_edge_threshold_sweep_v1` | `Testing/ResearchRuns/TS-T108_refinement_edge_threshold_sweep_v1` | Renamed | Recorded in summary.json |
| `TS-T109` | 2026-10-27 | Refinement edge tolerance paired | v1 | `Testing/ResearchRuns/refinement_edge_tolerance_paired_v1` | `Testing/ResearchRuns/TS-T109_refinement_edge_tolerance_paired_v1` | Renamed | Recorded in summary.json |
| `TS-T110` | 2026-10-27 | Refinement highopacity causal | v1 | `Testing/ResearchRuns/refinement_highopacity_causal_v1` | `Testing/ResearchRuns/TS-T110_refinement_highopacity_causal_v1` | Renamed | Recorded in summary.json |
| `TS-T111` | 2026-10-27 | Refinement highopacity paired audit | v1 | `Testing/ResearchRuns/refinement_highopacity_paired_audit_v1` | `Testing/ResearchRuns/TS-T111_refinement_highopacity_paired_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T112` | 2026-10-27 | Refinement spatial opacity 29 | v1 | `Testing/ResearchRuns/refinement_spatial_opacity_29_v1` | `Testing/ResearchRuns/TS-T112_refinement_spatial_opacity_29_v1` | Renamed | Recorded in summary.json |
| `TS-T113` | 2026-10-27 | Refinement spatial opacity camera predictors | v1 | `Testing/ResearchRuns/refinement_spatial_opacity_camera_predictors_v1` | `Testing/ResearchRuns/TS-T113_refinement_spatial_opacity_camera_predictors_v1` | Renamed | Recorded in summary.json |
| `TS-T114` | 2026-10-27 | Refinement spatial opacity paired audit | v1 | `Testing/ResearchRuns/refinement_spatial_opacity_paired_audit_v1` | `Testing/ResearchRuns/TS-T114_refinement_spatial_opacity_paired_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T115` | 2026-10-28 | Refinement edge gain fit | v1 | `Testing/ResearchRuns/refinement_edge_gain_fit_v1` | `Testing/ResearchRuns/TS-T115_refinement_edge_gain_fit_v1` | Renamed | Recorded in summary.json |
| `TS-T116` | 2026-10-28 | Refinement edge shift gain | v1 | `Testing/ResearchRuns/refinement_edge_shift_gain_v1` | `Testing/ResearchRuns/TS-T116_refinement_edge_shift_gain_v1` | Renamed | Recorded in summary.json |
| `TS-T117` | 2026-10-28 | Refinement geometry renderer inventory | v2 | `Testing/ResearchRuns/refinement_geometry_renderer_inventory_v2` | `Testing/ResearchRuns/TS-T117_refinement_geometry_renderer_inventory_v2` | Renamed | Recorded in summary.json |
| `TS-T118` | 2026-10-28 | Refinement local subpixel spatial | v1 | `Testing/ResearchRuns/refinement_local_subpixel_spatial_v1` | `Testing/ResearchRuns/TS-T118_refinement_local_subpixel_spatial_v1` | Renamed | Recorded in summary.json |
| `TS-T119` | 2026-10-28 | Refinement local subpixel transfer audit | v1 | `Testing/ResearchRuns/refinement_local_subpixel_transfer_audit_v1` | `Testing/ResearchRuns/TS-T119_refinement_local_subpixel_transfer_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T120` | 2026-10-28 | Refinement local subpixel | v1 | `Testing/ResearchRuns/refinement_local_subpixel_v1` | `Testing/ResearchRuns/TS-T120_refinement_local_subpixel_v1` | Renamed | Approx. · matching runtime log |
| `TS-T121` | 2026-10-28 | Refinement local subpixel | v2 | `Testing/ResearchRuns/refinement_local_subpixel_v2` | `Testing/ResearchRuns/TS-T121_refinement_local_subpixel_v2` | Renamed | Recorded in summary.json |
| `TS-T122` | 2026-10-28 | Refinement projected footprint census | v1 | `Testing/ResearchRuns/refinement_projected_footprint_census_v1` | `Testing/ResearchRuns/TS-T122_refinement_projected_footprint_census_v1` | Renamed | Recorded in summary.json |
| `TS-T123` | 2026-10-29 | Refinement area group control audit | v1 | `Testing/ResearchRuns/refinement_area_group_control_audit_v1` | `Testing/ResearchRuns/TS-T123_refinement_area_group_control_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T124` | 2026-10-29 | Refinement area group control audit | v2 | `Testing/ResearchRuns/refinement_area_group_control_audit_v2` | `Testing/ResearchRuns/TS-T124_refinement_area_group_control_audit_v2` | Renamed | Recorded in summary.json |
| `TS-T125` | 2026-10-29 | Refinement area influence camera audit | v1 | `Testing/ResearchRuns/refinement_area_influence_camera_audit_v1` | `Testing/ResearchRuns/TS-T125_refinement_area_influence_camera_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T126` | 2026-10-29 | Refinement area strata ablation | v1 | `Testing/ResearchRuns/refinement_area_strata_ablation_v1` | `Testing/ResearchRuns/TS-T126_refinement_area_strata_ablation_v1` | Renamed | Recorded in summary.json |
| `TS-T127` | 2026-10-29 | Refinement large footprint audit | v1 | `Testing/ResearchRuns/refinement_large_footprint_audit_v1` | `Testing/ResearchRuns/TS-T127_refinement_large_footprint_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T128` | 2026-10-29 | Refinement large triangle opacity ablation | v2 | `Testing/ResearchRuns/refinement_large_triangle_opacity_ablation_v2` | `Testing/ResearchRuns/TS-T128_refinement_large_triangle_opacity_ablation_v2` | Renamed | Recorded in summary.json |
| `TS-T129` | 2026-10-29 | Refinement large triangle random replicates | v1 | `Testing/ResearchRuns/refinement_large_triangle_random_replicates_v1` | `Testing/ResearchRuns/TS-T129_refinement_large_triangle_random_replicates_v1` | Renamed | Recorded in summary.json |
| `TS-T130` | 2026-10-29 | Refinement pixel attribution source audit | v1 | `Testing/ResearchRuns/refinement_pixel_attribution_source_audit_v1` | `Testing/ResearchRuns/TS-T130_refinement_pixel_attribution_source_audit_v1` | Renamed | Recorded in summary.json |

## Metal per-pixel contributor attribution

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T131` | 2026-10-29 | Real pilot | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/real_pilot_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T131_real_pilot_v1` | Renamed | Recorded in manifest.json |
| `TS-T132` | 2026-10-29 | Synthetic | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/synthetic_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T132_synthetic_v1` | Renamed | Recorded in manifest.json |
| `TS-T133` | 2026-10-29 | Synthetic | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/synthetic_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T133_synthetic_v2` | Renamed | Recorded in manifest.json |
| `TS-T134` | 2026-10-29 | Synthetic | v3 | `Testing/ResearchRuns/metal_contributor_trace_v1/synthetic_v3` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T134_synthetic_v3` | Renamed | Recorded in manifest.json |
| `TS-T135` | 2026-11-10 | Concentration sensitivity | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/concentration_sensitivity_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T135_concentration_sensitivity_v1` | Renamed | Recorded in summary.json |
| `TS-T136` | 2026-11-10 | Depth audit | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/depth_audit_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T136_depth_audit_v2` | Renamed | Recorded in summary.json |
| `TS-T137` | 2026-11-10 | Matched depth audit | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/matched_depth_audit_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T137_matched_depth_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T138` | 2026-11-10 | Real pilot | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/real_pilot_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T138_real_pilot_v2` | Renamed | Recorded in manifest.json |
| `TS-T139` | 2026-11-14 | Spatial separation audit | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/spatial_separation_audit_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T139_spatial_separation_audit_v1` | Renamed | Recorded in summary.json |
| `TS-T140` | 2026-11-16 | 29-camera context | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T140_context29_v1` | Renamed | Recorded in manifest.json |
| `TS-T141` | 2026-11-16 | Eight camera analysis | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_analysis_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T141_eight_camera_analysis_v1` | Renamed | Recorded in summary.json |
| `TS-T142` | 2026-11-16 | Eight camera assignment | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_assignment_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T142_eight_camera_assignment_v1` | Renamed | Approx. · summary.json file date |
| `TS-T143` | 2026-11-16 | Eight camera calipers | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_calipers_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T143_eight_camera_calipers_v1` | Renamed | Recorded in summary.json |
| `TS-T144` | 2026-11-16 | Eight camera decomposition | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_decomposition_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T144_eight_camera_decomposition_v1` | Renamed | Recorded in summary.json |
| `TS-T145` | 2026-11-16 | Eight camera geometry | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_geometry_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T145_eight_camera_geometry_v1` | Renamed | Approx. · per_pixel.csv file date |
| `TS-T146` | 2026-11-16 | Eight camera geometry | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_geometry_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T146_eight_camera_geometry_v2` | Renamed | Recorded in summary.json |
| `TS-T147` | 2026-11-16 | Eight camera overlap | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_overlap_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T147_eight_camera_overlap_v1` | Renamed | Recorded in summary.json |
| `TS-T148` | 2026-11-16 | Eight camera spatial | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_spatial_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T148_eight_camera_spatial_v1` | Renamed | Recorded in summary.json |
| `TS-T149` | 2026-11-16 | Eight camera visual | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/eight_camera_visual_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T149_eight_camera_visual_v1` | Renamed | Recorded in manifest.json |
| `TS-T150` | 2026-11-16 | Real replication eight-camera | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/real_replication_8cam_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T150_real_replication_8cam_v2` | Renamed | Recorded in manifest.json |
| `TS-T151` | 2026-11-20 | 29-camera context band decomposition | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_band_decomposition_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T151_context29_band_decomposition_v1` | Renamed | Recorded in summary.json |
| `TS-T152` | 2026-11-20 | 29-camera context cross camera prediction | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_cross_camera_prediction_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T152_context29_cross_camera_prediction_v1` | Renamed | Recorded in summary.json |
| `TS-T153` | 2026-11-20 | 29-camera context edge multiscale | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_edge_multiscale_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T153_context29_edge_multiscale_v1` | Renamed | Recorded in summary.json |
| `TS-T154` | 2026-11-20 | 29-camera context edge vector | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_edge_vector_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T154_context29_edge_vector_v2` | Renamed | Recorded in summary.json |
| `TS-T155` | 2026-11-20 | 29-camera context gaussian edge | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_gaussian_edge_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T155_context29_gaussian_edge_v1` | Renamed | Recorded in summary.json |
| `TS-T156` | 2026-11-20 | 29-camera context gradient bands | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_gradient_bands_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T156_context29_gradient_bands_v1` | Renamed | Recorded in summary.json |
| `TS-T157` | 2026-11-20 | 29-camera context matching | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_matching_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T157_context29_matching_v1` | Renamed | Recorded in summary.json |
| `TS-T158` | 2026-11-20 | 29-camera context population shift | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_population_shift_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T158_context29_population_shift_v1` | Renamed | Recorded in summary.json |
| `TS-T159` | 2026-11-20 | 29-camera context reassignment | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_reassignment_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T159_context29_reassignment_v1` | Renamed | Recorded in summary.json |
| `TS-T160` | 2026-11-20 | 29-camera context relative signal | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_relative_signal_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T160_context29_relative_signal_v1` | Renamed | Recorded in summary.json |
| `TS-T161` | 2026-11-20 | 29-camera context replacement controls | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_replacement_controls_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T161_context29_replacement_controls_v1` | Renamed | Recorded in summary.json |
| `TS-T162` | 2026-11-20 | 29-camera context | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T162_context29_v2` | Renamed | Recorded in manifest.json |
| `TS-T163` | 2026-11-20 | 29-camera context | v3 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_v3` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T163_context29_v3` | Renamed | Recorded in manifest.json |
| `TS-T164` | 2026-12-02 | Appearance | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/appearance_dec02_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T164_appearance_dec02_v1` | Renamed | Recorded in manifest.json |
| `TS-T165` | 2026-12-02 | Appearance | v2 | `Testing/ResearchRuns/metal_contributor_trace_v1/appearance_dec02_v2` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T165_appearance_dec02_v2` | Renamed | Recorded in manifest.json |
| `TS-T166` | 2026-12-02 | Color float | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/color_float_dec02_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T166_color_float_dec02_v1` | Renamed | Recorded in manifest.json |
| `TS-T167` | 2026-12-02 | Color synthetic | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/color_synthetic_dec02_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T167_color_synthetic_dec02_v1` | Renamed | Recorded in manifest.json |
| `TS-T168` | 2026-12-02 | 29-camera context nonprojection split | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/context29_nonprojection_split_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T168_context29_nonprojection_split_v1` | Renamed | Recorded in summary.json |
| `TS-T169` | 2026-12-02 | Benchmark quality | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/dec02_benchmark_quality_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T169_dec02_benchmark_quality_v1` | Renamed | Recorded in manifest.json |
| `TS-T170` | 2026-12-02 | Benchmark timing | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/dec02_benchmark_timing_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T170_dec02_benchmark_timing_v1` | Renamed | Recorded in manifest.json |
| `TS-T171` | 2026-12-02 | Saved visual | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/dec02_saved_visual_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T171_dec02_saved_visual_v1` | Renamed | Approx. · summary.json file date |
| `TS-T172` | 2026-12-02 | Visual | v1 | `Testing/ResearchRuns/metal_contributor_trace_v1/dec02_visual_v1` | `Testing/ResearchRuns/metal_contributor_trace_v1/TS-T172_dec02_visual_v1` | Renamed | Recorded in manifest.json |

## Per-vertex appearance and subdivision initialization

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T173` | 2026-12-02 | Vertex appearance quality repeat | v1 | `Testing/ResearchRuns/vertex_appearance_quality_repeat_v1` | `Testing/ResearchRuns/TS-T173_vertex_appearance_quality_repeat_v1` | Renamed | Recorded in manifest.json |
| `TS-T174` | 2026-12-02 | Vertex appearance quality | v1 | `Testing/ResearchRuns/vertex_appearance_quality_v1` | `Testing/ResearchRuns/TS-T174_vertex_appearance_quality_v1` | Renamed | Recorded in manifest.json |
| `TS-T175` | 2026-12-02 | Vertex appearance study | v1 | `Testing/ResearchRuns/vertex_appearance_study_v1` | `Testing/ResearchRuns/TS-T175_vertex_appearance_study_v1` | Renamed | Recorded in manifest.json |
| `TS-T176` | 2026-12-02 | Vertex appearance synthetic | v1 | `Testing/ResearchRuns/vertex_appearance_synthetic_v1` | `Testing/ResearchRuns/TS-T176_vertex_appearance_synthetic_v1` | Renamed | Recorded in manifest.json |
| `TS-T177` | 2026-12-02 | Vertex appearance synthetic | v2 | `Testing/ResearchRuns/vertex_appearance_synthetic_v2` | `Testing/ResearchRuns/TS-T177_vertex_appearance_synthetic_v2` | Renamed | Recorded in manifest.json |
| `TS-T178` | 2026-12-02 | Vertex subdivision initialization | v1 | `Testing/ResearchRuns/vertex_subdivision_initialization_v1` | `Testing/ResearchRuns/TS-T178_vertex_subdivision_initialization_v1` | Renamed | Approx. · summary.json file date |
| `TS-T179` | 2026-12-02 | Vertex subdivision initialization | v2 | `Testing/ResearchRuns/vertex_subdivision_initialization_v2` | `Testing/ResearchRuns/TS-T179_vertex_subdivision_initialization_v2` | Renamed | Approx. · summary.json file date |

## Support-preserving subdivision and independent native children

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T180` | 2026-12-03 | Dense exposure | v1 | `Testing/ResearchRuns/dec03_dense_exposure_v1` | `Testing/ResearchRuns/TS-T180_dec03_dense_exposure_v1` | Renamed | Recorded in manifest.json |
| `TS-T181` | 2026-12-03 | Exposure matching | v1 | `Testing/ResearchRuns/dec03_exposure_matching_v1` | `Testing/ResearchRuns/TS-T181_dec03_exposure_matching_v1` | Renamed | Recorded in summary.json |
| `TS-T182` | 2026-12-03 | Native child CPU fit repeat | v1 | `Testing/ResearchRuns/dec03_native_child_cpu_fit_repeat_v1` | `Testing/ResearchRuns/TS-T182_dec03_native_child_cpu_fit_repeat_v1` | Renamed | Recorded in manifest.json |
| `TS-T183` | 2026-12-03 | Native child CPU full frame | v1 | `Testing/ResearchRuns/dec03_native_child_cpu_full_frame_v1` | `Testing/ResearchRuns/TS-T183_dec03_native_child_cpu_full_frame_v1` | Renamed | Recorded in manifest.json |
| `TS-T184` | 2026-12-03 | Native child CPU geometry screen | v1 | `Testing/ResearchRuns/dec03_native_child_cpu_geometry_screen_v1` | `Testing/ResearchRuns/TS-T184_dec03_native_child_cpu_geometry_screen_v1` | Renamed | Recorded in manifest.json |
| `TS-T185` | 2026-12-03 | Native child CPU scene projection | v2 | `Testing/ResearchRuns/dec03_native_child_cpu_scene_projection_v2` | `Testing/ResearchRuns/TS-T185_dec03_native_child_cpu_scene_projection_v2` | Renamed | Recorded in manifest.json |
| `TS-T186` | 2026-12-03 | Native child CPU scene projection | v3 | `Testing/ResearchRuns/dec03_native_child_cpu_scene_projection_v3` | `Testing/ResearchRuns/TS-T186_dec03_native_child_cpu_scene_projection_v3` | Renamed | Recorded in manifest.json |
| `TS-T187` | 2026-12-03 | Native child expanded CPU | v1 | `Testing/ResearchRuns/dec03_native_child_expanded_cpu_v1` | `Testing/ResearchRuns/TS-T187_dec03_native_child_expanded_cpu_v1` | Renamed | Recorded in manifest.json |
| `TS-T188` | 2026-12-03 | Native child expanded CPU | v2 | `Testing/ResearchRuns/dec03_native_child_expanded_cpu_v2` | `Testing/ResearchRuns/TS-T188_dec03_native_child_expanded_cpu_v2` | Renamed | Recorded in manifest.json |
| `TS-T189` | 2026-12-03 | Native child expanded CPU | v3 | `Testing/ResearchRuns/dec03_native_child_expanded_cpu_v3` | `Testing/ResearchRuns/TS-T189_dec03_native_child_expanded_cpu_v3` | Renamed | Recorded in manifest.json |
| `TS-T190` | 2026-12-03 | Native child fit CPU replay | v1 | `Testing/ResearchRuns/dec03_native_child_fit_cpu_replay_v1` | `Testing/ResearchRuns/TS-T190_dec03_native_child_fit_cpu_replay_v1` | Renamed | Recorded in manifest.json |
| `TS-T191` | 2026-12-03 | Native child fit CPU replay | v2 | `Testing/ResearchRuns/dec03_native_child_fit_cpu_replay_v2` | `Testing/ResearchRuns/TS-T191_dec03_native_child_fit_cpu_replay_v2` | Renamed | Recorded in manifest.json |
| `TS-T192` | 2026-12-03 | Native child fit Metal repeat | v1 | `Testing/ResearchRuns/dec03_native_child_fit_metal_repeat_v1` | `Testing/ResearchRuns/TS-T192_dec03_native_child_fit_metal_repeat_v1` | Renamed | Recorded in manifest.json |
| `TS-T193` | 2026-12-03 | Native child fit Metal repeat | v2 | `Testing/ResearchRuns/dec03_native_child_fit_metal_repeat_v2` | `Testing/ResearchRuns/TS-T193_dec03_native_child_fit_metal_repeat_v2` | Renamed | Recorded in manifest.json |
| `TS-T194` | 2026-12-03 | Native child fit repeat check | v1 | `Testing/ResearchRuns/dec03_native_child_fit_repeat_check_v1` | `Testing/ResearchRuns/TS-T194_dec03_native_child_fit_repeat_check_v1` | Renamed | Approx. · summary.json file date |
| `TS-T195` | 2026-12-03 | Native child fit | v1 | `Testing/ResearchRuns/dec03_native_child_fit_v1` | `Testing/ResearchRuns/TS-T195_dec03_native_child_fit_v1` | Renamed | Recorded in manifest.json |
| `TS-T196` | 2026-12-03 | Native child fit | v2 | `Testing/ResearchRuns/dec03_native_child_fit_v2` | `Testing/ResearchRuns/TS-T196_dec03_native_child_fit_v2` | Renamed | Recorded in manifest.json |
| `TS-T197` | 2026-12-03 | Native child fit visuals | v1 | `Testing/ResearchRuns/dec03_native_child_fit_visuals_v1` | `Testing/ResearchRuns/TS-T197_dec03_native_child_fit_visuals_v1` | Renamed | Approx. · summary.json file date |
| `TS-T198` | 2026-12-03 | Native child fit visuals | v2 | `Testing/ResearchRuns/dec03_native_child_fit_visuals_v2` | `Testing/ResearchRuns/TS-T198_dec03_native_child_fit_visuals_v2` | Renamed | Approx. · summary.json file date |
| `TS-T199` | 2026-12-03 | Native child geometry followup | v1 | `Testing/ResearchRuns/dec03_native_child_geometry_followup_v1` | `Testing/ResearchRuns/TS-T199_dec03_native_child_geometry_followup_v1` | Renamed | Recorded in manifest.json |
| `TS-T200` | 2026-12-03 | Native child GPU poll | v1 | `Testing/ResearchRuns/dec03_native_child_gpu_poll_v1` | `Testing/ResearchRuns/TS-T200_dec03_native_child_gpu_poll_v1` | Renamed | Recorded in calm.json |
| `TS-T201` | 2026-12-03 | Native child GPU poll | v2 | `Testing/ResearchRuns/dec03_native_child_gpu_poll_v2` | `Testing/ResearchRuns/TS-T201_dec03_native_child_gpu_poll_v2` | Renamed | Recorded in calm.json |
| `TS-T202` | 2026-12-03 | Native child GPU poll | v3 | `Testing/ResearchRuns/dec03_native_child_gpu_poll_v3` | `Testing/ResearchRuns/TS-T202_dec03_native_child_gpu_poll_v3` | Renamed | Recorded in calm.json |
| `TS-T203` | 2026-12-03 | Native child GPU poll | v4 | `Testing/ResearchRuns/dec03_native_child_gpu_poll_v4` | `Testing/ResearchRuns/TS-T203_dec03_native_child_gpu_poll_v4` | Renamed | Recorded in calm.json |
| `TS-T204` | 2026-12-03 | Native child integrity CPU | v1 | `Testing/ResearchRuns/dec03_native_child_integrity_cpu_v1` | `Testing/ResearchRuns/TS-T204_dec03_native_child_integrity_cpu_v1` | Renamed | Approx. · summary.json file date |
| `TS-T205` | 2026-12-03 | Native child Metal parameter audit | v1 | `Testing/ResearchRuns/dec03_native_child_metal_parameter_audit_v1` | `Testing/ResearchRuns/TS-T205_dec03_native_child_metal_parameter_audit_v1` | Renamed | Approx. · summary.json file date |
| `TS-T206` | 2026-12-03 | Native child Metal scene | v1 | `Testing/ResearchRuns/dec03_native_child_metal_scene_v1` | `Testing/ResearchRuns/TS-T206_dec03_native_child_metal_scene_v1` | Renamed | Recorded in manifest.json |
| `TS-T207` | 2026-12-03 | Native child Metal synthetic | v1 | `Testing/ResearchRuns/dec03_native_child_metal_synthetic_v1` | `Testing/ResearchRuns/TS-T207_dec03_native_child_metal_synthetic_v1` | Renamed | Recorded in manifest.json |
| `TS-T208` | 2026-12-03 | Native child Metal synthetic | v2 | `Testing/ResearchRuns/dec03_native_child_metal_synthetic_v2` | `Testing/ResearchRuns/TS-T208_dec03_native_child_metal_synthetic_v2` | Renamed | Recorded in manifest.json |
| `TS-T209` | 2026-12-03 | Native child scene preflight | v1 | `Testing/ResearchRuns/dec03_native_child_scene_preflight_v1` | `Testing/ResearchRuns/TS-T209_dec03_native_child_scene_preflight_v1` | Renamed | Approx. · summary.json file date |
| `TS-T210` | 2026-12-03 | Native child sort reference | v1 | `Testing/ResearchRuns/dec03_native_child_sort_reference_v1` | `Testing/ResearchRuns/TS-T210_dec03_native_child_sort_reference_v1` | Renamed | Approx. · fixtures.json file date |
| `TS-T211` | 2026-12-03 | Preservation smooth audit | v1 | `Testing/ResearchRuns/dec03_preservation_smooth_audit_v1` | `Testing/ResearchRuns/TS-T211_dec03_preservation_smooth_audit_v1` | Renamed | Recorded in manifest.json |
| `TS-T212` | 2026-12-03 | Split seams | v1 | `Testing/ResearchRuns/dec03_split_seams_v1` | `Testing/ResearchRuns/TS-T212_dec03_split_seams_v1` | Renamed | Approx. · summary.json file date |
| `TS-T213` | 2026-12-03 | Support split refinement replay | v1 | `Testing/ResearchRuns/dec03_support_split_refinement_replay_v1` | `Testing/ResearchRuns/TS-T213_dec03_support_split_refinement_replay_v1` | Renamed | Recorded in manifest.json |
| `TS-T214` | 2026-12-03 | Support split refinement replay | v2 | `Testing/ResearchRuns/dec03_support_split_refinement_replay_v2` | `Testing/ResearchRuns/TS-T214_dec03_support_split_refinement_replay_v2` | Renamed | Recorded in manifest.json |
| `TS-T215` | 2026-12-03 | Support split refinement | v1 | `Testing/ResearchRuns/dec03_support_split_refinement_v1` | `Testing/ResearchRuns/TS-T215_dec03_support_split_refinement_v1` | Renamed | Recorded in manifest.json |
| `TS-T216` | 2026-12-03 | Support split refinement | v2 | `Testing/ResearchRuns/dec03_support_split_refinement_v2` | `Testing/ResearchRuns/TS-T216_dec03_support_split_refinement_v2` | Renamed | Recorded in manifest.json |
| `TS-T217` | 2026-12-03 | Support split study | v1 | `Testing/ResearchRuns/dec03_support_split_study_v1` | `Testing/ResearchRuns/TS-T217_dec03_support_split_study_v1` | Renamed | Recorded in manifest.json |
| `TS-T218` | 2026-12-03 | Support split study | v2 | `Testing/ResearchRuns/dec03_support_split_study_v2` | `Testing/ResearchRuns/TS-T218_dec03_support_split_study_v2` | Renamed | Recorded in manifest.json |
| `TS-T219` | 2026-12-03 | Support-preserving subdivision, synthetic fixtures | v1 | `Testing/ResearchRuns/dec03_support_split_synthetic_v1` | `Testing/ResearchRuns/TS-T219_dec03_support_split_synthetic_v1` | Renamed | Recorded in manifest.json |
| `TS-T220` | 2026-12-03 | Support-preserving subdivision, revised synthetic fixtures | v2 | `Testing/ResearchRuns/dec03_support_split_synthetic_v2` | `Testing/ResearchRuns/TS-T220_dec03_support_split_synthetic_v2` | Renamed | Recorded in manifest.json |
| `TS-T221` | 2026-12-03 | Vertex appearance preservation | v1 | `Testing/ResearchRuns/vertex_appearance_preservation_v1` | `Testing/ResearchRuns/TS-T221_vertex_appearance_preservation_v1` | Renamed | Recorded in manifest.json |

## Held-out Bonsai baseline, training, evaluation, and resume

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T222` | 2026-12-04 | Checkpoint audit early | v1 | `Testing/ResearchRuns/dec04_checkpoint_audit_early_v1` | `Testing/ResearchRuns/TS-T222_dec04_checkpoint_audit_early_v1` | Renamed | Approx. · summary.json file date |
| `TS-T223` | 2026-12-04 | Checkpoint audit final | v1 | `Testing/ResearchRuns/dec04_checkpoint_audit_final_v1` | `Testing/ResearchRuns/TS-T223_dec04_checkpoint_audit_final_v1` | Renamed | Approx. · summary.json file date |
| `TS-T224` | 2026-12-04 | Checkpoint audit initial | v1 | `Testing/ResearchRuns/dec04_checkpoint_audit_initial_v1` | `Testing/ResearchRuns/TS-T224_dec04_checkpoint_audit_initial_v1` | Renamed | Approx. · summary.json file date |
| `TS-T225` | 2026-12-04 | Checkpoint audit through 2000 | v1 | `Testing/ResearchRuns/dec04_checkpoint_audit_through2000_v1` | `Testing/ResearchRuns/TS-T225_dec04_checkpoint_audit_through2000_v1` | Renamed | Approx. · summary.json file date |
| `TS-T226` | 2026-12-04 | Checkpoint delta | v1 | `Testing/ResearchRuns/dec04_checkpoint_delta_v1` | `Testing/ResearchRuns/TS-T226_dec04_checkpoint_delta_v1` | Renamed | Approx. · summary.json file date |
| `TS-T227` | 2026-12-04 | Training-only Bonsai dataset preparation | v1 | `Testing/ResearchRuns/dec04_dataset_v1` | `Testing/ResearchRuns/TS-T227_dec04_dataset_v1` | Renamed | Recorded in manifest.json |
| `TS-T228` | 2026-12-04 | Revised training-only Bonsai dataset | v2 | `Testing/ResearchRuns/dec04_dataset_v2` | `Testing/ResearchRuns/TS-T228_dec04_dataset_v2` | Renamed | Recorded in manifest.json |
| `TS-T229` | 2026-12-04 | Eval repeat check | v1 | `Testing/ResearchRuns/dec04_eval_repeat_check_v1` | `Testing/ResearchRuns/TS-T229_dec04_eval_repeat_check_v1` | Renamed | Approx. · summary.json file date |
| `TS-T230` | 2026-12-04 | Held-out Bonsai evaluation repeat | v1 | `Testing/ResearchRuns/dec04_eval_repeat_v1` | `Testing/ResearchRuns/TS-T230_dec04_eval_repeat_v1` | Renamed | Recorded in manifest.json |
| `TS-T231` | 2026-12-04 | Held-out Bonsai baseline evaluation | v1 | `Testing/ResearchRuns/dec04_eval_v1` | `Testing/ResearchRuns/TS-T231_dec04_eval_v1` | Renamed | Recorded in manifest.json |
| `TS-T232` | 2026-12-04 | Held-out baseline failure records | v1 | `Testing/ResearchRuns/dec04_failures_v1` | `Testing/ResearchRuns/TS-T232_dec04_failures_v1` | Renamed | Approx. · symlink_feature_stage.log file date |
| `TS-T233` | 2026-12-04 | GPU watch | v1 | `Testing/ResearchRuns/dec04_gpu_watch_v1` | `Testing/ResearchRuns/TS-T233_dec04_gpu_watch_v1` | Renamed | Recorded in calm.json |
| `TS-T234` | 2026-12-04 | GPU watch | v2 | `Testing/ResearchRuns/dec04_gpu_watch_v2` | `Testing/ResearchRuns/TS-T234_dec04_gpu_watch_v2` | Renamed | Recorded in calm.json |
| `TS-T235` | 2026-12-04 | GPU watch | v3 | `Testing/ResearchRuns/dec04_gpu_watch_v3` | `Testing/ResearchRuns/TS-T235_dec04_gpu_watch_v3` | Renamed | Recorded in calm.json |
| `TS-T236` | 2026-12-04 | GPU watch | v4 | `Testing/ResearchRuns/dec04_gpu_watch_v4` | `Testing/ResearchRuns/TS-T236_dec04_gpu_watch_v4` | Renamed | Recorded in calm.json |
| `TS-T237` | 2026-12-04 | GPU watch | v5 | `Testing/ResearchRuns/dec04_gpu_watch_v5` | `Testing/ResearchRuns/TS-T237_dec04_gpu_watch_v5` | Renamed | Recorded in calm.json |
| `TS-T238` | 2026-12-04 | GPU watch | v6 | `Testing/ResearchRuns/dec04_gpu_watch_v6` | `Testing/ResearchRuns/TS-T238_dec04_gpu_watch_v6` | Renamed | Recorded in calm.json |
| `TS-T239` | 2026-12-04 | GPU watch | v7 | `Testing/ResearchRuns/dec04_gpu_watch_v7` | `Testing/ResearchRuns/TS-T239_dec04_gpu_watch_v7` | Renamed | Recorded in calm.json |
| `TS-T240` | 2026-12-04 | Localization | v1 | `Testing/ResearchRuns/dec04_localization_v1` | `Testing/ResearchRuns/TS-T240_dec04_localization_v1` | Renamed | Recorded in manifest.json |
| `TS-T241` | 2026-12-04 | Reconstruction | v1 | `Testing/ResearchRuns/dec04_reconstruction_v1` | `Testing/ResearchRuns/TS-T241_dec04_reconstruction_v1` | Renamed | Recorded in manifest.json |
| `TS-T242` | 2026-12-04 | Reconstruction | v2 | `Testing/ResearchRuns/dec04_reconstruction_v2` | `Testing/ResearchRuns/TS-T242_dec04_reconstruction_v2` | Renamed | Recorded in manifest.json |
| `TS-T243` | 2026-12-04 | Renderer benchmark | v1 | `Testing/ResearchRuns/dec04_renderer_benchmark_v1` | `Testing/ResearchRuns/TS-T243_dec04_renderer_benchmark_v1` | Renamed | Recorded in manifest.json |
| `TS-T244` | 2026-12-04 | Resume compare | v3 | `Testing/ResearchRuns/dec04_resume_compare_v3` | `Testing/ResearchRuns/TS-T244_dec04_resume_compare_v3` | Renamed | Approx. · summary.json file date |
| `TS-T245` | 2026-12-04 | Resume strict failure | v1 | `Testing/ResearchRuns/dec04_resume_strict_failure_v1` | `Testing/ResearchRuns/TS-T245_dec04_resume_strict_failure_v1` | Renamed | Approx. · execution.log file date |
| `TS-T246` | 2026-12-04 | Sampler audit repro | v1 | `Testing/ResearchRuns/dec04_sampler_audit_repro_v1` | `Testing/ResearchRuns/TS-T246_dec04_sampler_audit_repro_v1` | Renamed | Approx. · summary.json file date |
| `TS-T247` | 2026-12-04 | Sampler audit | v1 | `Testing/ResearchRuns/dec04_sampler_audit_v1` | `Testing/ResearchRuns/TS-T247_dec04_sampler_audit_v1` | Renamed | Approx. · summary.json file date |
| `TS-T248` | 2026-12-04 | Split | v1 | `Testing/ResearchRuns/dec04_split_v1` | `Testing/ResearchRuns/TS-T248_dec04_split_v1` | Renamed | Approx. · split.json file date |
| `TS-T249` | 2026-12-04 | Held-out baseline training, segment through step 1000 | v1 | `Testing/ResearchRuns/dec04_train_main_v1` | `Testing/ResearchRuns/TS-T249_dec04_train_main_v1` | Renamed | Recorded in manifest.json |
| `TS-T250` | 2026-12-04 | Held-out baseline training, segment through step 2000 | v2 | `Testing/ResearchRuns/dec04_train_main_v2` | `Testing/ResearchRuns/TS-T250_dec04_train_main_v2` | Renamed | Recorded in manifest.json |
| `TS-T251` | 2026-12-04 | Held-out baseline training, segment through step 3000 | v3 | `Testing/ResearchRuns/dec04_train_main_v3` | `Testing/ResearchRuns/TS-T251_dec04_train_main_v3` | Renamed | Recorded in manifest.json |
| `TS-T252` | 2026-12-04 | Train profile late | v1 | `Testing/ResearchRuns/dec04_train_profile_late_v1` | `Testing/ResearchRuns/TS-T252_dec04_train_profile_late_v1` | Renamed | Recorded in manifest.json |
| `TS-T253` | 2026-12-04 | Train quality | v1 | `Testing/ResearchRuns/dec04_train_quality_v1` | `Testing/ResearchRuns/TS-T253_dec04_train_quality_v1` | Renamed | Recorded in manifest.json |
| `TS-T254` | 2026-12-04 | Train quality | v2 | `Testing/ResearchRuns/dec04_train_quality_v2` | `Testing/ResearchRuns/TS-T254_dec04_train_quality_v2` | Renamed | Recorded in manifest.json |
| `TS-T255` | 2026-12-04 | Train smoke full | v1 | `Testing/ResearchRuns/dec04_train_smoke_full_v1` | `Testing/ResearchRuns/TS-T255_dec04_train_smoke_full_v1` | Renamed | Recorded in manifest.json |
| `TS-T256` | 2026-12-04 | Train smoke full | v2 | `Testing/ResearchRuns/dec04_train_smoke_full_v2` | `Testing/ResearchRuns/TS-T256_dec04_train_smoke_full_v2` | Renamed | Recorded in manifest.json |
| `TS-T257` | 2026-12-04 | Train smoke half | v1 | `Testing/ResearchRuns/dec04_train_smoke_half_v1` | `Testing/ResearchRuns/TS-T257_dec04_train_smoke_half_v1` | Renamed | Recorded in manifest.json |
| `TS-T258` | 2026-12-04 | Train smoke resume | v1 | `Testing/ResearchRuns/dec04_train_smoke_resume_v1` | `Testing/ResearchRuns/TS-T258_dec04_train_smoke_resume_v1` | Renamed | Recorded in manifest.json |
| `TS-T259` | 2026-12-04 | Train smoke resume | v2 | `Testing/ResearchRuns/dec04_train_smoke_resume_v2` | `Testing/ResearchRuns/TS-T259_dec04_train_smoke_resume_v2` | Renamed | Recorded in manifest.json |

## Metal tile-list SIMD and fork portability

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T260` | 2026-12-06 | Metal SIMD candidate build and CPU evidence | v1 | `Testing/metal-tilelist-simd/dec06_metal_efficiency_v1` | `Testing/metal-tilelist-simd/TS-T260_dec06_metal_efficiency_v1` | Renamed | Approx. · build.log file date |
| `TS-T261` | 2026-12-07 | Expanded SIMD parity, sustained rendering and matched training | — | `Testing/dec07-expanded-simd` | `Testing/TS-T261_dec07-expanded-simd` | Renamed | Fork and SIMD handoff report |
| `TS-T262` | 2026-12-07 | GPU calm monitoring series 01 | — | `Testing/dec07-expanded-simd/calm-01` | `Testing/TS-T261_dec07-expanded-simd/TS-T262_calm-01` | Renamed | Recorded in calm.json |
| `TS-T263` | 2026-12-07 | GPU calm monitoring series 02 | — | `Testing/dec07-expanded-simd/calm-02` | `Testing/TS-T261_dec07-expanded-simd/TS-T263_calm-02` | Renamed | Recorded in calm.json |
| `TS-T264` | 2026-12-07 | Expanded parity on held-out checkpoint training views | — | `Testing/dec07-expanded-simd/heldout-a` | `Testing/TS-T261_dec07-expanded-simd/TS-T264_heldout-a` | Renamed | Recorded in manifest.json |
| `TS-T265` | 2026-12-07 | Expanded parity on refined-checkpoint views | — | `Testing/dec07-expanded-simd/refined-a` | `Testing/TS-T261_dec07-expanded-simd/TS-T265_refined-a` | Renamed | Recorded in manifest.json |
| `TS-T266` | 2026-12-07 | Sustained comparison, 100 renders per arm | — | `Testing/dec07-expanded-simd/sustained-100-a` | `Testing/TS-T261_dec07-expanded-simd/TS-T266_sustained-100-a` | Renamed | Recorded in manifest.json |
| `TS-T267` | 2026-12-07 | Sustained comparison, 300 renders per arm | — | `Testing/dec07-expanded-simd/sustained-300-a` | `Testing/TS-T261_dec07-expanded-simd/TS-T267_sustained-300-a` | Renamed | Recorded in manifest.json |
| `TS-T268` | 2026-12-07 | Matched training, original builder control A | — | `Testing/dec07-expanded-simd/train-original-a` | `Testing/TS-T261_dec07-expanded-simd/TS-T268_train-original-a` | Renamed | Recorded in manifest.json |
| `TS-T269` | 2026-12-07 | Matched training, original builder control B | — | `Testing/dec07-expanded-simd/train-original-b` | `Testing/TS-T261_dec07-expanded-simd/TS-T269_train-original-b` | Renamed | Recorded in manifest.json |
| `TS-T270` | 2026-12-07 | Matched training, SIMD candidate A | — | `Testing/dec07-expanded-simd/train-simd-a` | `Testing/TS-T261_dec07-expanded-simd/TS-T270_train-simd-a` | Renamed | Recorded in manifest.json |
| `TS-T271` | 2026-12-07 | Fork publication and clean-checkout verification | — | `Testing/dec07-fork-publication` | `Testing/dec07-fork-publication` | Assigned · rename deferred | Verified fork publication and handoff |
| `TS-T272` | 2026-12-07 | Initial Metal SIMD qualification campaign | v1 | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1` | Renamed | Initial qualification report |
| `TS-T273` | 2026-12-07 | GPU calm monitoring series 01 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/calm-01` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T273_calm-01` | Renamed | Recorded in calm.json |
| `TS-T274` | 2026-12-07 | GPU calm monitoring series 02 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/calm-02` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T274_calm-02` | Renamed | Recorded in calm.json |
| `TS-T275` | 2026-12-07 | Consolidated initial SIMD qualification evidence | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed` | Renamed | Initial qualification report |
| `TS-T276` | 2026-12-07 | GPU calm monitoring series 01 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/calm-01` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T276_calm-01` | Renamed | Recorded in calm.json |
| `TS-T277` | 2026-12-07 | GPU calm monitoring series 02 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/calm-02` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T277_calm-02` | Renamed | Recorded in calm.json |
| `TS-T278` | 2026-12-07 | GPU calm monitoring series 03 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/calm-03` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T278_calm-03` | Renamed | Recorded in calm.json |
| `TS-T279` | 2026-12-07 | Paired original/SIMD renderer timing and gradients | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/comparison` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T279_comparison` | Renamed | Recorded in manifest.json |
| `TS-T280` | 2026-12-07 | Matched timing block 1 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/comparison/block_1` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T279_comparison/TS-T280_block_1` | Renamed | Approx. · gpu_slow_gate.json file date |
| `TS-T281` | 2026-12-07 | Matched timing block 2 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/comparison/block_2` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T279_comparison/TS-T281_block_2` | Renamed | Approx. · gpu_slow_gate.json file date |
| `TS-T282` | 2026-12-07 | Original/SIMD gradient comparison | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/comparison/gradient_check` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T279_comparison/TS-T282_gradient_check` | Renamed | Approx. · summary.json file date |
| `TS-T283` | 2026-12-07 | Held-out checkpoint timing on training cameras | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/heldout` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T283_heldout` | Renamed | Recorded in manifest.json |
| `TS-T284` | 2026-12-07 | Matched timing block 1 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/heldout/block_1` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T283_heldout/TS-T284_block_1` | Renamed | Approx. · resources_before.json file date |
| `TS-T285` | 2026-12-07 | Matched timing block 2 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/heldout/block_2` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T283_heldout/TS-T285_block_2` | Renamed | Approx. · resources_before.json file date |
| `TS-T286` | 2026-12-07 | Original and refined historical baseline sweep A | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/historical_a` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T286_historical_a` | Renamed | Recorded in manifest.json |
| `TS-T287` | 2026-12-07 | Historical baseline sweep A attempt 01 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/historical_a-01` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T287_historical_a-01` | Renamed | Recorded in manifest.json |
| `TS-T288` | 2026-12-07 | Original and refined historical baseline sweep B | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/historical_b` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T288_historical_b` | Renamed | Recorded in manifest.json |
| `TS-T289` | 2026-12-07 | Historical baseline sweep B attempt 01 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/historical_b-01` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T289_historical_b-01` | Renamed | Recorded in manifest.json |
| `TS-T290` | 2026-12-07 | Real-scene tile-list and contributor parity | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/real` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T290_real` | Renamed | Recorded in manifest.json |
| `TS-T291` | 2026-12-07 | Synthetic Metal SIMD parity | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/completed/synthetic` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T275_completed/TS-T291_synthetic` | Renamed | Recorded in manifest.json |
| `TS-T292` | 2026-12-07 | Original and refined historical baseline sweep A | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/historical_a` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T292_historical_a` | Renamed | Recorded in manifest.json |
| `TS-T293` | 2026-12-07 | Historical baseline sweep A attempt 01 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/historical_a-01` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T293_historical_a-01` | Renamed | Recorded in manifest.json |
| `TS-T294` | 2026-12-07 | Historical baseline sweep B attempt 01 | — | `Testing/metal-tilelist-simd/dec07_simd_qualification_v1/historical_b-01` | `Testing/metal-tilelist-simd/TS-T272_dec07_simd_qualification_v1/TS-T294_historical_b-01` | Renamed | Recorded in manifest.json |

## MLX rasterizer experiment

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T295` | 2026-10-28 | MLX 3D rasterizer C++ opt-in, Phase 116 randomized-order benchmark | — | `Testing/mlx3d_rasterizer_experiment/cpp_compat_opt_in_development/integration` | `Testing/mlx3d_rasterizer_experiment/cpp_compat_opt_in_development/TS-T295_integration` | Renamed | Approx. · Phase 116 log file date |

## Active numerical qualification

| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |
|---|---|---|---|---|---|---|---|
| `TS-T296` | 2026-12-07 | First training divergence localization | — | `Testing/TS-T296_training-first-divergence` | `Testing/TS-T296_training-first-divergence` | Registered · PASS | Experiment manifest |
| `TS-T297` | 2026-12-07 | Original Metal renderer repeatability | — | `Testing/TS-T297_original-repeatability` | `Testing/TS-T297_original-repeatability` | Registered · PASS | Experiment manifest |
| `TS-T298` | 2026-12-07 | SIMD renderer repeatability | — | `Testing/TS-T298_simd-repeatability` | `Testing/TS-T298_simd-repeatability` | Registered · PASS | Experiment manifest |
| `TS-T299` | 2026-12-07 | Independent Adam optimizer replay | — | `Testing/TS-T299_adam-replay` | `Testing/TS-T299_adam-replay` | Registered · PASS | Experiment manifest |
| `TS-T300` | 2026-12-07 | Apple Silicon renderer public-source audit | — | `Testing/TS-T300_metal-public-source-audit` | `Testing/TS-T300_metal-public-source-audit` | Registered · INCOMPLETE | Experiment manifest |
| `TS-T301` | 2026-12-08 | Native backward accumulation isolation | — | `Testing/TS-T301_backward-accumulation-isolation` | `Testing/TS-T301_backward-accumulation-isolation` | Registered · PASS | Experiment manifest |
| `TS-T302` | 2026-12-08 | Controlled ten-step training continuation | — | `Testing/TS-T302_continued-training-equivalence` | `Testing/TS-T302_continued-training-equivalence` | Registered · INCOMPLETE | Experiment manifest |
| `TS-T303` | 2026-12-10 | SIMD first-window training confirmation | — | `Testing/TS-T303_simd-training-confirmation` | `Testing/TS-T303_simd-training-confirmation` | Registered · PASS (ten-step development PSNR scope) | Experiment manifest |
| `TS-T304` | 2026-12-10 | Atomic CPU checkpoint and resume prototype | — | `Testing/TS-T304_atomic-resume-cpu` | `Testing/TS-T304_atomic-resume-cpu` | Registered · INCOMPLETE | Experiment manifest |
| `TS-T305` | 2026-12-10 | SIMD longer-window training confirmation | — | `Testing/TS-T305_longer-training-confirmation` | `Testing/TS-T305_longer-training-confirmation` | Registered · PASS (50-step development scope) | Experiment manifest |
| `TS-T306` | 2026-12-11 | Live post-prune checkpoint and camera refill | — | `Testing/TS-T306_live-prune-resume` | `Testing/TS-T306_live-prune-resume` | Registered · PASS (legacy restore integrity scope) | Experiment manifest |
| `TS-T307` | 2026-12-11 | Post-prune repeat controls and live atomic resume | — | `Testing/TS-T307_resume-repeat-atomic` | `Testing/TS-T307_resume-repeat-atomic` | Registered · PASS (recorded bounded scope) | Experiment manifest |
| `TS-T308` | 2026-12-11 | Independent standalone CPU RGB/alpha renderer reference | — | `Testing/TS-T308_cpu-renderer-oracle` | `Testing/TS-T308_cpu-renderer-oracle` | Registered · PASS (20 CPU fixtures) | Experiment manifest |
| `TS-T309` | 2026-12-11 | Nominal 4000 structural resume bridge and development comparison | — | `Testing/TS-T309_4k-structural-resume-bridge` | `Testing/TS-T309_4k-structural-resume-bridge` | Registered · INCOMPLETE | Experiment manifest |
| `TS-T310` | 2026-12-11 | Nominal 6001 recipe and 6000-step continuation protocol | — | `Testing/TS-T310_6k-continuation-protocol` | `Testing/TS-T310_6k-continuation-protocol` | Registered · INCOMPLETE | Experiment manifest |
| `TS-T311` | 2026-12-11 | Bonsai 4K pre/post-prune development quality attribution | — | `Testing/TS-T311_4k-prune-quality-attribution` | `Testing/TS-T311_4k-prune-quality-attribution` | Registered · PASS (diagnostic attribution) | Experiment protocol |
| `TS-T312` | 2026-12-11 | Standalone clean Metal RGB and alpha fixture parity | — | `Testing/TS-T312_public-metal-forward` | `Testing/TS-T312_public-metal-forward` | Registered · INCOMPLETE (runtime cutoff failure) | Experiment protocol |
| `TS-T313` | 2026-12-11 | Private original and SIMD tile builder stage attribution | — | `Testing/TS-T313_tilelist-stage-attribution` | `Testing/TS-T313_tilelist-stage-attribution` | Registered · PASS (two-camera stage profile) | Experiment protocol |
| `TS-T314` | 2026-12-11 | Bonsai step-3061 quality attribution on frozen development views | — | `Testing/TS-T314_3061-quality-attribution` | `Testing/TS-T314_3061-quality-attribution` | Registered · PASS (diagnostic) | Experiment protocol |
| `TS-T315` | 2026-12-13 | Stock Bonsai camera-round attribution after step 3061 | — | `Testing/TS-T315_stock-round-attribution` | `Testing/TS-T315_stock-round-attribution` | Registered · PASS (diagnostic only) | Experiment protocol |
| `TS-T316` | 2026-12-14 | Private conservative rectangle emission and stable tile ordering | — | `Testing/TS-T316_conservative-rectangle-emission` | `Testing/TS-T316_conservative-rectangle-emission` | Registered · PASS (two-view replication) | Experiment protocol |
| `TS-T317` | 2026-12-14 | Bounded half-power coverage parity on Metal | — | `Testing/TS-T317_half-power-parity` | `Testing/TS-T317_half-power-parity` | Registered · FAIL (runtime parity) | Experiment protocol |
| `TS-T318` | 2026-12-14 | Broader private forward workload screen | — | `Testing/TS-T318_forward-workload-screen` | `Testing/TS-T318_forward-workload-screen` | Registered · PASS parity and relative · FAIL 50 ms | Experiment protocol |
| `TS-T319` | 2026-12-14 | Tile-major raster dispatch | — | `Testing/TS-T319_tile-major-raster` | `Testing/TS-T319_tile-major-raster` | Registered · PASS (private screen) | Experiment protocol |
| `TS-T320` | 2026-12-14 | Fused spherical harmonic color evaluation | — | `Testing/TS-T320_fused-sh-color` | `Testing/TS-T320_fused-sh-color` | Registered · FAIL (relative timing) | Experiment protocol |
| `TS-T321` | 2026-12-14 | Sustained private forward comparisons | — | `Testing/TS-T321_sustained-forward` | `Testing/TS-T321_sustained-forward` | Registered · PASS (sustained private comparisons) | Experiment protocol |
| `TS-T322` | 2026-12-14 | Fractional coverage and offline Metal controls | — | `Testing/TS-T322_offline-cutoff-controls` | `Testing/TS-T322_offline-cutoff-controls` | Registered · PASS diagnostic · FAIL parity | Experiment protocol |
| `TS-T323` | 2026-12-14 | Compensated powered coverage | — | `Testing/TS-T323_compensated-coverage` | `Testing/TS-T323_compensated-coverage` | Registered · PASS (bounded Metal fixtures) | Experiment protocol |
| `TS-T324` | 2026-12-14 | Prepared immutable inference scene | — | `Testing/TS-T324_prepared-inference-scene` | `Testing/TS-T324_prepared-inference-scene` | Registered · PASS | Experiment protocol |
| `TS-T325` | 2026-12-14 | Isolated offline rebuild and boundary controls | — | `Testing/TS-T325_clean-metal-fixture` | `Testing/TS-T325_clean-metal-fixture` | Registered · PASS | Experiment protocol |
| `TS-T326` | 2026-12-14 | Standalone Metal error handling and explicit rollback | — | `Testing/TS-T326_metal-failure-rollback` | `Testing/TS-T326_metal-failure-rollback` | Registered · PASS | Experiment protocol |
| `TS-T327` | 2026-12-14 | Conservative ordered tile screen | — | `Testing/TS-T327_ordered-tile-screen` | `Testing/TS-T327_ordered-tile-screen` | Registered · PASS | Experiment protocol |
| `TS-T328` | 2026-12-14 | Native macOS viewer and Swift engine | — | `Testing/TS-T328_native-viewer` | `Testing/TS-T328_native-viewer` | Registered · PASS | Experiment protocol |
| `TS-T329` | 2026-12-14 | Native progress and completed snapshots | — | `Testing/TS-T329_native-monitor` | `Testing/TS-T329_native-monitor` | Registered · PASS | Experiment protocol |
| `TS-T330` | 2026-12-14 | Native Metal ordered tile experiment | — | `Testing/TS-T330_native-ordered-tiles` | `Testing/TS-T330_native-ordered-tiles` | Registered · PASS | Experiment protocol |
| `TS-T331` | 2026-12-14 | Native mixed density screen | — | `Testing/TS-T331_native-density-screen` | `Testing/TS-T331_native-density-screen` | Registered · FAIL | Experiment protocol |
| `TS-T332` | 2026-12-14 | Adaptive native renderer selection | — | `Testing/TS-T332_adaptive-native-renderer` | `Testing/TS-T332_adaptive-native-renderer` | Registered · FAIL | Experiment protocol |
| `TS-T333` | 2026-12-14 | Selector cost attribution | — | `Testing/TS-T333_selector-attribution` | `Testing/TS-T333_selector-attribution` | Registered · PASS | Experiment protocol |
| `TS-T334` | 2026-12-14 | Interleaved selector controls | — | `Testing/TS-T334_interleaved-selector` | `Testing/TS-T334_interleaved-selector` | Registered · PASS | Experiment protocol |
| `TS-T335` | 2026-12-14 | Conditioned selector controls | — | `Testing/TS-T335_conditioned-selector` | `Testing/TS-T335_conditioned-selector` | Registered · PASS | Experiment protocol |
| `TS-T336` | 2026-12-14 | Single projection adaptive rendering | — | `Testing/TS-T336_projection-reuse` | `Testing/TS-T336_projection-reuse` | Registered · PASS | Experiment protocol |
| `TS-T337` | 2026-12-14 | Projection reuse across densities | — | `Testing/TS-T337_reuse-density` | `Testing/TS-T337_reuse-density` | Registered · FAIL | Experiment protocol |
| `TS-T338` | 2026-12-14 | Bonsai stock update replay | — | `Testing/TS-T338_bonsai-update-replay` | `Testing/TS-T338_bonsai-update-replay` | Registered · FAIL | Experiment protocol |
| `TS-T339` | 2026-12-14 | Stock training stage profile | — | `Testing/TS-T339_training-stage-profile` | `Testing/TS-T339_training-stage-profile` | Registered · PASS | Experiment protocol |
| `TS-T340` | 2026-12-14 | Stock image loss acceleration screen | — | `Testing/TS-T340_image-loss-acceleration` | `Testing/TS-T340_image-loss-acceleration` | Registered · PASS | Experiment protocol |
| `TS-T341` | 2026-12-14 | Custom SSIM full-step training screen | — | `Testing/TS-T341_custom-ssim-training` | `Testing/TS-T341_custom-ssim-training` | Registered · FAIL | Experiment protocol |
| `TS-T342` | 2026-12-14 | Bonsai fidelity audit | — | `Testing/TS-T342_bonsai-fidelity-audit` | `Testing/TS-T342_bonsai-fidelity-audit` | Registered · PASS | CPU evidence audit |
| `TS-T343` | 2026-12-14 | Bonsai first divergence | — | `Testing/TS-T343_bonsai_first_divergence` | `Testing/TS-T343_bonsai_first_divergence` | Registered · FAIL | Experiment protocol |
| `TS-T344` | 2026-12-15 | Bonsai operation isolation | — | `Testing/TS-T344_bonsai_operation_isolation` | `Testing/TS-T344_bonsai_operation_isolation` | Registered · PASS | Experiment protocol |
| `TS-T345` | 2026-12-15 | Bonsai signed-edge live smoke | — | `Testing/TS-T345_bonsai_signed_edge_smoke` | `Testing/TS-T345_bonsai_signed_edge_smoke` | Registered · PASS | Experiment protocol |
| `TS-T346` | 2026-12-15 | Bonsai matched 4,000-step screen | — | `Testing/TS-T346_bonsai_4000_matched_screen` | `Testing/TS-T346_bonsai_4000_matched_screen` | Registered · FAIL | Experiment protocol |
| `TS-T347` | 2026-12-15 | Bonsai first divergent update | — | `Testing/TS-T347_bonsai_initial_operation` | `Testing/TS-T347_bonsai_initial_operation` | Registered · PASS | Experiment protocol |
| `TS-T348` | 2026-12-15 | Three-scene indoor 4,000-step screen | — | `Testing/TS-T348_indoor_4000_screen` | `Testing/TS-T348_indoor_4000_screen` | Registered · FAIL | Experiment protocol |
| `TS-T349` | 2026-12-15 | Kitchen 6,000-step continuation | — | `Testing/TS-T349_kitchen_continuation` | `Testing/TS-T349_kitchen_continuation` | Registered · FAIL | Experiment protocol |
| `TS-T350` | 2026-12-15 | Private indoor video reconstruction | — | `Testing/TS-T350_living_room_capture` | `Testing/TS-T350_living_room_capture` | Registered · PASS | Experiment protocol |
| `TS-T351` | 2026-12-15 | Private indoor capture coverage replay | — | `Testing/TS-T351_living_room_coverage` | `Testing/TS-T351_living_room_coverage` | Registered · PASS | Experiment protocol |
| `TS-T352` | 2026-12-15 | Private indoor capture smearing test | — | `Testing/TS-T352_living_room_smear` | `Testing/TS-T352_living_room_smear` | Registered · FAIL | Experiment protocol |
| `TS-T353` | 2026-12-16 | Private indoor capture broad-splat preservation | — | `Testing/TS-T353_living_room_broad_support` | `Testing/TS-T353_living_room_broad_support` | Registered · FAIL | Experiment protocol |
| `TS-T354` | 2026-12-16 | Private indoor capture size regularizer cutoff | — | `Testing/TS-T354_living_room_size_regularizer` | `Testing/TS-T354_living_room_size_regularizer` | Registered · FAIL | Experiment protocol |
| `TS-T355` | 2026-12-16 | Private indoor capture smear attribution and edge-weighted training | — | `Testing/TS-T355_living_room_smear_attribution` | `Testing/TS-T355_living_room_smear_attribution` | Registered · PLANNED | Experiment protocol |

## Containers and shared resources

Keep these paths as structural and dependency records during the version review. Individual checkpoint iterations, camera outputs, treatment artifacts, and build internals sit under their parent run entries.

| Current folder | Role |
|---|---|
| `Testing/ProfileLogs` | Profile log collection. Standalone logs are files and do not have folder IDs. |
| `Testing/QualityRuns` | Retained quality-runs container. No immediate run folders are present. |
| `Testing/ResearchRuns` | Research run container and target of the root pruning_diagnostics compatibility link. |
| `Testing/ResearchRuns/loose-results` | Collected outputs and receipts organized by subject. Contents are preserved separately from run paths. |
| `Testing/ResearchRuns/loose-results/checkpoint-genealogy` | Collected artifacts for checkpoint genealogy. |
| `Testing/ResearchRuns/loose-results/contributor-attribution` | Collected artifacts for contributor attribution. |
| `Testing/ResearchRuns/loose-results/pruning` | Collected artifacts for pruning. |
| `Testing/ResearchRuns/loose-results/refinement` | Collected artifacts for refinement. |
| `Testing/ResearchRuns/metal_contributor_trace_v1` | Attribution campaign container. The existing v1 in its name is preserved. |
| `Testing/ResearchRuns/runtime_logs` | Historical logs used as supporting date evidence. |
| `Testing/Shared` | Shared datasets, resources, caches, and compatibility links. |
| `Testing/Shared/LegacyPythonCache` | Shared resources or cache. |
| `Testing/Shared/Resources` | Shared resources or cache. |
| `Testing/Shared/matplotlib-cache` | Shared resources or cache. |
| `Testing/Tools` | Research tools arranged by topic. |
| `Testing/Tools/appearance` | Research tooling. |
| `Testing/Tools/attribution` | Research tooling. |
| `Testing/Tools/legacy-root` | Research tooling. |
| `Testing/Tools/maintenance` | Research tooling. |
| `Testing/Tools/metal` | Research tooling. |
| `Testing/Tools/pruning` | Research tooling. |
| `Testing/Tools/refinement` | Research tooling. |
| `Testing/Tools/subdivision` | Research tooling. |
| `Testing/dec07-fork-publication/clean` | Separate Git verification clone. Linked to the fork-verification experiment row. |
| `Testing/metal-tilelist-simd` | Metal SIMD runner and qualification container. |
| `Testing/metal-tilelist-simd/dec06_metal_efficiency_v1/gpu` | GPU records for the December 6 candidate build campaign. |
| `Testing/metal-tilelist-simd/dec06_metal_efficiency_v1/native` | Native candidate build products. |
| `Testing/mlx3d_rasterizer_experiment` | MLX rasterizer campaign container. |
| `Testing/mlx3d_rasterizer_experiment/cpp_compat_opt_in_development` | C++ opt-in development container. |
| `Testing/triangle-local` | Preserved legacy test tree. |
| `Testing/triangle-local/Testing` | Legacy test container. |
| `Testing/triangle-local/Testing/QualityRuns` | Legacy Bonsai training and quality runs. |
| `Testing/triangle-local/Testing/Resources` | Legacy profiling and benchmark runs. |
| `Testing/triangle-local/Testing/Resources/triangle-splatting-bonsai-20000` | Legacy Bonsai input dataset. Contains images and a sparse reconstruction. |
| `Testing/triangle-local/output` | Legacy model output container. |
| `Testing/worktrees` | Registered Git worktree container. |
| `Testing/worktrees/metal-tilelist-simd` | Registered Git worktree for codex/metal-tilelist-simd, separate from run output. |

## Compatibility links

These are aliases and share the identity of their physical target. Compatibility links share the target's version.

| Link path | Current target |
|---|---|
| `Testing/ResearchRuns/dec06_metal_efficiency_v1` | `../metal-tilelist-simd/dec06_metal_efficiency_v1` |
| `Testing/ResearchRuns/dec07_simd_qualification_v1` | `../metal-tilelist-simd/dec07_simd_qualification_v1` |
| `Testing/Resources` | `Shared/Resources` |
| `Testing/Shared/BonsaiTrainingMap` | `../ResearchRuns/dec04_dataset_v2` |
| `Testing/Shared/LegacyResources` | `../triangle-local/Testing/Resources` |
| `Testing/Shared/ProfileLogs` | `../ProfileLogs` |
| `Testing/dec06_metal_efficiency_v1` | `metal-tilelist-simd/dec06_metal_efficiency_v1` |
| `Testing/dec07_simd_qualification_v1` | `metal-tilelist-simd/dec07_simd_qualification_v1` |
| `Testing/metal-tilelist-simd/Worktree` | `../worktrees/metal-tilelist-simd` |
| `pruning_diagnostics` | `Testing/ResearchRuns` |

## Assignment and compatibility

The [machine-readable map](TESTING_VERSION_MAP.json) records the final path, date confidence, and dependency decision for every ID. The legacy paths continue to resolve through relative aliases. Historical manifests retain their original bytes. This register documents the research workspace. Experiment output and many historical reports live in that local workspace.

`TS-T271` is assigned at `Testing/dec07-fork-publication`. Physical rename deferred because it contains or belongs to a nested Git repository.
