#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Admit the two immutable final-main receipt archives for Swift-MD 1.4.0.

These identities identify historical qualification evidence, not dependency
requirements. The tagged source is never edited or given fabricated lockfiles.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

SOURCE_COMMIT = "92e1e20f571a40099c2e2183f3a094859565e59d"
SOURCE_TREE = "7b1c0a7ab2b8051f2b43fc46892a6faaa46656a5"
RUN = 47145769552
ARCHIVES = (
    ("ubuntu-24.04", 15746816640, "8c51fff3cbf8bc97d15546b4afb577234805da53a2273b3ac57b96fad2be1ea8"),
    ("xcode-27", 15746297533, "7b6577af3b214c98b373247e122598905a625fb68ab7fc5122a41ac0abe61e30"),
)
GFM = {"swift-gfm"}
BLOCKS = GFM | {"swift-html", "swift-highlight"}
SCOPES = {
    ".": GFM, "Adapters/SwiftMDBlocks": BLOCKS, "Adapters/SwiftMDDOCX": GFM,
    "Adapters/SwiftMDEPUB": GFM | {"swift-crypto", "swift-asn1"},
    "Adapters/SwiftMDODT": GFM, "Adapters/SwiftMDTypst": GFM,
    "Tools/SwiftMDCLI": BLOCKS, "Examples/DOCXGenerator": GFM,
    "Tests/MathMLBrowserProbe": BLOCKS,
}
SOURCES = {
    "swift-gfm": "https://github.com/ThorFuchs/Swift-GFM.git",
    "swift-highlight": "https://github.com/ThorFuchs/Swift-Highlight.git",
    "swift-html": "https://github.com/ThorFuchs/Swift-HTML.git",
    "swift-crypto": "https://github.com/apple/swift-crypto.git",
    "swift-asn1": "https://github.com/apple/swift-asn1.git",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True, timeout=30).strip()

def canonical(url):
    return url.rstrip("/").removesuffix(".git").lower()

def read_receipt(path, spec):
    host, artifact_id, digest = spec
    require(path.is_file() and path.stat().st_size <= 2_000_000, f"Missing/oversize receipt: {host}")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Receipt archive SHA-256 mismatch: {host}")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)) and len(names) <= 100, f"Ambiguous receipt members: {host}")
        def read(name):
            info = archive.getinfo(name)
            require(not info.is_dir() and info.file_size <= 200_000, f"Invalid receipt member {name}")
            return archive.read(info)
        before = read("before.json")
        require(before == read("after.json"), f"Dependency custody changed: {host}")
        receipt = json.loads(before)
        require(receipt["source_commit"] == SOURCE_COMMIT and receipt["source_tree"] == SOURCE_TREE,
                f"Wrong source in receipt: {host}")
        require(read("commit.txt").decode().strip() == SOURCE_COMMIT and
                read("tree.txt").decode().strip() == SOURCE_TREE, f"Source identity mismatch: {host}")
        require(set(receipt["scopes"]) == set(SCOPES), f"Unexpected receipt scopes: {host}")
        joined = {}
        for scope, expected in SCOPES.items():
            lock = Path("locks") / scope / "Package.resolved"
            raw = json.loads(read(lock.as_posix()))["pins"]
            pins = {p["identity"]: p for p in raw}
            require(len(pins) == len(raw) and set(pins) == expected, f"Unexpected lock closure: {host}/{scope}")
            states = {}
            for identity, pin in pins.items():
                require(pin["kind"] == "remoteSourceControl" and
                        canonical(pin["location"]) == canonical(SOURCES[identity]), f"Wrong origin: {identity}")
                state = pin["state"]
                require(set(state) == {"version", "revision"}, f"Non-version pin: {identity}")
                require(identity not in joined or joined[identity] == state, f"Cross-scope drift: {identity}")
                states[identity] = state
                joined[identity] = state
            require(states == receipt["scopes"][scope], f"Lock/receipt mismatch: {host}/{scope}")
        require(joined == receipt["resolved"], f"Combined graph mismatch: {host}")
    return receipt, {"host": host, "artifact_id": artifact_id, "archive_sha256": digest,
                     "graph_receipt_sha256": hashlib.sha256(before).hexdigest()}

def verify_receipts(root, linux, macos):
    require(git(root, "rev-parse", "HEAD") == SOURCE_COMMIT and
            git(root, "rev-parse", "HEAD^{tree}") == SOURCE_TREE, "Wrong release source identity")
    require(not git(root, "status", "--porcelain", "--untracked-files=all"), "Release source must be clean")
    first, a = read_receipt(linux, ARCHIVES[0])
    second, b = read_receipt(macos, ARCHIVES[1])
    require(first == second, "macOS/Linux qualified graph disagreement")
    return first["scopes"], {"source_commit": SOURCE_COMMIT, "source_tree": SOURCE_TREE,
                             "run_id": RUN, "artifacts": [a, b], "resolved": first["resolved"]}
