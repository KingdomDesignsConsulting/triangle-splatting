// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "TriangleStudio",
    platforms: [.macOS(.v14)],
    products: [
        .library(name: "TriangleEngine", targets: ["TriangleEngine"]),
        .executable(name: "TriangleViewer", targets: ["TriangleViewer"])
    ],
    targets: [
        .target(name: "TriangleKit"),
        .target(name: "TriangleMetal", dependencies: ["TriangleKit"]),
        .target(name: "TriangleEngine", dependencies: ["TriangleKit", "TriangleMetal"]),
        .executableTarget(name: "TriangleViewer", dependencies: ["TriangleKit", "TriangleEngine"]),
        .testTarget(name: "TriangleKitTests", dependencies: ["TriangleKit", "TriangleEngine"])
    ]
)
