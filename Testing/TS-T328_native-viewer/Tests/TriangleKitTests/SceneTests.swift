import Foundation
import XCTest
import TriangleKit

final class SceneTests: XCTestCase {
    // A unique directory also exercises spaces, Unicode and periods in URLs.
    private func withFile(_ body: (URL) throws -> Void) throws {
        let fm = FileManager.default
        let directory = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try fm.createDirectory(at: directory, withIntermediateDirectories: false)
        defer { try? fm.removeItem(at: directory) }
        try body(directory.appendingPathComponent("rendu Δ.1.json"))
    }

    private func snapshot(version: Int = 1) -> Scene {
        var camera = Camera()
        camera.yaw = 0.25
        camera.pitch = -0.125
        camera.zoom = 1.25
        camera.target = [0.1, 0.2, -0.1]
        let triangle = Triangle(a: [-0.5, 0.25, 0], b: [0.75, 0, -0.2], c: [0, -0.25, 0.4],
                                color: [0.1, 0.7, 0.9], opacity: 0.3, sigma: 1.33)
        return Scene(version: version, name: "Étoile \u{2728}", background: [0.25, 0, 1],
                     triangles: [triangle], camera: camera)
    }

    func testRoundTripAndReplacement() throws {
        try withFile { url in
            XCTAssertThrowsError(try Scene.load(from: url))
            try Scene.demo.save(to: url)
            XCTAssertEqual(try Scene.load(from: url), .demo)
            // An open reader must still see the complete previous file after replacement.
            let oldBytes = try Data(contentsOf: url)
            let oldReader = try FileHandle(forReadingFrom: url)
            defer { try? oldReader.close() }
            let scene = snapshot()
            try scene.save(to: url)
            XCTAssertEqual(try oldReader.readToEnd(), oldBytes)
            let restored = try Scene.load(from: url)
            XCTAssertEqual(restored, scene)
            XCTAssertEqual(try CPU.render(restored, width: 65, height: 49),
                           try CPU.render(scene, width: 65, height: 49))
            let directory = url.deletingLastPathComponent()
            XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: directory.path), [url.lastPathComponent])
        }
    }

    func testUnsupportedVersionsPreserveExistingDocument() throws {
        try withFile { url in
            try Scene.demo.save(to: url)
            let baseline = try Data(contentsOf: url)
            for version in [-1, 0, 2, Int.max] {
                let unsupported = snapshot(version: version)
                XCTAssertThrowsError(try unsupported.validate())
                XCTAssertThrowsError(try unsupported.save(to: url))
                XCTAssertEqual(try Data(contentsOf: url), baseline)
                XCTAssertEqual(try Scene.load(from: url), .demo)
            }
        }
    }

    func testRejectMalformedAndRecover() throws {
        try withFile { url in
            let encoded = try JSONEncoder().encode(snapshot())
            var cases = [Data(), Data([0xFF, 0]), Data("{}".utf8), Data("[]".utf8), Data(encoded.dropLast())]
            for version in [0, 2] {
                cases.append(try JSONEncoder().encode(snapshot(version: version)))
            }
            for bytes in cases {
                try bytes.write(to: url)
                XCTAssertThrowsError(try Scene.load(from: url))
                XCTAssertEqual(try Data(contentsOf: url), bytes)
            }
            try snapshot().save(to: url)
            XCTAssertEqual(try Scene.load(from: url), snapshot())
        }
    }
}

extension SceneTests {
    func testFileSizeBoundIncludesWhitespace() throws {
        try withFile { url in
            let value = snapshot()
            var data = try JSONEncoder().encode(value)
            data.append(Data(repeating: 32, count: (1 << 20) - data.count))
            try data.write(to: url)
            XCTAssertEqual(try Scene.load(from: url), value)
            data.append(32)
            try data.write(to: url)
            XCTAssertThrowsError(try Scene.load(from: url))
        }
    }
}
