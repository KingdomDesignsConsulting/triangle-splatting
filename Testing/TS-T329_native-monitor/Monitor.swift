import Darwin
import Foundation
import TriangleKit

public struct RunUpdate: Sendable {
    public let iteration: Int
    public let loss, elapsed: Double
    public let population: Int
    /// The matching receipt's reported iteration. Payloads are never inspected.
    public let checkpoint: Int?
    /// Nil revision clears the view. A repeated revision may omit an unchanged scene.
    public let scene: Scene?
    public let revision: Int?
}

private struct Step: Decodable, Equatable {
    let iteration, population: Int
    let loss, elapsed_seconds: Double
}

private struct Receipt: Decodable {
    let iteration, population, bytes: Int
    let sha256: String
    let resumable: Bool
}

private struct Snapshot: Decodable, Equatable {
    let revision, iteration: Int
    let scene: Scene
}

private enum ObservationError: LocalizedError {
    case folder, file, missing, record, regression, checkpoint, preview

    var errorDescription: String? {
        switch self {
        case .folder: return "Choose the original local run folder without symbolic links."
        case .file: return "Expected a readable, stable, bounded regular file without links."
        case .missing: return "No complete progress record in the last 128 KiB of steps.jsonl."
        case .record: return "The latest complete progress record is invalid."
        case .regression: return "Progress moved backwards or changed at the same iteration."
        case .checkpoint: return "Checkpoint metadata does not match the displayed step."
        case .preview: return "Preview is invalid, out of order or ahead of progress."
        }
    }
}

/// Call poll() serially. Discard the observer to forget a run. No timer or open file
/// survives a poll. The writer must publish complete preview.json files by atomic
/// rename, with increasing revisions. Each poll consumes only the latest snapshot.
public final class RunObserver: @unchecked Sendable {
    // Serialize polling and protect the last complete step and snapshot.
    private let lock = NSLock()
    private let folder: URL
    private let identity: stat
    private var previous: Step?
    private var latest: Snapshot?
    private var visible = false

    public init(folder: URL) throws {
        self.folder = folder
        identity = try Self.withFolder(folder) { _, info in info }
    }

    /// Errors leave the last successful observation intact. Clear any displayed
    /// preview on error and reopen the folder to start a different run.
    public func poll() throws -> RunUpdate {
        lock.lock()
        defer { lock.unlock() }
        let wasVisible = visible
        visible = false
        return try Self.withFolder(folder) { directory, info in
            guard Self.same(identity, info) else { throw ObservationError.folder }
            let step = try Self.readStep(directory)
            if let prior = previous {
                guard step.iteration >= prior.iteration, step.elapsed_seconds >= prior.elapsed_seconds,
                      step.iteration != prior.iteration || step == prior
                else { throw ObservationError.regression }
            }
            let checkpoint = try Self.readReceipt(directory, step)
            let snapshot = try readPreview(directory, step)
            let unchanged = wasVisible && snapshot?.revision == latest?.revision
            let update = RunUpdate(iteration: step.iteration, loss: step.loss, elapsed: step.elapsed_seconds,
                                   population: step.population, checkpoint: checkpoint,
                                   scene: unchanged ? nil : snapshot?.scene, revision: snapshot?.revision)
            previous = step
            if let snapshot { latest = snapshot }
            visible = snapshot != nil
            return update
        }
    }

    private static func readStep(_ directory: Int32) throws -> Step {
        guard let tail = try read(directory, "steps.jsonl", limit: 128 * 1024, tail: true),
              let end = tail.lastIndex(of: 10) else { throw ObservationError.missing }
        let start = tail[..<end].lastIndex(of: 10).map { $0 + 1 } ?? tail.startIndex
        guard let step = try? JSONDecoder().decode(Step.self, from: tail[start..<end]),
              step.iteration >= 0, step.population > 0, step.loss.isFinite, step.loss >= 0,
              step.elapsed_seconds.isFinite, step.elapsed_seconds >= 0
        else { throw ObservationError.record }
        return step
    }

    private static func readReceipt(_ directory: Int32, _ step: Step) throws -> Int? {
        let name = "resume_\(step.iteration).json"
        guard let data = try read(directory, name, limit: 16 * 1024) else { return nil }
        guard let receipt = try? JSONDecoder().decode(Receipt.self, from: data),
              receipt.iteration == step.iteration, receipt.population == step.population,
              receipt.bytes > 0, receipt.resumable, receipt.sha256.utf8.count == 64,
              receipt.sha256.allSatisfy({ $0.isASCII && $0.isHexDigit })
        else { throw ObservationError.checkpoint }
        return receipt.iteration
    }

    private func readPreview(_ directory: Int32, _ step: Step) throws -> Snapshot? {
        guard let data = try Self.read(directory, "preview.json", limit: 1 << 20) else { return nil }
        guard let frame = try? JSONDecoder().decode(Snapshot.self, from: data),
              frame.revision >= 0, frame.iteration >= 0, frame.iteration <= step.iteration
        else { throw ObservationError.preview }
        try frame.scene.validate()
        // A slower snapshot producer must not hold back the progress display.
        guard frame.iteration == step.iteration else { return nil }
        if let prior = latest {
            guard frame.revision > prior.revision || frame == prior else { throw ObservationError.preview }
        }
        return frame
    }

    private static func same(_ a: stat, _ b: stat) -> Bool {
        a.st_dev == b.st_dev && a.st_ino == b.st_ino
    }

    private static func withFolder<T>(_ url: URL, _ body: (Int32, stat) throws -> T) throws -> T {
        guard url.isFileURL, url.host?.isEmpty != false, !url.path.utf8.contains(0)
        else { throw ObservationError.folder }
        let fd = url.withUnsafeFileSystemRepresentation { path -> Int32 in
            guard let path else { return -1 }
            return open(path, O_RDONLY | O_DIRECTORY | O_CLOEXEC | O_NOFOLLOW_ANY)
        }
        guard fd >= 0 else { throw ObservationError.folder }
        defer { close(fd) }
        var info = stat()
        guard fstat(fd, &info) == 0 else { throw ObservationError.folder }
        return try body(fd, info)
    }

    /// Only fixed leaf names are opened relative to the verified directory. Check
    /// the directory entry again after reading to detect replacement or mutation.
    private static func read(_ directory: Int32, _ name: String, limit: Int, tail: Bool = false) throws -> Data? {
        var entry = stat()
        if fstatat(directory, name, &entry, AT_SYMLINK_NOFOLLOW) != 0 {
            if errno == ENOENT { return nil }
            throw ObservationError.file
        }
        guard entry.st_mode & S_IFMT == S_IFREG, entry.st_nlink == 1 else { throw ObservationError.file }
        let fd = openat(directory, name, O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK | O_NOCTTY)
        guard fd >= 0 else { throw ObservationError.file }
        defer { close(fd) }
        var info = stat()
        guard fstat(fd, &info) == 0, same(entry, info), info.st_size >= 0,
              tail || info.st_size <= limit else { throw ObservationError.file }
        let offset = max(0, info.st_size - off_t(limit))
        var data = Data(count: Int(info.st_size - offset))
        try data.withUnsafeMutableBytes { (bytes: UnsafeMutableRawBufferPointer) in
            guard let base = bytes.baseAddress else { return }
            var position = 0
            while position < bytes.count {
                let n = pread(fd, base + position, bytes.count - position, offset + off_t(position))
                guard n > 0 else { throw ObservationError.file }
                position += n
            }
        }
        var after = stat()
        guard fstatat(directory, name, &after, AT_SYMLINK_NOFOLLOW) == 0, same(info, after),
              after.st_nlink == 1, after.st_size == info.st_size,
              after.st_mtimespec.tv_sec == info.st_mtimespec.tv_sec,
              after.st_mtimespec.tv_nsec == info.st_mtimespec.tv_nsec else { throw ObservationError.file }
        if offset > 0 {
            // The first bytes might be the middle of a record. Never parse that fragment.
            guard let boundary = data.firstIndex(of: 10) else { throw ObservationError.missing }
            data = data[(boundary + 1)...]
        }
        return data
    }
}

