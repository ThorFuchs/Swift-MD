#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Qualify a generated mirror without modifying the candidate payload."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import zipfile

def run(*args, capture=False):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE if capture else None).stdout

def inventory(root):
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise ValueError(f"Unexpected candidate path: {p}")
        if p.is_file():
            result[p.relative_to(root).as_posix()] = {
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "mode": "100755" if p.stat().st_mode & stat.S_IXUSR else "100644",
            }
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root, source, output = (p.resolve() for p in (args.candidate, args.source, args.output))
    origin = json.loads((root / "MIRROR-ORIGIN.json").read_text())
    expected = origin["verified_public_tags"]
    assert set(expected) == {"swift-md", "swift-gfm", "swift-highlight", "swift-html"}
    assert origin["source_commit"] == expected["swift-md"]["revision"]
    assert origin["final_main_qualification"]["source_commit"] == origin["source_commit"]
    before = inventory(root)
    with tempfile.TemporaryDirectory(prefix="swiftmd-mirror-root-") as directory:
        work = Path(directory) / "mirror"
        shutil.copytree(root, work)
        common = ("--package-path", str(work))
        run("swift", "package", *common, "resolve")
        lock = work / "Package.resolved"
        saved = lock.read_bytes()
        raw = json.loads(saved)["pins"]
        pins = {p["identity"]: p for p in raw}
        assert len(raw) == len(pins) and set(pins) == set(expected)
        for name, tag in expected.items():
            pin = pins[name]
            assert pin["kind"] == "remoteSourceControl"
            assert pin["location"].rstrip("/").removesuffix(".git").lower() == tag["url"].rstrip("/").removesuffix(".git").lower()
            assert pin["state"] == {k: tag[k] for k in ("version", "revision")}
        run("swift", "test", *common, "--disable-automatic-resolution", "-j", "4")
        run("swift", "build", *common, "--disable-automatic-resolution", "-j", "4", "--product", "swift-md")
        directory = Path(run("swift", "build", *common, "--show-bin-path", capture=True).strip())
        actual = run(str(directory / "swift-md"), "--version", capture=True).strip()
        gfm = expected["swift-gfm"]
        assert f"SwiftGFM {gfm['version']} ({gfm['revision']})" in actual, actual
        assert lock.read_bytes() == saved, "Mirror test/build changed actual resolution"
        (output / "mirror-Package.resolved").write_bytes(saved)
        (output / "cli-version.txt").write_text(actual + "\n")
        print(actual)
    assert inventory(root) == before, "Candidate bytes changed during qualification"
    (output / "candidate-inventory.json").write_text(json.dumps(before, sort_keys=True, indent=2) + "\n")
    # Stored ZIP avoids platform compression differences. Explicit mode and time
    # permit exact byte comparison of independently generated candidates.
    with zipfile.ZipFile(output / "Swift-MD-Adapters-1.5.0-candidate.zip", "w", compression=zipfile.ZIP_STORED) as archive:
        for name, entry in before.items():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = int(entry["mode"], 8) << 16
            archive.writestr(info, (root / name).read_bytes())
    print("Mirror root graph, tests, CLI identity and candidate conservation PASS")

if __name__ == "__main__":
    main()
