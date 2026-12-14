import AppKit
import CryptoKit
import QuartzCore
import TriangleEngine
import TriangleKit

func fail(_ error: Error) -> Never {
    FileHandle.standardError.write(Data((error.localizedDescription + "\n").utf8))
    exit(1)
}

func report(_ content: [String: Any]) -> Never {
    do {
        let bytes = try JSONSerialization.data(withJSONObject: content, options: [.sortedKeys])
        FileHandle.standardOutput.write(bytes + Data([10]))
        exit(0)
    } catch { fail(error) }
}

func require(_ value: Bool, _ reason: String) throws {
    if !value { throw ViewerError.failure(reason) }
}

func verifyMetal() throws {
    let metal = try Engine(backend: .metal)
    let cpu = try Engine(backend: .cpu)
    var moved = Scene.demo
    moved.camera.orbit(dx: 0.23, dy: -0.12)
    moved.camera.pan(dx: 0.03, dy: 0.04)
    moved.camera.magnify(1.11)
    let red = Triangle(a: [-1,-1,0], b: [3,-1,0], c: [-1,2,0], color: [1,0,0], opacity: 0.5)
    var green = red
    green.color = [0,1,0]
    func fixture(_ triangles: [Triangle]) -> Scene {
        Scene(name: "Reference", background: [0,0,1], triangles: triangles)
    }
    let cases: [(Scene, Int, Int, [UInt8]?)] = [
        (fixture([]), 1, 1, [0,0,255,0]),
        (fixture([red]), 1, 1, [128,0,128,128]),
        (fixture([red, green]), 1, 1, [128,64,64,191]),
        (fixture([red]), 33, 17, nil), (.demo, 160, 100, nil),
        (moved, 257, 173, nil), (.demo, 640, 400, nil)
    ]
    var records = [[String:Any]]()
    for (index, item) in cases.enumerated() {
        let (scene, w, h, reference) = item
        let expected = try cpu.render(scene, width: w, height: h)
        let actual = try metal.render(scene, width: w, height: h)
        try require(expected.count == w*h*4 && actual.count == expected.count, "Invalid frame length")
        if let reference { try require(actual == reference && expected == reference, "Analytic case \(index) failed") }
        let delta = zip(actual, expected).reduce(0) { max($0, abs(Int($1.0)-Int($1.1))) }
        try require(delta <= 1, "Reference \(index) max byte error \(delta)")
        let hash = SHA256.hash(data: Data(actual)).map { String(format: "%02x", $0) }.joined()
        records.append(["index":index, "width":w, "height":h, "sha256":hash, "maxDelta":delta])
    }
    let device = metal.selectionReason
    metal.close()
    cpu.close()
    report(["status":"PASS", "frames":records, "device":device])
}

@MainActor func verifyWindow(_ app: Studio) {
    let view = app.viewport
    let original = view.scene
    let url = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        .appendingPathComponent("window-roundtrip.json")
    var count = 0
    var started = 0.0
    var latency = [Double]()
    var renders = [Double]()
    var sizes = Set<String>()
    var active = false
    var expectedRevision = 0
    view.onError = { fail($0) }
    view.onFrame = { w,h,ms in
        sizes.insert("\(w)x\(h)")
        renders.append(ms)
    }
    view.onDisplay = { time, revision in
        guard revision >= expectedRevision, !active, time > 0, time >= started else { return }
        active = true
        if started > 0 { latency.append((time-started)*1000) }
        count += 1
        // Settle layout before the next edit. Each edit waits for actual presentation.
        DispatchQueue.main.asyncAfter(deadline: .now()+0.05) {
            do {
                defer { expectedRevision = view.revision }
                active = false
                started = CACurrentMediaTime()
                switch count {
                case 1:
                    app.window.setContentSize(NSSize(width: 810, height: 470))
                    app.right()
                case 2:
                    try require(view.scene != original, "Orbit did not change the scene")
                    app.zoomIn()
                case 3:
                    var c = view.scene.camera
                    c.pan(dx: 0.12, dy: -0.06)
                    app.move(c)
                case 4:
                    try require(!FileManager.default.fileExists(atPath: url.path), "Output exists")
                    try app.store(url)
                    let saved = view.scene
                    app.fit()
                    try app.load(url)
                    try require(view.scene == saved && !app.window.isDocumentEdited, "Scene reload failed")
                case 5:
                    app.left()
                    app.reset()
                case 6...25: app.right()
                default:
                    try require(sizes.count >= 2 && latency.count == 25 && renders.count >= 26,
                                "Missing resize or presentation evidence")
                    let backend = view.engine.backend.rawValue
                    let scale = app.window.backingScaleFactor
                    let coalesced = view.coalesced
                    view.stop()
                    app.window.orderOut(nil)
                    report(["status":"PASS", "backend":backend, "scale":scale, "sizes":sizes.sorted(),
                            "completedDraws":renders.count, "coalescedRequests":coalesced,
                            "editToPresentationMs":latency, "renderMs":renders,
                            "roundTrip":true, "peakRSSBytes":peakRSS()])
                }
            } catch { fail(error) }
        }
    }
    DispatchQueue.main.asyncAfter(deadline: .now()+35) {
        fail(ViewerError.failure("Window timeout after \(count) presentations and \(renders.count) completed draws"))
    }
}

private func peakRSS() -> Int {
    var usage = rusage()
    return getrusage(RUSAGE_SELF, &usage) == 0 ? Int(usage.ru_maxrss) : -1
}
