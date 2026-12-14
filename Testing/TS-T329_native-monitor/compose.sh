#!/bin/bash
# Run from the physical checkout, with an unused TS-T329 build directory name.
set -eu
case "${1:-}" in ""|.*|*[!a-zA-Z0-9_-]*) exit 2;; esac
here="$(cd "$(dirname "$0")" && pwd -P)"
base="$here/../TS-T328_native-viewer"
root="$PWD/Testing/TS-T329_native-monitor"
test "$(cd "$root" && pwd -P)" = "$root"
out="$root/$1"
mkdir "$out"
mkdir "$out/cache"
export HOME="$out/cache" TMPDIR="$out/cache"
(cd "$base" && shasum -a 256 -c "$here/viewer.sha256")
while read -r hash path; do
    case "$path" in Package.swift|Sources/*/*.swift|Tests/*/*.swift) ;; *) exit 2;; esac
    test ! -L "$base/$path"
    mkdir -p "$out/$(dirname "$path")"
    cp "$base/$path" "$out/$path"
done < "$here/viewer.sha256"
(cd "$out" && shasum -a 256 -c "$here/viewer.sha256")
cp "$here/Monitor.swift" "$out/Sources/TriangleEngine/"
cp "$here/MonitorPanel.swift" "$out/Sources/TriangleViewer/"
cp "$here/CompletionCheck.swift" "$out/Sources/TriangleViewer/"
cp "$here/MonitorTests.swift" "$out/Tests/TriangleKitTests/"
(cd "$out" && patch -p1 < "$here/integration.patch")
