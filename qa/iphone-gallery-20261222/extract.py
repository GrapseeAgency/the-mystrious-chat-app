#!/usr/bin/env python3
"""Select two explicit XCUIImage attachments from one passing isolated test. Nothing else is copied."""
import argparse, hashlib, json, pathlib, re, shutil, struct, zlib
P=pathlib.Path
EXPECTED={
    "inline":("testInlineDecodedPhotoPaging",("13a-inline-indigo","13b-inline-rose")),
    "full":("testFullscreenDecodedPhotoPaging",("14a-full-indigo","14b-full-rose")),
}
UUID=r"[A-Fa-f0-9]{8}-(?:[A-Fa-f0-9]{4}-){3}[A-Fa-f0-9]{12}"
def checked_png(p):
    assert p.is_file() and not p.is_symlink() and 10000<=p.stat().st_size<=24*1024*1024
    b=p.read_bytes()
    assert b[:8]==b"\x89PNG\r\n\x1a\n"
    off=8; seen=[]; payload=0
    while off<len(b):
        assert len(b)-off>=12
        n,typ=struct.unpack_from(">I4s",b,off); off+=8
        assert n<=len(b)-off-4
        chunk=b[off:off+n]; crc=struct.unpack_from(">I",b,off+n)[0];off+=n+4
        assert zlib.crc32(typ+chunk)&0xffffffff==crc
        if not seen:
            assert typ==b"IHDR" and n==13
            w,h=struct.unpack_from(">II",chunk)
            assert w in (1178,1179) and h==2556,(w,h)
        elif typ==b"IHDR":raise ValueError("duplicate header")
        if typ==b"IDAT":payload+=n
        if typ==b"IEND": assert n==0 and off==len(b)
        seen.append(typ)
    assert seen[-1]==b"IEND" and seen.count(b"IEND")==1 and payload>=4096
    return hashlib.sha256(b).hexdigest()
def collect(kind,summary,manifest,raw,evidence):
    method,scenes=EXPECTED[kind]
    assert summary["passedTests"]==1 and summary["failedTests"]==0 and summary["skippedTests"]==0 and summary["totalTestCount"]==1 and not summary["testFailures"],"Unexpected result summary"
    ds=summary["devicesAndConfigurations"];assert len(ds)==1
    dv=ds[0]["device"]
    assert ds[0]["passedTests"]==1 and dv["modelName"]=="iPhone 16" and dv["platform"]=="iOS Simulator" and dv["osVersion"]=="18.5"
    uid=dv["deviceId"];assert re.fullmatch(UUID,uid) and dv["deviceName"]=="PulseUpdatesPhotoQA-"+uid.upper()
    mark="SequentialUpdatesPhotoTests/"+method
    groups=[g for g in manifest if g.get("testIdentifier")==mark+"()" and g.get("testIdentifierURL")=="test://com.apple.xcode/Pulse/PulseReferenceUITests/"+mark]
    assert len(groups)==1,"Expected the exact selected UITest"
    found={}; uuids=set()
    for a in groups[0]["attachments"]:
        if a.get("isAssociatedWithFailure") is not False or a.get("deviceId")!=uid or a.get("deviceName")!=dv["deviceName"]: continue
        f=a.get("exportedFileName",""); s=a.get("suggestedHumanReadableName","")
        if not re.fullmatch(UUID+r"\.png",f):continue
        for scene in scenes:
            if not re.fullmatch(r"iphone-original-"+re.escape(scene)+r"_0_"+UUID+r"\.png",s):continue
            assert scene not in found and f.lower() not in uuids
            p=raw/f; found[scene]=(p,checked_png(p));uuids.add(f.lower())
    assert set(found)==set(scenes),"Missing or ambiguous named original"
    assert len({h for _,h in found.values()})==2,"Identical screenshots"
    evidence.mkdir(parents=True,exist_ok=True)
    assert not any(evidence.glob(kind+"-*"))
    for scene in scenes:
        source,h=found[scene]
        dest=evidence/(kind+"-"+scene+".png");assert not dest.exists()
        shutil.copyfile(source,dest)
        assert hashlib.sha256(dest.read_bytes()).hexdigest()==h
        print(scene,h,dest.stat().st_size)
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("kind",choices=EXPECTED);parser.add_argument("temp",type=P);parser.add_argument("out",type=P)
    args=parser.parse_args()
    collect(args.kind,json.loads((args.temp/"summary.json").read_bytes()),json.loads((args.temp/"originals"/"manifest.json").read_bytes()),args.temp/"originals",args.out)
