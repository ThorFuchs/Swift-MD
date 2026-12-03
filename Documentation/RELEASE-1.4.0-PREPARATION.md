# Swift-MD 1.4.0 — compatible graph release preparation

This is a candidate gate, not a published release. The owner selected compatible lower bounds for production Swift packages, preserving immutable qualification evidence.

- Baseline [PR #17](https://github.com/ThorFuchs/Swift-MD/pull/17) is merged at `a83d4a96d4f771ccd0aada1d26a238e14a162116`; six baseline workflows passed the range-manifest change, including the independent security scan.
- Swift-GFM [1.2.0](https://github.com/ThorFuchs/Swift-GFM/releases/tag/1.2.0) is published at `56b02dc07cc07f143e4886c38ff521a2299e5dfd`. SwiftUI-MD PR #39 qualified the actual released parser, including native and portable tests.
- This separate Swift 6.4 lane updates nine package graphs in a disposable runner checkout, verifies real public tags and clean checkout commits, tests the actual root, adapter and CLI graph, checks independent DOCX/EPUB output and GFM reference, and retains exact before/after receipts. Historical baseline CI and checked-in locks are conserved.
- The 1.1.0 GFM and 1.0.1 highlight minimums in general-purpose manifests stay compatible lower bounds; actual new release qualification requires >=1.2.0 and >=1.1.0 respectively. SwiftHTML 0.1.x remains the verified provenance interval, not 0.2.x. Crypto/ASN1 are third-party releases, with actual tag/checkouts verified. No OS floors or source API are changed by the new qualification lane.
- Proposed 1.4.0 includes optional ODT/export packages and managed-image slots in the Typst projector since 1.3.0, plus compatible adapter requirements. The proposed release still needs exact final-main qualification, reviewed release notes and an actual tag. No artifact should be called a public distribution until real remote tag and actual generated-mirror public-consumer checks pass.
- After 1.4.0 publication, generate the 1.5.0 adapter mirror only from accepted source using actual qualified GFM/Highlight/HTML resolution; verify actual public tags, consumer closure, assets and license provenance. Retain the old mirror release unchanged. Do not edit the generated mirror manually. The fresh graph lane does not itself execute a generated-mirror consumer; the public-consumer check remains separate.

The new workflow is a qualification gate, not a promise of successful tests, a release or app admission.


## R1 — CLI release identity

Initial fresh-graph run [47097486125](https://github.com/ThorFuchs/Swift-MD/actions/runs/47097486125) resolved released Swift-GFM 1.2.0 and passed the Swift tests on both hosts, then failed the unchanged CLI version assertion: hardcoded 1.1.0/old commit did not match the actual lock. No downstream parity or final custody pass was inferred.

The CLI now embeds the actual selected Swift-GFM semantic version and SCM revision at build time using SwiftPM's `PackageOrigin.repository(url:displayVersion:scmRevision:)` from the plugin graph. A small dependency-free build tool emits only validated numeric version and hexadecimal commit literals. No runtime git/lock lookup, environment override, guessed hash, or new external library. The generated filename includes the selected identity, so a resolver update cannot reuse the prior generated source. The build tool and plugin are included by the authoritative mirror generator, not patched into a published mirror. The unchanged CLI regression compares output against the real lock. Historical baseline and fresh graph tests must both pass; no new release claimed.


## R2 — SwiftPM manifest revision omission

R1 [47109747297](https://github.com/ThorFuchs/Swift-MD/actions/runs/47109747297) passed the fresh-resolution Swift tests and independent DOCX/EPUB checks, then failed at plugin planning on both platforms. Legacy CLI/security lanes also failed at the same guard. SwiftPM's Workspace+Manifests.swift passes `revision: nil` when loading a versioned dependency manifest; PluginContextSerializer.swift substitutes the literal "no revision". See https://github.com/swiftlang/swift-package-manager/blob/swift-6.2.4-RELEASE/Sources/Workspace/Workspace%2BManifests.swift and https://github.com/swiftlang/swift-package-manager/blob/swift-6.2.4-RELEASE/Sources/SPMBuildCore/Plugins/PluginContextSerializer.swift .

R2 uses the canonical, version-resolved package from the actual graph, reads only the selected working copy's detached full .git/HEAD, compares any non-missing graph revision, and declares HEAD as a build input. The writer rechecks those bytes before emission. No Git subprocess, environment override, runtime checkout search, hardcoded version, or arbitrary lockfile fallback. Local overrides, symbolic/malformed HEAD, and mismatches fail closed.

A local synthetic two-release SwiftPM fixture on Linux Swift 6.2.1 demonstrated the production plugin and writer tracking an in-place 1.1.0 to 1.2.0 resolver update, with actual changed producer behavior and exact generated commit; a mismatched HEAD was rejected without output. This is a local fixture, not public producer qualification. The added repeatable CI witness checks both synthetic versions and three refusal cases. Actual release matrix must pass again, including original CLI and downstream reference/custody gates.


## R3 — portable writer test-harness discovery

R2 [47114221353](https://github.com/ThorFuchs/Swift-MD/actions/runs/47114221353) proved the synthetic 1.1.0 → 1.2.0 resolver update on both Linux and macOS: selected version, exact commit and executed producer behavior agreed at each step. The subsequent refusal harness stopped with `StopIteration` while searching private build directories for a binary named `SwiftMDVersionWriter-tool`. The real fresh-release matrix and refusal checks were not reached in those runs. The separate seven-job [regression workflow](https://github.com/ThorFuchs/Swift-MD/actions/runs/47114221274) passed.

R3 changes only test discovery: explicitly build the unchanged `SwiftMDVersionWriter` executable product with the fixture's isolated SwiftPM state, ask SwiftPM for the debug binary directory using `--show-bin-path`, verify the executable exists, and assert that the writer build does not alter `Package.resolved`. Retain the successful writer witness and all three refusal cases (mismatched, symbolic, malformed HEAD) without weakening their assertions. The production plugin, writer, CLI, package manifests, mirror generator, lockfiles and CI gates remain unchanged.

This is a new candidate requiring the actual R3 workflows to pass. No release or merge is claimed.
