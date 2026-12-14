import AppKit
import TriangleKit
import TriangleEngine
import UniformTypeIdentifiers

@MainActor final class Studio: NSObject, NSApplicationDelegate, NSWindowDelegate {
    let viewport: Viewport
    let window: NSWindow
    let status = NSTextField(labelWithString: "Preparing view…")
    let stats = NSTextField(labelWithString: "")
    let camera = NSTextField(labelWithString: "")
    private var source: URL?
    private var saved: Scene
    private let verifying: Bool

    init(engine: Engine, initial: Scene, source: URL? = nil, verifying: Bool = false) throws {
        self.source = source
        self.saved = initial
        self.verifying = verifying
        viewport = try Viewport(engine, scene: initial)
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1040, height: 570),
                          styleMask: [.titled, .closable, .resizable, .miniaturizable],
                          backing: .buffered, defer: false)
        super.init()
        window.isReleasedWhenClosed = false
        window.delegate = self
        window.contentMinSize = NSSize(width: 720, height: 410)
        window.center()
        window.appearance = NSAppearance(named: .darkAqua)
        window.titlebarAppearsTransparent = true
        let body = NSView()
        window.contentView = body
        body.wantsLayer = true
        body.layer?.backgroundColor = NSColor(calibratedWhite: 0.105, alpha: 1).cgColor
        let panel = NSStackView()
        panel.orientation = .vertical
        panel.alignment = .leading
        panel.spacing = 10
        func label(_ text: String, title: Bool = false) {
            let field = NSTextField(wrappingLabelWithString: text)
            field.font = title ? .systemFont(ofSize: 11, weight: .bold) : .systemFont(ofSize: 13)
            field.textColor = title ? .systemTeal : .secondaryLabelColor
            field.widthAnchor.constraint(equalToConstant: 192).isActive = true
            panel.addArrangedSubview(field)
        }
        func actions(_ pairs: [(String, Selector)]) {
            let row = NSStackView()
            row.spacing = 6
            for (title, selector) in pairs {
                let button = NSButton(title: title, target: self, action: selector)
                button.bezelStyle = .rounded
                row.addArrangedSubview(button)
            }
            panel.addArrangedSubview(row)
        }
        label("TRIANGLE STUDIO", title: true)
        stats.font = .systemFont(ofSize: 17, weight: .semibold)
        panel.addArrangedSubview(stats)
        actions([("Open…", #selector(openFile)), ("Save As…", #selector(saveAs))])
        panel.setCustomSpacing(22, after: panel.arrangedSubviews.last!)
        label("CAMERA", title: true)
        camera.font = .monospacedDigitSystemFont(ofSize: 12, weight: .regular)
        panel.addArrangedSubview(camera)
        actions([("Fit", #selector(fit)), ("Reset", #selector(reset))])
        label("Drag to orbit\nShift-drag to pan\nScroll to zoom")
        panel.setCustomSpacing(20, after: panel.arrangedSubviews.last!)
        label("RENDERER", title: true)
        label(engine.backend.rawValue.uppercased() + " · " + engine.selectionReason)
        label("Scene preview only. Training requires a qualified trainer.")
        status.font = .monospacedDigitSystemFont(ofSize: 12, weight: .medium)
        status.textColor = .secondaryLabelColor
        status.lineBreakMode = .byTruncatingTail
        status.maximumNumberOfLines = 1
        for view in [viewport, panel, status] {
            view.translatesAutoresizingMaskIntoConstraints = false
            body.addSubview(view)
        }
        NSLayoutConstraint.activate([
            panel.topAnchor.constraint(equalTo: body.topAnchor, constant: 20),
            panel.trailingAnchor.constraint(equalTo: body.trailingAnchor, constant: -18),
            panel.widthAnchor.constraint(equalToConstant: 192),
            viewport.leadingAnchor.constraint(equalTo: body.leadingAnchor, constant: 12),
            viewport.topAnchor.constraint(equalTo: body.topAnchor, constant: 8),
            viewport.trailingAnchor.constraint(equalTo: panel.leadingAnchor, constant: -18),
            viewport.bottomAnchor.constraint(equalTo: body.bottomAnchor, constant: -36),
            status.leadingAnchor.constraint(equalTo: viewport.leadingAnchor, constant: 4),
            status.trailingAnchor.constraint(equalTo: viewport.trailingAnchor),
            status.bottomAnchor.constraint(equalTo: body.bottomAnchor, constant: -10)
        ])
        viewport.edit = { [weak self] value in self?.move(value) }
        viewport.onError = { [weak self] error in
            self?.status.stringValue = error.localizedDescription
            self?.status.toolTip = error.localizedDescription
        }
        viewport.onFrame = { [weak self] w,h,ms in
            self?.status.stringValue = String(format: "%d × %d    /    %.2f ms render", w,h,ms)
            self?.status.toolTip = nil
        }
        refresh()
    }

    func applicationDidFinishLaunching(_ notification: Notification) {
        let bar = NSMenu()
        func menu(_ title: String, _ items: [(String, Selector, String)]) {
            let root = NSMenuItem()
            bar.addItem(root)
            let sub = NSMenu(title: title)
            root.submenu = sub
            for (name, action, key) in items {
                let item = sub.addItem(withTitle: name, action: action, keyEquivalent: key)
                item.target = self
            }
        }
        menu("Triangle Studio", [("Quit Triangle Studio", #selector(quit), "q")])
        menu("File", [("Open…", #selector(openFile), "o"), ("Save", #selector(save), "s"),
                      ("Save As…", #selector(saveAs), "S"), ("Close", #selector(closeWindow), "w")])
        menu("Camera", [("Fit Scene", #selector(fit), "f"), ("Reset Camera", #selector(reset), "0"),
                        ("Zoom In", #selector(zoomIn), "="), ("Zoom Out", #selector(zoomOut), "-"),
                        ("Orbit Left", #selector(left), "["), ("Orbit Right", #selector(right), "]")])
        NSApp.mainMenu = bar
        window.makeKeyAndOrderFront(nil)
        window.makeFirstResponder(viewport)
        if !verifying { NSApp.activate(ignoringOtherApps: true) }
        viewport.invalidateFrame()
    }

    private func refresh() {
        let scene = viewport.scene
        window.title = scene.name + "  —  Triangle Studio"
        window.isDocumentEdited = scene != saved
        stats.stringValue = "\(scene.triangles.count) triangles"
        camera.stringValue = String(format: "%.2f×  ·  %.0f° / %.0f°", scene.camera.zoom,
                                     scene.camera.yaw*180 / .pi, scene.camera.pitch*180 / .pi)
    }

    func move(_ value: Camera) {
        viewport.scene.camera = value
        refresh()
    }
    @objc func fit() { var s = viewport.scene; s.focus(); move(s.camera) }
    @objc func reset() { move(saved.camera) }
    @objc func zoomIn() { var c = viewport.scene.camera; c.magnify(1.2); move(c) }
    @objc func zoomOut() { var c = viewport.scene.camera; c.magnify(1/1.2); move(c) }
    @objc func left() { var c = viewport.scene.camera; c.orbit(dx: -0.1, dy: 0); move(c) }
    @objc func right() { var c = viewport.scene.camera; c.orbit(dx: 0.1, dy: 0); move(c) }
    @objc func quit() { NSApp.terminate(nil) }
    @objc func closeWindow() { window.performClose(nil) }

    private func mayDiscard() -> Bool {
        guard window.isDocumentEdited else { return true }
        let alert = NSAlert()
        alert.messageText = "Discard unsaved camera changes?"
        alert.addButton(withTitle: "Keep Editing")
        alert.addButton(withTitle: "Discard Changes")
        return alert.runModal() == .alertSecondButtonReturn
    }
    func windowShouldClose(_ sender: NSWindow) -> Bool { mayDiscard() }
    func windowWillClose(_ notification: Notification) {
        window.isDocumentEdited = false
        viewport.stop()
    }
    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        mayDiscard() ? .terminateNow : .terminateCancel
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    func load(_ url: URL) throws {
        let next = try Scene.load(from: url)
        viewport.replaceDocument(next)
        saved = next
        source = url
        refresh()
    }
    func store(_ url: URL) throws {
        try viewport.scene.save(to: url)
        saved = viewport.scene
        source = url
        refresh()
    }
    @objc func openFile() {
        guard mayDiscard() else { return }
        let picker = NSOpenPanel()
        picker.allowedContentTypes = [.json]
        guard picker.runModal() == .OK, let url = picker.url else { return }
        do { try load(url) } catch { NSAlert(error: error).runModal() }
    }
    @objc func save() {
        guard let source else { saveAs(); return }
        do { try store(source) } catch { NSAlert(error: error).runModal() }
    }
    @objc func saveAs() {
        let picker = NSSavePanel()
        picker.allowedContentTypes = [.json]
        picker.nameFieldStringValue = source?.lastPathComponent ?? "Scene.json"
        guard picker.runModal() == .OK, let url = picker.url else { return }
        do { try store(url) } catch { NSAlert(error: error).runModal() }
    }
}
