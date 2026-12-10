# Host verification and TS-T302 receipt preflight

December 9, 2026 · Follow-up to the [succession checkpoint](06-2026-12-09_LEAD-SUCCESSION-CHECKPOINT.md)

## Checkout and resources

The existing Triangle Splatting checkout was readable on Darwin arm64. Its dirty main was at `7d53742518d61ca4a1da96ada4a1df3c5d20f2af`, and its locally cached research branch was at `9052813`. The fork's research branch was independently read at `e193cd56c24e5eb0dd4ea21bb88916aa30aa9768` before publication. The session writable root was configured for a missing folder. The physical checkout rejected writes, and elevated fetch and directory creation did not complete. Local runtime and candidate binary hashes matched the TS-T302 constants. One read-only `ioreg` call produced exactly one utilization reading. No GPU lease or calm series was obtained, no Metal dispatch was attempted, and no project process was left running by this session. Main and the existing SIMD worktree were left in place.

## TS-T300 · File provenance remains incomplete

The main checkout had no configured object-store alternates, symlinked object-store entries, or promisor packs. A read-only scan decoded all 621 stored trees and all 35 stored commits, with replacement refs disabled. Both disputed blobs are entries of the same tree, `b1e45a090810269d98184687b888b32c8d3f13b7`. The wrapper entry is `__init__.py` and the host entry is `metal_raster_tilelist_tmp.mm`. Reverse traversal through parent trees found no path from a stored commit to either entry. Independent review found that a local standalone snapshot retains the tree under its rasterizer directory. Neither disputed blob appears in the object graph of local branches, remote-tracking branches, or tags. Both blob IDs were already published in [the historical scan](../../Testing/TS-T300_metal-public-source-audit/history-scan.json).

This identifies a stored directory snapshot and provides no attributable commit history. Archive object stores and other external sources were outside this scan. Source release clearance and public GPU inference remain gated under ADR-012. The next attributable implementation step is the behavior contract and an independently authored CPU oracle, subject to registration and host write access.

## TS-T302 · CPU preflight for fresh evidence

Added [validate_campaign.py](../../Testing/TS-T302_continued-training-equivalence/validate_campaign.py) alongside the historical scripts. It takes an explicit campaign root and a separately pinned manifest digest. It checks the campaign name, run and arm binding, input identity fields, artifact hashes, recorded exact restore, optimizer window, camera and population schedule, structural event sequence, component losses, per-group gradient summaries and both GPU gate receipts. The fast gate accepts an initial busy prefix followed by the actual eight-reading calm suffix. The preflight performs no renderer calls.

Seven synthetic tests passed on the local Mac using the same source text compiled in memory. A separate invocation with the actual `original-a` directory was rejected because the historical directory lacks a campaign manifest. The tests cover receipt reuse, changed checkpoint bytes, mismatched manifest hash, a failed GPU suffix, altered topology history and a missing gradient group. Synthetic fixtures exercised receipt logic. The fresh run producer, independent split and engine rehash at GPU launch, and renderer consumption of the validated checkpoint paths still need integration. The prototype does not score quality or independently authenticate a runner's claims. Historical flags, numerical tolerances and TS-T302 INCOMPLETE status remain recorded. No confirmatory arms ran, and the proposed quality thresholds remain a draft under ADR-013.

## ADR-014 · Private post-prune evidence

CPU rehash matched the local sidecars for step-2500 resume (`2245b70246af13b83c56ad9d9da4aae2f191e083bee4d71dc24ac3f128333e00`), step-3000 post-prune resume (`4aaddefebd1e23ef708835eb9b23e263e43f25418922ad18dee8ee577f3c0af3`), and step-3000 pre-prune evaluation (`f5c405bfdfe192a8c14bf1c8eef83ba1ab4b41703e87aedefc6e61c90f1cd2f8`). The training split digest was `df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4`, consistent with 255 train and 37 final entries and both CPU-loaded resume bindings. No final image was opened.

Both resume checkpoints loaded on CPU with weights-only deserialization and finite first and second moments across all six optimizer groups. A separate worker reproduced the hashes, counts, terminal population change, and optimizer-call guard. The post-prune artifact records 127,907 triangles, 60 pending camera names and Adam counters of 2,997 in all six groups. The step-2500 artifact records 142,192 triangles, 50 pending names and counters of 2,498. The stored 2,001–3,000 run rows show the final population change at iteration 3,000. All six current training-source digests match the historical run protocol. The local training loop prunes before the optimizer section and skips the optimizer call at its configured terminal iteration. The saved schedule used a terminal iteration of 3,000 and a position LR horizon of 30,000. The observed count difference agrees with 499 intervening effective updates. It does not establish the path of an ordinary 4,000-step prefix. A matched continuation requires a frozen structural schedule and a verified post-structure checkpoint boundary before a GPU comparison.

## Reproduce and continue

With the GitHub checkpoint synchronized and write access restored, run the CPU checks from the existing checkout.

```sh
cd "$(git rev-parse --show-toplevel)"
python3 -B Testing/TS-T302_continued-training-equivalence/test_validate_campaign.py
python3 -B Testing/TS-T302_continued-training-equivalence/validate_campaign.py \
  "$CAMPAIGN_DIR" --manifest-sha256 "$FROZEN_MANIFEST_SHA256"
```

The second command requires finished receipts from an integrated campaign producer. Use a newly registered Testing directory for the distinct confirmation campaign and add its own runner wiring after the live register and physical folder reconcile. Review the draft statistical design before freezing the manifest, keep the final view set sealed, and take a fresh GPU lease. TS-T303 remains a candidate ID. This checkpoint allocates no experiment or branch.
