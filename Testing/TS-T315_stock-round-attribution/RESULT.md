# TS-T315 · Stock camera-round attribution

December 14, 2026 Pacific. [Frozen question](PROTOCOL.md) and [GPU-only scheduling amendment](READINESS.md). Original engine, 780×520, 12 fixed development views, no final views. The −0.25 dB floor is relative to each camera's sealed post-prune 3,000 PSNR. Equality clears. Diagnostic completion confers no quality, speed, training extension or release approval.

## Execution and recovery

The first continuous training attempt deferred at the historical process watch. The resumed arm's first attempt passed four spaced checks, then saw 88–100% across all 40 immediate readings. Both exited before training. See [continuous](continuous-train-01-deferred.json) and [resumed](resumed-train-01-deferred.json) reviews. Keep all attempts. Use fresh suffixes and separate leases for subsequent runs. The exact source revision is [575615f](https://github.com/KingdomDesignsConsulting/triangle-splatting/commit/575615f23ca7e4c2b7598210b1957543cb637696).

Historical invocation from the physical checkout with the triangle_splatting interpreter and scratch, caches and temporary directories confined to the experiment. Verify controller fd2d39d34eb9cd0e833fc09c2cd4d21ba552d19d2449060ae4fa048a96cb10db and the scorer below. Run each line separately only after its dependencies pass. The resumed launch required a verified continuous endpoint miss and independent readback.

```sh
id=Testing/TS-T315_stock-round-attribution
c=Testing/worktrees/overnight-4k-to-6k-20261211/$id/controller.py
scorer=eaccf9b55112eb55ccf84801c07f506e62df6ef9a74757ffe91332b37d82d089
python -B Testing/run.py "$c" train --role continuous --run continuous-train-02
python -B Testing/run.py "$c" score --role continuous --run continuous-score-01 --training-run continuous-train-02 --receipt-sha256 8a6b72fd5e75a9ff3e5e4f66a320e540992c951d3970853d488922426c095d8e --scorer-sha256 "$scorer"
review="$PWD/$id/verifier-20261214/continuous-score-01-review.json"
python -B Testing/run.py "$c" train --role resumed --run resumed-train-02 --review "$review" --review-sha256 41e079c19491750683f477bd56f1a9749fe59d43260c4228f081bdcec5c7bdbd
python -B Testing/run.py "$c" score --role resumed --run resumed-score-01 --training-run resumed-train-02 --receipt-sha256 38fe163b3efa67af6e5e9a98def873a0d819bb10fa73e54bc0753895f5b73637 --scorer-sha256 "$scorer"
```

Each 939-step run matched its own historical sampler. Both restored 35 tensors exactly and retained the stock terminal optimizer skip. The population changed from 127,919 to 123,692 continuous and 123,700 resumed. Training took 175.83 and 175.53 s, with peak RSS 2,619,899,904 and 2,515,845,120 bytes. The [continuous receipt](continuous-train-02-receipt.json) and [resumed receipt](resumed-train-02-receipt.json) include sampled device allocations and checkpoint digests. Treat these as resource observations only.

## Diagnostic PASS · 4K quality still fails

DSCF5566 PSNR change in dB from post-prune 3,000. Both 3,000 and 3,061 reference metric sets replayed with zero maximum discrepancy. The full evaluations hash to 76f1d4655d83358c5bb3c0275958800094c9865fb6448e9511f09bff2d98b961 and 8d2f5c47bad16adff385f19544bec7d791a857b08f7bcaea7f9bb597ac66b4d8.

| Step | Continuous | Resumed |
|---|---:|---:|
| 3,061 | −0.23923 | −0.24060 |
| 3,315 | −0.31206 | −0.31253 |
| 3,570 | −0.66048 | −0.67160 |
| 3,825 | −0.65940 | −0.69004 |
| 4,000 before prune | −0.50601 | −0.51532 |
| 4,000 after prune | −0.50943 | −0.51889 |

Both first missed in (3,061, 3,315] and stayed below at each subsequent sample. The other five views below at 3,061 all recovered in both runs. DSCF5697 and DSCF5776 cleared by 3,315. DSCF5644 and DSCF5802 cleared by 3,570. DSCF5828 cleared at 3,315, missed at 3,570 and cleared again at 3,825. No other development view missed at pre-prune 4,000.

During the first crossing interval mean PSNR across 12 cameras rose 0.3655/0.3669 dB. Even DSCF5566 detail MAE and fine relative error fell. The grid cell x [260,390), y [312,416) added 127.44/131.82 millionths of full-frame MSE against net increases of 149.31/147.50 millionths. Those are 85.4%/89.4% of signed net change but only about 32% of gross increases because other regions improved. The largest decline occurred over 3,315 to 3,570 at −0.34842/−0.35907 dB. That cell contributed just 16.0%/14.0% of this second net increase. Detail and fine errors rose. The terminal prune cost only 0.00342/0.00357 dB. Keep it fixed.

Both step logs show DSCF5566 at 3,099, 3,416, 3,766 and 3,947. This observation cannot identify a causal update or exclude intervening recoveries. Next, freeze paired stock probes immediately before and after 3,099 and 3,416 and between these visits, retaining the same controls and round endpoints. Distinguish a drop on a camera's own update from loss during intervening updates before selecting a single matched intervention. Avoid special treatment for that camera or cell. TS-T310 stays on HOLD.

## Review

Per-camera PSNR, detail MAE and fine-error changes plus signed grids for both comparisons are in [continuous metrics](continuous-metrics.json) and [resumed metrics](resumed-metrics.json). The [continuous](continuous-results.json) and [resumed](resumed-results.json) summaries record run details. Independent CPU readbacks verified training, all metric deltas and 360 tile contributions per arm against saved RGB. A second reviewer checked scoring separately. These are reviews of the same runs.

| Arm | Training | Scoring | Second review |
|---|---|---|---|
| Continuous | [receipt check](continuous-train-02-review.json) | [grid check](continuous-score-01-review.json) | [score check](continuous-score-01.json) |
| Resumed | [receipt check](resumed-train-02-review.json) | [grid check](resumed-score-01-review.json) | [score check](resumed-score-01.json) |
