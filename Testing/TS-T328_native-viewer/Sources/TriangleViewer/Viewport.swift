import AppKit
import Metal
import QuartzCore
import TriangleKit
import TriangleEngine

enum ViewerError: LocalizedError {
    case failure(String)
    var errorDescription: String? {
        switch self { case .failure(let reason): return reason }
    }
}

/// A single in-flight immutable snapshot, plus the newest pending revision.
/// A superseded frame is never submitted after a newer document is installed.
final class Viewport: NSView {
    let engine: Engine
    var scene: Scene { didSet { invalidateFrame() } }
    var onFrame: ((Int, Int, Double) -> Void)?
    var onDisplay: ((Double, Int) -> Void)?
    var onError: ((Error) -> Void)?
    var edit: ((Camera) -> Void)?
    private let metal: CAMetalLayer?
    private let queue: MTLCommandQueue?
    private let worker = DispatchQueue(label: "TriangleStudio.render", qos: .userInteractive)
    private(set) var revision = 0
    private var document = 0
    private var busy = false
    private var stopped = false
    private(set) var coalesced = 0
    private(set) var presented = 0
    override var acceptsFirstResponder: Bool { true }

    init(_ engine: Engine, scene: Scene) throws {
        self.scene = scene
        self.engine = engine
        if let device = engine.device {
            let display = CAMetalLayer()
            display.device = device
            display.pixelFormat = .bgra8Unorm
            display.framebufferOnly = false
            display.colorspace = CGColorSpace(name: CGColorSpace.sRGB)
            display.isOpaque = true
            display.maximumDrawableCount = 2
            display.allowsNextDrawableTimeout = true
            guard let commands = device.makeCommandQueue() else {
                throw ViewerError.failure("Cannot create the display queue.")
            }
            metal = display
            queue = commands
        } else {
            metal = nil
            queue = nil
        }
        super.init(frame: .zero)
        layer = metal ?? CALayer()
        wantsLayer = true
        layer?.backgroundColor = NSColor.black.cgColor
        setAccessibilityElement(true)
        setAccessibilityRole(.image)
        setAccessibilityLabel("Triangle scene preview")
    }

    required init?(coder: NSCoder) { nil }

    func replaceDocument(_ next: Scene) {
        document &+= 1
        scene = next
    }

    func stop() {
        stopped = true
        worker.async { [engine] in engine.close() }
    }

    override func setFrameSize(_ size: NSSize) {
        super.setFrameSize(size)
        invalidateFrame()
    }
    override func viewDidChangeBackingProperties() {
        super.viewDidChangeBackingProperties()
        invalidateFrame()
    }
    override func viewDidMoveToWindow() {
        super.viewDidMoveToWindow()
        invalidateFrame()
    }

    func invalidateFrame() {
        if stopped { return }
        revision &+= 1
        if busy { coalesced += 1 }
        else { drawLatest() }
    }

    private func drawLatest() {
        guard !stopped, let window, bounds.width > 1, bounds.height > 1 else { return }
        let scale = min(window.backingScaleFactor, 640 / bounds.width, 480 / bounds.height)
        let w = max(1, Int(bounds.width * scale))
        let h = max(1, Int(bounds.height * scale))
        let stamp = revision, generation = document, snapshot = scene
        busy = true
        worker.async { [weak self, engine] in
            let start = CACurrentMediaTime()
            let result = Result { try engine.render(snapshot, width: w, height: h) }
            let ms = (CACurrentMediaTime() - start) * 1000
            DispatchQueue.main.async { [weak self] in
                guard let self, !self.stopped else { return }
                guard generation == self.document else { self.finish(stamp); return }
                do {
                    try self.present(result.get(), width: w, height: h, stamp: stamp) { [weak self] error in
                        guard let self, !self.stopped else { return }
                        if let error { self.onError?(error) }
                        else if generation == self.document {
                            self.presented += 1
                            self.onFrame?(w, h, ms)
                        }
                        self.finish(stamp)
                    }
                } catch {
                    self.onError?(error)
                    self.finish(stamp)
                }
            }
        }
    }

    private func finish(_ stamp: Int) {
        busy = false
        if revision != stamp { drawLatest() }
    }

    // Composited RGB already includes the background. Display it as opaque.
    private func present(_ pixels: [UInt8], width w: Int, height h: Int, stamp: Int,
                         completion: @escaping (Error?) -> Void) throws {
        guard pixels.count == w*h*4 else { throw ViewerError.failure("Incomplete image.") }
        if let metal, let queue {
            let size = CGSize(width: w, height: h)
            if metal.drawableSize != size { metal.drawableSize = size }
            let stride = (4*w + 255) & ~255
            guard let staging = queue.device.makeBuffer(length: stride*h, options: .storageModeShared),
                  let drawable = metal.nextDrawable(), drawable.texture.width == w, drawable.texture.height == h,
                  let command = queue.makeCommandBuffer(), let blit = command.makeBlitCommandEncoder() else {
                throw ViewerError.failure("Metal display unavailable. Restore the window or reopen with CPU.")
            }
            let dest = staging.contents().assumingMemoryBound(to: UInt8.self)
            for y in 0..<h {
                for x in 0..<w {
                    let i = 4*(y*w+x), j = stride*y+4*x
                    dest[j] = pixels[i+2]
                    dest[j+1] = pixels[i+1]
                    dest[j+2] = pixels[i]
                    dest[j+3] = 255
                }
            }
            blit.copy(from: staging, sourceOffset: 0, sourceBytesPerRow: stride,
                      sourceBytesPerImage: stride*h, sourceSize: MTLSize(width: w, height: h, depth: 1),
                      to: drawable.texture, destinationSlice: 0, destinationLevel: 0,
                      destinationOrigin: MTLOrigin(x: 0, y: 0, z: 0))
            blit.endEncoding()
            if let callback = onDisplay {
                drawable.addPresentedHandler { shown in
                    let time = shown.presentedTime
                    DispatchQueue.main.async { callback(time, stamp) }
                }
            }
            command.present(drawable)
            command.addCompletedHandler { done in
                let error: Error? = done.status == .completed ? nil :
                    (done.error ?? ViewerError.failure("Metal presentation failed."))
                DispatchQueue.main.async { completion(error) }
            }
            command.commit()
        } else {
            guard let provider = CGDataProvider(data: Data(pixels) as CFData),
                  let space = CGColorSpace(name: CGColorSpace.sRGB),
                  let image = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32,
                                      bytesPerRow: w*4, space: space,
                                      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue),
                                      provider: provider, decode: nil, shouldInterpolate: true, intent: .defaultIntent)
            else { throw ViewerError.failure("Cannot create the CPU image.") }
            CATransaction.begin()
            CATransaction.setDisableActions(true)
            layer?.contents = image
            CATransaction.commit()
            completion(nil)
        }
    }

    override func mouseDown(with event: NSEvent) { window?.makeFirstResponder(self) }
    override func mouseDragged(with event: NSEvent) {
        if event.modifierFlags.contains(.shift) { rightMouseDragged(with: event); return }
        var camera = scene.camera
        camera.orbit(dx: Float(event.deltaX)*0.01, dy: Float(event.deltaY)*0.01)
        edit?(camera)
    }
    override func rightMouseDragged(with event: NSEvent) {
        var camera = scene.camera
        let scale = 2 / Float(max(1, bounds.height)) / camera.zoom
        camera.pan(dx: -Float(event.deltaX)*scale, dy: Float(event.deltaY)*scale)
        edit?(camera)
    }
    override func scrollWheel(with event: NSEvent) {
        var camera = scene.camera
        camera.magnify(exp(Float(event.scrollingDeltaY)*(event.hasPreciseScrollingDeltas ? 0.008 : 0.08)))
        edit?(camera)
    }
}
