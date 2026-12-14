# Draft TS-T302 campaign evaluation and paired PSNR screen

December 9, 2026 · Implementation draft under existing TS-T302 scope

The Mac session disconnected before a process could be launched. The fork head at the start of this pass was `5681c2b2c0c0c38370f0a0db51a79393b411120d`. This pass adds evaluation and scoring drafts beside the existing receipt validator. No host writes, GPU work, experiment registration, or new measurements occurred.

## Evidence review

The 31 published measures in [summary.json](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/summary.json) reproduce all eight of the historical original-range flags. The three absolute SIMD-versus-original median PSNR declines are 0.00001030, 0.00000321 and 0.00002473 dB. The largest excursion below an original control minimum is 0.00000585 dB. These exploratory numbers provide context for the proposal, not fresh confirmation. TS-T302 remains INCOMPLETE.

## Draft confirmation design

Freeze the block order, named primary original and variability original, checkpoint, source and image hashes, camera membership, numerical controls and resource budget before observing outputs. In each of 16 blocks, run one primary original (P), one variability original (V) and one SIMD candidate (S). A balanced example uses `PVS PSV VPS VSP SPV SVP` twice, followed by `PVS PSV VPS SVP`. The resulting first/second/third position counts are P = 6/5/5, V = 5/6/5 and S = 5/5/6. This is a checked example, not the final launch order. Freeze an independently randomized ordering of the selected 16 block permutations and retain the randomization receipt.

The primary endpoint is the paired mean PSNR difference across the three development cameras within each block. Count strict wins above −0.01 dB. Require at least 12 of 16 wins and no observed paired camera difference below −0.05 dB. Exact mean-margin ties count as losses. Exact camera-floor ties meet the observed floor. The original-repeat differences use V minus P and remain descriptive. For independent blocks with a win probability of at most one-half, the one-sided calibration is 2,517/65,536, or 3.8406%. The observed camera floor is a separate sample-level screen. These thresholds are the proposal in ADR-013. They do not establish equivalence or justify production promotion. Independence requires one fresh process per arm, the same restored model, Adam, camera, and RNG state, prospective order, and evidence that block clustering or load drift did not compromise the comparison.

The design has 48 ten-step runs. Previous checkpoint sizes imply roughly 5.21 GB for final state bytes alone. Measure storage and execution costs from a separately identified pilot, freeze a cap before confirmation, and keep timing and diagnostic capture in separate runs. A deferred launch retains its evidence and cannot silently shrink the block denominator. Final 37 views stay sealed. Follow the first-window result with a newly registered longer confirmation at a different verified state if warranted.

## Data flow and remaining runner integration

1. The launch adapter checks the frozen campaign digest, split and training image identities, runner and engine digest, and the registered physical root. It uses a fresh process per arm and records the actual builder digest, slow-check UTC, original and immediate gate samples, restored state, exact iteration/camera/structure sequence, loss components and per-group gradient evidence. It publishes the final checkpoint and hash-bound run receipt only after successful completion. Any missing group or structural event needs a prospective contract decision before evidence collection. The existing [preflight](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/validate_campaign.py) validates those receipts.
2. The [evaluation draft](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/evaluate_campaign.py) takes the explicit campaign path, requires the preflight, independently rechecks the split and the three training-camera identities, verifies pinned local evaluator sources and the original engine, and opens a fresh per-attempt result directory. It rehashes the exact checkpoint bytes passed to weights-only deserialization and uses the original renderer for every arm under a separate GPU gate. It writes ordered PSNR rows bound to their actual checkpoint digests. The legacy evaluator remains the historical reproduction path.
3. The [scoring draft](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/score_campaign.py) checks all 16 three-arm blocks, positional balance, run and camera sets, the successful evaluation receipt and checkpoint digests. It calculates the strict paired PSNR rule and retains per-camera candidate and original-control differences. This is the quality screen. Structural, exact-restore, forward/gradient/optimizer, resource and independent repeat checks remain separate.

The earlier preflight was tested on the Mac before this session. For this pass, an independent in-memory arithmetic check outside Python reproduced the historical flags and the proposed score for 11 versus 12 wins, exact mean ties, exact and below-floor differences, and an incomplete campaign. The new Python files and synthetic unit tests have not run because the Mac execution environment was unavailable. Review launcher imports, paths, source digests and receipts on the Mac before relying on this draft. Keep the TS-T302 prototype in its registered directory. The distinct confirmation needs its own registered directory and an explicit ID/root binding in its launcher. No TS-T303 reservation was made.

## Commands after local synchronization

From the physical checkout, use the existing project Python and registered prototype paths. The first command is CPU-only. The latter two require a completed campaign, an integrated receipt producer, and a fresh calm record for rendering.

```sh
prototype=Testing/TS-T302_continued-training-equivalence
python3 -B "$prototype/test_score_campaign.py"
python -B Testing/run.py "$prototype/evaluate_campaign.py" \
  "$CAMPAIGN_DIR" --manifest-sha256 "$FROZEN_MANIFEST_SHA256" \
  --stability "$CALM_JSON" --evaluation-id eval-01
python3 -B "$prototype/score_campaign.py" \
  "$CAMPAIGN_DIR" --manifest-sha256 "$FROZEN_MANIFEST_SHA256" \
  --evaluation-id eval-01
```
