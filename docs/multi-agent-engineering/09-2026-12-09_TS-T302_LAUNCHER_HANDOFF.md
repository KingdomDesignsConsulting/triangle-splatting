# TS-T302 launcher handoff

December 9, 2026 · CPU-verified launcher draft in the existing TS-T302 scope

The Mac shell was reachable again. The configured writable folder was still absent and the physical checkout had its historical dirty main and local research ref. The GitHub evaluation draft was read from the fork and compiled in memory on the Mac without touching the checkout. Its 15 receipt and scoring tests passed. These are synthetic Python tests, not a Metal execution receipt.

## Launcher

[launch_campaign.py](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/81e09cfeef8be125765aec55c34edce5ff1ae27b/Testing/TS-T302_continued-training-equivalence/launch_campaign.py) runs one named arm per process using the private historical trainer. The adapter uses the already injected gradient and step hooks. It leaves the instrumented function bytes and their checkpoint source binding intact. The generated no-profile training protocol must match its prospectively pinned digest before the gate opens. On the verified historical options, changing the profile from basic to none yields SHA-256 `a30b0f1b7306fe111ba0c2929261cb58f7e5f51948c0041589165abf6b7a7c85`. Recompute it if the effective protocol differs.

The runner records full finite-gradient summaries and the five active loss terms at each update. It verifies the known structural schedule, checks parameter identities and actual Adam counter increments, and compares the enriched step sequence to the trainer's original step output. The original JSONL, step snapshot and completed-step records are retained. The updated validator requires their agreement with hash-bound `step_diagnostics.json`. Timing requires a separate run with diagnostic capture disabled.

The launcher derives the ten-camera plan from the pinned checkpoint's pending queue and private Python RNG clone. A CPU read of the checkpoint reproduced DSCF5795, DSCF5748, DSCF5836, DSCF5831, DSCF5588, DSCF5740, DSCF5707, DSCF5692, DSCF5587 and DSCF5600 in all eight historical arms. An independent reviewer reproduced the same camera sequence. A synthetic CPU rehearsal wrapped a real six-group Adam update and rejected an injected SH change. The mask group uses a zero learning rate in the historical protocol. The counter check is an Adam state-update check and does not assert a nonzero parameter displacement.

The checked slow gate timestamp comes from the historical monitor's actual freshness check. The fixed candidate is loaded after readiness succeeds, its loaded module hash is checked, and its tile-list dispatches must cover the captured steps. The per-campaign lock serializes its launches. It does not substitute for an exclusive project GPU lease and the fresh calm probe. A failed or deferred attempt stays in its named attempt directory. Only a successfully completed, sealed directory is renamed into the frozen run slot. A retry uses a fresh attempt ID.

## First execution after checkout synchronization

Use a campaign directly below the registered TS-T302 prototype directory, precreated `cache` and `attempts` children, and a frozen manifest with the existing receipt and evaluation fields. In addition, populate `launcher_runtime_sha256` with the files enumerated in the launcher's `RUNTIME` tuple and pin the launcher's own hash as `inputs.runner`. Keep raw outcomes and private inputs local. Start with a named two-arm pilot after access returns. Its purpose is to exercise actual gradients, restore, GPU gates, builder dispatch and receipt format. The 16-block scorer requires a separate registered confirmation and is not part of that pilot.

```sh
prototype=Testing/TS-T302_continued-training-equivalence
python3 -B "$prototype/test_validate_campaign.py"
python3 -B "$prototype/test_score_campaign.py"
python -B Testing/run.py "$prototype/launch_campaign.py" \
  "$CAMPAIGN_DIR" --manifest-sha256 "$FROZEN_MANIFEST_SHA256" \
  --run-id "$RUN_ID" --attempt-id attempt-01 --stability "$CALM_JSON"
```

The private Torch 2.4/MPS invocation, real loss and gradient evidence, extension dispatch, gate handling during a run, and final artifact publication still require the local pilot. No new ID, GPU launch, Drive upload or production change occurred. TS-T302 remains INCOMPLETE.
