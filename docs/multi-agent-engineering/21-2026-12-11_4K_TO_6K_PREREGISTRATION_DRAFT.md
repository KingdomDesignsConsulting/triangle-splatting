# Preregistration draft — Bonsai 3,000 to 4,000 to 6,000 steps

Status is draft while the TS-T307 CPU and GPU checks and the model-weight preflight are pending. The original renderer, seed 0, and 255 training cameras are fixed. All 37 final views remain sealed.

## Schedule compatibility

Keep the production launcher and checkpoint loader unchanged. A versioned private successor should separate nominal iterations (3000, 4000, or 6001) from the requested end step, validate the requested end and checkpoint milestones, and preserve existing optimizer, pruning, and camera rules. Pin the train runtime, source parameters, actual renderer, data, and checkpoint binding. Keep position LR max steps at 30000, densification interval 1000, densify-from 999, densify-until 1001, and existing prune thresholds. The expected topology schedule is densification at 1000 and pruning at subsequent 1000-step boundaries. SH degree reaches 3 at 3000. If a historical checkpoint was saved with a different horizon, a new named input requires a recorded exact binding diff plus independent schedule and payload verification. The normal loader continues to require whole-binding equality.

## Phase A — 3K bridge with nominal 4000

Use the verified step-2500 fixture SHA-256 `2245b70246af13b83c56ad9d9da4aae2f191e083bee4d71dc24ac3f128333e00`. Test terminal-skip and extended-nominal Adam behavior from the same fixed pre-prune 3000 input. Require the same keep mask, all six retained parameter and moment slices, three stats resets, counters at 2997, and matching sampler, loop and RNG state. The expected call counts are zero and one, with zero effective updates in both. The unconditional 3000 terminal skip differs in control flow from an extended schedule. Carry a newly bound nominal-4000 original control and an exact fresh-process restart of its emitted 3000 generation through at least 3061 and the actual first refill. Continue only after independent exact-state and trajectory review.

## Phase B — Paired 4K quality comparison

Use the matched nominal-4000 lineages, with the same renderer and the same frozen 12 development views. Compare post-prune 3000 and post-prune 4000 artifacts. Retain 3500 and pre-prune states for diagnosis as budget permits. Expected step 4000 observation is DSCF5834 with 80 pending cameras and six Adam counters at 3996.

Use the prior project thresholds as proposed values and freeze them with the replicate and resource rules before evaluation. Require at least 5% relative detail MAE reduction, 3% fine-band relative-error reduction, detail improvement on at least 8 of 12 cameras, mean PSNR loss at most 0.05 dB, worst-camera loss at most 0.25 dB, mean SSIM loss at most .001, mean LPIPS increase at most .002, worst-camera detail MAE increase at most 10%. Evaluate project-local image bytes with pinned LPIPS weights and controlled cache paths. Verify those weights before calling this full gate executable. Report synchronized training time, RSS, relevant Metal allocation, and population alongside image metrics.

## Phase C — 6K recipe

If 4K passes, register nominal 6001 with effective stop 6000. Transfer the verified 4000 state only after testing the terminal-skip versus extended-call semantics from a fixed 4000 pre-prune state. If that bridge fails, prepare the 6001 recipe from an earlier verified fixture before any schedule divergence. Record exact recipe and optimizer bindings and checkpoint identities, original controls, and atomic reload checks. The stock normal-loss weight becomes 0.0001 at step 5001, with distortion staying at zero. Compare 4K and 6K under the declared continuation recipe and report the effect of the full recipe. A causal normal-loss comparison requires separate same-boundary branches. Expected boundary counters are 4995 at 5000 and 5994 at 6000. Verify the first actual sampler refill and structural save/reload in the launch check.

GPU and decision status belongs in the overnight closeout. A finalized launcher, exact quality manifest, registered 4K/6K run paths, and independent review are mandatory before claiming either experiment launch-ready.
