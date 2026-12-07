# Testing version maintenance

[Testing version register](TESTING_VERSION_REGISTER.md) and [JSON map](TESTING_VERSION_MAP.json) identify the historical Triangle Splatting experiment folders. IDs are permanent. New experiments and newly discovered historical runs take the next unused ID beginning at `TS-T296`. The ID is independent of an experiment's existing revision suffix, source commit, or software release.

The assigned name uses the ID, an underscore, and the full original folder name. For a nested run, use the final parent path in the map. Keep the old name as a relative symlink at each renamed location. Existing aliases can continue to point through those old names. Resolve an assigned ID to its final path with:

```sh
python3 -c 'import json,sys; print(next(r["new_path"] for r in json.load(open("docs/TESTING_VERSION_MAP.json"))["entries"] if r["id"] == sys.argv[1]))' TS-T267
```

`TS-T271` has an assigned ID and retains its original path because the folder contains the separate clean Git checkout and its submodules. Leave registered worktrees and nested repositories in place when assigning IDs.

Historical path and SHA-256 records retain their original bytes. The [integrity verifier](../Testing/Tools/maintenance/verify_archived_integrity.py) checks the most specific folder mapping for historical paths under `Testing/` and `pruning_diagnostics/`. It then uses the existing archive-aware lookup when a live file is unavailable.

The [migration tool](../Testing/Tools/maintenance/migrate_testing_versions.py) accepts `plan`, `apply`, and `verify`. The first two commands are specific to the approved, pre-migration register. The migrated workspace can rerun `verify` with the retained private audit under `Archive/2026-12-07-testing-versions`. Python 3.11 and the project's macOS checkout are required for the migration. Run the historical verification with the project data and archive catalog available.

```sh
python3 -B Testing/Tools/maintenance/migrate_testing_versions.py verify --audit Archive/2026-12-07-testing-versions
python3 -B Testing/Tools/maintenance/verify_archived_integrity.py \
  diagnostics/dec04_heldout/integrity_final.json \
  diagnostics/dec03_research/integrity.json \
  dec03_native_child_research_bundle_v1.zip::checksums.json
```

The GitHub documentation describes the local research workspace. The private inventory, logs, model checkpoints, and experiment outputs remain local.
