import TriangleEngine
import TriangleKit
import XCTest

final class EngineTests: XCTestCase {
    func testUnsupportedAPIsAndClose() throws {
        for version in [Int.min, 0, 2, Int.max] {
            XCTAssertThrowsError(try Engine(version: version, backend: .cpu)) { error in
                XCTAssertEqual(error as? EngineError, .incompatibleVersion(version))
            }
        }
        let engine = try Engine(version: 1, backend: .cpu)
        guard case .cpu = engine.backend else { return XCTFail("Forced CPU backend changed") }
        XCTAssertNil(engine.device)
        XCTAssertFalse(engine.supportsTraining)
        for command in [TrainingCommand.start, .pause, .resume, .cancel] {
            XCTAssertThrowsError(try engine.request(command)) { error in
                XCTAssertEqual(error as? EngineError, .trainerUnavailable)
            }
        }
        XCTAssertThrowsError(try engine.render(.demo, width: 0, height: 10))
        let expected = try CPU.render(.demo, width: 43, height: 29)
        XCTAssertEqual(try engine.render(.demo, width: 43, height: 29), expected)
        engine.close()
        engine.close()
        XCTAssertThrowsError(try engine.render(.demo, width: 43, height: 29)) { error in
            XCTAssertEqual(error as? EngineError, .closed)
        }
    }
}
