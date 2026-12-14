import Foundation
import Metal
import TriangleKit

/// Synchronous, opt-in Metal rendering of a TriangleKit snapshot.
///
/// The return value contains top-down RGBA8 pixels. RGB includes the scene
/// background. Alpha measures accumulated triangle opacity, excluding background.
public final class MetalRenderer {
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

    public func render(_ scene: Scene, width: Int, height: Int) throws -> [UInt8] {
        // This validates dimensions and bounds total pixel work before allocation.
        let triangles = try scene.projected(width: width, height: height)
        let pixels = width * height
        var dimensions = SIMD4<UInt32>(UInt32(width), UInt32(pixels), UInt32(triangles.count), 0)
        var background = SIMD4<Float>(scene.background, 0)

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
