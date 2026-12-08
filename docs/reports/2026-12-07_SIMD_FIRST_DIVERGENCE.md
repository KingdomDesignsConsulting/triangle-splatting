# Metal SIMD first-divergence investigation

December 7, 2026 · TS-T296–TS-T300

## First divergence

The unchanged stock training loop ran from the Bonsai step-2500 full-state checkpoint. A runtime probe synchronized and captured model, Adam, camera, and RNG state before forward. It recorded rendered tensors and each scalar loss after forward, all six gradient groups after backward, and parameter and Adam-state tensors after the update. Each diagnostic arm verified 35 restored tensors. The probes were synchronized for correctness and provide no performance measurement.

| Test | Original repeat | SIMD repeat | Cross-implementation |
|---|---|---|---|
| Step 2501 | Pre-state and forward bitwise exact. Maximum gradient delta 6.91e-9 in the one-step window. | Pre-state and forward bitwise exact. Maximum gradient delta 1.04e-8. | Pre-state and forward bitwise exact. Maximum gradient delta 1.50e-8. |
| Step 2502 with independently updated inputs | 53 RGB channels outside tolerance, maximum RGB delta 1.42e-5. | 3 RGB channels outside tolerance, maximum RGB delta 7.81e-6. | 4–50 RGB channels outside tolerance, maximum RGB deltas 9.86e-6 to 1.42e-5. |
| Step 2502 from the same frozen step-2501 state | — | — | Pre-state, forward tensors, and loss bitwise exact. Maximum gradient delta 7.86e-9. All captured values passed tolerance. |

At step 2501, backward was the first stage with bitwise differences in all six parameter groups. The largest gradient difference was in triangle vertices. Every first-step comparison remained within the existing tolerances. Independent step-2502 inputs had different model and Adam tensors. Camera intrinsics, tensors, background, RNG, learning-rate options, and recorded structural state agreed. With those independently updated inputs, the first out-of-tolerance stage was forward in all six pairs. Total loss was bitwise equal in each of those pairs at that step.

In four of the six step-2502 pairs, nine triangle-vertex gradient values exceeded tolerance. The maximum was 7.21e-5. Those pairs included an original repeat, an SIMD repeat, and cross-implementation pairs. Seven updated parameter values exceeded tolerance in those same pairs. A separately restored shared checkpoint removed the forward differences on camera DSCF5748. The observed sequence supports inherited training-state drift. The specific backward kernel or floating-point accumulation mechanism producing the first bitwise difference is still unisolated.

Gradients were compared at absolute tolerance 1e-6 and relative tolerance 1e-5. Forward and optimizer comparisons retained absolute tolerance 2e-6 and relative tolerance 2e-5. The two short windows used two original and two SIMD executions each, plus one original/SIMD frozen-state replay pair. This is too narrow to define a qualification envelope across cameras or training phases.

## Adam replay

The CPU single-tensor Adam path independently replayed the four step-2501 updates using each captured gradient, the original checkpoint's parameters and moments, and that arm's scheduled learning rates. The configuration used beta values 0.9 and 0.999, epsilon 1e-15, and zero weight decay. No captured parameter, moment, or counter value exceeded tolerance. The maximum parameter difference was 9.54e-7. This establishes that the first-step observed updates can be reproduced from the captured inputs and actual optimizer configuration.

## Renderer source and private build

The full embedded Metal program in the installed production binary matched the local Objective-C++ source. The full program in the isolated SIMD binary matched the output of the verified candidate generator. A separate private host build compiled the baseline wrapper and imported 13 exports under Python 3.11.16 and PyTorch 2.4.0. The rebuild's embedded Metal program also matched. Its SHA-256 is `a66e72fe8bcf0ca1c8f4ddc0734429214a880cd53e7983485ec2516d4194338f`.

The active Python Metal wrapper and Objective-C++ source are local to the existing checkout. The pinned upstream Python wrapper carries attribution under two project license files. The local wrapper lacks those notices, and its file-level provenance still needs to be established before publication. This was a private host compile and import. It did not exercise GPU kernels from the rebuild or qualify a public clean checkout.

## Phase status

| ID | Status | Result |
|---|---|---|
| TS-T296 | PASS | Located the first bitwise difference at step-2501 backward and the first tolerance crossing at step-2502 forward after state drift. Shared-state replay restored forward identity. |
| TS-T297 | INCOMPLETE | Original-repeat variation measured through two steps. A broader fixed-state and continued-training baseline is needed. |
| TS-T298 | INCOMPLETE | SIMD-repeat and cross-implementation variation measured. Training acceptance remains open. |
| TS-T299 | PASS | All four first-step Adam replays passed with the existing tolerances. |
| TS-T300 | INCOMPLETE | Active native source matched both installed programs. Private host build passed. Public source provenance and attribution remain open. |
| TS-T301 onward | DEFERRED | Clean public build, independent inference qualification, integration, and downstream optimization await their prerequisites. |

## Reproduce the fixed-state replay

Run from the project root with the trained Bonsai fixture, local renderer, and historical runners available. The shared replay requires a completed original one-step run at `Testing/TS-T296_training-first-divergence/step1-original-a`. Use a fresh output directory and a fresh calm record. The four spaced and eight immediate GPU-utilization checks precede the work. Project output, caches, and temporary files stay under the versioned experiment.

~~~sh
d="$PWD/Testing/TS-T296_training-first-divergence"
export TMPDIR="$d/tmp" TMP="$d/tmp" TEMP="$d/tmp" XDG_CACHE_HOME="$d/cache" MPLCONFIGDIR="$d/cache"
python -B diagnostics/metal_native_child_sort_v1/monitor.py --output "$d/replay-calm"
for arm in original simd; do
  python -B Testing/run.py Testing/TS-T296_training-first-divergence/probe.py \
    --arm "$arm" --output "$d/replay-$arm" --stability "$d/replay-calm/calm.json" \
    --steps 1 --frozen-step2501 || break
done
python -B "$d/compare.py" --iteration 2502 --output "$d/replay-comparison.json" \
  "$d/replay-original" "$d/replay-simd"
~~~

Next, freeze a multi-camera repeatability protocol with enough baseline draws to estimate the original within-renderer envelope. Instrument the affected vertex-gradient entries around step 2502 to identify the accumulation path. Complete the source provenance audit before publishing an installable renderer and running clean-checkout inference tests.
