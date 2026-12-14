import Foundation

public struct Triangle: Codable, Equatable, Sendable {
    public var a, b, c: SIMD3<Float>
    public var color: SIMD3<Float>
    public var opacity, sigma: Float

    public init(a: SIMD3<Float>, b: SIMD3<Float>, c: SIMD3<Float>,
                color: SIMD3<Float>, opacity: Float = 1, sigma: Float = 1) {
        self.a = a
        self.b = b
        self.c = c
        self.color = color
        self.opacity = opacity
        self.sigma = sigma
    }
}

private func clamped(_ x: Float, _ low: Float, _ high: Float) -> Float {
    min(high, max(low, x))
}

private func within(_ v: SIMD3<Float>, _ range: ClosedRange<Float>) -> Bool {
    range.contains(v.x) && range.contains(v.y) && range.contains(v.z)
}

public struct Camera: Codable, Equatable, Sendable {
    /// Angles in radians. Increasing yaw turns the right axis toward negative Z.
    public var yaw, pitch, zoom: Float
    public var target: SIMD3<Float>

    public init(yaw: Float = 0, pitch: Float = 0, zoom: Float = 1,
                target: SIMD3<Float> = .zero) {
        self.yaw = yaw
        self.pitch = pitch
        self.zoom = zoom
        self.target = target
    }

    fileprivate var axes: (right: SIMD3<Float>, up: SIMD3<Float>, depth: SIMD3<Float>) {
        let cy = cosf(yaw), sy = sinf(yaw), cp = cosf(pitch), sp = sinf(pitch)
        return (SIMD3(cy, 0, -sy), SIMD3(sy * sp, cp, cy * sp), SIMD3(sy * cp, -sp, cy * cp))
    }

    public mutating func orbit(dx: Float, dy: Float) {
        guard dx.isFinite, dy.isFinite else { return }
        yaw = (yaw + dx).remainder(dividingBy: 2 * Float.pi)
        pitch = clamped(pitch + dy, -1.55, 1.55)
    }

    /// Adds camera-plane world units to the target. Positive dy points up.
    public mutating func pan(dx: Float, dy: Float) {
        guard dx.isFinite, dy.isFinite else { return }
        let frame = axes
        let p = target + frame.right * dx + frame.up * dy
        for i in 0..<3 { target[i] = clamped(p[i], -10_000, 10_000) }
    }

    public mutating func magnify(_ factor: Float) {
        guard factor.isFinite, factor > 0 else { return }
        zoom = clamped(zoom * factor, 0.05, 64)
    }
}

public enum SceneError: Error, LocalizedError, Sendable {
    case version(Int)
    case invalidName
    case invalidCamera
    case invalidBackground
    case invalidTriangle(Int)
    case tooManyTriangles
    case invalidSize
    case fileTooLarge
    case invalidFile

    public var errorDescription: String? {
        switch self {
        case .version(let version): return "Unsupported scene version \(version). Expected version 1."
        case .invalidName: return "Use a nonblank scene name up to 256 UTF-8 bytes."
        case .invalidCamera: return "Camera settings are out of range."
        case .invalidBackground: return "Background color components must be between 0 and 1."
        case .invalidTriangle(let i): return "Triangle \(i + 1) has an invalid coordinate, color, opacity or sigma."
        case .tooManyTriangles: return "A scene can contain at most 256 triangles."
        case .invalidSize: return "The requested image size or scene workload exceeds the rendering limits."
        case .fileTooLarge: return "A scene file can contain at most 1 MiB."
        case .invalidFile: return "Choose a local scene file."
        }
    }
}

public struct Scene: Codable, Equatable, Sendable {
    public var version: Int
    public var name: String
    public var background: SIMD3<Float>
    public var triangles: [Triangle]
    public var camera: Camera

    public init(version: Int = 1, name: String, background: SIMD3<Float>,
                triangles: [Triangle], camera: Camera = Camera()) {
        self.version = version
        self.name = name
        self.background = background
        self.triangles = triangles
        self.camera = camera
    }

    public func validate() throws {
        guard version == 1 else { throw SceneError.version(version) }
        guard name.utf8.count <= 256, !name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        else { throw SceneError.invalidName }
        guard within(background, 0...1) else { throw SceneError.invalidBackground }
        guard (-Float.pi...Float.pi).contains(camera.yaw), (-1.55...1.55).contains(camera.pitch),
              (0.05...64).contains(camera.zoom), within(camera.target, -10_000...10_000)
        else { throw SceneError.invalidCamera }
        guard triangles.count <= 256 else { throw SceneError.tooManyTriangles }
        for (i, t) in triangles.enumerated() {
            guard within(t.a, -1_000...1_000), within(t.b, -1_000...1_000), within(t.c, -1_000...1_000),
                  within(t.color, 0...1), (0...1).contains(t.opacity), (0.01...64).contains(t.sigma)
            else { throw SceneError.invalidTriangle(i) }
        }
    }

    private static let fileLimit = 1 << 20

    public static func load(from url: URL) throws -> Scene {
        guard url.isFileURL else { throw SceneError.invalidFile }
        let info = try url.resourceValues(forKeys: [.fileSizeKey, .isRegularFileKey])
        guard info.isRegularFile == true else { throw SceneError.invalidFile }
        guard (info.fileSize ?? 0) <= fileLimit else { throw SceneError.fileTooLarge }
        let input = try FileHandle(forReadingFrom: url)
        defer { try? input.close() }
        var data = Data()
        while let part = try input.read(upToCount: fileLimit + 1 - data.count), !part.isEmpty {
            data.append(part)
            guard data.count <= fileLimit else { throw SceneError.fileTooLarge }
        }
        let scene = try JSONDecoder().decode(Scene.self, from: data)
        try scene.validate()
        return scene
    }

    public func save(to url: URL) throws {
        guard url.isFileURL else { throw SceneError.invalidFile }
        try validate()
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
        let data = try encoder.encode(self)
        guard data.count <= Self.fileLimit else { throw SceneError.fileTooLarge }
        try data.write(to: url, options: .atomic)
    }

    /// Face the XY plane and frame the scene on the reference 16:10 canvas.
    public mutating func focus() {
        camera = Camera()
        guard let first = triangles.first, triangles.count <= 256 else { return }
        var low = first.a, high = first.a
        for t in triangles {
            for point in [t.a, t.b, t.c] {
                guard within(point, -1_000...1_000) else { return }
                for i in 0..<3 {
                    low[i] = min(low[i], point[i])
                    high[i] = max(high[i], point[i])
                }
            }
        }
        camera.target = (low + high) * 0.5
        let span = high - low
        camera.zoom = clamped(1.84 / max(0.0001, max(span.y, span.x / 1.6)), 0.05, 64)
    }

    /// Pixel centers have integer coordinates. Projected Y increases downward.
    public func projected(width: Int, height: Int) throws -> [Projected] {
        try validate()
        guard (1...4096).contains(width), (1...4096).contains(height),
              width * height <= 4_194_304, width * height * triangles.count <= 134_217_728
        else { throw SceneError.invalidSize }
        let frame = camera.axes
        let scale = Float(height) * 0.5 * camera.zoom
        let center = SIMD2(Float(width - 1), Float(height - 1)) * 0.5
        func dot(_ a: SIMD3<Float>, _ b: SIMD3<Float>) -> Float {
            (a.x * b.x + a.y * b.y) + a.z * b.z
        }
        func pixel(_ v: SIMD3<Float>) -> SIMD2<Float> {
            let p = v - camera.target
            return center + SIMD2(dot(p, frame.right), -dot(p, frame.up)) * scale
        }
        var result: [(depth: Float, index: Int, triangle: Projected)] = []
        for (index, t) in triangles.enumerated() {
            let face = Projected(a: pixel(t.a), b: pixel(t.b), c: pixel(t.c),
                                 color: t.color, opacity: t.opacity, sigma: t.sigma)
            guard abs(face.twiceArea) > 1e-8 else { continue }
            let midpoint = ((t.a + t.b) + t.c) / 3
            result.append((dot(midpoint - camera.target, frame.depth), index, face))
        }
        result.sort { $0.depth == $1.depth ? $0.index < $1.index : $0.depth < $1.depth }
        return result.map { $0.triangle }
    }
}

