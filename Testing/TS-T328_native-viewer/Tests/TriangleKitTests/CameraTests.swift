import TriangleKit
import XCTest

final class CameraTests: XCTestCase {
    private func scene(_ camera: Camera) -> Scene {
        let shape = Triangle(a: [0, 0, 0], b: [1, 0, 0], c: [0, 1, 0], color: [1, 0, 0])
        return Scene(name: "Axes", background: .zero, triangles: [shape], camera: camera)
    }

    private func project(_ camera: Camera, width: Int = 9, height: Int = 5) throws -> Projected {
        try XCTUnwrap(scene(camera).projected(width: width, height: height).first)
    }

    func testAxesPanAndZoom() throws {
        var camera = Camera()
        let original = try project(camera)
        XCTAssertEqual(original.a, [4, 2])
        XCTAssertEqual(original.b, [6.5, 2])
        XCTAssertEqual(original.c, [4, -0.5])
        XCTAssertEqual(try project(camera, width: 8, height: 4).a, [3.5, 1.5])
        camera.pan(dx: 0.5, dy: 0.25)
        XCTAssertEqual(camera.target, [0.5, 0.25, 0])
        XCTAssertEqual(try project(camera).a, [2.75, 2.625])
        camera.magnify(2)
        XCTAssertEqual(try project(camera).a, [1.5, 3.25])
        XCTAssertEqual(try project(camera).b, [6.5, 3.25])
    }

    func testOrbitAndRefocus() throws {
        var camera = Camera()
        camera.orbit(dx: .pi / 3, dy: 0)
        let rotated = try project(camera)
        XCTAssertEqual(rotated.a, [4, 2])
        XCTAssertEqual(rotated.b.x, 5.25, accuracy: 1e-5)
        XCTAssertEqual(rotated.c, [4, -0.5])
        camera.target = [100, 100, 100]
        var misplaced = scene(camera)
        misplaced.focus()
        try misplaced.validate()
        let frame = try CPU.render(misplaced, width: 64, height: 64)
        XCTAssertTrue(stride(from: 3, to: frame.count, by: 4).contains { frame[$0] > 0 })
    }
}
