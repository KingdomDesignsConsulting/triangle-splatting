# TS-T303 evaluator-only recovery

December 10, 2026 · All 48 training receipts passed. The evaluator deferred before drawing, so no PSNR data were available. The spaced check was 9%, 10%, 21% and 12%. The next 40 one-second samples peaked at 76% and reached seven successive readings below 30%. The attempt is retained and has no `evaluation.json` or score.

The recovery launcher verifies the pinned code and 48-slot validation identity. It retries only the unchanged original renderer and scorer. Every new evaluation has a new ID and fresh four-spaced/eight-immediate readiness. It waits without dispatch while the GPU is busy and retains each deferral. Only a pre-render readiness deferral can retry. Completed training slots, model inputs, depth settings, development cameras, and acceptance thresholds remain frozen.

Run `python -B Testing/TS-T303_simd-training-confirmation/finish_evaluation.py --deadline-utc "$DEADLINE_UTC"` in the authorized physical checkout. No training jobs are rerun.
