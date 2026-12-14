import Foundation
import Metal
import TriangleKit

// TS-T336 diagnostic. Inputs are valid only for this draw. The selector and
// both encoders consume the same immutable projection. No cross-frame cache.
struct ProjectedDraw {
    let records: [Projected]
    let width, height: Int
    let background: SIMD3<Float>

    init(_ scene: Scene, width: Int, height: Int, projections: inout Int) throws {
        projections += 1
        records = try scene.projected(width:width,height:height)
        self.width = width
        self.height = height
        background = scene.background
    }

    var useTiles: Bool {
        guard records.count >= 64 else { return false }
        var references = 0
        for t in records {
            let x0 = max(0,Int(floorf(min(t.a.x,t.b.x,t.c.x))))
            let x1 = min(width-1,Int(ceilf(max(t.a.x,t.b.x,t.c.x))))
            let y0 = max(0,Int(floorf(min(t.a.y,t.b.y,t.c.y))))
            let y1 = min(height-1,Int(ceilf(max(t.a.y,t.b.y,t.c.y))))
            if x0 <= x1 && y0 <= y1 {
                references += (x1/16 - x0/16 + 1) * (y1/16 - y0/16 + 1)
            }
        }
        let tiles = ((width + 15)/16) * ((height + 15)/16)
        return references <= 65_536 && references <= (tiles * records.count)/4
    }
}

// Dense encoder derived from TS-T328 MetalRenderer.
private final class ReusedDense {
    public enum Failure: LocalizedError {
        case unavailable(String)
        case incomplete(String)

        public var errorDescription: String? {
            switch self {
            case .unavailable(let item): return "Metal could not create the " + item + "."
            case .incomplete(let reason): return "Metal rendering did not complete. " + reason
            }
        }
    }

    private let device: MTLDevice
    private let queue: MTLCommandQueue
    private let pipeline: MTLComputePipelineState

    public init(device: MTLDevice) throws {
        let options = MTLCompileOptions()
        options.languageVersion = .version3_1
        options.fastMathEnabled = false
        let library = try device.makeLibrary(source: Self.shader, options: options)
        guard let function = library.makeFunction(name: "compositeSnapshot") else {
            throw Failure.unavailable("compositing function")
        }
        pipeline = try device.makeComputePipelineState(function: function)
        guard let queue = device.makeCommandQueue() else {
            throw Failure.unavailable("command queue")
        }
        self.queue = queue
        self.device = device
    }

    func render(_ draw: ProjectedDraw) throws -> [UInt8] {
        let width = draw.width, height = draw.height
        let triangles = draw.records
        let pixels = width * height
        var dimensions = SIMD4<UInt32>(UInt32(width), UInt32(pixels), UInt32(triangles.count), 0)
        var background = SIMD4<Float>(draw.background, 0)

        // Transfer four float4 values per triangle. No Swift struct padding or
        // Codable representation crosses the device boundary.
        var rows = [SIMD4<Float>]()
        rows.reserveCapacity(4 * triangles.count)
        for t in triangles {
            rows.append(SIMD4(t.a.x, t.a.y, t.b.x, t.b.y))
            rows.append(SIMD4(t.c.x, t.c.y, t.opacity, t.sigma))
            rows.append(SIMD4(t.color, 0))
            rows.append(SIMD4(t.signedInverseLengths, t.inverseInradius))
        }
        if rows.isEmpty { rows.append(.zero) } // Bind a nonempty buffer with count zero.
        let input = rows.withUnsafeBytes { bytes -> MTLBuffer? in
            guard let address = bytes.baseAddress else { return nil }
            return device.makeBuffer(bytes: address, length: bytes.count, options: .storageModeShared)
        }
        guard let input else { throw Failure.unavailable("triangle buffer") }
        let byteCount = pixels * 4
        guard let output = device.makeBuffer(length: byteCount, options: .storageModeShared) else {
            throw Failure.unavailable("image buffer")
        }
        guard let command = queue.makeCommandBuffer() else {
            throw Failure.unavailable("command buffer")
        }
        guard let encoder = command.makeComputeCommandEncoder() else {
            throw Failure.unavailable("compute encoder")
        }
        encoder.setComputePipelineState(pipeline)
        encoder.setBuffer(input, offset: 0, index: 0)
        encoder.setBytes(&dimensions, length: MemoryLayout<SIMD4<UInt32>>.size, index: 1)
        encoder.setBytes(&background, length: MemoryLayout<SIMD4<Float>>.size, index: 2)
        encoder.setBuffer(output, offset: 0, index: 3)
        let groupSize = max(1, min(128, pipeline.maxTotalThreadsPerThreadgroup))
        let groups = (pixels + groupSize - 1) / groupSize
        encoder.dispatchThreadgroups(
            MTLSize(width: groups, height: 1, depth: 1),
            threadsPerThreadgroup: MTLSize(width: groupSize, height: 1, depth: 1)
        )
        encoder.endEncoding()
        command.commit()
        command.waitUntilCompleted()
        guard command.status == .completed, command.error == nil else {
            throw Failure.incomplete(command.error?.localizedDescription ?? "No driver diagnostic.")
        }
        return withExtendedLifetime(output) {
            Array(UnsafeRawBufferPointer(start: output.contents(), count: byteCount))
        }
    }

    private static let shader = """
    #include <metal_stdlib>
    using namespace metal;
    #pragma clang fp contract(off)

    static inline float edge(float2 a, float2 b, float2 point) {
        float2 direction = b - a;
        float2 offset = point - a;
        return direction.x * offset.y - direction.y * offset.x;
    }

    kernel void compositeSnapshot(
        device const float4 *rows [[buffer(0)]],
        constant uint4 &dimensions [[buffer(1)]],
        constant float4 &background [[buffer(2)]],
        device uchar4 *image [[buffer(3)]],
        uint index [[thread_position_in_grid]]
    ) {
        if (index >= dimensions.y) return;
        float2 point = float2(index % dimensions.x, index / dimensions.x);
        float4 result = 0.0f;
        float remaining = 1.0f;
        for (uint t = 0; t < dimensions.z; ++t) {
            float4 ab = rows[4*t];
            float4 shape = rows[4*t + 1];
            float2 lower = floor(min(min(ab.xy, ab.zw), shape.xy));
            float2 upper = ceil(max(max(ab.xy, ab.zw), shape.xy));
            if (any(point < lower) || any(point > upper) || shape.z <= 0.0f) continue;

            float4 scale = rows[4*t + 3];
            float d0 = edge(ab.xy, ab.zw, point) * scale.x;
            float d1 = edge(ab.zw, shape.xy, point) * scale.y;
            float d2 = edge(shape.xy, ab.xy, point) * scale.z;
            float inside = min(min(d0, d1), d2);
            if (inside <= 0.0f) continue;

            float coverage = min(1.0f, inside * scale.w);
            float alpha = min(0.99f, shape.z * precise::pow(coverage, shape.w));
            if (alpha < 1.0f / 255.0f) continue;
            float next = remaining * (1.0f - alpha);
            if (next < 0.0001f) break;
            result += float4(rows[4*t + 2].xyz, 1.0f) * (remaining * alpha);
            remaining = next;
        }
        result += background * remaining;
        image[index] = uchar4(clamp(result, 0.0f, 1.0f) * 255.0f + 0.5f);
    }
    """
}

// Tile lists and encoder derived from TS-T330 TiledRenderer.
final class ReuseRenderer {
    public private(set) var fallback = false
    public private(set) var offsets: [UInt32] = []
    public private(set) var ids: [UInt32] = []

    private typealias Failure = ReusedDense.Failure
    private let dense: ReusedDense
    private let device: MTLDevice
    private let queue: MTLCommandQueue
    private let pipeline: MTLComputePipelineState

    /// Internal input must come from Scene.projected. The scene contract bounds
    /// each axis by 4096, the face count by 256 and all projected coordinates.
    /// Tiles intersecting an inclusive pixel bound are retained in both orders
    /// of winding. A nil result requests the unmodified dense implementation.
    static func list(_ faces: [Projected], width: Int, height: Int)
        -> (offsets: [UInt32], ids: [UInt32])? {
        let columns = (width + 15) / 16
        let tiles = columns * ((height + 15) / 16)
        var ranges: [(index: UInt32, x: ClosedRange<Int>, y: ClosedRange<Int>)] = []
        ranges.reserveCapacity(faces.count)
        var references = 0
        for (i, t) in faces.enumerated() {
            let left = max(0, Int(floorf(min(t.a.x, t.b.x, t.c.x))))
            let right = min(width - 1, Int(ceilf(max(t.a.x, t.b.x, t.c.x))))
            let top = max(0, Int(floorf(min(t.a.y, t.b.y, t.c.y))))
            let bottom = min(height - 1, Int(ceilf(max(t.a.y, t.b.y, t.c.y))))
            guard left <= right, top <= bottom else { continue }
            let x = (left / 16)...(right / 16)
            let y = (top / 16)...(bottom / 16)
            let count = x.count * y.count
            guard count <= 65_536 - references else { return nil }
            references += count
            ranges.append((UInt32(i), x, y))
        }

        // Prefix offsets specify disjoint output intervals per tile.
        var offsets = [UInt32](repeating: 0, count: tiles + 1)
        for row in ranges {
            for y in row.y {
                for x in row.x { offsets[y * columns + x + 1] += 1 }
            }
        }
        for i in 0..<tiles { offsets[i + 1] += offsets[i] }
        precondition(offsets[tiles] == UInt32(references))
        var cursor = offsets
        var ids = [UInt32](repeating: 0, count: references)
        // Filling in projected order preserves depth ties within every tile.
        for row in ranges {
            for y in row.y {
                for x in row.x {
                    let tile = y * columns + x
                    ids[Int(cursor[tile])] = row.index
                    cursor[tile] += 1
                }
            }
        }
        return (offsets, ids)
    }

    public init(device: MTLDevice) throws {
        dense = try ReusedDense(device: device)
        let options = MTLCompileOptions()
        options.languageVersion = .version3_1
        options.fastMathEnabled = false
        let library = try device.makeLibrary(source: Self.shader, options: options)
        guard let function = library.makeFunction(name: "compositeOrderedTiles") else {
            throw Failure.unavailable("compositing function")
        }
        pipeline = try device.makeComputePipelineState(function: function)
        guard let queue = device.makeCommandQueue() else {
            throw Failure.unavailable("command queue")
        }
        self.queue = queue
        self.device = device
    }

    private(set) var projections = 0
    private(set) var selected = false
    private(set) var usedTiles = false

    func render(_ scene: Scene, width: Int, height: Int) throws -> [UInt8] {
        projections = 0
        usedTiles = false
        let draw = try ProjectedDraw(scene,width:width,height:height,projections:&projections)
        selected = draw.useTiles
        guard selected else {
            offsets = []
            ids = []
            fallback = false
            return try dense.render(draw)
        }
        let triangles = draw.records
        guard let list = Self.list(triangles, width: width, height: height) else {
            offsets = []
            ids = []
            fallback = true
            return try dense.render(draw)
        }
        usedTiles = true
        offsets = list.offsets
        ids = list.ids
        fallback = false
        let entries = (offsets + ids).withUnsafeBytes { bytes -> MTLBuffer? in
            guard let address = bytes.baseAddress else { return nil }
            return device.makeBuffer(bytes: address, length: bytes.count, options: .storageModeShared)
        }
        guard let entries else { throw Failure.unavailable("ordered tile buffer") }
        let pixels = width * height
        var dimensions = SIMD4<UInt32>(UInt32(width), UInt32(pixels), UInt32(triangles.count), UInt32(offsets.count))
        var background = SIMD4<Float>(draw.background, 0)

        // Transfer four float4 values per triangle. No Swift struct padding or
        // Codable representation crosses the device boundary.
        var rows = [SIMD4<Float>]()
        rows.reserveCapacity(4 * triangles.count)
        for t in triangles {
            rows.append(SIMD4(t.a.x, t.a.y, t.b.x, t.b.y))
            rows.append(SIMD4(t.c.x, t.c.y, t.opacity, t.sigma))
            rows.append(SIMD4(t.color, 0))
            rows.append(SIMD4(t.signedInverseLengths, t.inverseInradius))
        }
        if rows.isEmpty { rows.append(.zero) } // Bind a nonempty buffer with count zero.
        let input = rows.withUnsafeBytes { bytes -> MTLBuffer? in
            guard let address = bytes.baseAddress else { return nil }
            return device.makeBuffer(bytes: address, length: bytes.count, options: .storageModeShared)
        }
        guard let input else { throw Failure.unavailable("triangle buffer") }
        let byteCount = pixels * 4
        guard let output = device.makeBuffer(length: byteCount, options: .storageModeShared) else {
            throw Failure.unavailable("image buffer")
        }
        guard let command = queue.makeCommandBuffer() else {
            throw Failure.unavailable("command buffer")
        }
        guard let encoder = command.makeComputeCommandEncoder() else {
            throw Failure.unavailable("compute encoder")
        }
        encoder.setComputePipelineState(pipeline)
        encoder.setBuffer(input, offset: 0, index: 0)
        encoder.setBytes(&dimensions, length: MemoryLayout<SIMD4<UInt32>>.size, index: 1)
        encoder.setBytes(&background, length: MemoryLayout<SIMD4<Float>>.size, index: 2)
        encoder.setBuffer(output, offset: 0, index: 3)
        encoder.setBuffer(entries, offset: 0, index: 4)
        let groupSize = max(1, min(128, pipeline.maxTotalThreadsPerThreadgroup))
        let groups = (pixels + groupSize - 1) / groupSize
        encoder.dispatchThreadgroups(
            MTLSize(width: groups, height: 1, depth: 1),
            threadsPerThreadgroup: MTLSize(width: groupSize, height: 1, depth: 1)
        )
        encoder.endEncoding()
        command.commit()
        command.waitUntilCompleted()
        guard command.status == .completed, command.error == nil else {
            throw Failure.incomplete(command.error?.localizedDescription ?? "No driver diagnostic.")
        }
        return withExtendedLifetime(output) {
            Array(UnsafeRawBufferPointer(start: output.contents(), count: byteCount))
        }
    }

    private static let shader = """
    #include <metal_stdlib>
    using namespace metal;
    #pragma clang fp contract(off)

    static inline float edge(float2 a, float2 b, float2 point) {
        float2 direction = b - a;
        float2 offset = point - a;
        return direction.x * offset.y - direction.y * offset.x;
    }

    kernel void compositeOrderedTiles(
        device const float4 *rows [[buffer(0)]],
        constant uint4 &dimensions [[buffer(1)]],
        constant float4 &background [[buffer(2)]],
        device uchar4 *image [[buffer(3)]],
        device const uint *entries [[buffer(4)]],
        uint index [[thread_position_in_grid]]
    ) {
        if (index >= dimensions.y) return;
        float2 point = float2(index % dimensions.x, index / dimensions.x);
        float4 result = 0.0f;
        float remaining = 1.0f;
        uint columns = (dimensions.x + 15u) / 16u;
        uint tile = ((index / dimensions.x) / 16u) * columns + (index % dimensions.x) / 16u;
        uint end = entries[tile + 1u];
        for (uint slot = entries[tile]; slot < end; ++slot) {
            uint t = entries[dimensions.w + slot];
            float4 ab = rows[4*t];
            float4 shape = rows[4*t + 1];
            float2 lower = floor(min(min(ab.xy, ab.zw), shape.xy));
            float2 upper = ceil(max(max(ab.xy, ab.zw), shape.xy));
            if (any(point < lower) || any(point > upper) || shape.z <= 0.0f) continue;

            float4 scale = rows[4*t + 3];
            float d0 = edge(ab.xy, ab.zw, point) * scale.x;
            float d1 = edge(ab.zw, shape.xy, point) * scale.y;
            float d2 = edge(shape.xy, ab.xy, point) * scale.z;
            float inside = min(min(d0, d1), d2);
            if (inside <= 0.0f) continue;

            float coverage = min(1.0f, inside * scale.w);
            float alpha = min(0.99f, shape.z * precise::pow(coverage, shape.w));
            if (alpha < 1.0f / 255.0f) continue;
            float next = remaining * (1.0f - alpha);
            if (next < 0.0001f) break;
            result += float4(rows[4*t + 2].xyz, 1.0f) * (remaining * alpha);
            remaining = next;
        }
        result += background * remaining;
        image[index] = uchar4(clamp(result, 0.0f, 1.0f) * 255.0f + 0.5f);
    }
    """
}

