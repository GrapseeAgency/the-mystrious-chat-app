#!/usr/bin/env python3
"""Fail closed unless an exact, authorized scratch QA commit has been selected."""
import hashlib, json, os, pathlib, subprocess
from xml.etree import ElementTree
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
FINGERPRINT="02b67b3ba636601d393a4a433c94f0fb961181e730ecc96abeaf1531b5c7166a"
PARENT="b128cea152af35fd8a3821d32c3bb9b78033ea6c"
PREVIOUS_PARENT="8fa4f4877be1bf7e53f41c6366b5b6a6e679f765"
PRODUCT_COMMIT="081aba2d218d222d461be7317c8b7aeb7b8d9fae"
SEALED_PRODUCT_PARENT="e3d2777df28427e5e34ab819f10e3e3761d77fbb"
BASELINE="44430a6a32a86829d581af6ac29a437230235325"
SUCCESSOR_PATHS={
    ".github/workflows/anuxeve-optical-responsive-diagnostic.yml",
    "qa/anuxeve-optical-diagnostic/avd.sh",
    "qa/anuxeve-optical-diagnostic/capture.py",
    "qa/anuxeve-optical-diagnostic/prepare.py",
}
BRANCH="refs/heads/qa/android-phone-resize-20261221"
def blob(b):return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(["git","-C",str(ROOT),*a],text=True,env={**os.environ,"GIT_NO_LAZY_FETCH":"1"}).strip()
def accepted():
    assert os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REF")==BRANCH
    assert os.environ.get("GITHUB_REPOSITORY")=="GrapseeAgency/the-mystrious-chat-app"
    assert os.environ.get("GITHUB_EVENT_NAME")=="push"
    assert os.environ.get("ANUXEVE_QA_FINGERPRINT")==FINGERPRINT
    commit=git("rev-parse","HEAD")
    assert commit==os.environ.get("GITHUB_SHA") and git("rev-parse","HEAD^")==PARENT
    assert git("rev-parse","HEAD^^")==PREVIOUS_PARENT
    assert git("rev-parse","HEAD^^^")==PRODUCT_COMMIT
    assert git("rev-parse","HEAD^^^^")==SEALED_PRODUCT_PARENT
    assert git("rev-parse","HEAD^^^^^")==BASELINE
    assert not git("status","--porcelain")
    return commit
def main():
    commit=accepted()
    pins_raw=(D/"pins.json").read_bytes()
    assert sha(pins_raw)=="ef435bb2023ab49a2caa044dc7922faae2def4c0dabcce2a6a4227e094b6aa6c","Diagnostic pin set is not the locally reviewed file."
    manifest=json.loads(pins_raw)
    assert manifest["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE", "Private hold: exact product+QA scope has not been approved."
    assert not manifest["unresolvedScopeGates"]
    assert manifest["candidateFingerprint"]==FINGERPRINT and manifest["candidateParent"]==SEALED_PRODUCT_PARENT
    assert manifest["roomBlob"]=="b953d9b9ef0ecebc8338fa68409b3c83bff354af"
    product=manifest["product_pins"]; assert len(product)==71 and len(manifest["changed_paths"])==46 and len(manifest["qa_files"])==6
    assert set(git("diff","--name-only",PARENT,commit).splitlines())==SUCCESSOR_PATHS
    assert set(git("diff","--name-only",BASELINE,commit).splitlines())==set(manifest["changed_paths"])|set(manifest["qa_files"])
    old_workflow=manifest["oldWorkflowUnchanged"]
    assert blob((ROOT/old_workflow["path"]).read_bytes())==old_workflow["gitBlob"]
    for path,old_blob in manifest["changed_path_preimages"].items():
        try:
            val=git("rev-parse","--verify",f"{BASELINE}:{path}")
        except subprocess.CalledProcessError:
            val=None
        assert val==old_blob,(path,"public source changed before approval")
    for path,record in product.items():
        b=(ROOT/path).read_bytes()
        assert blob(b)==record["gitBlob"] and sha(b)==record["sha256"],path
    for path,digest in manifest["frozen_qa_blobs"].items():assert blob((ROOT/path).read_bytes())==digest,path
    for path,count in manifest["locale_counts"].items():assert len(ElementTree.parse(ROOT/path).getroot())==count,path
    runtime={}
    for entry in manifest["additive_stages"].values():
        path=entry["path"];f=ROOT/path;b=f.read_bytes()
        assert blob(b)==entry["expectedBaseBlob"],path
        s=b.decode()
        for before,after in entry["changes"]:
            assert s.count(before)==1,path
            s=s.replace(before,after)
        if b"observeRoomQueue" in b:assert "observeRoomQueue" in s
        new=s.encode();f.write_bytes(new);runtime[path]=blob(new)
    fixture=ROOT/manifest["fixture_path"]
    assert blob(fixture.read_bytes())==manifest["fixture_before"]
    seed=(ROOT/"qa/android-phone-resize/ReferenceReview.kt").read_bytes()
    assert blob(seed)==manifest["fixture_after"] and b"QA draft keep this unsent" in seed
    fixture.write_bytes(seed)
    assert set(git("diff","--name-only").splitlines())==set(runtime)|{manifest["fixture_path"]}
    receipt={"candidateCommit":commit,"candidateFingerprint":FINGERPRINT,"roomBlob":manifest["roomBlob"],
             "productPins":product,"fixtureBlob":blob(seed),"runtimeDependencyPins":runtime}
    receipt["runtimeSourceFingerprint"]=sha(json.dumps(receipt,sort_keys=True).encode())
    (pathlib.Path(os.environ["RUNNER_TEMP"])/"anuxeve-diag-source.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print("Verified exact responsive-only source, one synthetic fixture, same pinned dependencies and no added products.")
if __name__=="__main__": main()
