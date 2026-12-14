import TriangleKit
import XCTest

final class ValidationTests: XCTestCase {
    private func shape(x: Float = 0, color: Float = 0, opacity: Float = 1, sigma: Float = 1) -> Triangle {
        Triangle(a: [x, 0, 0], b: [1, 0, 0], c: [0, 1, 0],
                 color: [0, color, 0], opacity: opacity, sigma: sigma)
    }

    private func scene(_ triangles: [Triangle] = [], name: String = "A", bg: Float = 0,
                       camera: Camera = Camera()) -> Scene {
        Scene(name: name, background: [0, 0, bg], triangles: triangles, camera: camera)
    }

    func testRejectNonfiniteState() {
        for x in [Float.nan, .infinity, -.infinity] {
            let cases = [scene(bg: x), scene([shape(x: x)]), scene([shape(color: x)]),
                         scene([shape(opacity: x)]), scene([shape(sigma: x)]),
                         scene(camera: Camera(yaw: x)), scene(camera: Camera(pitch: x)),
                         scene(camera: Camera(zoom: x)), scene(camera: Camera(target: [0, 0, x]))]
            for invalid in cases {
                XCTAssertThrowsError(try invalid.validate())
                XCTAssertThrowsError(try CPU.render(invalid, width: 1, height: 1))
            }
        }
    }

    func testFiniteLimits() {
        let valid = Array(repeating: shape(x: 1000, color: 1, opacity: 0, sigma: 64), count: 256)
        XCTAssertNoThrow(try scene(valid, name: String(repeating: "é", count: 128), bg: 1).validate())
        let invalid = [
            scene(valid + [shape()]), scene(name: ""), scene(name: " \t\n"),
            scene(name: String(repeating: "é", count: 129)), scene(bg: -0.001), scene(bg: 1.001),
            scene([shape(x: -1001)]), scene([shape(color: -0.1)]), scene([shape(color: 1.1)]),
            scene([shape(opacity: 1.1)]), scene([shape(opacity: -0.01)]), scene([shape(sigma: 0)]),
            scene([shape(sigma: 65)]), scene(camera: Camera(zoom: 0)), scene(camera: Camera(zoom: 65)),
            scene(camera: Camera(target: [10001, 0, 0]))
        ]
        for candidate in invalid { XCTAssertThrowsError(try candidate.validate(), candidate.name) }
    }

    func testRasterBudgetsBeforeAllocation() {
        let empty = scene()
        for (w, h) in [(0, 1), (1, -1), (Int.max, Int.max), (Int.min, 1), (1, 4097), (2049, 2048)] {
            XCTAssertThrowsError(try empty.projected(width: w, height: h))
            XCTAssertThrowsError(try CPU.render(empty, width: w, height: h))
        }
        XCTAssertNoThrow(try empty.projected(width: 4096, height: 1024))
        XCTAssertNoThrow(try scene(Array(repeating: shape(), count: 32)).projected(width: 2048, height: 2048))
        XCTAssertThrowsError(try scene(Array(repeating: shape(), count: 33)).projected(width: 2048, height: 2048))
    }
}
