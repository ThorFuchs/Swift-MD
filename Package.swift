// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "Swift-MD",
    platforms: [.macOS(.v14), .iOS(.v17), .visionOS(.v1)],
    products: [
        .library(name: "SwiftMD", targets: ["SwiftMD"]),
        .library(name: "SwiftMDHTML", targets: ["SwiftMDHTML"]),
        .library(name: "SwiftMDTypst", targets: ["SwiftMDTypst"]),
        .library(name: "SwiftMDEPUB", targets: ["SwiftMDEPUB"]),
        .library(name: "SwiftMDODT", targets: ["SwiftMDODT"]),
        .library(name: "SwiftMDDOCX", targets: ["SwiftMDDOCX"]),
        .library(name: "SwiftMDExport", targets: ["SwiftMDExport"]),
    ],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-GFM.git", from: "1.3.0"),
        .package(url: "https://github.com/apple/swift-crypto.git", from: "4.2.0"),
    ],
    targets: [
        .target(name: "SwiftMD", dependencies: [.product(name: "SwiftGFM", package: "Swift-GFM")]),
        .target(name: "SwiftMDHTML", dependencies: ["SwiftMD", .product(name: "SwiftGFM", package: "Swift-GFM")]),
        .target(name: "SwiftMDTypst", dependencies: ["SwiftMD", .product(name: "SwiftGFM", package: "Swift-GFM")]),
        .target(name: "SwiftMDEPUB", dependencies: [
            .product(name: "SwiftGFM", package: "Swift-GFM"),
            .product(name: "Crypto", package: "swift-crypto"),
        ]),
        .target(name: "SwiftMDODT", dependencies: ["SwiftMD", .product(name: "SwiftGFM", package: "Swift-GFM")]),
        .target(name: "SwiftMDDOCX", dependencies: ["SwiftMD", .product(name: "SwiftGFM", package: "Swift-GFM")]),
        .target(name: "SwiftMDExport"),
        .target(name: "SwiftMDTestSupport", dependencies: ["SwiftMD"], path: "Tests/SwiftMDTestSupport"),
        .testTarget(name: "SwiftMDTests", dependencies: ["SwiftMD", .product(name: "SwiftGFM", package: "Swift-GFM")]),
        .testTarget(name: "SwiftMDHTMLTests", dependencies: ["SwiftMDHTML", "SwiftMD", "SwiftMDTestSupport"]),
        .testTarget(name: "SwiftMDTypstTests", dependencies: ["SwiftMDTypst", "SwiftMD", "SwiftMDTestSupport"]),
        .testTarget(name: "SwiftMDEPUBTests", dependencies: ["SwiftMDEPUB"], resources: [.copy("Fixtures")]),
        .testTarget(name: "SwiftMDODTTests", dependencies: ["SwiftMDODT", "SwiftMD", "SwiftMDTestSupport"]),
        .testTarget(name: "SwiftMDDOCXTests", dependencies: ["SwiftMDDOCX", "SwiftMD", "SwiftMDTestSupport"]),
        .testTarget(name: "SwiftMDExportTests", dependencies: ["SwiftMDExport"]),
    ],
    swiftLanguageModes: [.v6]
)
