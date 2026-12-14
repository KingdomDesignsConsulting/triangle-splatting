# TS-T303 first-window SIMD training confirmation

December 10, 2026 Pacific · **PASS for the frozen ten-step development PSNR screen**

All 48 training runs completed in the 16 prespecified blocks. Each block had a primary original arm, a second original arm to estimate repeat variability, and one SIMD arm. The same original Metal renderer evaluated all 48 checkpoints on the three frozen training cameras, generating 144 PSNR measurements. An independent reader rehashed the sealed checkpoints and receipts, verified the GPU gates and actual builder counts, and recomputed every score using decimal arithmetic. [Compact result and evidence identities](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T303_simd-training-confirmation/confirmation-result-20261210.json)

| Prespecified criterion | Observed | Result |
|---|---:|---|
| Blocks with mean SIMD-minus-original PSNR strictly above −0.01 dB | 16 of 16, with 12 required | PASS |
| Worst observed paired camera delta at least −0.05 dB | −0.000029745351654 dB, DSCF5828 in block 3 | PASS |
| Completed, validated slots | 48 of 48 | PASS |
| Exact restore and training structure | 35 tensors per arm, retained 142,192 triangles, and Adam counter 2,508 in all six groups | PASS |

The mean of the 16 paired block differences was −0.0000016667 dB. Individual block means ran from −0.0000109938 to +0.0000136518 dB. The second-original versus primary-original camera differences ranged from −0.0000249031 to +0.0000332041 dB. These original repeats are descriptive. Candidate tile-list dispatches were zero in the 32 original runs and 160 in the 16 SIMD runs.

## Execution and scope

The first readiness deferral came at 92% before slot 10. The nine completed slots remained sealed. Slot 10 began about 22 minutes 54 seconds after slot 9 completed. Later spaced-window contention was recorded and waited out without changing the 48-slot order. The first evaluation attempt deferred before rendering when the immediate gate failed. The successful evaluator's spaced samples were 25%, 12%, 24% and 10%, and its eight immediate samples were 15%, 29%, 12%, 22%, 28%, 13%, 27% and 0%. The paused windows and failed evaluator receipt remain in the checkout. The [continuation](14-2026-12-10_TS-T303_CONTINUATION.md) and [evaluator recovery](15-2026-12-10_TS-T303_EVALUATOR_RECOVERY.md) were recorded before viewing PSNR.

This result covers one Apple Silicon host, the frozen Bonsai step-2500 checkpoint, ten updates, and the development view set. The time gap and single-host conditions limit generalization. The 37 final views are still sealed. The diagnostic runs supply no performance benchmark. Broad training qualification requires a prospectively registered longer comparison at another verified state. Public Metal source clearance remains separate.

## Reproduce the score

```sh
experiment=Testing/TS-T303_simd-training-confirmation
campaign="$experiment/campaign-confirmation-20261210"
python -B "$experiment/score_campaign.py" "$campaign" \
  --manifest-sha256 d0ddd2f419221a7bfe4aff2465d30c3e082b7d8342dd5c56ebc359e047a4559c \
  --evaluation-id eval-confirmation-02
```

Raw checkpoint bytes, progress logs and render evaluation receipts remain in the project checkout. GitHub retains compact digest-bound evidence and the frozen source. No owned job remained active at closeout.
