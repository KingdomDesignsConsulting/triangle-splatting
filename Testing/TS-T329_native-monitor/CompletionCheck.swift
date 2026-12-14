import AppKit
import TriangleKit
import TriangleEngine

// This test uses completed GPU commands, without assuming a visible screen.
// A separate display test requires real drawable presentation timestamps.
@MainActor func verifyCompletion(_ app: Studio) throws {
    let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
    let destination = root.appendingPathComponent("navigation.json")
    let fixture = root.appendingPathComponent("monitor-fixture", isDirectory: true)
    try FileManager.default.createDirectory(at: fixture, withIntermediateDirectories: false)
    let log = fixture.appendingPathComponent("steps.jsonl")
    let preview = fixture.appendingPathComponent("preview.json")
    let record = Data("{\"iteration\":1,\"loss\":0.25,\"elapsed_seconds\":1,\"population\":30}\n".utf8)
    try record.write(to: log, options: .withoutOverwriting)
    struct Envelope: Encodable {
        let revision: Int
        let iteration = 1
        let scene: Scene
    }
    func publish(_ revision: Int, scene: Scene) throws {
        try JSONEncoder().encode(Envelope(revision: revision, scene: scene)).write(to: preview, options: .atomic)
    }
    try publish(1, scene: .demo)
    let view = app.viewport
    var sizes = Set<String>()
    var times: [Double] = []
    var monitorUpdates: [Int] = []
    var navigation = 0
    var target = 0
    var ready = true
    func finish() {
        guard navigation == 5, monitorUpdates == [1, 3] else { return }
        guard sizes.count >= 2 else { fail(ViewerError.failure("No resize observed.")) }
        app.monitor.stop()
        view.stop()
        app.window.orderOut(nil)
        report(["status":"PASS", "backend":view.engine.backend.rawValue,
                "sizes":sizes.sorted(), "renderMs":times, "coalesced":view.coalesced,
                "completed":view.presented, "fixtureRevisions":monitorUpdates,
                "roundTrip":true, "displayVerified":false])
    }
    app.monitor.onFailure = { fail($0) }
    app.monitor.onUpdate = { update, hasImage in
        guard let revision = update.revision, hasImage, update.iteration == 1 else {
            fail(ViewerError.failure("No monitor frame."))
        }
        if monitorUpdates.last == revision { return }
        monitorUpdates.append(revision)
        do {
            if revision == 1 {
                try publish(2, scene: .demo)
                var moved = Scene.demo
                moved.camera.orbit(dx: 0.25, dy: 0.1)
                try publish(3, scene: moved)
            } else {
                try require(update.scene?.camera.yaw == 0.25, "Wrong preview revision.")
                app.monitor.stop()
                finish()
            }
        } catch { fail(error) }
    }
    view.onError = { fail($0) }
    view.onFrame = { w,h,ms in
        times.append(ms)
        sizes.insert("\(w)x\(h)")
        guard ready, view.completedRevision >= target, navigation < 5 else { return }
        ready = false
        DispatchQueue.main.async {
            do {
                switch navigation {
                case 0:
                    app.window.setContentSize(NSSize(width:810, height:470))
                    app.window.contentView?.layoutSubtreeIfNeeded()
                    app.right()
                    try app.monitor.start(fixture)
                case 1:
                    app.zoomIn()
                    var c = view.scene.camera
                    c.pan(dx:0.1, dy:0.05)
                    app.move(c)
                case 2:
                    try require(!FileManager.default.fileExists(atPath: destination.path), "Output exists")
                    try app.store(destination)
                    let saved = view.scene
                    app.fit()
                    try app.load(destination)
                    try require(saved == view.scene && !app.window.isDocumentEdited, "Round trip failed")
                case 3:
                    app.left()
                    app.reset()
                default: break
                }
                navigation += 1
                target = view.revision
                ready = true
                finish()
            } catch { fail(error) }
        }
    }
    DispatchQueue.main.asyncAfter(deadline: .now()+35) {
        fail(ViewerError.failure("Completion timeout at navigation \(navigation), previews \(monitorUpdates)."))
    }
}
