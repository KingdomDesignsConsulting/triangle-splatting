# Overnight Triangle Splatting readiness and CPU results

December 10, 2026 Pacific · Leads and independent verification complete for launch readiness

- **TS-T302 evaluator smoke PASS.** Original-renderer evaluation delivered all six finite PSNR values on the three frozen training cameras. An independent reader reconciled the evaluator, camera manifest, checkpoint and both GPU receipts. Mean SIMD-minus-original difference was −0.0000040635 dB. The original 3K pre-prune fixture initializes a model and camera scaffold only. Held-out views remain sealed. Scope is evaluator operation. [Smoke receipt](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/evaluator-smoke-20261210.json)
- **TS-T303 technical GO.** Physical directory and map entries were verified unused before registration. Frozen manifest SHA-256 `d0ddd2f419221a7bfe4aff2465d30c3e082b7d8342dd5c56ebc359e047a4559c`. Seed 30320261210 reconstructs 32 original and 16 SIMD arms, each role occurs five or six times per position, and SIMD comes before and after each original role eight times. All 15 CPU contract tests passed. Independent review verified the source hashes and frozen camera identities. Observed available disk was 347 GiB. The plan budgets 35–45 minutes under calm GPU conditions, with a 75-minute allocation and an additional end-of-window buffer beyond any individual owned subprocess. A failed or ambiguous post-gate run ends the campaign as incomplete. A documented pre-GPU deferral may retry once in the same slot. [Frozen confirmation manifest](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T303_simd-training-confirmation/campaign-confirmation-20261210/campaign.json)
- **TS-T304 synthetic CPU milestone PASS.** On Python 3.11.16 and Torch 2.4.0, four filesystem and continuation checks passed. Exact six-group Adam/model/RNG/queue reload, a normal update, structural parameter rebind plus continuation, continued sampling across refill, pre-publication interruption and corruption, committed corruption fallback and fixture-binding rejection were exercised. This uses temporary same-filesystem staging, checked payloads and atomic generation rename. A post-rename directory fsync error calls for inspecting the named generation before retry. The toy prunes after an update. The actual Bonsai prune placement before the optional Adam call remains a separate integration test. [CPU test receipt](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T304_atomic-resume-cpu/cpu-test-01.log)
- **TS-T300 renderer review delivered.** Independent review supports the recorded quarantine scopes and reference compositing properties. Public renderer provenance remains INCOMPLETE. [Source disposition and behavior handoff](12-2026-12-10_TS-T300_PUBLIC_RENDERER_CONTRACT.md)

## Bonsai resume discriminator

Independent CPU checks reproduced the 3K prune mask. The retained 127,907 rows match all six post-prune parameter tensors bitwise. Keep-mask SHA-256 is `9afe3d708a6341a11261eed22534780478afc76a7ea49c264a9a03779283e0e8`. Using the frozen 2.5K pending queue and Python RNG, a reconstruction from the first full subsequent camera sweep independently matched the sorted-and-seeded shuffled training split. Both recoveries gave the same canonical refill digest `f5a0861d94b9d0531a6cee15ce58de470681c41a19d438763b40cc496be71bd1`. Replay matched 500 historical camera selections and the final checkpoint's queue and Python RNG. With 60 cameras already pending at 3K, the next refill is predicted at 3061. Historical CPU structural replay and sampler recovery establish an integration reference and supply no new 4K trajectory.

Before a real 4K quality comparison, register a matched original-renderer pair from the same verified earlier fixture under the same effective 4K horizon. Compare an uninterrupted control with the arm serialized and restored at the exact 3000 post-structure boundary. At 3000 record the prune mask, group rebinding, Adam call, effective update and counters separately. Continue at least through 3061, record refill ordering and exact restore state, and keep the final 37 cameras sealed. This paired run is required to test the live event ordering.

## Execution

From the physical research checkout with the same pinned Python and Torch runtime, run the already frozen manifest.

```sh
experiment=Testing/TS-T303_simd-training-confirmation
campaign="$experiment/campaign-confirmation-20261210"
python -B "$experiment/confirmation.py" run "$campaign" \
  --manifest-sha256 d0ddd2f419221a7bfe4aff2465d30c3e082b7d8342dd5c56ebc359e047a4559c \
  --deadline-utc "$DEADLINE_UTC"
```

The controller has a fresh campaign requirement, gates each arm and preserves ordered outcomes. If any scientific or receipt gate fails, retain the attempts and record the actual completed count. Scoring requires all 48 sealed slots. The published pilot and 15 preflight tests were verified before this confirmation design was frozen.
