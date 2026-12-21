#!/usr/bin/env python3
"""Copy only verified original screenshot bytes and their route/candidate receipt."""
import hashlib, json, os, pathlib, re, sys
from capture import DIMENSIONS, DPI, PROFILE, ROUTES, ROUTE_WITNESS, FINGERPRINT, PINSET, ROOT, GUARD_SCRIPT, import_pinned

CAPTURE_POLICY = "exact QA native window confirmed unprotected before and after screencap"

def validate(group, receipt, source, apk_hash, read_bytes, png_size):
    assert receipt["group"]==group and receipt["profile"]==PROFILE
    assert receipt["candidateFingerprint"]==FINGERPRINT
    assert receipt["candidateCommit"]==source["candidateCommit"] and receipt["roomBlob"]==source["roomBlob"]
    assert receipt["runtimeSourceFingerprint"]==source["runtimeSourceFingerprint"]
    assert re.fullmatch("[a-f0-9]{64}",apk_hash) and receipt["apkSha256"]==apk_hash
    assert receipt["freshAvd"] is True and receipt["device"]=="Generic Android 14 AOSP emulator; not a physical Galaxy"
    s=receipt["settings"]
    assert tuple(s["dimensionsPx"])==DIMENSIONS and s["physicalDensityDpi"]==s["activeDensityDpi"]==DPI
    assert float(s["systemFontScale"])==1.0 and s["logicalDpApprox"]==[px*160/DPI for px in DIMENSIONS]
    items=receipt["frames"]; names=[f["route"] for f in items]
    assert names and len(names)==len(set(names)) and set(names)<=set(ROUTES[group])
    safe={}
    for f in items:
        route=f["route"]
        name="anuxeve-aosp-"+route+".png"
        assert f["name"]==name and tuple(f["pixels"])==DIMENSIONS and f["witness"] in ROUTE_WITNESS[route]
        assert f["capturePolicy"]==CAPTURE_POLICY
        raw=read_bytes(name)
        assert len(raw)==f["bytes"] and hashlib.sha256(raw).hexdigest()==f["sha256"] and png_size(raw)==DIMENSIONS
        assert len(raw)>=max(24_000,DIMENSIONS[0]*DIMENSIONS[1]//110)
        if route=="group-chat-keyboard":
            k=f["nativeIme"];b=f["composerBoundsPx"]
            assert k["nativeInputShown"] is True and 0<=b[0]<b[2]<=DIMENSIONS[0] and 0<=b[1]<b[3]<=DIMENSIONS[1]
            assert any(b[3]<=frame[1] for frame in k["visibleImeFramesPx"])
        safe[name]=raw
    return safe

def main():
    group=sys.argv[1];assert group in ROUTES
    assert PINSET["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE"
    tmp=pathlib.Path(os.environ["RUNNER_TEMP"]);out=tmp/f"anuxeve-diag-{group}"
    f=out/"receipt.json"
    if not f.is_file():
        print(f"{group}: no original passed the native window and route guard.")
        return
    guard=import_pinned("verified_png_gate",GUARD_SCRIPT)
    source=json.loads((tmp/"anuxeve-diag-source.json").read_text())
    assert source["candidateCommit"]==os.environ["GITHUB_SHA"] and source["candidateFingerprint"]==FINGERPRINT
    receipt=json.loads(f.read_text())
    safe=validate(group,receipt,source,os.environ["PHONE_QA_APK_SHA256"],lambda n:(out/n).read_bytes(),guard.png_size)
    dest=tmp/f"anuxeve-archive-{group}";dest.mkdir(exist_ok=False)
    for name,raw in safe.items():(dest/name).write_bytes(raw)
    (dest/"receipt.json").write_bytes(f.read_bytes())
    assert {x.name for x in dest.iterdir()}==set(safe)|{"receipt.json"}
    with open(os.environ["GITHUB_OUTPUT"],"a") as gh:
        print(f"count={len(safe)}\nhas_inbox={'yes' if 'anuxeve-aosp-inbox.png' in safe else 'no'}",file=gh)
    print(f"{group}: {len(safe)} verified original PNG(s); no completeness requirement.")
if __name__=="__main__":main()
