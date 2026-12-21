#!/usr/bin/env python3
"""Accept individually verified files only. Write a clean artifact directory, never an APK or log."""
import hashlib, json, os, pathlib, re, sys
from capture import PROFILES, PROFILE_SPECS, ROUTES, FINGERPRINT, import_pinned, ROOT, PINSET

def validate(profile,receipt,source,apk_hash,read_bytes,png_size):
    dims,base,dpi,font=PROFILES[profile]
    assert receipt["profile"]==profile and receipt["candidateFingerprint"]==FINGERPRINT
    assert receipt["candidateCommit"]==source["candidateCommit"] and receipt["roomBlob"]==source["roomBlob"]
    assert receipt["runtimeSourceFingerprint"]==source["runtimeSourceFingerprint"]
    assert receipt["apkSha256"]==apk_hash and re.fullmatch("[a-f0-9]{64}",apk_hash)
    assert receipt["freshAvd"] is True and receipt["device"]=="Generic Android 14 AOSP emulator; not a physical Galaxy"
    assert "latin" in receipt["imeId"].lower()
    s=receipt["settings"]
    assert tuple(s["dimensionsPx"])==dims and s["physicalDensityDpi"]==base and s["activeDensityDpi"]==dpi and s["fontScale"]==font
    assert s["logicalDpApprox"]==[dims[0]*160/dpi,dims[1]*160/dpi]
    assert s["axis"]==PROFILE_SPECS[profile]["axis"]
    assert float(s["systemFontScale"])==font
    assert re.findall(r"Physical density:\s*(\d+)",s["systemWmDensity"])==[str(base)]
    assert re.findall(r"Override density:\s*(\d+)",s["systemWmDensity"])==([] if base==dpi else [str(dpi)])
    frames=receipt["frames"];names=tuple(f["route"] for f in frames)
    assert 1<=len(names)<=len(ROUTES[profile]) and names==ROUTES[profile][:len(names)]
    assert receipt["completeForProfile"]==(names==ROUTES[profile])
    safe={}
    for f in frames:
        name=f"{profile}-{f['route']}.png";assert f["name"]==name and tuple(f["pixels"])==dims
        raw=read_bytes(name)
        assert len(raw)==f["bytes"] and hashlib.sha256(raw).hexdigest()==f["sha256"] and png_size(raw)==dims
        assert len(raw)>=max(24_000,dims[0]*dims[1]//110)
        expected_ime=f["route"]=="chat-open";ime=f["ime"]
        assert ime["nativeInputShown"] is expected_ime and bool(ime["visibleImeFramesPx"]) is expected_ime
        if f["route"].startswith("chat-"):
            box=f["composerBoundsPx"]
            assert f["routeProof"]=="Verified room identity and original unsent synthetic draft"
            assert 0<=box[0]<box[2]<=dims[0] and 0<=box[1]<box[3]<=dims[1]
            if expected_ime:assert any(box[3]<=frame[1] for frame in ime["visibleImeFramesPx"])
        elif f["route"]=="settings":
            assert f["routeProof"]=="Native Settings root via the Profile destination"
        elif f["route"]=="updates":
            assert f["routeProof"]=="Native Updates with signed synthetic post" and f["fixtureHasVisiblePost"] is True
        safe[name]=raw
    return safe
def main():
    profile=sys.argv[1];assert profile in PROFILES
    assert PINSET["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE"
    tmp=pathlib.Path(os.environ["RUNNER_TEMP"]);d=tmp/f"anuxeve-diag-{profile}"
    f=d/"receipt.json"
    if not f.is_file():
        print(f"{profile}: no original reached its complete verifier.")
        return
    guard=import_pinned("verified_png_gate",ROOT/"qa/android-phone-resize/capture.py","6be022d70c192fe175fb6f8b45084d2ecc4e8b5b")
    source=json.loads((tmp/"anuxeve-diag-source.json").read_text())
    assert source["candidateCommit"]==os.environ["GITHUB_SHA"] and source["candidateFingerprint"]==FINGERPRINT
    receipt=json.loads(f.read_text())
    safe=validate(profile,receipt,source,os.environ["PHONE_QA_APK_SHA256"],lambda n:(d/n).read_bytes(),guard.png_size)
    dest=tmp/f"anuxeve-archive-{profile}";dest.mkdir(exist_ok=False)
    for name,raw in safe.items():(dest/name).write_bytes(raw)
    (dest/"receipt.json").write_bytes(f.read_bytes())
    assert {x.name for x in dest.iterdir()}==set(safe)|{"receipt.json"}
    kind="complete" if receipt["completeForProfile"] else "partial"
    with open(os.environ["GITHUB_OUTPUT"],"a") as out:print(f"kind={kind}\ncount={len(safe)}",file=out)
    print(f"{profile}: {len(safe)} exact original PNG(s), {kind}.")
if __name__=="__main__":main()
