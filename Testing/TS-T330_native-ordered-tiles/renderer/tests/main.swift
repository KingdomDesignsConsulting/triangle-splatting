import Foundation
import TriangleKit

func triangle(_ x: Float, _ y: Float, _ u: Float, _ v: Float, _ opacity: Float = 1) -> Projected {
    Projected(a: [x,y], b: [u,v], c: [x,v], color: [1,0,0], opacity: opacity)
}
var checks = 0
var memberships = 0
func check(_ faces: [Projected], _ width: Int, _ height: Int, total: Int? = nil) {
    let actual = TiledRenderer.list(faces, width: width, height: height)
    var counts: [UInt32] = [0]
    var ids: [UInt32] = []
    for y in stride(from: 0, to: height, by: 16) {
        for x in stride(from: 0, to: width, by: 16) {
            for (i, f) in faces.enumerated() {
                let upper = SIMD2(ceilf(max(f.a.x,f.b.x,f.c.x)),ceilf(max(f.a.y,f.b.y,f.c.y)))
                let lower = SIMD2(floorf(min(f.a.x,f.b.x,f.c.x)),floorf(min(f.a.y,f.b.y,f.c.y)))
                if upper.x < Float(x) || lower.x > Float(min(x + 15, width - 1)) { continue }
                if upper.y < Float(y) || lower.y > Float(min(y + 15, height - 1)) { continue }
                ids.append(UInt32(i))
            }
            counts.append(UInt32(ids.count))
        }
    }
    if let total { precondition(ids.count == total) }
    if ids.count > 65536 { precondition(actual == nil) }
    else { precondition(actual?.offsets == counts && actual?.ids == ids) }
    checks += 1
    memberships += ids.count
}
let grid = triangle(0,0,255,255)
let short = triangle(0,0,271,239)
let last = triangle(0,0,687,95)
check(Array(repeating: grid, count: 255) + [short], 688,256,total:65535)
check(Array(repeating: grid, count: 256), 688,256,total:65536)
check(Array(repeating: grid, count: 254) + [short,last], 688,256,total:65537)
check([], 1,1,total:0)
check([triangle(-1,-1,-0.1,-0.1)], 1,1,total:1)
check([triangle(-4,-4,-1,-1)], 1,1,total:0)
check([triangle(16.01,16.01,17,17)], 17,17,total:1)
check([triangle(17,17,20,20)], 17,17,total:0)
check([triangle(15.01,15.01,15.99,15.99,0)], 16,16,total:1)
check([triangle(15.01,15.01,15.99,15.99,0)], 17,17,total:4)
check([triangle(-4e9,-4e9,4e9,4e9)], 4096,1024,total:16384)
check([triangle(-4e9,-4e9,4e9,4e9)], 1,4096,total:256)
var state: UInt32 = 330
func coordinate(_ span: Int) -> Float {
    state = 1664525 &* state &+ 1013904223
    return Float(Int(state % UInt32(4*span+256))-128) / 4
}
for (w,h) in [(640,400),(321,201),(1,17),(32,32),(109,77)] {
    for _ in 0..<10 {
        var faces = [Projected]()
        for _ in 0..<256 {
            let a = SIMD2(coordinate(w), coordinate(h))
            let b = SIMD2(coordinate(w), coordinate(h))
            let c = SIMD2(coordinate(w), coordinate(h))
            faces.append(Projected(a:a,b:b,c:c,color:[0,0,0]))
        }
        check(faces,w,h)
    }
}
print("{\"status\":\"PASS\",\"checks\":\(checks),\"expectedMemberships\":\(memberships),\"seed\":330}")
