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

let seed: UInt32 = 332_202_612
let poses = [
    Camera(yaw: 0.06, pitch: 0.09, zoom: 0.72, target: [-0.04,0.08,0]),
    Camera(yaw: -0.12, pitch: 0.22, zoom: 1.72, target: [0.07,-0.02,0.08]),
    Camera(yaw: 0.26, pitch: -0.12, zoom: 0.83, target: [-0.09,0.11,-0.02]),
    Camera(yaw: -0.19, pitch: -0.06, zoom: 1.02, target: [0.08,0.05,-0.08]),
    Camera(yaw: 0.16, pitch: 0.14, zoom: 1.58, target: [-0.11,-0.09,0.02]),
    Camera(yaw: -0.31, pitch: 0.18, zoom: 0.93, target: [0.12,0.02,-0.04])
]
func cloud(_ n: Int, _ state0: UInt32, _ extent: Float, _ radius: Float) -> [Triangle] {
    var state = state0
    func unit() -> Float {
        state = state &* 1_664_525 &+ 1_013_904_223
        return Float(state >> 8) / 16_777_216
    }
    var triangles = [Triangle]()
    for _ in 0..<n {
        let x = extent * (3.2 * unit() - 1.6), y = extent * (2 * unit() - 1), z = unit() - 0.5
        let r = radius * (0.9 + 0.2 * unit())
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
    init(_ base: Scene, _ width: Int, _ height: Int, _ pose: Int = 0, camera: Camera? = nil) {
        self.width = width
        self.height = height
        self.pose = pose
        var value = base
        value.camera = camera ?? poses[pose]
        scene = value
        key = "\(base.name)-\(width)x\(height)-\(pose)"
    }
}

let workloads = ["small", "sparse", "broad", "changing"]
func broad(_ n: Int) -> [Triangle] {
    var layers = [Triangle]()
    for i in 0..<n {
        let z = Float(i) / 120 - 0.5
        let dx = Float(i % 5 - 2) / 8
        let dy = Float(i % 7 - 3) / 8
        let color = SIMD3(Float((i * 13 + 17) % 31)/30, Float((i * 7 + 4) % 29)/28, Float((i * 5 + 12) % 17)/16)
        layers.append(Triangle(a: [-10+dx,-7+dy,z], b: [10+dx,-7+dy,z],
                               c: [dx,9+dy,z], color: color, opacity: 0.25, sigma: 1))
    }
    return layers
}

func fixtures() -> [Fixture] {
    func scene(_ name: String, _ triangles: [Triangle]) -> Scene {
        Scene(name: name, background: [0.04, 0.08, 0.12], triangles: triangles)
    }
    let matrix = [scene("small",cloud(24,seed,0.65,0.18)),
                  scene("sparse",cloud(192,seed,1,0.047)),
                  scene("broad",broad(120)),
                  scene("changing",cloud(128,seed,0.28,0.49))]
    return matrix.flatMap { base in poses.indices.map { Fixture(base,640,400,$0) } }
}

// Strict containment at four pixel centers implies containment on the entire
// convex rectangle. Check geometry independently of rounded tile bounds.
func checkCoverage(_ f: Fixture) throws -> Int {
    let n = f.scene.name == "broad" ? 120 : 0
    guard n > 0 else { return 0 }
    var layers = f.scene
    layers.triangles = Array(layers.triangles.prefix(n))
    let projected = try layers.projected(width:f.width,height:f.height)
    try require(projected.count == n, "missing layer " + f.key)
    for t in projected {
        for x in [0,f.width-1] {
            for y in [0,f.height-1] {
                let p = SIMD2(Float(x),Float(y))
                func side(_ a: SIMD2<Float>, _ b: SIMD2<Float>) -> Float {
                    let v = b - a, delta = p - a
                    return v.x * delta.y - v.y * delta.x
                }
                let s = [side(t.a,t.b),side(t.b,t.c),side(t.c,t.a)]
                try require(s.allSatisfy { $0 > 0 } || s.allSatisfy { $0 < 0 }, "coverage " + f.key)
            }
        }
    }
    return n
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
    var useTiles: Bool {
        projected >= 64 && !overflow && ids.count * 4 <= (offsets.count - 1) * projected
    }
    func matches(_ renderer: TiledRenderer) -> Bool {
        if overflow { return renderer.fallback && renderer.offsets.isEmpty && renderer.ids.isEmpty }
        return !renderer.fallback && renderer.offsets == offsets && renderer.ids == ids
    }
}

// The direct small-scene branch still goes through the original renderer,
// whose projection validates the scene and dimensions before allocation.
func selectTiles(_ scene: Scene, _ width: Int, _ height: Int) throws -> Bool {
    guard scene.triangles.count >= 64 else { return false }
    let records = try scene.projected(width:width,height:height)
    guard records.count >= 64 else { return false }
    var references = 0
    for t in records {
        let x0 = max(0,Int(floorf(min(t.a.x,t.b.x,t.c.x))))
        let x1 = min(width-1,Int(ceilf(max(t.a.x,t.b.x,t.c.x))))
        let y0 = max(0,Int(floorf(min(t.a.y,t.b.y,t.c.y))))
        let y1 = min(height-1,Int(ceilf(max(t.a.y,t.b.y,t.c.y))))
        if x0 <= x1 && y0 <= y1 {
            references += (x1/16 - x0/16 + 1) * (y1/16 - y0/16 + 1)
        }
    }
    let tiles = ((width + 15)/16) * ((height + 15)/16)
    return references <= 65_536 && references <= (tiles * records.count)/4
}

func route(_ tiled: Bool) -> String { tiled ? "tiled" : "dense" }

var boundaryTests = [JSON]()
func testBoundaries() throws {
    // Real projection and clipping with a margin inside the intended tiles.
    for group in ["count","projected","quarter","cap"] {
        for delta in -1...1 {
            let width = group == "cap" ? 672 : 640, height = 400
            func box(_ nx: Int, _ ny: Int) -> Triangle {
                func v(_ x: Int, _ y: Int) -> SIMD3<Float> {
                    SIMD3(Float(2*x-width+1)/Float(height),Float(height-1-2*y)/Float(height),0)
                }
                return Triangle(a:v(2,2),b:v(16*nx-3,2),c:v(2,16*ny-3),color:[1,0,0])
            }
            let faces: [Triangle], target: Int, expected: Bool
            switch group {
            case "quarter":
                faces = Array(repeating:box(10,25),count:62) + [box(20,24),box(20+delta,1)]
                target = 16000 + delta
                expected = delta <= 0
            case "cap":
                faces = Array(repeating:box(16,16),count:254) + [box(25,20),box(12+delta,1)]
                target = 65536 + delta
                expected = delta <= 0
            default:
                target = 64 + delta
                expected = delta >= 0
                let point = Triangle(a:.zero,b:.zero,c:.zero,color:.zero)
                faces = Array(repeating:box(1,1),count:target) +
                        Array(repeating:point,count:group == "projected" ? 65-target : 0)
            }
            let scene = Scene(name:group,background:.zero,triangles:faces)
            let oracle = try Oracle(Fixture(scene,width,height,camera:Camera()))
            let tiled = try selectTiles(scene,width,height)
            boundaryTests.append(["case":group,"count":faces.count,"projected":oracle.projected,
                                  "references":oracle.ids.count,"tiles":oracle.offsets.count-1,
                                  "route":route(tiled),"expected":route(expected)])
            try require(oracle.ids.count == target && oracle.useTiles == expected && tiled == expected,
                        "boundary " + group)
        }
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
var cycles = [String:[Expected]]()
func evaluate(_ f: Fixture, _ gpu: GPU?) throws {
    try checkDeadline()
    let workload = f.scene.name
    let layers = try checkCoverage(f)
    let oracle = try Oracle(f)
    let cpu = try CPU.render(f.scene,width:f.width,height:f.height)
    let selected = try selectTiles(f.scene,f.width,f.height)
    var row: JSON = ["route":route(selected),"workload":workload, "broad_layers":layers, "key":f.key, "fixture":f.scene.name, "pose":f.pose,
                     "width":f.width,"height":f.height, "scene_sha256":try identity(f.scene),
                     "camera_sha256":try identity(f.scene.camera), "cpu_sha256":hash(cpu),
                     "projected":oracle.projected, "references":oracle.ids.count,
                     "offsets_sha256":hash(oracle.offsets), "ids_sha256":hash(oracle.ids),
                     "overflow":oracle.overflow]
    defer { rows.append(row) }
    try require(cpu.count == 4*f.width*f.height && selected == oracle.useTiles, f.key)
    guard let gpu else { return }
    let dense = try gpu.dense.render(f.scene,width:f.width,height:f.height)
    let adaptive = selected ? try gpu.tiled.render(f.scene,width:f.width,height:f.height)
                            : try gpu.dense.render(f.scene,width:f.width,height:f.height)
    let digest = hash(dense)
    let denseDelta = maxDifference(cpu, dense), adaptiveDelta = maxDifference(cpu, adaptive)
    let match = !selected || oracle.matches(gpu.tiled)
    row["dense_sha256"] = digest
    row["adaptive_sha256"] = hash(adaptive)
    row["actual_offsets_sha256"] = hash(selected ? gpu.tiled.offsets : [])
    row["actual_ids_sha256"] = hash(selected ? gpu.tiled.ids : [])
    row["fallback"] = selected && gpu.tiled.fallback
    row["lists_exact"] = match
    row["cpu_dense_max"] = denseDelta
    row["cpu_adaptive_max"] = adaptiveDelta
    row["exact"] = dense == adaptive
    try require(match && dense == adaptive && denseDelta <= 1 && adaptiveDelta <= 1, f.key + " parity")
    cycles[workload, default: []].append(Expected(fixture:f,oracle:oracle,digest:digest))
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
    let workload, name: String
    let initial: Memory
    var routes = [String]()
    var pose = [Int](), ms = [Double](), rss = [Int](), driver = [Int](), hashes = [String]()
    var json: JSON {
        ["workload":workload,"arm":name,"initial_rss":initial.rss,"initial_driver":initial.driver,"pose":pose,
         "route":routes,"ms":ms,"rss":rss,"driver":driver,"sha256":hashes,"warmups":12]
    }
    mutating func draw(_ index: Int, _ gpu: GPU, adaptive: Bool) throws {
        try checkDeadline()
        let expected = cycles[workload]![index % 6], f = expected.fixture
        let begin = now()
        let tiled = adaptive ? try selectTiles(f.scene,f.width,f.height) : false
        let pixels: [UInt8]
        if tiled {
            pixels = try gpu.tiled.render(f.scene,width:f.width,height:f.height)
        } else {
            pixels = try gpu.dense.render(f.scene,width:f.width,height:f.height)
        }
        let end = now()
        let memory = try Memory(gpu.device)
        let digest = hash(pixels)
        routes.append(route(tiled))
        pose.append(f.pose)
        ms.append(Double(end - begin) / 1e6)
        rss.append(memory.rss)
        driver.append(memory.driver)
        hashes.append(digest)
        try require(tiled == (adaptive && expected.oracle.useTiles) && digest == expected.digest && (!tiled || expected.oracle.matches(gpu.tiled)),
                    "\(name) frame \(index) output or route")
    }
}

var arms = [Arm]()
func measure(_ gpu: GPU, workload: String, name: String) throws {
    let adaptive = name.hasPrefix("adaptive")
    var arm = Arm(workload:workload,name:name, initial:try Memory(gpu.device))
    defer { arms.append(arm) }
    for i in 0..<312 {
        try autoreleasepool { try arm.draw(i,gpu,adaptive:adaptive) }
    }
}

var comparisons = [JSON]()
func score(_ workload: String) -> Bool {
    var result = true
    for n in [100,300] {
        let stats = arms.suffix(4).map { Window($0,n) }
        let spread = abs(stats[0].median - stats[3].median)
        for (d,t) in [(0,1),(3,2)] {
            let dense = stats[d], tiled = stats[t]
            let gain = dense.median - tiled.median
            let control = workload == "small" || workload == "broad"
            let median = control ? tiled.median <= 1.05 * dense.median : gain >= 0.05 * dense.median && gain > spread
            let tail = tiled.p95 <= 1.05 * dense.p95
            let rssGrowth = tiled.peakRSS - min(stats[0].peakRSS, dense.peakRSS)
            let driverGrowth = tiled.peakDriver - min(stats[0].peakDriver, dense.peakDriver)
            let memory = max(rssGrowth,driverGrowth) <= 64*1024*1024
            let pass = median && tail && memory
            comparisons.append(["workload":workload,"window":n,"pair":d == 0 ? 1 : 2,"dense":dense.json,"adaptive":tiled.json,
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
    try testBoundaries()
    let gpu: GPU? = phase == "parity" ? try GPU() : nil
    for f in fixtures() { try autoreleasepool { try evaluate(f,gpu) } }
    try require(rows.count == 24, "fixture count")
    for workload in workloads {
        let subset = rows.filter { ($0["workload"] as? String) == workload }
        try require(subset.compactMap { $0["pose"] as? Int } == Array(0..<6), "cycle order")
        let count = subset.filter { ($0["route"] as? String) == "tiled" }.count
        switch workload {
        case "sparse": try require(count == 6, "sparse routes")
        case "changing": try require((1...5).contains(count), "changing routes")
        default: try require(count == 0, "dense routes")
        }
        for field in ["cpu_sha256","camera_sha256","scene_sha256"] {
            try require(Set(subset.compactMap { $0[field] as? String }).count == 6, workload + " " + field)
        }
        if gpu != nil {
            guard let cycle = cycles[workload] else { throw Failure(reason:"missing cycle") }
            try require(cycle.map { $0.fixture.pose } == Array(0..<6) &&
                        Set(cycle.map { $0.digest }).count == 6, workload + " frames")
        }
    }
    var passed = true
    if let gpu {
        for workload in workloads {
            for name in ["dense1","adaptive1","adaptive2","dense2"] {
                try measure(gpu,workload:workload,name:name)
            }
            if !score(workload) { passed = false }
        }
    }
    report["status"] = passed ? "PASS" : "MISS"
    try checkDeadline()
} catch {
    report["status"] = "FAIL"
    report["reason"] = (error as? Failure)?.reason ?? error.localizedDescription
    code = 1
}
report["boundary_tests"] = boundaryTests
report["rows"] = rows
report["arms"] = arms.map { $0.json }
report["comparisons"] = comparisons
report["duration_ms"] = Double(now()-started) / 1e6
let output = try JSONSerialization.data(withJSONObject:report,options:[.sortedKeys,.withoutEscapingSlashes])
print(String(decoding:output,as:UTF8.self))
exit(code)

