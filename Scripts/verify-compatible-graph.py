#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check actual fresh SwiftPM receipts, public tags and clean checkout identity."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GFM = {"swift-gfm"}
BLOCKS = GFM | {"swift-html", "swift-highlight"}
SCOPES = {
    ".": GFM, "Adapters/SwiftMDBlocks": BLOCKS,
    "Adapters/SwiftMDDOCX": GFM, "Adapters/SwiftMDEPUB": GFM | {"swift-crypto", "swift-asn1"},
    "Adapters/SwiftMDODT": GFM, "Adapters/SwiftMDTypst": GFM,
    "Tools/SwiftMDCLI": BLOCKS, "Examples/DOCXGenerator": GFM,
    "Tests/MathMLBrowserProbe": BLOCKS,
}
SOURCES = {
    "swift-gfm": ("https://github.com/ThorFuchs/Swift-GFM.git", (1, 2, 0)),
    "swift-highlight": ("https://github.com/ThorFuchs/Swift-Highlight.git", (1, 1, 0)),
    "swift-html": ("https://github.com/ThorFuchs/Swift-HTML.git", (0, 1, 1)),
    "swift-crypto": ("https://github.com/apple/swift-crypto.git", (4, 2, 0)),
    "swift-asn1": ("https://github.com/apple/swift-asn1.git", (1, 7, 5)),
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True, timeout=90).strip()

def normal(url):
    return url.rstrip("/").removesuffix(".git").lower()

def verify(root):
    receipts, joined, checked_tags = {}, {}, set()
    for scope, expected in SCOPES.items():
        package = root / scope
        raw = json.loads((package / "Package.resolved").read_text())["pins"]
        pins = {p["identity"]: p for p in raw}
        require(len(raw) == len(pins) and set(pins) == expected, f"Unexpected pin closure: {scope}: {set(pins)}")
        receipts[scope] = {}
        for name, p in sorted(pins.items()):
            url, floor = SOURCES[name]
            state = p["state"]
            require(p["kind"] == "remoteSourceControl" and normal(p["location"]) == normal(url), f"Wrong source: {name}")
            require(set(state) == {"version", "revision"}, f"Non-version requirement selected: {name}")
            v, rev = state["version"], state["revision"]
            require(re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", v), f"Non-stable version: {name}")
            selected = tuple(map(int, v.split(".")))
            ceiling = (floor[0]+1, 0, 0) if floor[0] else (0, floor[1]+1, 0)
            require(floor <= selected < ceiling, f"Unexpected version: {name} {v}")
            require(re.fullmatch(r"[a-f0-9]{40}", rev), f"Invalid commit: {name}")
            found = [p for p in (package / ".build/checkouts").iterdir()
                     if p.is_dir() and p.name.lower() == name]
            require(len(found) == 1, f"Missing/duplicate checkout: {scope}: {name}")
            require(git(found[0], "rev-parse", "HEAD") == rev, f"Wrong HEAD: {scope}: {name}")
            require(not git(found[0], "status", "--porcelain", "--untracked-files=no"), f"Modified checkout: {name}")
            if (name, v, rev) not in checked_tags:
                refs = ["refs/tags/" + v, "refs/tags/v" + v]
                out = git(root, "ls-remote", "--tags", url, *[r for ref in refs for r in (ref, ref+"^{}")])
                tags = dict(line.split("\t")[::-1] for line in out.splitlines() if line)
                actual = {tags.get(ref+"^{}", tags.get(ref)) for ref in refs if ref in tags}
                require(actual == {rev}, f"Public tag mismatch: {name} {v}: {actual}")
                checked_tags.add((name, v, rev))
            require(name not in joined or joined[name] == state, f"Cross-scope producer drift: {scope}: {name}")
            joined[name] = state
            receipts[scope][name] = state
            print(scope, name, v, rev, "clean")
    return {"source_commit": git(root, "rev-parse", "HEAD"),
            "source_tree": git(root, "rev-parse", "HEAD^{tree}"), "resolved": joined, "scopes": receipts}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    receipt = verify(args.root.resolve())
    if args.receipt:
        args.receipt.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print("Compatible released graph and exact checkout custody PASS")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        sys.exit("HOLD: " + str(error))
