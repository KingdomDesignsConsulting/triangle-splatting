import Foundation
import Metal
import TriangleKit
import TriangleMetal

public enum Backend: String, Sendable { case automatic, metal, cpu }
public enum TrainingCommand: Sendable { case start, pause, resume, cancel }
public enum EngineError: LocalizedError, Equatable {
    case incompatibleVersion(Int), closed, metalUnavailable, trainerUnavailable
    public var errorDescription: String? {
        switch self {
        case .incompatibleVersion(let v): return "Unsupported engine version \(v). Expected 1."
        case .closed: return "The engine has been closed."
        case .metalUnavailable: return "Metal is unavailable. Choose CPU to render this scene."
        case .trainerUnavailable: return "This viewer has no qualified training backend."
        }
    }
}

/// Synchronous, serialized renderer. Call render off the main thread.
/// An explicit Metal request fails if no device is available. Automatic
/// selection can use CPU at initialization. Draw errors always reach the caller.
public final class Engine: @unchecked Sendable {
    public static let interfaceVersion = 1
    public let backend: Backend
    public let selectionReason: String
    public let supportsTraining = false
    public let device: MTLDevice?
    private let lock = NSLock()
    private var renderer: MetalRenderer?
    private var closed = false

    public init(version: Int = 1, backend requested: Backend = .automatic) throws {
        guard version == Self.interfaceVersion else { throw EngineError.incompatibleVersion(version) }
        var message = "CPU selected"
        if requested != .cpu {
            do {
                guard let gpu = MTLCreateSystemDefaultDevice() else { throw EngineError.metalUnavailable }
                renderer = try MetalRenderer(device: gpu)
                device = gpu
                backend = .metal
                selectionReason = gpu.name
                return
            } catch {
                if requested == .metal { throw error }
                message = "CPU fallback · \(error.localizedDescription)"
            }
        }
        device = nil
        backend = .cpu
        selectionReason = message
    }

    public func render(_ scene: Scene, width: Int, height: Int) throws -> [UInt8] {
        try lock.withLock {
            guard !closed else { throw EngineError.closed }
            if let renderer { return try renderer.render(scene, width: width, height: height) }
            return try CPU.render(scene, width: width, height: height)
        }
    }

    public func request(_ command: TrainingCommand) throws {
        try lock.withLock {
            guard !closed else { throw EngineError.closed }
            throw EngineError.trainerUnavailable
        }
    }

    public func close() {
        lock.withLock {
            closed = true
            renderer = nil
        }
    }
}
