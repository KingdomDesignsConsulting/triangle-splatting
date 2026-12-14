import Foundation

extension Scene {
    /// Thirty facets. All geometry and colors are part of the editable scene.
    public static let demo: Scene = {
        typealias Point = SIMD2<Float>
        func rgb(_ hex: Int) -> SIMD3<Float> {
            SIMD3(Float(hex >> 16), Float((hex >> 8) & 255), Float(hex & 255)) / 255
        }
        var faces: [Triangle] = []
        func facet(_ p: Point, _ q: Point, _ r: Point, _ z: Float,
                   _ color: Int, _ sigma: Float = 0.025, _ opacity: Float = 1) {
            faces.append(Triangle(a: SIMD3(p, z), b: SIMD3(q, z), c: SIMD3(r, z),
                                  color: rgb(color), opacity: opacity, sigma: sigma))
        }

        // Dusk and the warm halo behind the sun.
        facet([-1.85, -0.52], [1.92, -0.52], [0.18, 1.25], 0.82, 0x9F65DC, 1.4)
        facet([-0.65, -0.52], [1.86, -0.52], [0.83, 1.03], 0.78, 0xFF617F, 1.25)
        let sun: Point = [0.72, 0.37]
        let rim: [Point] = [[-0.11, 0.26], [0.11, 0.26], [0.26, 0.11], [0.26, -0.11],
                            [0.11, -0.26], [-0.11, -0.26], [-0.26, -0.11], [-0.26, 0.11]]
        let dawn = [0xFFF8BB, 0xFFE297, 0xFFCA7B, 0xFFAA70,
                    0xFF8D70, 0xFFAA70, 0xFFCA7B, 0xFFE297]
        for i in rim.indices {
            facet(sun, sun + rim[i], sun + rim[(i + 1) % rim.count], 0.66, dawn[i], 0.01)
        }

        // Ridges step forward from violet into glacial turquoise.
        facet([-1.83, -0.30], [-1.36, 0.38], [-0.40, -0.30], 0.48, 0x713FA8)
        facet([-0.65, -0.31], [0.25, 0.30], [1.30, -0.31], 0.46, 0xBC527E)
        facet([0.16, -0.32], [1.31, 0.47], [1.86, -0.32], 0.42, 0x8042A6)
        facet([1.31, 0.47], [1.03, -0.32], [1.86, -0.32], 0.41, 0x412979)
        let summit: Point = [-0.54, 0.73]
        facet([-1.71, -0.32], summit, [0.54, -0.32], 0.18, 0x314DAD)
        facet(summit, [-0.29, -0.32], [0.54, -0.32], 0.16, 0x58D6DB)
        facet(summit, [-0.89, -0.32], [-0.29, -0.32], 0.14, 0x292263)
        facet(summit, [-0.96, 0.35], [-0.65, 0.40], 0.11, 0xBAEAFF)
        facet(summit, [-0.65, 0.40], [-0.44, 0.30], 0.10, 0x77B6EF)
        facet(summit, [-0.44, 0.30], [-0.17, 0.37], 0.09, 0xFFF6DB)

        // Reflection and long horizontal ripples.
        facet([-1.82, -0.26], [1.82, -0.26], [-1.82, -1.22], -0.05, 0x227EB1)
        facet([1.82, -0.26], [-1.82, -1.22], [1.82, -1.22], -0.06, 0x20448C)
        facet([0.42, -0.26], [1.02, -0.26], [0.66, -0.99], -0.08, 0xFB6C9B, 0.7)
        facet([0.23, -0.42], [1.21, -0.39], [0.80, -0.45], -0.10, 0xFFC795)
        facet([0.36, -0.64], [1.06, -0.59], [0.79, -0.65], -0.11, 0xFF9B97)
        facet([-1.11, -0.54], [0.12, -0.51], [-0.51, -0.59], -0.12, 0x5AE0D4)

        // Near shore.
        facet([-1.76, 0.05], [-0.15, -0.34], [-1.76, -0.61], -0.29, 0x162352)
        facet([1.78, 0.10], [0.98, -0.34], [1.78, -0.48], -0.33, 0x2B1E56)
        facet([-1.80, -0.50], [0.37, -1.09], [-1.80, -1.09], -0.49, 0x111835)
        facet([1.80, -0.54], [0.62, -1.09], [1.80, -1.09], -0.46, 0x151B40)
        return Scene(name: "Opal Lake", background: rgb(0x29215C), triangles: faces)
    }()
}

