import TriangleKit
import XCTest

final class RasterTests: XCTestCase {
    private let red: SIMD3<Float> = [1, 0, 0]
    private let green: SIMD3<Float> = [0, 1, 0]
    private let blue: SIMD3<Float> = [0, 0, 1]

    // 3-4-5 right triangle with incenter (0, 0) and inradius 1.
    private func shape(_ color: SIMD3<Float>, z: Float = 0, alpha: Float = 0.5,
                       sigma: Float = 1, reverse: Bool = false) -> Triangle {
        let a: SIMD3<Float> = [-1, -1, z]
        let b: SIMD3<Float> = [3, -1, z]
        return Triangle(a: reverse ? b : a, b: reverse ? a : b, c: [-1, 2, z],
                        color: color, opacity: alpha, sigma: sigma)
    }

    private func render(_ shapes: [Triangle], width: Int = 1, height: Int = 1,
                        camera: Camera = Camera()) throws -> [UInt8] {
        let scene = Scene(name: "reference", background: blue, triangles: shapes, camera: camera)
        return try CPU.render(scene, width: width, height: height)
    }

    private func pixel(_ frame: [UInt8], _ width: Int, _ x: Int, _ y: Int) -> [UInt8] {
        let i = 4 * (x + width * y)
        guard i + 4 <= frame.count else { return [] }
        return Array(frame[i..<(i + 4)])
    }

    func testEmptyAndDegenerate() throws {
        let clear = try render([], width: 7, height: 3)
        XCTAssertEqual(clear, Array(repeating: [0, 0, 255, 0] as [UInt8], count: 21).flatMap { $0 })
        let line = Triangle(a: [-1, 0, 0], b: [0, 0, 0], c: [1, 0, 0], color: green)
        XCTAssertEqual(try render([line, shape(red, alpha: 0)], width: 7, height: 3), clear)
    }

    func testSinglePixelTransfer() throws {
        XCTAssertEqual(try render([shape(red)]), [128, 0, 128, 128])
        XCTAssertEqual(try render([shape(red, alpha: 1)]), [252, 0, 3, 252])
        let cutoff: Float = 1 / 255
        XCTAssertEqual(try render([shape(red, alpha: cutoff.nextDown)]), [0, 0, 255, 0])
        XCTAssertEqual(try render([shape(red, alpha: cutoff)]), [1, 0, 254, 1])
    }

    func testFrontToBackAndStableDepthTies() throws {
        let near = shape(red, z: -1)
        let far = shape(green, z: 1)
        let same = shape(green, z: -1)
        XCTAssertEqual(try render([far, near]), [128, 64, 64, 191])
        XCTAssertEqual(try render([near, far]), [128, 64, 64, 191])
        XCTAssertEqual(try render([near, same]), [128, 64, 64, 191])
        XCTAssertEqual(try render([same, near]), [64, 128, 64, 191])
    }

    func testStopBeforeCrossingContribution() throws {
        // Two layers leave 0.075² transmittance. A third would leave
        // 0.00005625, below the stop threshold, so it contributes nothing.
        let front = shape(red, alpha: 0.925)
        let crossing = shape(green, alpha: 1)
        XCTAssertEqual(try render([front, front, crossing]), [254, 0, 1, 254])
    }

    func testRowsAndPowerFalloff() throws {
        // Height 4 places rows at world Y 0.75, 0.25, -0.25, -0.75.
        // Bottom-center distance is 0.25, top-center distance is 0.4.
        let image = try render([shape(red, alpha: 1, sigma: 2)], width: 9, height: 4)
        XCTAssertEqual(image.count, 9 * 4 * 4)
        XCTAssertEqual(pixel(image, 9, 4, 0), [41, 0, 214, 41])
        XCTAssertEqual(pixel(image, 9, 4, 3), [16, 0, 239, 16])
        XCTAssertEqual(pixel(image, 9, 0, 2), [0, 0, 255, 0])
        XCTAssertEqual(pixel(image, 9, 2, 2), [0, 0, 255, 0])
        XCTAssertEqual(image, try render([shape(red, alpha: 1, sigma: 2, reverse: true)], width: 9, height: 4))
    }

    func testDeterminismAndResize() throws {
        let original = try CPU.render(.demo, width: 103, height: 59)
        XCTAssertEqual(original.count, 103 * 59 * 4)
        XCTAssertTrue(stride(from: 3, to: original.count, by: 4).contains { original[$0] > 0 })
        _ = try CPU.render(.demo, width: 59, height: 103)
        XCTAssertEqual(try CPU.render(.demo, width: 103, height: 59), original)
    }
}
