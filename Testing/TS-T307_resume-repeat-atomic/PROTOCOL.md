# TS-T307 three-block post-prune restart screen

Frozen before new GPU observations. Each block independently repeats the original renderer from the sealed TS-T306 step-1500 fixture, at the existing nominal 3,000-step horizon. The original process continues through 2,061 and emits its own atomic generation at the actual post-prune step-2000 callback. Three fresh original-renderer arms in that block restart from those exact bytes. Legacy A and B call the unchanged reader and the atomic arm verifies the externally pinned generation seal before invoking that same reader. Fresh arms run in the order fixed by the controller. The uninterrupted producer always comes first. Comparisons remain within block.

All three complete blocks are required. Every arm must restore 35 tensors exactly, and resumed arms must share the producer's own sealed SHA-256. Verify the structural checks, Adam counters and updates, camera order and queue, refill at 2041, topology, SH, RNG and finite state. Record all losses and model/moment drift as diagnostic comparisons in the completed receipts.

Evaluate DSCF5592, DSCF5750 and DSCF5828 from the frozen development list using the original renderer. Bind actual images, checkpoints and engine digests. Render the first checkpoint twice and report the evaluator's own variation. Each atomic versus continuous block must have mean PSNR delta strictly greater than −0.01 dB and every camera delta at least −0.05 dB. These are the previous project screen's practical engineering bounds, used here as a bounded resume advancement screen. The scorer reports all role contrasts, including original restart-repeat spread. Wide repeat spread or evidence of an atomic-specific difference warrants review before extending the run. The three-block diagnostic cannot estimate a population-wide effect. All 37 final views remain sealed.

With Splat-Apple and Flash-iOS sharing the Mac, take four spaced GPU readings and the existing eight immediate readings below 30% before each arm. A detected Splat-Apple compute command before dispatch or during a Triangle Splatting child defers the owned attempt. Only the owned process group may be stopped, and partial evidence remains in its attempt directory. A GPU-constrained or incomplete matrix supplies no quality verdict.

Run from the physical Triangle Splatting checkout with the verified conda Python. Set the campaign path under this registered experiment.

```sh
PYTHON=/opt/homebrew/Caskroom/miniconda/base/envs/triangle_splatting/bin/python
experiment=Testing/TS-T307_resume-repeat-atomic
campaign="$PWD/$experiment/campaign-repeat-20261211"
"$PYTHON" -B Testing/run.py "$experiment/controller.py" freeze "$campaign"
"$PYTHON" -B Testing/run.py "$experiment/controller.py" run "$campaign" \
  --manifest-sha256 "$manifest_sha" --deadline-utc "$deadline_utc"
"$PYTHON" -B Testing/run.py "$experiment/verify_replay.py" "$campaign" \
  --manifest-sha256 "$manifest_sha"
```

Use the exact manifest digest printed by freeze. The UTC deadline leaves time before handoff for independent readback and closeout. Raw payloads and full traces stay in the physical checkout.
