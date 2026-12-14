import AppKit
import TriangleEngine
import TriangleKit

/// One observer, one outstanding poll and one CPU-rendered preview.
/// Monitoring never enters the training process or queues GPU work.
@MainActor final class MonitorPanel: NSObject, NSWindowDelegate {
    private let panel = NSPanel(contentRect: NSRect(x: 0, y: 0, width: 410, height: 425),
                                styleMask: [.titled, .closable, .utilityWindow],
                                backing: .buffered, defer: false)
    private let details = NSTextField(wrappingLabelWithString: "")
    private let caption = NSTextField(wrappingLabelWithString: "")
    private let image = NSImageView()
    private let worker = DispatchQueue(label: "TriangleStudio.observer", qos: .utility)
    private var timer: Timer?
    private var generation = 0
    private var busy = false
    private var observer: RunObserver?
    private var frameKey: Int?
    var onUpdate: ((RunUpdate, Bool) -> Void)?
    var onFailure: ((Error) -> Void)?

    override init() {
        super.init()
        panel.title = "Run monitor"
        panel.isReleasedWhenClosed = false
        panel.delegate = self
        panel.center()
        panel.appearance = NSAppearance(named: .darkAqua)
        panel.isFloatingPanel = true
        let title = NSTextField(labelWithString: "LATEST COMPLETE RECORD")
        title.textColor = .systemTeal
        title.font = .systemFont(ofSize: 11, weight: .bold)
        details.font = .monospacedDigitSystemFont(ofSize: 13, weight: .medium)
        caption.textColor = .secondaryLabelColor
        caption.font = .systemFont(ofSize: 12)
        image.imageScaling = .scaleProportionallyUpOrDown
        image.setAccessibilityLabel("Published reconstruction preview")
        image.wantsLayer = true
        image.layer?.backgroundColor = NSColor.black.cgColor
        let stack = NSStackView(views: [title, details, image, caption])
        stack.orientation = .vertical
        stack.spacing = 12
        stack.alignment = .leading
        stack.translatesAutoresizingMaskIntoConstraints = false
        let body = NSView()
        panel.contentView = body
        body.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: body.leadingAnchor, constant: 20),
            stack.topAnchor.constraint(equalTo: body.topAnchor, constant: 18),
            details.widthAnchor.constraint(equalToConstant: 370),
            details.heightAnchor.constraint(equalToConstant: 70),
            image.widthAnchor.constraint(equalToConstant: 370),
            image.heightAnchor.constraint(equalToConstant: 231),
            caption.widthAnchor.constraint(equalToConstant: 370)
        ])
    }

    func choose() {
        let picker = NSOpenPanel()
        picker.canChooseFiles = false
        picker.canChooseDirectories = true
        picker.prompt = "Monitor"
        picker.message = "Choose a run folder containing steps.jsonl. This only reads completed records."
        guard picker.runModal() == .OK, let url = picker.url else { return }
        do { try start(url) } catch { NSAlert(error: error).runModal() }
    }

    func start(_ folder: URL) throws {
        let reader = try RunObserver(folder: folder)
        stop()
        observer = reader
        panel.title = "Run monitor · " + folder.lastPathComponent
        details.stringValue = "Reading latest record…"
        caption.stringValue = "Read only"
        panel.orderFront(nil)
        let timer = Timer(timeInterval: 1, repeats: true) { [weak self] _ in
            DispatchQueue.main.async { self?.refresh() }
        }
        self.timer = timer
        RunLoop.main.add(timer, forMode: .common)
        refresh()
    }

    func windowWillClose(_ notification: Notification) { stop() }
    func stop() {
        generation &+= 1
        observer = nil
        timer?.invalidate()
        timer = nil
        frameKey = nil
        image.image = nil
        panel.orderOut(nil)
    }

    private func refresh() {
        guard !busy, let reader = observer else { return }
        busy = true
        let stamp = generation
        worker.async { [weak self] in
            let result = Result { () -> (RunUpdate, CGImage?) in
                let update = try reader.poll()
                guard let scene = update.scene else { return (update, nil) }
                let bytes = try CPU.render(scene, width: 368, height: 230)
                guard let provider = CGDataProvider(data: Data(bytes) as CFData),
                      let space = CGColorSpace(name: CGColorSpace.sRGB),
                      let frame = CGImage(width: 368, height: 230, bitsPerComponent: 8,
                                          bitsPerPixel: 32, bytesPerRow: 1472, space: space,
                                          bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue),
                                          provider: provider, decode: nil, shouldInterpolate: true, intent: .defaultIntent)
                else { throw ViewerError.failure("Preview image unavailable.") }
                return (update, frame)
            }
            DispatchQueue.main.async { [weak self] in
                guard let self else { return }
                self.busy = false
                guard stamp == self.generation else { self.refresh(); return }
                do {
                    let (step, frame) = try result.get()
                    let checkpoint = step.checkpoint.map { "Receipt at step \($0) · payload unverified" }
                        ?? "No checkpoint receipt at this step"
                    self.details.stringValue = String(format: "Step %lld    /    %.2f s    /    Loss %.6g\n%lld triangles\n%@",
                                                       Int64(step.iteration), step.elapsed, step.loss,
                                                       Int64(step.population), checkpoint)
                    if let frame {
                        self.image.image = NSImage(cgImage: frame, size: .zero)
                        self.frameKey = step.revision
                    } else if step.revision == nil || self.frameKey != step.revision {
                        self.image.image = nil
                        self.frameKey = nil
                    }
                    self.caption.stringValue = self.frameKey.map { "Read only · Snapshot \($0) · CPU preview" }
                        ?? "Read only · No published preview for this step"
                    self.onUpdate?(step, self.image.image != nil)
                } catch {
                    self.image.image = nil
                    self.frameKey = nil
                    self.details.stringValue = error.localizedDescription
                    self.caption.stringValue = "Read only · Waiting for a valid record"
                    self.onFailure?(error)
                }
            }
        }
    }
}
