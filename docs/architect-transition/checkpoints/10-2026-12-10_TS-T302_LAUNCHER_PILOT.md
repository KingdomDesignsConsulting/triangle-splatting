# TS-T302 two-arm Metal launcher pilot

December 10, 2026 · Existing TS-T302 launcher scope · PASS for launcher integration

One host approval installed the six scripts from `d446417f9e6d3fabdf2f0ce35f4c027e2a8e05dd`, froze the manifest and ran both arms sequentially on the Mac. The GitHub research branch was fetched before installation. The historical dirty main was preserved. The [compact pilot evidence](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/launcher-pilot-20261210.json) records checkpoint and receipt digests. Model bytes, run logs and private inputs remain in the local campaign under `Testing/TS-T302_continued-training-equivalence/campaign-launcher-pilot-20261210`.

## Observations

Fifteen Python tests passed in Python 3.11.16 and PyTorch 2.4.0. The four spaced utilization readings were 22%, 9%, 8% and 13%. Each arm passed eight immediate samples below 30%, with maxima of 9% for original and 8% for SIMD. The campaign validator exited zero after independently rereading the completed receipts.

| Measure | Original | SIMD |
|---|---:|---:|
| Completed updates | 10 | 10 |
| Exactly restored tensors | 35 | 35 |
| Candidate tile-list calls | 0 | 10 |
| Final population | 142,192 | 142,192 |
| Final Adam state counter, each of six groups | 2,508 | 2,508 |
| Final recorded loss | 0.0556766726 | 0.0556766950 |

No structural change was recorded. The maximum paired total loss difference over the ten steps was 4.47e-8. The maximum final parameter difference was 3.21e-4 in opacity. No parameter group exceeded the corresponding maximum absolute difference from the six pairs of four historical original repeats; the largest RMS difference was 1.91e-6. The historical runs provide descriptive context only. This result validates the launcher, real builder dispatch and receipt chain for one pair. There was no PSNR evaluation, timing comparison or final-view evaluation. TS-T302 training equivalence remains INCOMPLETE.

## Verify the local pilot again

```sh
prototype=Testing/TS-T302_continued-training-equivalence
campaign="$prototype/campaign-launcher-pilot-20261210"
python3 -B "$prototype/validate_campaign.py" "$campaign" \
  --manifest-sha256 9d1826e81f055b987874c307162e56740ea5d8ca600e65a24a698346d3bc4ee7
```

The next gate is a prospectively bound evaluator smoke test that opens only the two sealed pilot checkpoints, renders the three training cameras with the original renderer and verifies the per-checkpoint PSNR receipt. The existing evaluator explicitly requires 16 balanced blocks. Exercise its rendering path separately before registering and running the confirmation, and preserve the strict denominator in its scorer.
