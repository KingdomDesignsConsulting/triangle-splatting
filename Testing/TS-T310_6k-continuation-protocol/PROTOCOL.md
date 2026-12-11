# TS-T310 Bonsai 6,000-step continuation decision

## Locked study design

Use the original renderer, seed 0, the pinned 255-camera training split, and the full stock schedule with nominal horizon 6001 and actual stop 6000. Verify source, renderer, training map, initial checkpoint, and exact bound options before dispatch. Keep the 37 final views sealed through development selection.

Use the same fixed 12 development cameras and split-derived image hashes as TS-T309. Compare post-prune, resumable baseline and endpoint checkpoints at 4,000, 5,000, and 6,000 steps. Use matched lineages and report per-camera paired detail MAE, fine-band relative error, PSNR, SSIM, LPIPS, edge profiles, renderer-independent resource usage, and triangle counts. The quality, resource, and replication thresholds must be committed before evaluation. Retain each observed pruning event and its actual population.

Position LR stays on its 30,000-step schedule. Under the audited stock objective, the normal loss activates at step 5,001 with coefficient 0.0001. The distortion coefficient stays at zero. Interpret the result as the effect of the full continuation recipe, including the normal term. A causal normal-loss test requires separate arms restored from one 5,000-step state with the changed objective field explicitly bound.

| Expected schedule check | Observation to verify |
|---|---|
| 4,000 bridge | Post-prune complete state and no effective Adam update. Confirm one extended nominal call versus terminal skip on the same pre-prune state. |
| 5,000 | First additional prune, camera DSCF5846, 100 pending, six Adam counters 4,995 if structural calls have zero effect. |
| 5,001 | First nonzero stock normal-loss coefficient. |
| 6,000 | Post-prune endpoint, camera DSCF5736, 120 pending, six Adam counters 5,994 under the same assumptions. |

## Launch rule

Require a verified TS-T309 live 3,000-step resume bridge and a completed 4,000-step comparison that meets the prospective quality and resource gate. Require a fixed-input 4,000-step horizon bridge showing terminal-skip and extended-call paths leave the same retained parameters, moments, counters, sampler, RNG, and reset buffers. Rebind a new named checkpoint after the bridge with a verified two-field nominal horizon change and exact payload preservation. If the 4,000-step binding does not transfer, budget replay from the earlier verified fixture and document the resulting comparison.

The first 6,000-horizon smoke must check the first actual sampler refill and a live atomic generation save and reload before the full study. Keep one GPU process under a live lease and defer on Splat-Apple activity. A frozen 6,000-horizon launcher, measured time and space forecast, and independent review are required for a GO. This protocol supplies the study design. The current launch decision belongs in the closeout.
