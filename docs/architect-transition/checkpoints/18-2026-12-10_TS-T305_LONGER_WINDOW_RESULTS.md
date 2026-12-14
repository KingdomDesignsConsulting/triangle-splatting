# TS-T305 longer-window SIMD training confirmation

December 10, 2026 Pacific · **PASS for the frozen 50-step development PSNR screen**

All 48 training runs sealed and all 144 development PSNRs were finite. The original renderer evaluated every state. Independent readback rehashed the sealed artifacts and reproduced all 16 Decimal paired-block scores. [Compact evidence and receipt identities](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T305_longer-training-confirmation/confirmation-result-20261210.json)

| Gate | Criterion | Observed |
|---|---|---|
| Paired block PSNR | At least 12 block means strictly above −0.01 dB | **16 of 16** |
| Observed camera floor | Every paired camera delta at least −0.05 dB | **−0.00684979723324 dB** worst, DSCF5828 in block 6 |
| Integrity and exact restore | All runs validated and 35 tensors restored per arm | **48 of 48** |
| Live sampler and effective updates | One refill at 1531, 50 optimizer updates, constant population | **Verified on all 48 runs** |

The mean of the 16 paired block deltas was **+0.0011949344 dB**, and the block means ranged from −0.0017098482 to +0.0044441931 dB. Original-repeat camera deltas ranged from −0.0070448111 to +0.0064921269 dB. The worst candidate camera and the worst original-repeat camera were both DSCF5828 in block 6. The original-repeat ranges provide descriptive context. The result supports bounded noninferiority on the frozen screen.

All arms used the verified 1,500-step state with 180,268 triangles and SH degree 1. Per-step receipts include the full pending camera queue digest, loop flags, finite gradients and all six optimizer counters. The live camera queue refilled once at 1531 on DSCF5590, and had 235 pending cameras at 1550. Each final Adam counter was 1,549. The 32 original runs recorded zero candidate tile-list calls and the 16 SIMD runs recorded 800 in total. The training loop and topology remained fixed throughout the 50 updates.

## Execution evidence

The controller retained twelve busy spaced windows and continued in the original order. The final evaluator passed its spaced gate at 4%, 10%, 10%, and 0%, and its eight immediate readings were 2%, 7%, 3%, 3%, 4%, 3%, 0%, and 4%. No owned job remained active at closeout. The local checkpoint hashes, score, evaluation and validation digests are indexed in the compact evidence file.

TS-T303 and TS-T305 now cover two Bonsai states, two starting populations, and both ten- and fifty-step windows, including a sampler refill. These results use one host and the three fixed development views. The final 37 views remain sealed. Structural training, full-scene convergence, performance, and provenance of the historical Metal sources are separate qualification scopes.

## Verify the score from the sealed local campaign

```sh
experiment=Testing/TS-T305_longer-training-confirmation
campaign="$experiment/campaign-longer-20261210"
python -B "$experiment/score_campaign.py" "$campaign" \
  --manifest-sha256 7555bc655fdd8707a142f943e18e8b322271b7e2bd817f6127f4c3dd1bc94bb8 \
  --evaluation-id eval-confirmation-01
```
