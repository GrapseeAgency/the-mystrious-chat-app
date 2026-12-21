#!/usr/bin/env python3
"""Materialize exact, test-only data edits on the authorized branch's disposable runner."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
from xml.etree import ElementTree

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
BASE = "8286054d3e28b8b32137cc1da358524f480cf8e2"
BRANCH = "refs/heads/qa/android-phone-resize-20261221"
def sha_file(data):
    return hashlib.sha1((f"blob {len(data)}\0").encode()+data).hexdigest()
def git(*argv):
    return subprocess.check_output(["git","-C",str(ROOT),*argv], text=True).strip()
manifest=json.loads((D/"manifest.json").read_text())
assert os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REF")==BRANCH
FIRST_QA_COMMIT="2400745d65f14cd696f34194fe2634dd9c842b0d"
assert os.environ["GITHUB_SHA"]==git("rev-parse","HEAD")
assert git("rev-parse",FIRST_QA_COMMIT+"^")==BASE
assert subprocess.run(["git","-C",str(ROOT),"merge-base","--is-ancestor",FIRST_QA_COMMIT,"HEAD"]).returncode==0
assert set(git("diff","--name-only",FIRST_QA_COMMIT,"HEAD").splitlines()) == {
    ".github/workflows/android-phone-resize-evidence.yml",
    "qa/android-phone-resize/prepare.py",
    "qa/android-phone-resize/capture.py",
    "qa/android-phone-resize/manifest.json",
    "qa/android-phone-resize/ReferenceReview.kt",
}, "Unexpected change relative to the verified screenshot candidate."
assert not git("status","--porcelain")
for path, expected in manifest["product_pins"].items():
    assert sha_file((ROOT/path).read_bytes())==expected, f"Exact product pin mismatch: {path}"
for path,count in manifest["locale_counts"].items():
    assert len(ElementTree.parse(ROOT/path).getroot())==count, path
for e in manifest["additive_stages"].values():
    f=ROOT/e["path"]; original=f.read_bytes()
    assert sha_file(original)==e["expectedBaseBlob"], f"Unexpected dependency baseline: {e['path']}"
    edited=original.decode()
    for before,after in e["changes"]:
        assert edited.count(before)==1, f"Non-unique dependency anchor: {e['path']}"
        edited=edited.replace(before,after)
    if b"observeRoomQueue" in original:
        assert "observeRoomQueue" in edited, "Room queue contract removed"
    f.write_text(edited)
    manifest.setdefault("runtime_dependency_pins",{})[e["path"]]=sha_file(f.read_bytes())
fixture=ROOT/manifest["fixture_path"]
assert sha_file(fixture.read_bytes())==manifest["fixture_before"]
fixture_bytes=(D/"ReferenceReview.kt").read_bytes()
assert sha_file(fixture_bytes)==manifest["fixture_after"]
fixture.write_bytes(fixture_bytes)
staged_paths=set(manifest["runtime_dependency_pins"])|{manifest["fixture_path"]}
actual=set(git("diff","--name-only").splitlines())
assert actual==staged_paths, "Extra modified paths on the runner."
runtime={k:manifest[k] for k in ("product_pins","runtime_dependency_pins","fixture_path","fixture_after")}
runtime["candidateCommit"]=os.environ["GITHUB_SHA"];runtime["candidateBase"]=BASE
runtime["runtimeSourceFingerprint"]=hashlib.sha256(json.dumps(runtime,sort_keys=True).encode()).hexdigest()
out=Path(os.environ["RUNNER_TEMP"])/"android-phone-source.json"
out.write_text(json.dumps(runtime,indent=2)+"\n")
print("Exact candidate and synthetic-only fixture verified; authorized branch worktree ready for one debug build.")
