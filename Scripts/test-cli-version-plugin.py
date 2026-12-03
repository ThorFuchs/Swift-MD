#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Isolated local fixture: the same production plugin tracks a real resolver
update. No network, public tag mutation, or real dependency cache override.
The synthetic producer is not Swift-GFM and the test never claims release
qualification of that producer.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "Tools/SwiftMDCLI"
URL = "https://github.com/ThorFuchs/Swift-GFM.git"

def run(args, cwd=None, env=None, capture=False):
    return subprocess.run(args, cwd=cwd, env=env, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def main():
    with tempfile.TemporaryDirectory(prefix="swiftmd-version-plugin-") as temp:
        base = Path(temp)
        producer = base / "producer"
        consumer = base / "consumer"
        write(producer / "Package.swift", """// swift-tools-version: 6.1
import PackageDescription
let package = Package(name: "SwiftGFM", products: [.library(name: "SwiftGFM", targets: ["SwiftGFM"])],
    targets: [.target(name: "SwiftGFM")])
""")
        run(["git", "init", "-q", str(producer)])
        write(consumer / "Package.swift", """// swift-tools-version: 6.1
import PackageDescription
let package = Package(name: "Consumer", dependencies: [
    .package(url: "https://github.com/ThorFuchs/Swift-GFM.git", from: "1.1.0")
], targets: [
    .executableTarget(name: "SwiftMDCLI", dependencies: [.product(name: "SwiftGFM", package: "Swift-GFM")],
                      plugins: [.plugin(name: "SwiftMDVersionPlugin")]),
    .executableTarget(name: "SwiftMDVersionWriter"),
    .plugin(name: "SwiftMDVersionPlugin", capability: .buildTool(), dependencies: [.target(name: "SwiftMDVersionWriter")])
])
""")
        for path in ("Plugins/SwiftMDVersionPlugin/plugin.swift", "Sources/SwiftMDVersionWriter/main.swift"):
            target = consumer / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(CLI / path, target)
        write(consumer / "Sources/SwiftMDCLI/main.swift",
              'import SwiftGFM\nprint("SwiftGFM \\(ResolvedSwiftGFM.version) (\\(ResolvedSwiftGFM.revision))", producerValue())\n')
        # Scope the Git URL rewrite and SwiftPM state to this test only.
        env = os.environ.copy()
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_CONFIG_COUNT"] = "1"
        env["GIT_CONFIG_KEY_0"] = "url." + producer.as_uri() + ".insteadOf"
        env["GIT_CONFIG_VALUE_0"] = URL
        env["GIT_TERMINAL_PROMPT"] = "0"
        common = ["--package-path", str(consumer), "--cache-path", str(base / "cache"),
                  "--config-path", str(base / "config"), "--security-path", str(base / "security")]
        for version, value in [("1.1.0", 11), ("1.2.0", 12)]:
            write(producer / "Sources/SwiftGFM/API.swift", f"public func producerValue() -> Int {{ {value} }}\n")
            run(["git", "add", "."], cwd=producer)
            run(["git", "-c", "user.name=Local Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "Synthetic " + version], cwd=producer)
            run(["git", "tag", version], cwd=producer)
            revision = run(["git", "rev-parse", "HEAD"], cwd=producer, capture=True).strip()
            if value == 12:
                run(["swift", "package", *common, "update"], env=env)
            actual = run(["swift", "run", *common, "-j", "2", "SwiftMDCLI"], env=env, capture=True).strip()
            assert actual == f"SwiftGFM {version} ({revision}) {value}", actual
            pins = json.loads((consumer / "Package.resolved").read_text())["pins"]
            assert len(pins) == 1 and pins[0]["state"] == {"version": version, "revision": revision}, pins
            print("Synthetic version, exact commit and executed code agree:", actual)
        # Build the same writer source as an ordinary executable product.
        # SwiftPM owns the binary layout; do not inspect private plugin paths
        # or depend on the internal "-tool" executable naming convention.
        lock = consumer / "Package.resolved"
        before_writer_build = lock.read_bytes()
        build = ["swift", "build", *common, "--configuration", "debug",
                 "--disable-automatic-resolution"]
        run([*build, "-j", "2", "--product", "SwiftMDVersionWriter"], env=env)
        bin_dir = Path(run([*build, "--show-bin-path"], env=env, capture=True).strip())
        assert bin_dir.is_absolute() and bin_dir.is_dir(), bin_dir
        writer = bin_dir / "SwiftMDVersionWriter"
        assert writer.is_file() and os.access(writer, os.X_OK), writer
        assert lock.read_bytes() == before_writer_build, "Writer build changed the selected graph"
        print("Writer product located through SwiftPM:", writer)
        head, output = base / "HEAD", base / "Generated.swift"
        head.write_text(revision + "\n")
        run([str(writer), version, revision, str(head), str(output)])
        assert revision in output.read_text()
        output.unlink()
        for bad in ("0" * 40 + "\n", "ref: refs/heads/main\n", revision + "\nextra"):
            head.write_text(bad)
            result = subprocess.run([str(writer), version, revision, str(head), str(output)],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=base)
            assert result.returncode != 0 and not output.exists(), bad
        print("Writer refuses mismatched, symbolic and malformed HEAD without emitting source.")

if __name__ == "__main__":
    main()
