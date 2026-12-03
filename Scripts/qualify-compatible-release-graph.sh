#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Run only in a clean disposable checkout on a CI runner, never an existing worktree.
set -euo pipefail
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
[[ $# == 1 && "$1" == /* && ! -e "$1" ]] || { echo "Expected a new absolute evidence directory" >&2; exit 2; }
OUT="$1"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd -P)"
[[ "$OUT" != "$ROOT" && "$OUT" != "$ROOT/"* ]] || { echo "Evidence must be outside source checkout" >&2; exit 2; }
git -C "$ROOT" rev-parse HEAD | tee "$OUT/commit.txt"
git -C "$ROOT" rev-parse 'HEAD^{tree}' | tee "$OUT/tree.txt"
swift --version | tee "$OUT/swift-version.txt"
python3 - "$OUT/swift-version.txt" <<'PY'
import re,sys
m=re.search(r'Swift version (\d+)\.(\d+)',open(sys.argv[1]).read())
assert m and tuple(map(int,m.groups())) >= (6,4)
PY
[[ -z "$(git -C "$ROOT" status --porcelain --untracked-files=all)" ]] || { echo "Source must be clean" >&2; exit 1; }
WORK="$(mktemp -d "$RUNNER_TEMP/swiftmd-fresh-graph.XXXXXX")"
git clone --quiet --no-hardlinks --no-checkout "$ROOT" "$WORK/source"
cd "$WORK/source"
git checkout --quiet --detach "$(cat "$OUT/commit.txt")"
mkdir -p "$OUT/resolved" "$OUT/epubs"
npm ci --ignore-scripts --prefix Tools/NodeDependencies 2>&1 | tee "$OUT/npm.log"
export SWIFTMD_NODE="$(command -v node)"
export SWIFTMD_KATEX="$PWD/Tools/NodeDependencies/node_modules/katex"
export SWIFTMD_PELE="$PWD/Tools/NodeDependencies/node_modules/pele/dist/pele.js"
export SWIFTMD_KATEX_JS="$SWIFTMD_KATEX/dist/katex.js"
export SWIFTMD_PELE_GLOBAL_JS="$PWD/Tools/NodeDependencies/node_modules/pele/dist/pele.global.js"
export SWIFTMDEPUB_TEST_OUTPUT="$OUT/epubs"
export SWIFTMDDOCX_TEST_OUTPUT="$OUT/example.docx"
capture() {
    python3 Scripts/verify-compatible-release-graph.py capture "$2" "$1" "$OUT/resolved"
}
resolve() {
    swift package --package-path "$2" update 2>&1 | tee "$OUT/$1.resolve.log"
    capture "$1" "$2"
}
test_scope() {
    scope="$1"; package="$2"
    resolve "$scope" "$package"
    swift test --package-path "$package" --disable-automatic-resolution -j 4 2>&1 | tee "$OUT/$scope.tests.log"
    cmp "$package/Package.resolved" "$OUT/resolved/$scope.Package.resolved"
    capture "$scope" "$package"
}
test_scope core .
swift build --product SwiftMDTypst --disable-automatic-resolution -j 4 2>&1 | tee "$OUT/core-typst.build.log"
test_scope typst Adapters/SwiftMDTypst
test_scope blocks Adapters/SwiftMDBlocks
python3 Scripts/check-swifthtml-checkout.py
test_scope docx Adapters/SwiftMDDOCX
python3 Scripts/check-docx-fixture.py "$OUT/example.docx"
test_scope epub Adapters/SwiftMDEPUB
python3 Adapters/SwiftMDEPUB/verify_reference.py "$OUT/epubs"
test_scope odt Adapters/SwiftMDODT
swift test --package-path Adapters/SwiftMDExport -j 4 2>&1 | tee "$OUT/export.tests.log"
resolve cli Tools/SwiftMDCLI
swift build --package-path Tools/SwiftMDCLI --disable-automatic-resolution -j 4 2>&1 | tee "$OUT/cli.build.log"
cmp Tools/SwiftMDCLI/Package.resolved "$OUT/resolved/cli.Package.resolved"
capture cli Tools/SwiftMDCLI
python3 Scripts/verify-compatible-release-graph.py join "$OUT/resolved" | tee "$OUT/graph.log"
# The versioned mirror witness uses a disposable, lock-only commit. It never
# moves an existing tag in the real repository and has no remote push.
if [[ "$(uname -s)" == Linux ]]; then
    python3 - <<'PY'
import pathlib,subprocess
raw=subprocess.check_output(["git","status","--porcelain","-z","--untracked-files=all"]).decode().split("\0")
paths=[]
for record in raw:
    if not record: continue
    path=record[3:]
    assert pathlib.Path(path).name == "Package.resolved",record
    assert record[:2] in {" M","??"},record
    paths.append(path)
if paths:
    subprocess.run(["git","add","--",*paths],check=True)
    subprocess.run(["git","-c","user.name=Local Graph Witness","-c","user.email=local-witness@example.invalid",
                    "commit","-m","Synthetic local resolver receipts only; never publish"],check=True)
PY
    git diff --name-only "$(cat "$OUT/commit.txt")" HEAD | tee "$OUT/synthetic-lock-only-paths.txt"
    git rev-parse HEAD | tee "$OUT/synthetic-mirror-source.txt"
    python3 Scripts/test-distribution.py 2>&1 | tee "$OUT/mirror-consumer.log"
fi
git -C "$ROOT" diff --exit-code HEAD
echo "FRESH RELEASE GRAPH PASS (not a published SwiftMD or mirror release)" | tee "$OUT/status.txt"
