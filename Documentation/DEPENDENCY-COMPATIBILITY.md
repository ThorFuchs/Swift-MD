# Dependency policy — compatible package requirements

Owner decision: product SwiftPM manifests use a compatible minimum, not exact version constraints. Stable >=1 dependencies use `from:`; pre-1.0 external APIs use `.upToNextMinor(from:)` until compatibility guarantees exist. The existing Core Swift-GFM `from: "1.1.0"` already follows this policy and is conserved. Adapter/CLI floors remain the minimum already used by their code. No deployment-floor changes.

The generated Swift-MD-Adapters distribution MUST originate from the committed generator and source, not a manually patched mirror. Its generated manifest now uses compatible ranges. Provenance, fixture licenses, actual resolved versions/revisions, npm integrity, existing locked evidence and all runtime tests remain exact. Tests that deliberately pin disposable release candidates or historical regression fixtures are evidence contracts, not consumer dependency requirements.

Release-chain convergence: Swift-GFM 1.2.0 is a separate release candidate (typed math, tools 6.4); this branch does not assume the unpublished tag exists. Once published and verified, resolve the core/adapter/CLI manifests on the selected Swift 6.4 toolchain, retain actual locks and rerun full suites and distribution/public candidate gates. Existing lockfiles are NOT fabricated or deleted in this change. A resolved 1.1.0 baseline does not prove compatibility with 1.2.0. Regenerate and qualify a new mirror from this accepted source using the actual approved resolution. The mirror may then be published as a new release, never move 1.4.0. EPUB and ODT local checkouts in ViewMarkdown need a separately admitted new source revision; no hidden override.

No release, lock migration, or full consumer acceptance is claimed by this candidate.

## Baseline CI repair

The first candidate exposed two intentional evidence constraints: the historical Typst workflow asserted the old exact manifest syntax, and the synthetic mirror consumer selected a newer Swift-Highlight release than the old fixture lock. Keep the historical baseline proof exact at the **fixture consumer root only** (synthetic Core and locked producers), while the generated production manifest stays range-based. This avoids silently rewriting historical provenance. A separate unconstrained latest-compatible graph qualification with fresh resolver receipts is still required; an exact fixture pass cannot establish it.


## Released-producer admission — NR01.3

Swift-GFM 1.2.0 is now published as an annotated tag at `56b02dc07cc07f143e4886c38ff521a2299e5dfd`. Its final-main CI and CodeQL passed. The previously qualified baseline stays intact: do not hand-edit locks or relabel historical tests.

The new **SwiftMD fresh compatible release graph** workflow updates actual dependency resolutions in a disposable clone on macOS and Linux using Swift tools 6.4+. It requires the released GFM 1.2.0 identity, checks the overlapping package closures and exact checkout/tag identities, tests the real Core, Typst, Blocks, DOCX, EPUB, ODT and Export packages, builds the CLI and runs an independently generated local mirror consumer on Linux. EPUB and DOCX verification retain their independent format checks. Generated receipts are evidence only, not replacements for committed locks. The workflow retains logs and lockfiles and compares the two platform graphs. No remote tag or release is created.

The existing six workflows qualify the historical baseline. The new workflow is a separate release-admission gate, not a substitute for any of them. The proposed Swift-MD 1.4.0 / generated Swift-MD-Adapters 1.5.0 versions remain subject to release review. Once the actual updated graph passes, take actual resolver receipts into the release preparation (no synthetic locks), run the exact final-main gates and regenerate the mirror from the approved committed source and public tags.
