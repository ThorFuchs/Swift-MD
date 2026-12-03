// SPDX-License-Identifier: Apache-2.0
import Foundation
import PackagePlugin

/// The graph already selected by SwiftPM is authoritative. No filesystem
/// discovery, git subprocess, network access, user environment or lockfile
/// guess is necessary. Local/unversioned overrides cannot masquerade as
/// immutable released producer identities.
@main
struct SwiftMDVersionPlugin: BuildToolPlugin {
    enum Failure: Error, CustomStringConvertible {
        case noReleasedProducer
        var description: String {
            "SwiftMD CLI requires one version-resolved Swift-GFM Git dependency."
        }
    }

    func createBuildCommands(context: PluginContext, target: Target) async throws -> [Command] {
        let producers = context.package.dependencies.map(\.package).compactMap { package -> (String, String)? in
            guard case let .repository(url, version, revision) = package.origin else { return nil }
            let normalized = url.lowercased().trimmingCharacters(in: CharacterSet(charactersIn: "/"))
            guard normalized == "https://github.com/thorfuchs/swift-gfm.git" ||
                  normalized == "https://github.com/thorfuchs/swift-gfm" else { return nil }
            return (version, revision)
        }
        guard producers.count == 1, let (version, revision) = producers.first,
              version.range(of: #"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$"#,
                            options: .regularExpression) != nil,
              revision.utf8.count == 40,
              revision.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) })
        else { throw Failure.noReleasedProducer }

        // Include the selected identity in the declared output path so a
        // resolver change cannot reuse a generated file from the old graph.
        let output = context.pluginWorkDirectoryURL
            .appendingPathComponent("ResolvedSwiftGFM-\(version)-\(revision).swift")
        let writer = try context.tool(named: "SwiftMDVersionWriter")
        return [.buildCommand(displayName: "Embed resolved Swift-GFM release identity",
                              executable: writer.url,
                              arguments: [version, revision, output.path],
                              inputFiles: [], outputFiles: [output])]
    }
}
