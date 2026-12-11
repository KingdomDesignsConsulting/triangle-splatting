# TS-T306 live prune and exact-boundary resume

December 11, 2026 Pacific · Prospective protocol frozen before GPU work

The original renderer will continue from the independently verified historical step-1500 checkpoint through 2061, retaining the same nominal 3000-step trainer horizon. It will seal its actual completed-2000 checkpoint after the scheduled prune and Adam call. Another fresh process will load only that emitted payload and continue steps 2001–2061. The historical step-2000 artifact supplies background evidence and is not a substitute for the fresh payload.

- Confirm SH degree 1 before step 2000 and degree 2 at the boundary. At pruning, verify six live parameter rebindings, population and all surviving parameter/moment rows against the observed keep mask, and the three resets of the live render-stat buffers. Record an Adam call at step 2000 and test whether fresh leaves receive gradients or counters advance. The expected group counter is 1998 at that boundary.
- Bind original engine, code, split, recipe, source checkpoint, and ordered live sampler. CPU reconstruction reproduced all 561 historical camera choices. The fresh step-2000 checkpoint should have 40 pending cameras, with the first replay-arm refill at 2041 on DSCF5611. Finish with 234 pending cameras and counter 2059.
- Require the legacy exact 35-tensor restore, explicit identical scalar and loop state, correct optimizer references, and exact deterministic trajectory fields after restore. Compare terminal sampler and RNG states. Compare tensor drift and losses descriptively, requiring finite values and stable shape. A single paired continuation provides no numerical-equivalence or PSNR claim.

The fixture uses legacy checkpoint files and their SHA-256 sidecars. This experiment targets real live restore and structural instrumentation, while TS-T304 remains the separate CPU generation-store prototype. Only the original renderer and training split are used. There is no timing benchmark or final-view evaluation. A declined GPU readiness gate preserves its attempt and can retry once before any update.

Frozen SHA-256 `50777da9ec42e222dfb1c3021ecd64f9bdb36677378b8abbedd93ee5e2138e9b`.

```sh
experiment=Testing/TS-T306_live-prune-resume
campaign="$experiment/campaign-prune-resume-20261211"
python -B "$experiment/run_pair.py" "$campaign" \
  --manifest-sha256 50777da9ec42e222dfb1c3021ecd64f9bdb36677378b8abbedd93ee5e2138e9b \
  --deadline-utc "$DEADLINE_UTC"
```
