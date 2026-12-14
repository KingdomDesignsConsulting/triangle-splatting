# TS-T305 longer-window confirmation

December 10, 2026 Pacific · Prospective manifest frozen before GPU observations

TS-T303 passed a 10-step development-image qualification at step 2500. TS-T305 starts from a separately verified historical Bonsai state at step 1500 with 180,268 triangles, SH degree 1, and every Adam counter at 1,499. The pinned start snapshot is `5ff6f69574559de278ae36b9de83b3f41220440175c0861e280835f757fcafd2`. The 50-step evaluation window ends at 1550 with fixed topology and SH degree, and plans 50 actual Adam updates ending at 1,549 per group.

CPU replay independently reproduced the 50 ordered historical camera choices and the 255-camera refill order. Each arm now verifies the live refill list and per-step camera order, pending camera count and digest, refill flag, loop flags, population and Adam counters. The queue is empty after 1530, refills at 1531, and has 235 entries after 1550. None of the three scoring cameras occurs in this continuation window. They remain development views drawn from the original training split. The 37 final views remain sealed. The evaluator's bounded read is 160 MiB to accommodate this larger ~137 MB population, with exact sealed sidecar size and checkpoint digest verification before loading.

The prior PSNR rule and balanced 16 blocks with two original arms and one SIMD arm remain fixed. Seed 30520261210 fixes slot order and gives 8/8 relative SIMD precedence against each original role. Require at least 12 of 16 strict paired-mean wins against −0.01 dB, and a minimum observed paired camera delta of −0.05 dB. Evaluate all 48 states with the original renderer. Sixteen CPU contract tests and exact historical camera replay passed before registration.

The controller defers on a busy spaced GPU sample and retries with a fresh gate. Immediate per-arm deferrals may retry once in the same frozen slot. Evaluation readiness deferrals may retry in a fresh output directory. Preserve all deferrals and stop before launch when the remaining budget cannot support the proposed work. This is an exploratory qualification across two Bonsai snapshots on one host, with no performance benchmark or final-view scores.

Frozen manifest SHA-256 `7555bc655fdd8707a142f943e18e8b322271b7e2bd817f6127f4c3dd1bc94bb8`.

```sh
experiment=Testing/TS-T305_longer-training-confirmation
campaign="$experiment/campaign-longer-20261210"
python -B "$experiment/confirmation.py" run "$campaign" \
  --manifest-sha256 7555bc655fdd8707a142f943e18e8b322271b7e2bd817f6127f4c3dd1bc94bb8 \
  --deadline-utc "$DEADLINE_UTC"
```
