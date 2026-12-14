import AppKit
import TriangleEngine
import TriangleKit

@MainActor func launch() throws {
    var args = Array(CommandLine.arguments.dropFirst())
    if args == ["--verify-metal"] { try verifyMetal() }
    let probe = args == ["--verify-window"]
    if probe { args.removeAll() }
    let cpu = args.first == "--cpu"
    if cpu { args.removeFirst() }
    guard args.count <= 1, args.first?.hasPrefix("-") != true else {
        throw ViewerError.failure("Usage: TriangleViewer [--cpu] [scene.json]")
    }
    let source = args.first.map { URL(fileURLWithPath: $0) }
    let initial = try source.map { try Scene.load(from: $0) } ?? Scene.demo
    let engine = try Engine(backend: probe ? .metal : (cpu ? .cpu : .automatic))
    let application = NSApplication.shared
    application.setActivationPolicy(probe ? .accessory : .regular)
    let studio = try Studio(engine: engine, initial: initial, source: source, verifying: probe)
    if probe { verifyWindow(studio) }
    application.delegate = studio
    withExtendedLifetime(studio) { application.run() }
}

do { try MainActor.assumeIsolated { try launch() } }
catch { fail(error) }
