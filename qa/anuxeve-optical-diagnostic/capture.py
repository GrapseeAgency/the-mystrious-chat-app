#!/usr/bin/env python3
"""Diagnostic capture only; use exact sealed native app and original screencap bytes."""
from datetime import datetime, timezone
import hashlib, importlib.util, json, os, pathlib, re, sys, time
from prepare import BRANCH, FINGERPRINT, blob
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
PKG="app.pulse.chat.demo.debug"
ROOM="Open group Field Notes Crew"
POSTS=("The last light found the valley before we did.", "Two frames from the walk to the studio.", "A quieter corner of the studio today.")
# The files stay dormant until the complete exact pins are approved.
PINSET=json.loads((D/"pins.json").read_text())
PROFILE_SPECS=PINSET["profiles"]
PROFILES={name:((p["width"],p["height"]),p["base"],p["dpi"],p["font"]) for name,p in PROFILE_SPECS.items()}
ROUTES={name:("chat-closed","chat-open","settings","updates") for name in PROFILES}
def import_pinned(tag,path,digest):
    assert blob(path.read_bytes())==digest,path.name
    spec=importlib.util.spec_from_file_location(tag,path);mod=importlib.util.module_from_spec(spec)
    sys.modules[tag]=mod;spec.loader.exec_module(mod);return mod
def utc():return datetime.now(timezone.utc).isoformat()
def config(guard,profile):
    dims,base,dpi,font=PROFILES[profile]
    sizes=guard.adb("shell","wm","size")
    scale=guard.adb("shell","wm","density")
    raw_font=guard.adb("shell","settings","get","system","font_scale").strip()
    assert re.findall(r"Physical size:\s*(\d+)x(\d+)",sizes)==[(str(dims[0]),str(dims[1]))]
    assert "Override size" not in sizes
    assert re.findall(r"Physical density:\s*(\d+)",scale)==[str(base)]
    assert re.findall(r"Override density:\s*(\d+)",scale)==([] if base==dpi else [str(dpi)])
    assert float(raw_font)==font
    return {"dimensionsPx":dims,"physicalDensityDpi":base,"activeDensityDpi":dpi,"fontScale":font,
             "logicalDpApprox":[dims[0]*160/dpi,dims[1]*160/dpi],
            "systemWmDensity":scale.strip(),"systemFontScale":raw_font,
            "axis":PROFILE_SPECS[profile]["axis"]}
def main():
    profile,source_file,out_path=sys.argv[1:];assert profile in PROFILES
    assert PINSET["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE"
    assert os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REF")==BRANCH
    assert os.environ.get("GITHUB_REPOSITORY")=="GrapseeAgency/the-mystrious-chat-app"
    manifest=json.loads(pathlib.Path(source_file).read_text())
    assert manifest["candidateCommit"]==os.environ["GITHUB_SHA"] and manifest["candidateFingerprint"]==FINGERPRINT
    guard=import_pinned("verified_capture_gate",ROOT/"qa/android-phone-resize/capture.py","6be022d70c192fe175fb6f8b45084d2ecc4e8b5b")
    q=import_pinned("reference_review",ROOT/"apps/android/ci/reference_review.py","a2a899ea155a4c8c42d2c63aaf0293dfe1c57077")
    assert guard.PKG==q.PKG==PKG
    assert guard.adb("get-serialno").strip()==f"emulator-{PROFILE_SPECS[profile]['port']}"
    assert guard.adb("shell","getprop","ro.kernel.qemu").strip()=="1"
    model=guard.adb("shell","getprop","ro.product.model").strip()
    android=guard.adb("shell","getprop","ro.build.version.release").strip()
    ime_id=guard.adb("shell","settings","get","secure","default_input_method").strip()
    assert android=="14" and "latin" in ime_id.lower()
    start_config=config(guard,profile); pixels=tuple(PROFILES[profile][0])
    out=pathlib.Path(out_path);out.mkdir(exist_ok=False)
    apk_hash=os.environ["PHONE_QA_APK_SHA256"];assert re.fullmatch(r"[a-f0-9]{64}",apk_hash)
    proof={"candidateCommit":manifest["candidateCommit"],"candidateFingerprint":FINGERPRINT,
        "runtimeSourceFingerprint":manifest["runtimeSourceFingerprint"],"roomBlob":manifest["roomBlob"],"apkSha256":apk_hash,
        "device":"Generic Android 14 AOSP emulator; not a physical Galaxy","model":model,
        "imeId":ime_id,"profile":profile,"settings":start_config,"freshAvd":True,
         "scope":"Only four unprotected synthetic native originals; not all-route, native Galaxy, or TalkBack proof. Semantic title is not proof of painted title width.",
        "frames":[],"completeForProfile":False}
    def record(tag, verify_route, keyboard):
        assert tag not in [f["route"] for f in proof["frames"]] and tag in ROUTES[profile]
        print(f"{profile}:{tag}: checking route, native IME and unprotected window before capturing.",flush=True)
        before=guard.wait_ime(keyboard,tries=12)
        route=verify_route()
        guard.assert_window()
        assert config(guard,profile)==start_config
        png=guard.adb("exec-out","screencap","-p",raw=True)
        assert len(png)>=max(24_000,pixels[0]*pixels[1]//110) and guard.png_size(png)==pixels
        tail=verify_route()
        assert tail["routeProof"]==route["routeProof"]
        guard.assert_window()
        after=guard.wait_ime(keyboard,tries=12)
        assert before==after and config(guard,profile)==start_config
        if keyboard:
            for checked,sample in ((route,before),(tail,after)):
                assert any(checked["composerBoundsPx"][3]<=f[1] for f in sample["visibleImeFramesPx"])
        name=f"{profile}-{tag}.png"
        data={"route":tag,"name":name,"sha256":hashlib.sha256(png).hexdigest(),"bytes":len(png),
              "pixels":pixels,"ime":after,"capturedAtUtc":utc(),**route}
        (out/name).write_bytes(png)
        proof["frames"].append(data)
        proof["completeForProfile"]=tuple(f["route"] for f in proof["frames"])==ROUTES[profile]
        tmp=out/"receipt.tmp";tmp.write_text(json.dumps(proof,indent=2)+"\n");tmp.replace(out/"receipt.json")
        print(f"{profile}:{tag} independently verified.",flush=True)
    def room_route(shown):
        bounds,node=guard.scope(q)
        if shown and node.get("focused")!="true":raise RuntimeError("Room composer is not the focused IME owner.")
        return {"routeProof":"Verified room identity and original unsent synthetic draft","composerBoundsPx":bounds}
    def settings_route():
        q.require("Settings","Close settings","Personal",timeout=21)
        return {"routeProof":"Native Settings root via the Profile destination"}
    def feed_view():
        root=q.screen(timeout=12)
        assert q.find(root,"Updates") is not None or q.find(root,"Write an update") is not None,"Exact Updates destination not present."
        found=next((label for label in POSTS if q.find(root,label)),None)
        if not found:raise RuntimeError("No signed synthetic post visible in native feed.")
        return {"routeProof":"Native Updates with signed synthetic post","fixtureHasVisiblePost":True}
    print(f"{profile}: one fresh offline enrollment.",flush=True)
    q.launch_native()
    q.startup("Enter demo as Anuxeve Demo",timeout=70);q.tap("Enter demo as Anuxeve Demo")
    print(f"{profile}: one demo entry requested; waiting for the exact fixture Inbox.",flush=True)
    time.sleep(10)
    q.startup(ROOM,timeout=120)
    q.tap(ROOM)
    record("chat-closed",lambda:room_route(False),False)
    bounds,_=guard.scope(q)
    guard.adb("shell","input","tap",str((bounds[0]+bounds[2])//2),str((bounds[1]+bounds[3])//2))
    record("chat-open",lambda:room_route(True),True)
    q.back();guard.wait_ime(False,tries=12);q.tap("Back to chats")
    q.tap("Profile");q.tap("Settings")
    record("settings",settings_route,False)
    q.tap("Close settings");q.tap("Updates")
    q.require("For You","Feed preferences",timeout=35)
    try:feed_view()
    except RuntimeError:
        # The feed header/inline writer can fill a very short viewport. One
        # native swipe only, still before capture and never into a subpage.
        w,h=pixels
        guard.adb("shell","input","swipe",str(w//2),str(h*68//100),str(w//2),str(h*35//100),"350")
        time.sleep(.7);feed_view()
    record("updates",feed_view,False)
if __name__=="__main__":main()
