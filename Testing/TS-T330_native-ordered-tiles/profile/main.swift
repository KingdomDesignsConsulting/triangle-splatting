import Foundation
import Darwin
import Metal
import CryptoKit
import TriangleKit
import TriangleMetal

typealias JSON = [String: Any]
struct Failure: Error { let reason: String }
func require(_ condition: Bool, _ message: String) throws {
    if !condition { throw Failure(reason: message) }
}
func now() -> UInt64 { DispatchTime.now().uptimeNanoseconds }
let started = now()
func checkDeadline() throws {
    try require(now() - started < 222_000_000_000, "worker budget")
}
func hash<T>(_ data: [T]) -> String {
    let digest = data.withUnsafeBytes { SHA256.hash(data: $0) }
    let digits = Array("0123456789abcdef".utf8)
    var bytes = [UInt8]()
    for byte in digest {
        bytes.append(digits[Int(byte >> 4)])
        bytes.append(digits[Int(byte & 15)])
    }
    return String(decoding: bytes, as: UTF8.self)
}
func identity<T: Encodable>(_ value: T) throws -> String {
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
    return hash(Array(try encoder.encode(value)))
}

let seed: UInt32 = 330_202_612
let poses = [
    Camera(),
    Camera(yaw: 0.18, pitch: -0.11, zoom: 1.15, target: [0.08, -0.04, 0]),
    Camera(yaw: -0.23, pitch: 0.16, zoom: 0.8, target: [-0.06, 0.12, 0]),
    Camera(yaw: 0.37, pitch: 0.06, zoom: 1.26, target: [0.17, 0.04, 0.03]),
    Camera(yaw: -0.44, pitch: -0.23, zoom: 1.05, target: [-0.12, -0.16, 0]),
    Camera(yaw: 0.08, pitch: 0.32, zoom: 0.91, target: [0.02, 0.09, -0.05])
]
func sparse() -> [Triangle] {
    var state = seed
    func unit() -> Float {
        state = state &* 1_664_525 &+ 1_013_904_223
        return Float(state >> 8) / 16_777_216
    }
    var triangles = [Triangle]()
    for _ in 0..<256 {
        let x = 3.2 * unit() - 1.6, y = 2 * unit() - 1, z = unit() - 0.5
        let r = 0.012 + 0.052 * unit()
        let a = SIMD3(x - r, y - r, z), b = SIMD3(x + r, y - 0.6 * r, z)
        let c = SIMD3(x + (unit() - 0.5) * r, y + r, z)
        let color = SIMD3(unit(), unit(), unit())
        let opacity = 0.25 + 0.75 * unit(), sigma = 0.5 + unit()
        triangles.append(Triangle(a: a, b: b, c: c, color: color, opacity: opacity, sigma: sigma))
    }
    return triangles
}

struct Fixture {
    let scene: Scene
    let width, height, pose: Int
    let key: String
    init(_ base: Scene, _ width: Int, _ height: Int, _ pose: Int = 0) {
        self.width = width
        self.height = height
        self.pose = pose
        var value = base
        value.camera = poses[pose]
        scene = value
        key = "\(base.name)-\(width)x\(height)-\(pose)"
    }
}

func fixtures() -> [Fixture] {
    var cases = [Fixture]()
    func scene(_ name: String, _ triangles: [Triangle]) -> Scene {
        Scene(name: name, background: [0.04, 0.08, 0.12], triangles: triangles)
    }
    let cloud = scene("sparse", sparse())
    let red = Triangle(a: [-1,-1,0], b: [0,1,0], c: [1,-1,0], color: [1,0,0], opacity: 0.55)
    let green = Triangle(a: [1,-1,0], b: [0,1,0], c: [-1,-1,0], color: [0,1,0], opacity: 0.68)
    let blue = Triangle(a: [-1,-1,1], b: [0,1,1], c: [1,-1,1], color: [0,0,1])
    let far = Triangle(a: [6,6,1], b: [8,6,1], c: [7,9,1], color: [1,1,0])
    let line = Triangle(a: [-1,0,0], b: [0,0,0], c: [1,0,0], color: [1,0,1])
    for (w,h) in [(640,400), (321,201)] {
        for p in poses.indices {
            cases.append(Fixture(cloud,w,h,p))
            cases.append(Fixture(.demo,w,h,p))
        }
        func screen(_ x: Int, _ y: Int) -> SIMD3<Float> {
            SIMD3(Float(2*x-w+1)/Float(h), Float(h-1-2*y)/Float(h), 0)
        }
        let edge = Triangle(a: screen(w-15,h+3), b: screen(w+6,h+2), c: screen(w-3,h-15), color: [1,1,1])
        let zero = Triangle(a: screen(0,0), b: screen(16,0), c: screen(16,16), color: [1,0,1], opacity: 0)
        for value in [scene("empty", []), scene("overlap", [blue,red,green]),
                      scene("edge", [edge,zero]), scene("offscreen", [far]), scene("degenerate", [line])] {
            cases.append(Fixture(value,w,h))
        }
    }
    let broad = Triangle(a: [-2,-2,0], b: [2,-2,0], c: [0,2,0], color: [0.2,0.8,0.6], opacity: 0.55)
    cases.append(Fixture(scene("overflow", Array(repeating: broad, count: 66)),640,400))
    return cases
}

// Tile-first oracle. Compare each rectangle to the inclusive first and last
// pixel centers of this clipped tile. Never convert a vertex into a tile ID.
struct Oracle {
    let projected: Int
    let offsets, ids: [UInt32]
    var overflow: Bool { ids.count > 65_536 }
    init(_ f: Fixture) throws {
        let faces = try f.scene.projected(width: f.width, height: f.height)
        projected = faces.count
        var result = [UInt32](), starts = [UInt32(0)]
        for y in stride(from: 0, to: f.height, by: 16) {
            for x in stride(from: 0, to: f.width, by: 16) {
                let right = min(f.width-1, x+15), bottom = min(f.height-1, y+15)
                for (i, t) in faces.enumerated() {
                    if floorf(min(t.a.x,t.b.x,t.c.x)) > Float(right) { continue }
                    if ceilf(max(t.a.x,t.b.x,t.c.x)) < Float(x) { continue }
                    if floorf(min(t.a.y,t.b.y,t.c.y)) > Float(bottom) { continue }
                    if ceilf(max(t.a.y,t.b.y,t.c.y)) < Float(y) { continue }
                    result.append(UInt32(i))
                }
                starts.append(UInt32(result.count))
            }
        }
        offsets = starts
        ids = result
    }
    func matches(_ renderer: TiledRenderer) -> Bool {
        if overflow { return renderer.fallback && renderer.offsets.isEmpty && renderer.ids.isEmpty }
        return !renderer.fallback && renderer.offsets == offsets && renderer.ids == ids
    }
}

struct Memory {
    let rss, driver: Int
    init(_ device: MTLDevice) throws {
        var info = mach_task_basic_info()
        var count = mach_msg_type_number_t(MemoryLayout<mach_task_basic_info>.size / MemoryLayout<integer_t>.size)
        let status = withUnsafeMutablePointer(to: &info) { ptr in
            ptr.withMemoryRebound(to: integer_t.self, capacity: Int(count)) { memory in
                task_info(mach_task_self_, task_flavor_t(MACH_TASK_BASIC_INFO), memory, &count)
            }
        }
        try require(status == KERN_SUCCESS, "RSS unavailable")
        rss = Int(info.resident_size)
        driver = device.currentAllocatedSize
    }
}

struct GPU {
    let device: MTLDevice
    let dense: MetalRenderer
    let tiled: TiledRenderer
    init() throws {
        guard let d = MTLCreateSystemDefaultDevice() else { throw Failure(reason: "device unavailable") }
        device = d
        dense = try MetalRenderer(device: d)
        tiled = try TiledRenderer(device: d)
    }
}

struct Expected {
    let fixture: Fixture
    let oracle: Oracle
    let digest: String
}

func maxDifference(_ a: [UInt8], _ b: [UInt8]) -> Int {
    guard a.count == b.count else { return 256 }
    var result = 0
    for i in a.indices { result = max(result, abs(Int(a[i])-Int(b[i]))) }
    return result
}

var rows = [JSON]()
var cycle = [Expected]()
func evaluate(_ f: Fixture, _ gpu: GPU?) throws {
    try checkDeadline()
    let oracle = try Oracle(f)
    let cpu = try CPU.render(f.scene,width:f.width,height:f.height)
    var row: JSON = ["key":f.key, "fixture":f.scene.name, "pose":f.pose,
                     "width":f.width,"height":f.height, "scene_sha256":try identity(f.scene),
                     "camera_sha256":try identity(f.scene.camera), "cpu_sha256":hash(cpu),
                     "projected":oracle.projected, "references":oracle.ids.count,
                     "offsets_sha256":hash(oracle.offsets), "ids_sha256":hash(oracle.ids),
                     "overflow":oracle.overflow]
    defer { rows.append(row) }
    try require(cpu.count == 4*f.width*f.height && oracle.overflow == (f.scene.name == "overflow"), f.key)
    guard let gpu else { return }
    let dense = try gpu.dense.render(f.scene,width:f.width,height:f.height)
    let tiled = try gpu.tiled.render(f.scene,width:f.width,height:f.height)
    let digest = hash(dense)
    let denseDelta = maxDifference(cpu, dense), tiledDelta = maxDifference(cpu, tiled)
    let match = oracle.matches(gpu.tiled)
    row["dense_sha256"] = digest
    row["tiled_sha256"] = hash(tiled)
    row["actual_offsets_sha256"] = hash(gpu.tiled.offsets)
    row["actual_ids_sha256"] = hash(gpu.tiled.ids)
    row["fallback"] = gpu.tiled.fallback
    row["lists_exact"] = match
    row["cpu_dense_max"] = denseDelta
    row["cpu_tiled_max"] = tiledDelta
    row["exact"] = dense == tiled
    try require(match && dense == tiled && denseDelta <= 1 && tiledDelta <= 1, f.key + " parity")
    if f.scene.name == "sparse" && f.width == 640 {
        cycle.append(Expected(fixture:f,oracle:oracle,digest:digest))
    }
}

struct Window {
    let median, p95: Double
    let counts: [Int]
    let peakRSS, peakDriver: Int
    init(_ arm: Arm, _ n: Int) {
        let sample = arm.ms.dropFirst(12).prefix(n).sorted()
        func quantile(_ p: Double) -> Double {
            let z = p * Double(n-1)
            let lo = Int(z), hi = Int(ceil(z))
            return sample[lo] + (sample[hi] - sample[lo]) * (z - Double(lo))
        }
        median = quantile(0.5)
        p95 = quantile(0.95)
        counts = [50.0,33.33,16.67].map { threshold in sample.filter { $0 <= threshold }.count }
        peakRSS = max(arm.initial.rss, arm.rss.prefix(12+n).max()!)
        peakDriver = max(arm.initial.driver, arm.driver.prefix(12+n).max()!)
    }
    var json: JSON {
        ["median_ms":median, "p95_ms":p95, "counts":counts, "peak_rss":peakRSS, "peak_driver":peakDriver]
    }
}

struct Arm {
    let name: String
    let initial: Memory
    var pose = [Int](), ms = [Double](), rss = [Int](), driver = [Int](), hashes = [String]()
    var json: JSON {
        ["arm":name,"initial_rss":initial.rss,"initial_driver":initial.driver,"pose":pose,
         "ms":ms,"rss":rss,"driver":driver,"sha256":hashes,"warmups":12]
    }
    mutating func draw(_ index: Int, _ gpu: GPU, tiled: Bool) throws {
        try checkDeadline()
        let expected = cycle[index % 6], f = expected.fixture
        let begin = now()
        let pixels: [UInt8]
        if tiled {
            pixels = try gpu.tiled.render(f.scene,width:f.width,height:f.height)
        } else {
            pixels = try gpu.dense.render(f.scene,width:f.width,height:f.height)
        }
        let end = now()
        let memory = try Memory(gpu.device)
        let digest = hash(pixels)
        pose.append(f.pose)
        ms.append(Double(end - begin) / 1e6)
        rss.append(memory.rss)
        driver.append(memory.driver)
        hashes.append(digest)
        try require(digest == expected.digest && (!tiled || expected.oracle.matches(gpu.tiled)),
                    "\(name) frame \(index) output or route")
    }
}

var arms = [Arm]()
func measure(_ gpu: GPU, name: String) throws {
    let tiled = name.hasPrefix("tiled")
    var arm = Arm(name:name, initial:try Memory(gpu.device))
    defer { arms.append(arm) }
    for i in 0..<312 {
        try autoreleasepool { try arm.draw(i,gpu,tiled:tiled) }
    }
}

var comparisons = [JSON]()
func score() -> Bool {
    var result = true
    for n in [100,300] {
        let stats = arms.map { Window($0,n) }
        let spread = abs(stats[0].median - stats[3].median)
        for (d,t) in [(0,1),(3,2)] {
            let dense = stats[d], tiled = stats[t]
            let gain = dense.median - tiled.median
            let median = gain >= 0.05 * dense.median && gain > spread
            let tail = tiled.p95 <= 1.05 * dense.p95
            let rssGrowth = tiled.peakRSS - min(stats[0].peakRSS, dense.peakRSS)
            let driverGrowth = tiled.peakDriver - min(stats[0].peakDriver, dense.peakDriver)
            let memory = max(rssGrowth,driverGrowth) <= 64*1024*1024
            let pass = median && tail && memory
            comparisons.append(["window":n,"pair":d == 0 ? 1 : 2,"dense":dense.json,"tiled":tiled.json,
                                "gain_ms":gain,"gain_pct":100 * gain / dense.median,"spread_ms":spread,
                                "rss_growth":rssGrowth,"driver_growth":driverGrowth,
                                "median_pass":median,"tail_pass":tail,"memory_pass":memory,"pass":pass])
            result = result && pass
        }
    }
    return result
}

let phase = CommandLine.arguments.last ?? ""
var report: JSON = ["phase":phase, "seed":seed, "thresholds_ms":[50.0,33.33,16.67]]
var code: Int32 = 0
do {
    try require(CommandLine.arguments.count == 3 && CommandLine.arguments[1] == "--phase" &&
                ["cpu","parity"].contains(phase), "usage: --phase cpu|parity")
    let gpu: GPU? = phase == "parity" ? try GPU() : nil
    for f in fixtures() { try autoreleasepool { try evaluate(f,gpu) } }
    try require(rows.count == 35, "fixture count")
    if let gpu {
        try require(cycle.map { $0.fixture.pose } == Array(0..<6), "cycle order")
        for name in ["dense1","tiled1","tiled2","dense2"] { try measure(gpu,name:name) }
        report["status"] = score() ? "PASS" : "MISS"
    } else {
        report["status"] = "PASS"
    }
    try checkDeadline()
} catch {
    report["status"] = "FAIL"
    report["reason"] = (error as? Failure)?.reason ?? error.localizedDescription
    code = 1
}
report["rows"] = rows
report["arms"] = arms.map { $0.json }
report["comparisons"] = comparisons
report["duration_ms"] = Double(now()-started) / 1e6
let output = try JSONSerialization.data(withJSONObject:report,options:[.sortedKeys,.withoutEscapingSlashes])
print(String(decoding:output,as:UTF8.self))
exit(code)

