// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "BookingApp",
    platforms: [
        .iOS(.v17),
        .macOS(.v14),
    ],
    products: [
        .library(name: "BookingKit", targets: ["BookingKit"]),
        .executable(name: "BookingApp", targets: ["BookingApp"]),
        .executable(name: "BookingKitTests", targets: ["BookingKitTests"]),
    ],
    targets: [
        .target(
            name: "BookingKit",
            path: "Sources/BookingKit"
        ),
        .executableTarget(
            name: "BookingApp",
            dependencies: ["BookingKit"],
            path: "Sources/BookingApp"
        ),
        .executableTarget(
            name: "BookingKitTests",
            dependencies: ["BookingKit"],
            path: "Tests/BookingKitTests"
        ),
    ]
)
