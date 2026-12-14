#!/bin/bash
# Package a local release build inside a new research output directory.
set -eu
case "${1:-}" in ""|.*|*[!a-zA-Z0-9_-]*) exit 2;; esac
root="$PWD/Testing/TS-T329_native-monitor"
test "$(cd "$root" && pwd -P)" = "$root"
out="$root/$1"
mkdir "$out"
mkdir "$out/cache"
export HOME="$out/cache" TMPDIR="$out/cache" CFFIXED_USER_HOME="$out/cache"
bin="$root/lead/build/out/Products/Release/TriangleViewer"
test -x "$bin"
app="$out/Triangle Studio.app"
mkdir -p "$app/Contents/MacOS"
cp "$bin" "$app/Contents/MacOS/TriangleViewer"
cat > "$app/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>Triangle Studio</string>
    <key>CFBundleDisplayName</key><string>Triangle Studio</string>
    <key>CFBundleIdentifier</key><string>org.trianglesplatting.research.TriangleStudio</string>
    <key>CFBundleExecutable</key><string>TriangleViewer</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleShortVersionString</key><string>0.1</string>
    <key>CFBundleVersion</key><string>329</string>
    <key>LSMinimumSystemVersion</key><string>14.0</string>
    <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST
plutil -lint "$app/Contents/Info.plist"
codesign --force --sign - --timestamp=none "$app"
codesign --verify --strict "$app"
shasum -a 256 "$app/Contents/MacOS/TriangleViewer"
