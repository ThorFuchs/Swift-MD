#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify actual SwiftPM released graph, exact producer custody and cross-scope joins."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

GFM = ("1.2.0", "56b02dc07cc07f143e4886c38ff521a2299e5dfd")
HTML = ("0.1.1", "54eb43255083dcfcb9beca6c519c56389e7baaa5")
HIGHLIGHT = ("1.1.0", "50b0dcf73cb8c27d0d402f52efa1e294cc3d50ee")
PINS = {
    "swift-gfm": ("https://github.com/ThorFuchs/Swift-GFM.git", "1.1.0"),
    "swift-highlight": ("https://github.com/ThorFuchs/Swift-Highlight.git", "1.0.1"),
    "swift-html": ("https://github.com/ThorFuchs/Swift-HTML.git", "0.1.1"),
    "swift-crypto": ("https://github.com/apple/swift-crypto.git", "4.2.0"),
    "swift-asn1": ("https://github.com/apple/swift-asn1.git", "1.0.0"),
}
EXPECTED = {
    "core": {"swift-gfm"},
    "typst": {"swift-gfm"},
    "blocks": {"swift-gfm", "swift-highlight", "swift-html"},
    "docx": {"swift-gfm"},
    "epub": {"swift-gfm", "swift-crypto", "swift-asn1"},
    "odt": {"swift-gfm"},
    "cli": {"swift-gfm", "swift-highlight", "swift-html"},
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=120).strip()

def version(value):
    require(isinstance(value, str) and re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", value),
            f"Not stable SemVer: {value!r}")
    return tuple(map(int, value.split(".")))

def canonical(url):
    return url.rstrip("/").removesuffix(".git").lower()

def public_tag(url, value):
    refs = ["refs/tags/" + value, "refs/tags/v" + value]
    raw = git("ls-remote", "--tags", url, *[x for r in refs for x in (r, r+"^{}")])
    tags = dict(line.split("\t")[::-1] for line in raw.splitlines() if line)
    return {tags.get(ref+"^{}", tags[ref]) for ref in refs if ref in tags}

def capture(package, scope, output):
    lock = package/"Package.resolved"
    entries = json.loads(lock.read_text())["pins"]
    pins = {}
    for entry in entries:
        name = entry["identity"]
        require(name in PINS and name not in pins, f"Unknown/duplicate pin {name}")
        url, lower = PINS[name]
        state = entry["state"]
        require(entry["kind"] == "remoteSourceControl" and canonical(entry["location"]) == canonical(url),
                f"Wrong source {name}")
        require(set(state) == {"version", "revision"}, f"Non-version dependency {name}")
        value, rev = state["version"], state["revision"]
        v, floor = version(value), version(lower)
        upper = (floor[0]+1,0,0) if floor[0] else (0,floor[1]+1,0)
        require(floor <= v < upper, f"Outside compatible range: {name} {value}")
        require(re.fullmatch(r"[a-f0-9]{40}", rev), f"Invalid commit {name}")
        if name in {"swift-gfm","swift-html","swift-highlight"}:
            admitted = {"swift-gfm":GFM,"swift-html":HTML,"swift-highlight":HIGHLIGHT}[name]
            require((value,rev) == admitted, f"Different producer; review required: {name} {state}")
        require(public_tag(url,value) == {rev}, f"Tag/receipt mismatch: {name}")
        matches = [p for p in (package/".build/checkouts").iterdir()
                   if p.is_dir() and p.name.lower() == name]
        require(len(matches) == 1, f"Missing/duplicate checkout {name}")
        require(git("-C",str(matches[0]),"rev-parse","HEAD") == rev, f"Checkout/receipt mismatch {name}")
        require(not git("-C",str(matches[0]),"status","--porcelain","--untracked-files=all"),
                f"Dirty dependency checkout {name}")
        pins[name] = state
    require(set(pins) == EXPECTED[scope], f"Unexpected {scope} closure: {set(pins)}")
    output.mkdir(parents=True,exist_ok=True)
    (output/(scope+".Package.resolved")).write_bytes(lock.read_bytes())
    (output/(scope+".json")).write_text(json.dumps(pins,sort_keys=True,indent=2)+"\n")
    print(scope,json.dumps(pins,sort_keys=True))

def join(dirs):
    joined = {}
    for directory in dirs:
        for scope in EXPECTED:
            pins = json.loads((directory/(scope+".json")).read_text())
            require(set(pins) == EXPECTED[scope], f"Missing receipt closure {scope}")
            lock = json.loads((directory/(scope+".Package.resolved")).read_text())["pins"]
            require({p["identity"]:p["state"] for p in lock} == pins and len(lock)==len(pins),
                    f"Receipt/lock mismatch {scope}")
            for name,state in pins.items():
                require(name not in joined or joined[name] == state, f"Cross-scope/platform drift: {name}")
                joined[name] = state
    print(json.dumps(joined,sort_keys=True,indent=2))
    print("All requested actual resolver closures agree.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    cap=sub.add_parser("capture")
    cap.add_argument("package",type=Path)
    cap.add_argument("scope",choices=EXPECTED)
    cap.add_argument("output",type=Path)
    j=sub.add_parser("join")
    j.add_argument("directories",type=Path,nargs="+")
    a=p.parse_args()
    try:
        if a.action=="capture":
            capture(a.package,a.scope,a.output)
        else:
            join(a.directories)
    except (ValueError,KeyError,OSError,subprocess.SubprocessError) as e:
        sys.exit("HOLD: "+str(e))
