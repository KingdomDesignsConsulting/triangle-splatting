# Metal backward numerical isolation and SIMD qualification

December 8, 2026 · TS-T297, TS-T298, TS-T300, TS-T301, TS-T302

## Fixed-state backward repeatability

Eight draws per builder ran on each of four frozen workloads from the Bonsai step-2500 or step-3000 state. The optimizer did not advance. The three cameras came from the training split. The earlier measurements for these cameras recorded approximately 139,000 to 364,000 candidate-list entries, with resolution varying from 390×260 to 780×520. This provides varied workloads with limited isolation of overlap as an independent variable.

| State | Camera | Original maximum gradient delta | SIMD maximum gradient delta | Cross-builder maximum |
|---|---|---:|---:|---:|
| Step 3000 | DSCF5592 | 1.86e-8 | 1.56e-8 | 1.82e-8 |
| Step 3000 | DSCF5750 | 2.03e-8 | 2.03e-8 | 2.03e-8 |
| Step 3000 | DSCF5828 | 1.02e-8 | 1.02e-8 | 1.02e-8 |
| Step 2500 | DSCF5592 | 8.79e-9 | 9.17e-9 | 8.91e-9 |

All captured forward tensors and losses matched bitwise. All gradient comparisons passed the existing absolute tolerance of 1e-6 and relative tolerance of 1e-5. The forward comparisons were exact and therefore satisfy the existing 2e-6 absolute and 2e-5 relative tolerances. The analyzer uses four disjoint within-builder pairs and eight matched cross-builder draws per workload. It records RMS and relative differences, norm differences, nonfinite values, zero masks, and distributions of affected indices. Shared draws across contrasts limit statistical independence. This established fixed-state behavior on these workloads.

## Backward stage and accumulation

The Python autograd wrapper passes tile ranges, sorted primitive IDs, projected edges, opacity, color, depth, saved forward state, and image loss derivatives to `raster_backward_full_tilelist_simd`. Each GPU lane computes per-pixel contributions. A SIMD sum combines lanes for each scalar, then one designated lane adds the result through a relaxed compare-and-swap loop. The wrapper returns the intermediate edge, color and geometry-related gradients to PyTorch for the remaining transformations.

Eight native executions with identical arguments varied before those PyTorch transformations. The maximum edge-normal difference was 3.73e-9. Edge offsets, opacity, color, and other returned gradients also varied. The measured depth and normal-view gradients agreed in those executions.

A separate bounded trace used 48 selected pixels for one native edge-normal component of triangle 51522 on DSCF5592. It kept one pixel's image-gradient seeds at a time and replayed the installed kernel. All 48 repeated contributions matched bitwise, with 25 nonzero values. A float64 fixed-order sum was −0.004383890102872101. The sampled float32 sums ranged from −0.0043838913552463055 to −0.004383889492601156 across forward, reverse, and 256 shuffled orders. All 12 Metal totals for the same masked pixel set fell in that range, and several differed from each other. This supports accumulation-order rounding for this bounded entry. Masked VJPs preserve the native kernel and alter its seed workload. They do not capture the original per-SIMD-group atomic arrival order or establish the mechanism behind every training difference.

## Ten-step continuation screen

Four original and four SIMD runs restored the same step-2500 checkpoint and performed steps 2501 through 2510 in the prespecified order. Each restore verified the model, Adam state, camera queue and RNG. Camera sequence and population matched. All eight final states were evaluated with the original renderer on the same three training cameras.

The prespecified screen reported eight candidate medians outside the original min–max span. They covered two loss steps, three Adam moments, and three development-camera PSNR values. Six parameter-group RMS displacement medians stayed within the original spans. The largest PSNR excursion below the original band was about 0.000006 dB. With four controls and an exact-range screen, that result warrants review and does not establish meaningful quality degradation. Final held-out evaluation was excluded.

The exploratory basic-profile median of run medians was 162.00 ms original and 148.15 ms SIMD over seven measured steps per run after three warmup steps. This is an 8.5% reduction in this short campaign. Peak RSS across original runs was about 2.40–2.46 GB and across SIMD runs about 2.42–2.47 GB. Per-loss components and per-step gradient norms were outside this continuation screen's capture. The final states and structured reports retain the measured optimizer and reconstruction metrics.

## Publication provenance

The October archive and the later preservation archive contain exact matches for the current Python wrapper and Objective-C++ renderer. Both blobs occur in an archived Git pack. Neither file appears in that archive's working index or in any of the 34 locally stored commit trees examined. The pinned upstream Python wrapper carries both Apache and Gaussian Splatting notices. Its typed settings class is structurally identical to the local class. The rasterizer implementation differs, and the longest exact run of normalized non-comment text is five lines. The archive evidence establishes prior bytes and does not establish file-level authorship or the right to redistribute the native implementation under the fork's terms.

The candidate generator and SIMD kernel source have a local source commit and build from the same identified native input. They do not settle the provenance of that input. A minimal replacement Python wrapper can be written from the documented API and independently tested against the tensor contracts. The Objective-C++ host and embedded Metal still need a source history, authorization, or a replacement. If retaining upstream-derived code, carry its applicable license text and original attribution, and identify the modifications. No generic notice was applied to the unaudited files.

## Closeout and commands

| ID | Current experiment directory | Status | Result |
|---|---|---|---|
| TS-T297 | Testing/TS-T297_original-repeatability | PASS | Four original fixed-state workloads passed. |
| TS-T298 | Testing/TS-T298_simd-repeatability | PASS | Four SIMD fixed-state workloads passed. |
| TS-T300 | Testing/TS-T300_metal-public-source-audit | INCOMPLETE | Exact historical copies verified. Wrapper and native file provenance still unresolved. |
| TS-T301 | Testing/TS-T301_backward-accumulation-isolation | PASS | Native boundary and bounded rounding mechanism reproduced. |
| TS-T302 | Testing/TS-T302_continued-training-equivalence | INCOMPLETE | Eight ten-step runs and development evaluation completed. The screen flagged review findings. |
| TS-T303 onward | Unallocated | DEFERRED | Public clean GPU build, independent inference, training qualification, integration and optimization await their respective gates. |

The publication base is `d215d886b5e4ef603f1191381795959235b826b6`. The experiments use the recorded local runtime from main at `7d53742518d61ca4a1da96ada4a1df3c5d20f2af` with independently checked native and checkpoint digests. The research branch is `experiment/ts-t301-backward-isolation`. GPU launches used the four spaced and eight immediate readings below 30%. The reports and compact evidence are public. The GPU runners also require the local native source and binaries, historical diagnostics, and Bonsai fixtures.

Use fresh run directories under their assigned Testing IDs. Set TMPDIR, TMP, TEMP, XDG_CACHE_HOME and MPLCONFIGDIR to existing writable directories under the current experiment before running the commands. Obtain a fresh calm record using the historical monitor.

~~~sh
python -B diagnostics/metal_native_child_sort_v1/monitor.py --output "$NEW_CALM_DIRECTORY"
python -B Testing/run.py Testing/TS-T297_original-repeatability/repeatability.py --arm original --output "$ORIGINAL_RESULTS" --stability "$CALM_JSON"
python -B Testing/run.py Testing/TS-T297_original-repeatability/repeatability.py --arm simd --output "$SIMD_RESULTS" --stability "$CALM_JSON"
python -B Testing/TS-T297_original-repeatability/analyze.py "$ORIGINAL_RESULTS" "$SIMD_RESULTS" --output "$COMPARISON_JSON"
python -B Testing/run.py Testing/TS-T301_backward-accumulation-isolation/contributions.py --output "$CONTRIBUTION_RESULTS" --stability "$CALM_JSON"
python -B Testing/run.py Testing/TS-T302_continued-training-equivalence/continued.py --arm "$BUILDER" --output "$CONTINUATION_DIR" --stability "$CALM_JSON"
python -B Testing/run.py Testing/TS-T302_continued-training-equivalence/evaluate.py --output "$DEVELOPMENT_EVAL_DIR" --stability "$CALM_JSON"
~~~

The native-boundary replay within the original fixed-state run also uses `PYTHONPATH=Testing/TS-T301_backward-accumulation-isolation` and `--native-output` with a fresh TS-T301 subdirectory. Use the arm order and exact acceptance screen in the TS-T302 manifest. Additional training decisions need a prospectively defined practically meaningful quality margin and a larger original control sample. Resolve file provenance independently before proceeding with the public clean GPU build and inference qualification.
