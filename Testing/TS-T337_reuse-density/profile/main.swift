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

let seed: UInt32 = 337_202_612
let poses = [
    Camera(yaw: -0.11, pitch: 0.08, zoom: 0.81, target: [0.09,-0.12,0.04]),
    Camera(yaw: 0.26, pitch: -0.14, zoom: 1.61, target: [-0.06,0.11,-0.07]),
    Camera(yaw: -0.22, pitch: 0.15, zoom: 0.91, target: [0.07,-0.03,0.01]),
    Camera(yaw: 0.10, pitch: 0.19, zoom: 1.08, target: [-0.06,0.08,-0.03]),
    Camera(yaw: -0.17, pitch: -0.13, zoom: 1.49, target: [0.05,0.06,-0.06]),
    Camera(yaw: 0.29, pitch: -0.20, zoom: 0.98, target: [-0.11,0.10,0.04])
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

let workloads = ["small", "sparse", "broad"]
func broad(_ n: Int) -> [Triangle] {
    var layers = [Triangle]()
    for i in 0..<n {
        let z = Float(i) / 120 - 0.5
        let dx = Float(i % 5 - 2) / 8
        let dy = Float(i % 7 - 3) / 8
        let color = SIMD3(Float((i * 11 + 7) % 31)/30, Float((i * 19 + 13) % 29)/28, Float((i * 7 + 3) % 17)/16)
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
                  scene("broad",broad(120))]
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

func verifyCandidate(_ scene: Scene, _ width: Int, _ height: Int, _ oracle: Oracle) throws {
    var count = 0
    let draw = try ProjectedDraw(scene,width:width,height:height,projections:&count)
    try require(count == 1 && draw.records.count == oracle.projected && draw.useTiles == oracle.useTiles,
                "reused projection")
    // Exercise the builder directly even when the policy bypasses the tiled path.
    if let list = ReuseRenderer.list(draw.records,width:width,height:height) {
        try require(!oracle.overflow && list.offsets == oracle.offsets && list.ids == oracle.ids, "CPU list mismatch")
    } else {
        try require(oracle.overflow, "unexpected capacity rejection")
    }
}

var rejectedInputs = 0
func testRejections() throws {
    let base = fixtures()[6].scene
    var invalid = base
    func reject(_ scene: Scene, _ width: Int = 640, _ height: Int = 400) throws {
        var count = 0
        do {
            _ = try ProjectedDraw(scene,width:width,height:height,projections:&count)
            throw Failure(reason:"unsafe input accepted")
        } catch is SceneError {
            try require(count == 1, "validation bypass")
            rejectedInputs += 1
        }
    }
    try reject(base,0,400)
    try reject(base,640,-1)
    try reject(base,Int.max,Int.max)
    try reject(base,2048,2048)
    invalid.camera.zoom = .nan
    try reject(invalid)
    invalid = base
    invalid.triangles[3].b.x = .infinity
    try reject(invalid)
    invalid = base
    invalid.triangles = Array(repeating:base.triangles[0],count:257)
    try reject(invalid)
    invalid.triangles = []
    invalid.version = 99
    try reject(invalid)
    try require(rejectedInputs == 8, "invalid input count")
}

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
            try verifyCandidate(scene,width,height,oracle)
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
    let reuse: ReuseRenderer
    init() throws {
        guard let d = MTLCreateSystemDefaultDevice() else { throw Failure(reason: "device unavailable") }
        device = d
        dense = try MetalRenderer(device: d)
        tiled = try TiledRenderer(device: d)
        reuse = try ReuseRenderer(device: d)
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

func reuseMatches(_ renderer: ReuseRenderer, _ oracle: Oracle) -> Bool {
    guard renderer.projections == 1, renderer.selected == oracle.useTiles,
          renderer.usedTiles == oracle.useTiles, !renderer.fallback else { return false }
    if !renderer.usedTiles { return renderer.offsets.isEmpty && renderer.ids.isEmpty }
    return renderer.offsets == oracle.offsets && renderer.ids == oracle.ids
}

var rows = [JSON]()
var cycles = [String:[Expected]]()
func evaluate(_ f: Fixture, _ gpu: GPU?) throws {
    try checkDeadline()
    let workload = f.scene.name
    let layers = try checkCoverage(f)
    let oracle = try Oracle(f)
    try verifyCandidate(f.scene,f.width,f.height,oracle)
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
    let reuse = try gpu.reuse.render(f.scene,width:f.width,height:f.height)
    let reuseDelta = maxDifference(cpu,reuse)
    let reuseMatch = reuseMatches(gpu.reuse,oracle)
    row["reuse_sha256"] = hash(reuse)
    row["cpu_reuse_max"] = reuseDelta
    row["reuse_exact"] = reuse == dense
    row["reuse_lists_exact"] = reuseMatch
    row["reuse_route"] = route(gpu.reuse.usedTiles)
    row["reuse_count"] = gpu.reuse.projections
    row["reuse_fallback"] = gpu.reuse.fallback
    row["reuse_offsets_sha256"] = hash(gpu.reuse.offsets)
    row["reuse_ids_sha256"] = hash(gpu.reuse.ids)
    try require(reuse == dense && reuseDelta <= 1 && reuseMatch, f.key + " reuse parity")
    cycles[workload, default: []].append(Expected(fixture:f,oracle:oracle,digest:digest))
}

enum Mode: String {
    case dense, adaptive, reuse
}

struct Arm {
    let workload, name: String
    let initial: Memory
    var routes = [String](), decisions = [String](), counts = [Int]()
    var pose = [Int](), ms = [Double](), rss = [Int](), driver = [Int](), hashes = [String]()
    var json: JSON {
        ["workload":workload,"arm":name,"initial_rss":initial.rss,"initial_driver":initial.driver,"pose":pose,
         "route":routes,"decision":decisions,"count":counts,"ms":ms,"rss":rss,"driver":driver,"sha256":hashes,"warmups":6]
    }
    mutating func draw(_ index: Int, _ gpu: GPU, mode: Mode) throws {
        try checkDeadline()
        let expected = cycles[workload]![index % 6], f = expected.fixture
        let selecting = mode != .dense
        let begin = now()
        let adaptiveTiles = mode == .adaptive ? try selectTiles(f.scene,f.width,f.height) : false
        let pixels: [UInt8]
        if mode == .reuse {
            pixels = try gpu.reuse.render(f.scene,width:f.width,height:f.height)
        } else if adaptiveTiles {
            pixels = try gpu.tiled.render(f.scene,width:f.width,height:f.height)
        } else {
            pixels = try gpu.dense.render(f.scene,width:f.width,height:f.height)
        }
        let end = now()
        let decision = mode == .reuse ? gpu.reuse.selected : adaptiveTiles
        let tiled = mode == .reuse ? gpu.reuse.usedTiles : adaptiveTiles
        let count = mode == .reuse ? gpu.reuse.projections : -1
        let memory = try Memory(gpu.device)
        let digest = hash(pixels)
        routes.append(route(tiled))
        counts.append(count)
        decisions.append(selecting ? route(decision) : "none")
        pose.append(f.pose)
        ms.append(Double(end - begin) / 1e6)
        rss.append(memory.rss)
        driver.append(memory.driver)
        hashes.append(digest)
        try require(end > begin && f.pose == index % 6 && count == (mode == .reuse ? 1 : -1) &&
                    decision == (selecting && expected.oracle.useTiles) &&
                    tiled == (selecting && expected.oracle.useTiles) &&
                    (mode != .reuse || reuseMatches(gpu.reuse,expected.oracle)) &&
                    digest == expected.digest && (!adaptiveTiles || expected.oracle.matches(gpu.tiled)),
                    "\(name) frame \(index) output or route")
    }
}

let armNames = ["dense1","adaptive1","reuse1","reuse2","adaptive2","dense2"]
// The first block of each arm records startup in full before the 12 balanced rounds.
let schedule: [String] = ([0] + Array(0..<12)).flatMap { round -> [String] in
    let modes = ["dense","adaptive","reuse"]
    let rotation = modes.dropFirst(round % 3) + modes.prefix(round % 3)
    return rotation.map { $0 + "1" } + rotation.reversed().map { $0 + "2" }
}
func verifySchedule() throws {
    try require(schedule.count == 78, "schedule length")
    for (index,name) in schedule.enumerated() {
        let round = max(0,index / 6 - 1), slot = index % 6
        let position = (round + min(slot,5-slot)) % 3
        try require(name == armNames[slot < 3 ? position : 5-position], "schedule order")
    }
}
var arms = [Arm]()
var executed = [String]()
func measure(_ gpu: GPU, workload: String) throws {
    let base = arms.count
    for (block,name) in schedule.enumerated() {
        guard let mode = Mode(rawValue:String(name.dropLast())), let slot = armNames.firstIndex(of:name)
        else { throw Failure(reason:"arm mode") }
        let id = base + slot
        if id == arms.count {
            arms.append(Arm(workload:workload,name:name,initial:try Memory(gpu.device)))
        }
        let start = 30 * (block / 6)
        try require(id < arms.count && arms[id].name == name && arms[id].ms.count == start, "block order")
        executed.append(name)
        // One complete warmup cycle then four measured cycles per visit.
        for i in start..<(start+30) {
            try autoreleasepool { try arms[id].draw(i,gpu,mode:mode) }
        }
    }
    try require(Array(executed.suffix(78)) == schedule && arms.dropFirst(base).map { $0.name } == armNames &&
                arms.allSatisfy { $0.ms.count == 390 }, "complete schedule")
}

let phase = CommandLine.arguments.last ?? ""
var report: JSON = ["phase":phase, "seed":seed, "thresholds_ms":[50.0,33.33,16.67]]
var code: Int32 = 0
do {
    try require(CommandLine.arguments.count == 3 && CommandLine.arguments[1] == "--phase" &&
                ["cpu","parity"].contains(phase), "usage: --phase cpu|parity")
    try verifySchedule()
    try testRejections()
    try testBoundaries()
    let gpu: GPU? = phase == "parity" ? try GPU() : nil
    for f in fixtures() { try autoreleasepool { try evaluate(f,gpu) } }
    try require(rows.count == 18, "fixture count")
    for workload in workloads {
        let subset = rows.filter { ($0["workload"] as? String) == workload }
        try require(subset.compactMap { $0["pose"] as? Int } == Array(0..<6), "cycle order")
        let target = workload == "sparse" ? "tiled" : "dense"
        let population = workload == "small" ? 24 : (workload == "sparse" ? 192 : 120)
        try require(subset.allSatisfy { $0["route"] as? String == target }, "routes")
        try require(subset.allSatisfy { $0["projected"] as? Int == population }, "projected population")
        if workload == "broad" {
            try require(subset.allSatisfy { $0["references"] as? Int == 120_000 }, "broad coverage")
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
    if let gpu {
        for workload in workloads {
            try measure(gpu,workload:workload)
        }
        try require(executed == workloads.flatMap { _ in schedule } && arms.count == 18, "all blocks")
    }
    report["status"] = "PASS"
    try checkDeadline()
} catch {
    report["status"] = "FAIL"
    report["reason"] = (error as? Failure)?.reason ?? error.localizedDescription
    code = 1
}
report["boundary_tests"] = boundaryTests
report["rejected_inputs"] = rejectedInputs
report["rows"] = rows
report["block_order"] = phase == "cpu" ? workloads.flatMap { _ in schedule } : executed
report["arms"] = arms.map { $0.json }
report["duration_ms"] = Double(now()-started) / 1e6
let output = try JSONSerialization.data(withJSONObject:report,options:[.sortedKeys,.withoutEscapingSlashes])
print(String(decoding:output,as:UTF8.self))
exit(code)

