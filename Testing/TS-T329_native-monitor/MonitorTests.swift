import CryptoKit
import Darwin
import Foundation
import TriangleEngine
import TriangleKit
import XCTest

final class MonitorTests: XCTestCase {
    private struct Snapshot: Encodable {
        let iteration: Int
        let revision: Int
        let scene: Scene
    }

    private func withRun(_ perform: (URL) throws -> Void) throws {
        let fm = FileManager.default
        // Foundation can spell a temporary folder with /var, a symlink on
        // macOS. Resolve only the test harness directory before creating data.
        let env = ProcessInfo.processInfo.environment
        let root = env["TS329_SCRATCH"] ?? env["TMPDIR"] ?? fm.temporaryDirectory.path
        let resolved = try XCTUnwrap(realpath(root, nil))
        defer { free(resolved) }
        let folder = URL(fileURLWithPath: String(cString: resolved), isDirectory: true)
            .appendingPathComponent(UUID().uuidString, isDirectory: true)
        try fm.createDirectory(at: folder, withIntermediateDirectories: false)
        defer { try? fm.removeItem(at: folder) }
        try perform(folder)
    }

    private func step(_ index: Int, elapsed: Int = 1, population: Int = 10,
                      loss: String = "0.25") -> String {
        "{\"iteration\":\(index),\"loss\":\(loss),\"elapsed_seconds\":\(elapsed),\"population\":\(population)}\n"
    }

    private func publish(_ contents: String, _ folder: URL, file: String = "steps.jsonl") throws {
        try Data(contents.utf8).write(to: folder.appendingPathComponent(file), options: .atomic)
    }

    private func preview(_ folder: URL, _ iteration: Int, _ revision: Int, scene: Scene = .demo) throws {
        let packet = Snapshot(iteration: iteration, revision: revision, scene: scene)
        try JSONEncoder().encode(packet).write(to: folder.appendingPathComponent("preview.json"), options: .atomic)
    }

    func testPartialAppendAndReplacement() throws {
        try withRun { folder in
            let line = step(7)
            try publish(String(line.dropLast()), folder)
            let observer = try RunObserver(folder: folder)
            XCTAssertThrowsError(try observer.poll())
            let file = folder.appendingPathComponent("steps.jsonl")
            let sink = try FileHandle(forWritingTo: file)
            defer { try? sink.close() }
            try sink.seekToEnd()
            try sink.write(contentsOf: Data(("\n" + step(8).dropLast()).utf8))
            let first = try observer.poll()
            XCTAssertEqual(first.iteration, 7)
            XCTAssertEqual(first.population, 10)
            XCTAssertEqual(first.loss, 0.25)
            XCTAssertEqual(first.elapsed, 1)
            XCTAssertNil(first.scene)
            XCTAssertNil(first.checkpoint)
            try sink.write(contentsOf: Data([10]))
            XCTAssertEqual(try observer.poll().iteration, 8)
            try publish(step(9), folder)
            XCTAssertEqual(try observer.poll().iteration, 9)
            try publish(step(7), folder)
            XCTAssertThrowsError(try observer.poll())
            XCTAssertEqual(try RunObserver(folder: folder).poll().iteration, 7)
        }
    }

    func testInvalidStepsAndTransactionalRecovery() throws {
        try withRun { folder in
            XCTAssertThrowsError(try RunObserver(folder: folder).poll())
            try publish(step(4, elapsed: 10), folder)
            let observer = try RunObserver(folder: folder)
            XCTAssertEqual(try observer.poll().iteration, 4)
            let invalid = ["{\n", "{}\n", step(3, elapsed: 11), step(4, elapsed: 10, population: 11),
                           step(5, elapsed: 9), step(5, elapsed: 11, population: 0),
                           step(5, elapsed: 11, loss: "-0.1"), step(5, elapsed: 11, loss: "NaN"),
                           step(5, elapsed: 11, loss: "1e999"), step(5, elapsed: 11, loss: "null")]
            for record in invalid {
                try publish(step(4, elapsed: 10) + record, folder)
                XCTAssertThrowsError(try observer.poll())
            }
            try publish(step(5, elapsed: 10), folder)
            XCTAssertEqual(try observer.poll().iteration, 5)
        }
    }

    func testCheckpointIsOnlyReportedMetadata() throws {
        try withRun { folder in
            let name = "resume_13.json"
            try publish(step(13), folder)
            let observer = try RunObserver(folder: folder)
            let digest = String(repeating: "a", count: 64)
            let valid = """
            {"iteration":13,"population":10,"resumable":true,"bytes":8,"sha256":"\(digest)"}
            """
            for (from, to) in [("13", "12"), ("10", "20"), ("true", "false"), ("8", "0"),
                               (digest, "abc"), (digest, String(repeating: "g", count: 64))] {
                try publish(valid.replacingOccurrences(of: from, with: to), folder, file: name)
                XCTAssertThrowsError(try observer.poll())
            }
            try publish(valid + String(repeating: " ", count: 16384), folder, file: name)
            XCTAssertThrowsError(try observer.poll())
            try publish(valid, folder, file: name)
            // There is deliberately no model payload in this directory.
            XCTAssertEqual(try observer.poll().checkpoint, 13)
            try publish(step(14), folder)
            XCTAssertNil(try observer.poll().checkpoint)
        }
    }

    func testPreviewOrderingAndSlowReader() throws {
        try withRun { folder in
            try publish(step(8), folder)
            try preview(folder, 8, 1)
            let observer = try RunObserver(folder: folder)
            XCTAssertEqual(try observer.poll().scene, .demo)
            let duplicate = try observer.poll()
            XCTAssertNil(duplicate.scene)
            XCTAssertEqual(duplicate.revision, 1)
            var moved = Scene.demo
            moved.camera.pan(dx: 1, dy: 0)
            try preview(folder, 8, 1, scene: moved)
            XCTAssertThrowsError(try observer.poll())
            try preview(folder, 8, 0)
            XCTAssertThrowsError(try observer.poll())
            try preview(folder, 7, 100)
            let stale = try observer.poll()
            XCTAssertNil(stale.scene)
            XCTAssertNil(stale.revision)
            XCTAssertEqual(stale.iteration, 8)
            try preview(folder, 9, 100)
            XCTAssertThrowsError(try observer.poll())
            for index in 2...12 {
                try publish(step(index + 7), folder)
                try preview(folder, index + 7, index, scene: moved)
            }
            let latest = try observer.poll()
            XCTAssertEqual(latest.iteration, 19)
            XCTAssertEqual(latest.revision, 12)
            XCTAssertEqual(latest.scene, moved)
            weak var dropped: RunObserver?
            do {
                let reopened = try RunObserver(folder: folder)
                dropped = reopened
                XCTAssertEqual(try reopened.poll().scene, moved)
            }
            XCTAssertNil(dropped)
        }
    }

    func testTornAndInvalidPreviewPreserveWatermarks() throws {
        try withRun { folder in
            try publish(step(3), folder)
            let observer = try RunObserver(folder: folder)
            try preview(folder, 3, 3)
            XCTAssertEqual(try observer.poll().revision, 3)
            try publish(step(20), folder)
            try publish("{", folder, file: "preview.json")
            XCTAssertThrowsError(try observer.poll())
            var invalid = Scene.demo
            invalid.version = 99
            try preview(folder, 20, 30, scene: invalid)
            XCTAssertThrowsError(try observer.poll())
            try publish(step(4), folder)
            try preview(folder, 4, 4)
            XCTAssertEqual(try observer.poll().revision, 4)
        }
    }

    func testBoundedTailAndReadOnlyFiles() throws {
        try withRun { folder in
            let contents = String(repeating: step(1), count: 3000) + step(2)
            let file = folder.appendingPathComponent("steps.jsonl")
            try publish(contents, folder)
            let observer = try RunObserver(folder: folder)
            XCTAssertEqual(try observer.poll().iteration, 2)
            XCTAssertEqual(try Data(contentsOf: file), Data(contents.utf8))
            XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: folder.path), ["steps.jsonl"])
            try publish(contents + String(repeating: "x", count: 140000), folder)
            XCTAssertThrowsError(try observer.poll())
            try publish(step(3), folder)
            XCTAssertEqual(try observer.poll().iteration, 3)
        }
    }

    func testSymlinkInputRejected() throws {
        try withRun { folder in
            let name = "capture.jsonl"
            let observer = try RunObserver(folder: folder)
            try publish(step(1), folder, file: name)
            try FileManager.default.createSymbolicLink(at: folder.appendingPathComponent("steps.jsonl"),
                                                       withDestinationURL: folder.appendingPathComponent(name))
            XCTAssertThrowsError(try observer.poll())
        }
    }

    func testHistoricalDevelopmentRun() throws {
        guard let path = ProcessInfo.processInfo.environment["TS329_HISTORY"] else {
            throw XCTSkip("Supply TS329_HISTORY for the pinned development record.")
        }
        let folder = URL(fileURLWithPath: path, isDirectory: true)
        let file = folder.appendingPathComponent("steps.jsonl")
        let expected = "2bc403f7b0cdd68288fb4308a9340cc162be1867682471b291da171c1c2797da"
        let bytes = try Data(contentsOf: file)
        let hash = SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
        guard hash == expected else { return XCTFail("Historical record identity changed") }
        let update = try RunObserver(folder: folder).poll()
        XCTAssertEqual(update.iteration, 2061)
        XCTAssertEqual(update.population, 142224)
        XCTAssertEqual(update.loss, 0.07373340427875519, accuracy: 1e-15)
        XCTAssertEqual(update.elapsed, 97.9335670840228, accuracy: 1e-12)
        XCTAssertEqual(update.checkpoint, 2061)
        XCTAssertNil(update.scene)
        XCTAssertEqual(try Data(contentsOf: file), bytes)
    }
}

extension MonitorTests {
    func testResendAfterReadError() throws {
        try withRun { folder in
            try publish(step(9), folder)
            try preview(folder, 9, 3)
            let observer = try RunObserver(folder: folder)
            XCTAssertEqual(try observer.poll().scene, .demo)
            try publish("{", folder, file: "preview.json")
            XCTAssertThrowsError(try observer.poll())
            try preview(folder, 9, 3)
            XCTAssertEqual(try observer.poll().scene, .demo)
            XCTAssertNil(try observer.poll().scene)
        }
    }

    func testFolderIdentityAndHardLinks() throws {
        try withRun { root in
            let fm = FileManager.default
            let folder = root.appendingPathComponent("run", isDirectory: true)
            try fm.createDirectory(at: folder, withIntermediateDirectories: false)
            try publish(step(1), folder)
            let reader = try RunObserver(folder: folder)
            XCTAssertEqual(try reader.poll().iteration, 1)
            try fm.linkItem(at: folder.appendingPathComponent("steps.jsonl"),
                            to: root.appendingPathComponent("alias.jsonl"))
            XCTAssertThrowsError(try reader.poll())
            try fm.moveItem(at: folder, to: root.appendingPathComponent("old"))
            try fm.createDirectory(at: folder, withIntermediateDirectories: false)
            try publish(step(2), folder)
            XCTAssertThrowsError(try reader.poll())
            XCTAssertEqual(try RunObserver(folder: folder).poll().iteration, 2)
        }
    }

    func testPreviewSizeLimit() throws {
        try withRun { folder in
            try publish(step(3), folder)
            let reader = try RunObserver(folder: folder)
            let packet = Snapshot(iteration: 3, revision: 3, scene: .demo)
            var bytes = try JSONEncoder().encode(packet)
            bytes.append(Data(repeating: 32, count: (1 << 20) - bytes.count))
            let path = folder.appendingPathComponent("preview.json")
            try bytes.write(to: path, options: .atomic)
            XCTAssertEqual(try reader.poll().revision, 3)
            bytes.append(32)
            try bytes.write(to: path, options: .atomic)
            XCTAssertThrowsError(try reader.poll())
        }
    }
}
