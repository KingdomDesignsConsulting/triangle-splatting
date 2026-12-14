# Triangle Studio · run monitor

The TS-T329 viewer adds **Monitor Run…** (Command-R) to the native [TS-T328 application](../TS-T328_native-viewer/README.md). Choose a local training directory containing steps.jsonl. A separate read-only panel shows the latest complete iteration, loss, elapsed seconds, population and whether a matching resume receipt was reported. Close the panel to stop observing. No control is sent to a trainer. A historical record does not prove that a job is active.

The main window still supports its own camera and JSON documents. The panel displays only a separately published compatible scene. It does not deserialize PyTorch files, derive a scene from loss values or infer that a checkpoint will restore correctly.

## File contract

- Append complete UTF-8 JSON records to steps.jsonl, ending each with LF. Fields are iteration, population, elapsed_seconds and loss. The last complete line must fit within the bounded 128 KiB tail. Old and incomplete lines are ignored. Reopening the folder starts a new observation.
- Optional resume_N.json reports iteration N, population, positive bytes, a SHA-256 string and resumable true. The panel identifies a receipt, without reading or validating model bytes.
- An optional preview.json contains revision, iteration and a valid version 1 scene. Write a completed file and atomically rename it into place. Use increasing revision numbers, and match the observed step. Older previews are cleared. The observer rejects invalid and future frames. The document and envelope together must fit in 1 MiB.
- Polling runs once per second. Only one read and CPU preview can be outstanding. Newer snapshots can replace intermediate updates. A generation token prevents late results from a closed or replaced monitor reaching the panel. No monitor GPU work, no training mutation, no implicit connections to another project.
- Use physical local folders and regular files. Symlinks, multiply linked files, inconsistent records and folder replacement are rejected. The reader expects cooperative local producers. This is not an adversarial filesystem security boundary.

## Build from this research revision

Use the checkout root, installed Swift and Apple tools, and unused output names. The following commands assemble a separate package and locally signed macOS bundle. The composition script checks all 15 original Swift package files against the frozen manifest before applying the reviewed viewer patch. The release build path below matches the tested Xcode 27.2 host. Check the local product path before packaging on another toolchain.

```sh
src=Testing/TS-T329_native-monitor
root="$PWD/$src"
mkdir -p "$root/cache" "$root/lead"
export HOME="$root/cache" TMPDIR="$root/cache" CFFIXED_USER_HOME="$root/cache"
export CLANG_MODULE_CACHE_PATH="$root/cache/clang" SWIFTPM_MODULECACHE_OVERRIDE="$root/cache/swift"
bash "$src/compose.sh" viewer-03
swift build --package-path "$root/viewer-03" --scratch-path "$root/lead/build" \
  --disable-sandbox --disable-dependency-cache --manifest-cache none \
  --cache-path "$root/cache" --config-path "$root/cache/config" --security-path "$root/cache/security" -c release
bash "$src/bundle.sh" app-01
```

Launch the app from app-01. Use the bundled executable with `--cpu` to force the CPU fallback. The build is ad hoc signed for local use, without distribution signing or notarization. Use the original TS-T328 package for rollback.

The project team wrote the observer, panel, tests and integration scripts from the documented JSON shapes, original TS-T328 application and Apple APIs. No training data, screenshots, private shader implementations, archived models or external libraries are distributed. See [protocol](PROTOCOL.md) and [results](RESULT.md).
