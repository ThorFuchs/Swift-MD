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
