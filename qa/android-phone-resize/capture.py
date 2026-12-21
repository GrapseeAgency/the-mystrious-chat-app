#!/usr/bin/env python3
"""Capture untouched full-screen PNGs of the native Room on a disposable emulator only."""
import argparse, hashlib, importlib.util, json, os, pathlib, re, struct, subprocess, sys, time, zlib
from datetime import datetime, timezone

PKG="app.pulse.chat.demo.debug"
ROOM="Field Notes Crew"
DRAFT="QA draft keep this unsent"
PNG_HEADER=b"\x89PNG\r\n\x1a\n"
CASES={"compact":(960,1830,480),"large":(1320,2820,480)}
EXACT_PACKAGE=PKG
COMPOSER_LABEL="Message"

def png_size(data):
    if not data.startswith(PNG_HEADER):
        raise ValueError("Not an authentic PNG.")
    width=height=None
    chunk_index=0
    pos=8
    idat=False
    while pos+12<=len(data):
        length=struct.unpack(">I",data[pos:pos+4])[0]
        name=data[pos+4:pos+8]
        end=pos+8+length
        if end+4>len(data):raise ValueError("Truncated PNG chunk.")
        payload=data[pos+8:end]
        crc=struct.unpack(">I",data[end:end+4])[0]
        if crc != zlib.crc32(name+payload):raise ValueError("PNG CRC failure.")
        if chunk_index==0:
            if name!=b"IHDR" or length!=13:raise ValueError("Bad IHDR.")
            width,height=struct.unpack(">II",payload[:8])
            if width==0 or height==0:raise ValueError("Empty image dimensions.")
        if name==b"IDAT":idat=True
        if name==b"IEND":
            if not idat or length!=0 or end+4!=len(data):raise ValueError("Not an untouched complete screenshot.")
            return width,height
        pos=end+4;chunk_index+=1
    raise ValueError("No IEND.")

def parse_ime_signal(raw):
    # Android 14 InputMethodManagerService's input-shown flag, not just a show request.
    hits=re.findall(r"(?<![A-Za-z])mInputShown=(true|false)\b",raw)
    if len(set(hits))!=1:
        return None
    return hits[0]=="true"

def parse_ime_frames(raw):
    frames=[]
    for line in raw.splitlines():
        if not re.search(r"\btype=ime\b",line,re.I) or not re.search(r"\b(?:m)?visible=true\b",line,re.I):
            continue
        coords=re.search(r"(?:\bframe|\bmFrame)=\[(-?\d+),\s*(-?\d+)\]\[(-?\d+),\s*(-?\d+)\]",line)
        if coords:
            area=tuple(map(int,coords.groups()))
            if area[2]-area[0]>0 and area[3]-area[1]>0:frames.append(area)
    return frames

def adb(*args,raw=False):
    data=subprocess.check_output(["adb",*args],timeout=45)
    return data if raw else data.decode("utf-8","replace")

def wait_ime(shown, tries=24):
    """Two independent native signals. Require two consecutive stable frames."""
    stable=0
    for _ in range(tries):
        raw=adb("shell","dumpsys","input_method")
        status=parse_ime_signal(raw)
        frames=parse_ime_frames(adb("shell","dumpsys","window","displays"))
        # WindowManager does not always print the structured IME source in this sub-dump.
        if shown and not frames:
            frames=parse_ime_frames(adb("shell","dumpsys","window"))
        if status is shown and bool(frames)==shown:
            stable+=1
            if stable==2:return {"nativeInputShown":shown,"visibleImeFramesPx":frames}
        else:
            stable=0
        time.sleep(.35)
    raise RuntimeError(f"Real AOSP IME never verified as {'open' if shown else 'closed'}; no screenshot claimed.")

def box(node):
    coords=list(map(int,re.findall(r"-?\d+",node.get("bounds",""))))
    if len(coords)!=4 or coords[2]<=coords[0] or coords[3]<=coords[1]:
        raise RuntimeError("Composer has no visible bounds.")
    return coords

def composer(q,tree):
    relevant=[]
    for node in tree.iter("node"):
        if node.get("package")==EXACT_PACKAGE and node.get("class")=="android.widget.EditText" and node.get("enabled")=="true":
            relevant.append(node)
    if len(relevant)==1:
        return relevant[0]
    for node in relevant:
        if COMPOSER_LABEL in q.labels(node):
            return node
    raise RuntimeError("Actual editable native room composer was not identified.")

def scope(q):
    for _ in range(9):
        tree=q.require("Open group information for Field Notes Crew","Back to chats","Open message tools")
        # Only this seed room. Never enter Contact/Shared Media or capture an extra app.
        assert not any(q.find(tree,x) is not None for x in ("Media visibility","Notification settings","Allow notifications"))
        n=composer(q,tree)
        b=box(n)
        if DRAFT in (n.get("text","")+" "+n.get("content-desc","")):
            return b,n
        # Some native accessibility versions expose editable text as a contained child
        # rather than duplicating it on the merged EditText. Require matching geometry.
        for child in tree.iter("node"):
            if child.get("package")!=PKG or DRAFT not in (child.get("text","")+" "+child.get("content-desc","")):
                continue
            c=box(child)
            if b[0]<=c[0]<c[2]<=b[2] and b[1]<=c[1]<c[3]<=b[3]:
                return b,n
        time.sleep(.4)
    raise RuntimeError("Actual native composer did not expose the verified, unsent local synthetic draft.")

APP_COMPONENT=PKG+"/app.pulse.android.MainActivity"

def is_qa_component(value):
    return re.search(r"(?<![\w.])"+re.escape(APP_COMPONENT)+r"(?=[\s}:]|$)",value) is not None

def verify_focused_unprotected(displays, windows, activities):
    # Android 14 reports current window/app focus in each DisplayContent dump,
    # not in the separate WindowManagerService window list.
    focus_lines=re.findall(r"(?m)^[ \t]*mCurrentFocus=[ \t]*(Window\{[^}\r\n]+\})[ \t]*$",displays)
    app_windows=[line for line in focus_lines if is_qa_component(line) and " EXITING}" not in line]
    if len(app_windows)!=1:
        raise RuntimeError(f"Offline QA window is not unambiguously focused on a display ({len(focus_lines)} focus record(s)).")
    focused=app_windows[0]
    resumed=re.findall(r"(?m)^[ \t]*(?:topResumedActivity|mResumedActivity)=[ \t]*(ActivityRecord\{[^}\r\n]+\})",activities)
    if not any(is_qa_component(record) for record in resumed):
        raise RuntimeError(f"Exact QA Activity was not resumed ({len(resumed)} native resume record(s)).")
    sections=re.split(r"(?m)^[ \t]*Window #\d+[ \t]+",windows)[1:]
    blocks=[section for section in sections if section.startswith(focused+":")]
    if len(blocks)!=1:
        raise RuntimeError("Focused QA window could not be corroborated in the detailed WindowState list.")
    # Validate every QA Activity window in this snapshot, even inactive children.
    # Missing attrs fail closed; Android still enforces secure surfaces itself.
    app_blocks=[section for section in sections if is_qa_component(section.splitlines()[0])]
    assert blocks[0] in app_blocks
    for section in app_blocks:
        attrs=re.search(r"(?ms)^[ \t]*mAttrs=\{(.*?)\r?\n(?=[ \t]*Requested w=)",section)
        flags=re.search(r"(?m)^[ \t]*fl=([^\r\n}]*)",attrs.group(1)) if attrs else None
        if flags is None:
            raise RuntimeError("Window flags missing; cannot establish capture is permitted.")
        value=flags.group(1).strip()
        if re.search(r"\b(?:FLAG_)?SECURE\b",value) or re.fullmatch(r"0x[0-9a-fA-F]+",value) and int(value,16)&0x2000:
            raise RuntimeError("Protected app window; do not take screenshots.")

def assert_window():
    verify_focused_unprotected(adb("shell","dumpsys","window","displays"),
                               adb("shell","dumpsys","window","-a","windows"),
                               adb("shell","dumpsys","activity","activities"))

def snap(q,out,tag,expected,shown):
    ime_before=wait_ime(shown)
    bounds,n=scope(q)
    if shown and n.get("focused")!="true":
        raise RuntimeError("IME belongs to another input or field not focused.")
    if shown and not any(bounds[3]<=frame[1] for frame in ime_before["visibleImeFramesPx"]):
        raise RuntimeError("Actual room composer is clipped by the shown keyboard.")
    assert_window()
    png=adb("exec-out","screencap","-p",raw=True)
    if len(png) < max(24_000,expected[0]*expected[1]//110):
        raise RuntimeError("Frame is consistent with blank/protected capture; do not publish it.")
    if png_size(png)!=expected:
        raise RuntimeError(f"Full screen dimensions {png_size(png)} do not match {expected}.")
    # The keyboard/foreground must stay correct after the original frame was sampled.
    scope(q); assert_window(); ime_after=wait_ime(shown)
    assert ime_before==ime_after,"IME moved while capture was taken."
    filename=tag+".png"
    (out/filename).write_bytes(png)
    return {"name":filename,"sha256":hashlib.sha256(png).hexdigest(),"bytes":len(png),
            "dimensionsPx":expected,"composerBoundsPx":bounds,"ime":ime_after,
            "capturedAtUtc":datetime.now(timezone.utc).isoformat()}

def prepare_fresh_offline_home(q,recovery):
    if adb("shell","getprop","ro.kernel.qemu").strip()!="1" or not adb("get-serialno").strip().startswith("emulator-"):
        raise RuntimeError("Fixture reset not allowed without disposable emulator.")
    q.wait_boot()
    entry="Enter demo as Anuxeve Demo"
    ready="Open group Field Notes Crew"
    for attempt in range(2):
        assert adb("shell","pm","clear",PKG).strip()=="Success"
        q.launch_native()
        q.startup(entry,timeout=105)
        q.tap(entry)
        # Do not repeatedly detach and reattach UiAutomation during initial Room seeding.
        time.sleep(12)
        try:
            q.startup(ready,timeout=150)
            return
        except AssertionError as error:
            if attempt or recovery["used"] or "Startup did not reach "+ready not in str(error) or "Opening demo" not in str(error):
                raise
            recovery["used"]=True
            print("Synthetic offline enrollment stayed on Opening demo; one bounded reset on disposable emulator.",flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--apk-sha256",required=True)
    ap.add_argument("--source",type=pathlib.Path,required=True);ap.add_argument("--output",type=pathlib.Path,required=True)
    args=ap.parse_args()
    assert os.environ.get("GITHUB_ACTIONS")=="true", "Not an authorized disposable Actions runner."
    serial=adb("get-serialno").strip()
    assert serial.startswith("emulator-") and adb("shell","getprop","ro.kernel.qemu").strip()=="1", "Never change a physical phone."
    assert re.fullmatch("[a-f0-9]{64}",args.apk_sha256)
    qpath=pathlib.Path(__file__).resolve().parents[2]/"apps/android/ci/reference_review.py"
    assert (hashlib.sha1((f"blob {qpath.stat().st_size}\0").encode()+qpath.read_bytes()).hexdigest()=="a2a899ea155a4c8c42d2c63aaf0293dfe1c57077")
    spec=importlib.util.spec_from_file_location("reference_review",qpath);q=importlib.util.module_from_spec(spec);sys.modules[spec.name]=q;spec.loader.exec_module(q)
    assert q.PKG==PKG
    source=json.loads(args.source.read_text())
    assert source["candidateCommit"]==os.environ["GITHUB_SHA"]
    args.output.mkdir(parents=True, exist_ok=False)
    manifest={"sourceCommit":source["candidateCommit"],"sourceFingerprint":source["runtimeSourceFingerprint"],
              "apkSha256UsedForAll":args.apk_sha256,"installType":"one build, disposable offline fixture, data reset between viewport sizes",
              "deviceLabel":"Generic AOSP Android emulator (not Samsung Galaxy hardware)","profiles":[]}
    for env,target in (("ro.product.manufacturer","manufacturer"),("ro.product.model","model"),("ro.build.version.release","android"),("ro.build.fingerprint","fingerprint")):
        manifest[target]=adb("shell","getprop",env).strip()
    manifest["imeId"]=adb("shell","settings","get","secure","default_input_method").strip()
    if "latin" not in manifest["imeId"].lower():
        raise RuntimeError("Fixture emulator did not activate the expected real AOSP input method.")
    manifest["guard"]="Native composer exposed the unsent synthetic draft before and after each original frame. No permission, calls, media or protected route used."
    def record():
        count=sum(k in p for p in manifest["profiles"] for k in ("keyboardOpen","keyboardClosed"))
        manifest["complete"]=count==4
        manifest["verifiedFrameCount"]=count
        tmp=args.output/"receipt.tmp"
        tmp.write_text(json.dumps(manifest,indent=2)+"\n")
        tmp.replace(args.output/"receipt.json")
    recovery={"used":False}
    for label,(width,height,density) in CASES.items():
        adb("shell","wm","size",f"{width}x{height}"); adb("shell","wm","density",str(density))
        adb("shell","settings","put","system","font_scale","1.0")
        adb("shell","settings","put","system","accelerometer_rotation","0")
        adb("shell","settings","put","system","user_rotation","0")
        print(f"{label}: enrolling the isolated offline fixture.",flush=True)
        prepare_fresh_offline_home(q,recovery)
        wait_ime(False)
        q.tap("Open group Field Notes Crew")
        print(f"{label}: verifying native composer and restored unsent draft.",flush=True)
        b,_=scope(q)
        profile={"name":label,"dpi":density,"pixels":[width,height],
                 "logicalDp":[width*160/density,height*160/density],"systemFontScale":1.0}
        manifest["profiles"].append(profile)
        profile["keyboardClosed"]=snap(q,args.output,label+"-ime-closed",(width,height),False)
        record()
        print(f"{label}: closed keyboard original verified; focusing actual native composer.",flush=True)
        adb("shell","input","tap",str((b[0]+b[2])//2),str((b[1]+b[3])//2))
        profile["keyboardOpen"]=snap(q,args.output,label+"-ime-open",(width,height),True)
        record()
        print(f"{label}: open keyboard original verified.",flush=True)
        q.back()
        wait_ime(False)
    print("Verified and saved four untouched same-build, real-IME AOSP emulator PNGs.")
if __name__=="__main__":main()
