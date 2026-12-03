#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Run only in a disposable qualification checkout. Actual resolution changes
# runner lockfiles; never substitute generated/fabricated pin values.
set -euo pipefail
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
OUT="$1"
mkdir -p "$OUT"
python3 Scripts/test-cli-version-plugin.py 2>&1 | tee "$OUT/cli-version-plugin-fixture.log"
scopes=(. Adapters/SwiftMDBlocks Adapters/SwiftMDDOCX Adapters/SwiftMDEPUB Adapters/SwiftMDODT Adapters/SwiftMDTypst Tools/SwiftMDCLI Examples/DOCXGenerator Tests/MathMLBrowserProbe)
for p in "${scopes[@]}"; do
  swift package --package-path "$p" update
  mkdir -p "$OUT/locks/$p"
  cp "$p/Package.resolved" "$OUT/locks/$p/Package.resolved"
done
python3 Scripts/verify-compatible-graph.py --receipt "$OUT/before.json"
python3 Scripts/check-swifthtml-checkout.py
npm ci --ignore-scripts --prefix Tools/NodeDependencies
export SWIFTMD_NODE="$(command -v node)"
export SWIFTMD_KATEX="$ROOT/Tools/NodeDependencies/node_modules/katex"
export SWIFTMD_PELE="$ROOT/Tools/NodeDependencies/node_modules/pele/dist/pele.js"
export SWIFTMD_KATEX_JS="$ROOT/Tools/NodeDependencies/node_modules/katex/dist/katex.js"
export SWIFTMD_PELE_GLOBAL_JS="$ROOT/Tools/NodeDependencies/node_modules/pele/dist/pele.global.js"
export SWIFTMDDOCX_TEST_OUTPUT="$OUT/example.docx"
export SWIFTMDEPUB_TEST_OUTPUT="$OUT/epubs"
mkdir -p "$SWIFTMDEPUB_TEST_OUTPUT"
for p in . Adapters/SwiftMDBlocks Adapters/SwiftMDDOCX Adapters/SwiftMDEPUB Adapters/SwiftMDODT Adapters/SwiftMDTypst; do
  label="$(basename "$p")"
  [[ "$p" != "." ]] || label=Core
  swift test --package-path "$p" --disable-automatic-resolution -j 4 2>&1 | tee "$OUT/$label-tests.log"
done
swift test --package-path Adapters/SwiftMDExport -j 4 2>&1 | tee "$OUT/SwiftMDExport-tests.log"
python3 Scripts/check-docx-fixture.py "$SWIFTMDDOCX_TEST_OUTPUT"
python3 Adapters/SwiftMDEPUB/verify_reference.py "$SWIFTMDEPUB_TEST_OUTPUT"
for p in Tools/SwiftMDCLI Examples/DOCXGenerator Tests/MathMLBrowserProbe; do
  swift build --package-path "$p" --disable-automatic-resolution -j 4
done
export SWIFTMD_CLI="$ROOT/Tools/SwiftMDCLI/.build/debug/swift-md"
python3 Scripts/test-cli.py
python3 Scripts/test-markdown-math-cli.py
python3 Scripts/render-docx-examples.py --binary Examples/DOCXGenerator/.build/debug/GalleryDOCX --check
python3 Scripts/render-examples.py --binary "$SWIFTMD_CLI" --node "$SWIFTMD_NODE" --check
REF="$RUNNER_TEMP/cmark-reference-compatible"
git clone --no-checkout https://github.com/github/cmark-gfm.git "$REF"
git -C "$REF" checkout --detach 27d942c8b0a62d192f616e5bf3578f4b6a89e180
cmake -S "$REF" -B "$REF/build" -DCMARK_TESTS=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build "$REF/build" -j 4
python3 Scripts/analyze-published-gfm.py --reference "$REF/build/src/cmark-gfm"
python3 Scripts/test-gfm029-profile.py --candidate "$SWIFTMD_CLI" --reference "$REF/build/src/cmark-gfm" --expect-baseline
python3 Scripts/verify-compatible-graph.py --receipt "$OUT/after.json"
cmp "$OUT/before.json" "$OUT/after.json"
for p in "${scopes[@]}"; do
  cmp "$p/Package.resolved" "$OUT/locks/$p/Package.resolved"
done
