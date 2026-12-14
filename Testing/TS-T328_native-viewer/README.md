# Triangle Studio · native macOS viewer

This opt-in research package runs on Apple Silicon with macOS 14 or newer as its build target. The tested system is the M4 host using Xcode 27.2, macOS SDK 27.2 and Swift 6.4.2 in Swift 5 language mode. [Test scope](PROTOCOL.md) and [results](RESULT.md).

## Open a scene

Launch TriangleViewer to open the built-in Opal Lake scene. Drag to orbit, Shift-drag or right-drag to pan and scroll to zoom. The Camera menu provides keyboard navigation. Fit frames the scene for a 16:10 canvas. Reset restores the saved camera. Save As writes a JSON document. Open validates the whole document before replacing the current scene. Saving uses atomic replacement. External edits to the same path do not trigger a conflict prompt.

The document stores version 1, name, background, camera and ordered triangles. Save the demo to see example values. Coordinates are finite, the orthographic camera looks toward increasing depth, Y is up and pixel rows run top to bottom. Each triangle has three 3D points, RGB, opacity and sigma. This bounded preview supports up to 256 triangles and 1 MiB per file. It has no optimizer, spherical harmonics, sampler or resumable training state. A full campaign checkpoint cannot be opened as a scene.

## Swift interface

Import TriangleKit for value types and TriangleEngine for the versioned renderer. The lifetime of a session is explicit. Call synchronous rendering off the main thread.

```swift
let engine = try Engine(version: 1, backend: .automatic)
defer { engine.close() }
let pixels = try engine.render(Scene.demo, width: 640, height: 400)
```

The result is top-down RGBA8. RGB already includes the background. Alpha represents accumulated object coverage. Automatic selection tries Metal first and reports the backend and selection reason. Explicit Metal throws on failure. Use the executable's `--cpu` argument to force CPU rendering. A display error never silently switches backends. Closing the viewer leaves the original CLI and all production defaults unchanged.

## Source and limits

The TS-T328 team authored this Swift package and embedded runtime Metal source for this experiment. Profile wrote TriangleKit and original demo geometry, renderer wrote TriangleMetal, lead wrote TriangleEngine and the application, and quality wrote the tests. Behavior references include the project’s public renderer contract and native integration plan. No historical shader, private host implementation, scene data, downloaded dependencies or SDK contents are distributed here. Only Apple platform frameworks, Swift and XCTest are used. Preserve project notices. This research interface provides Swift source compatibility within the declared version. No stable binary ABI or C bridge is claimed.

Training capabilities are false. The four requests return an explicit unsupported error. No UI control can start or change a training run.
