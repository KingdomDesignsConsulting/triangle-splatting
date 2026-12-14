import Foundation

@inline(__always)
private func cross(_ u: SIMD2<Float>, _ v: SIMD2<Float>) -> Float {
    let a = u.x * v.y
    let b = u.y * v.x
    return a - b
}

private func length(_ v: SIMD2<Float>) -> Float {
    sqrtf(v.x * v.x + v.y * v.y)
}

public struct Projected: Codable, Equatable, Sendable {
    public let a, b, c: SIMD2<Float>
    public let color: SIMD3<Float>
    public let opacity, sigma: Float

    public init(a: SIMD2<Float>, b: SIMD2<Float>, c: SIMD2<Float>,
                color: SIMD3<Float>, opacity: Float = 1, sigma: Float = 1) {
        self.a = a
        self.b = b
        self.c = c
        self.color = color
        self.opacity = opacity
        self.sigma = sigma
    }

    var twiceArea: Float { cross(b - a, c - a) }

    /// Edges AB, BC, CA. The winding sign makes inward distance positive.
    public var signedInverseLengths: SIMD3<Float> {
        let sign: Float = twiceArea < 0 ? -1 : 1
        return SIMD3(sign / length(b - a), sign / length(c - b), sign / length(a - c))
    }

    public var inverseInradius: Float {
        ((length(b - a) + length(c - b)) + length(a - c)) / abs(twiceArea)
    }
}

public enum CPU {
    @inline(__always)
    private static func byte(_ value: Float) -> UInt8 {
        UInt8(min(1, max(0, value)) * 255 + 0.5)
    }

    /// The RGB channels include the background. A records the accumulated triangle opacity.
    public static func render(_ scene: Scene, width: Int, height: Int) throws -> [UInt8] {
        let faces = try scene.projected(width: width, height: height)
        var sum = [SIMD4<Float>](repeating: .zero, count: width * height)
        var transmission = [Float](repeating: 1, count: width * height)

        for face in faces {
            let a = face.a, b = face.b, c = face.c
            let x0 = max(0, Int(floorf(min(a.x, b.x, c.x))))
            let y0 = max(0, Int(floorf(min(a.y, b.y, c.y))))
            let x1 = min(width - 1, Int(ceilf(max(a.x, b.x, c.x))))
            let y1 = min(height - 1, Int(ceilf(max(a.y, b.y, c.y))))
            guard x0 <= x1, y0 <= y1, face.opacity > 0 else { continue }
            let ab = b - a, bc = c - b, ca = a - c
            let inv = face.signedInverseLengths, scale = face.inverseInradius
            let rgba = SIMD4(face.color, 1)
            for y in y0...y1 {
                for x in x0...x1 {
                    let i = y * width + x
                    let before = transmission[i]
                    guard before > 0 else { continue }
                    let point = SIMD2(Float(x), Float(y))
                    let first = cross(ab, point - a) * inv.x
                    guard first > 0 else { continue }
                    let second = cross(bc, point - b) * inv.y
                    guard second > 0 else { continue }
                    let third = cross(ca, point - c) * inv.z
                    guard third > 0 else { continue }
                    let ratio = min(1, min(first, second, third) * scale)
                    let alpha = min(0.99, face.opacity * powf(ratio, face.sigma))
                    guard alpha >= 1.0 / 255.0 else { continue }
                    let next = before * (1 - alpha)
                    if next < 0.0001 {
                        // A negative sign marks termination while retaining background weight.
                        transmission[i] = -before
                        continue
                    }
                    sum[i] += rgba * (before * alpha)
                    transmission[i] = next
                }
            }
        }
        let bg = SIMD4(scene.background, 0)
        var pixels = [UInt8](repeating: 0, count: sum.count * 4)
        for i in sum.indices {
            let value = sum[i] + bg * abs(transmission[i])
            pixels[4 * i] = byte(value.x)
            pixels[4 * i + 1] = byte(value.y)
            pixels[4 * i + 2] = byte(value.z)
            pixels[4 * i + 3] = byte(value.w)
        }
        return pixels
    }
}

