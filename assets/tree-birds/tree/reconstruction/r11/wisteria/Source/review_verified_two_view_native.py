"""Strict Wisteria native visual gate; never admit a failed partial set."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

from PIL import Image, ImageStat

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
GEOMETRY="253dfc6b8a23b028e7797f7b75817da4963f3c69638c9a668d177a434aafe28c"
PILOT=(736,737)
FOLLOW=(714,726,751,759)
ALL=tuple(sorted(PILOT+FOLLOW))
SEATED=(726,736,737)
W,H=576,324
CUT=737


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def load_png(path,mode):
    with Image.open(path) as im:
        assert im.format=="PNG" and im.size==(W,H),(path.name,im.format,im.size)
        assert im.n_frames==1
        return im.convert(mode)


def id_mask(p):
    return load_png(p,"L").point(lambda x:255 if x>=127 else 0)


def inspect(root,f):
    d=root/f"{f:04}"
    frame=json.loads((d/"native-frame.json").read_text())
    tag="A" if f<CUT else "B"
    assert frame["source_sha256"]==MASTER and frame["geometry_sha256"]==GEOMETRY
    assert frame["native_frame"]==f and frame["shot"]==tag and frame["accepted_cut"]==CUT and frame["native_fps"]==30
    assert frame["coordinates_px"]==[W,H] and frame["samples"]==12 and not frame["denoised"]
    assert frame["master_saved"] is False and frame["geometry_changed"] is False
    assert len(frame["original_lights_preserved"])==4 and frame["original_world_preserved"]
    assert frame["body_rays"][1]==12 and frame["body_rays"][0]>=3
    assert frame["bird_surface_rays"][1]==24 and frame["bird_surface_rays"][0]>=7
    assert frame["cgroup_limit_bytes"] is not None and int(frame["cgroup_limit_bytes"])==11*1024**3
    expected=("native.png",f"bird-mask-{f:04}.png",f"twig-mask-{f:04}.png")
    assert set(frame["files_sha256"])==set(expected)
    for k in expected:
        assert sha(d/k)==frame["files_sha256"][k]
    beauty=load_png(d/expected[0],"RGB")
    bird=id_mask(d/expected[1])
    twig=id_mask(d/expected[2])
    n=bird.histogram()[255]
    bb=bird.getbbox()
    assert n>=40 and bb and bb[2]-bb[0]>=10 and bb[3]-bb[1]>=8,(f,"bird native-visible identity too small",n,bb)
    assert min(bb[0],bb[1],W-bb[2],H-bb[3])>=18
    luma=beauty.convert("L")
    b=ImageStat.Stat(luma,mask=bird)
    assert 10<b.mean[0]<246 and b.stddev[0]>3.5,(f,"bird beauty too flat/dark",b.mean,b.stddev)
    overall=ImageStat.Stat(luma)
    assert 10<overall.mean[0]<246 and overall.stddev[0]>5,(f,"near-blank context",overall.mean,overall.stddev)
    twig_n=None; twig_luma=None
    if f in SEATED:
        assert frame["twig_rays_when_seated"][1]==12 and frame["twig_rays_when_seated"][0]>=3
        u,v=frame["mount_xy_from_top"]
        x,y=round(u*W),round(v*H)
        assert 15<x<W-15 and 15<y<H-15
        around=(x-14,y-14,x+15,y+15)
        t=twig.crop(around)
        twig_n=t.histogram()[255]
        assert twig_n>=12,(f,"actual bark near mount too small/missing",twig_n)
        twig_luma=ImageStat.Stat(luma.crop(around),mask=t).mean[0]
        assert twig_luma>10,(f,"actual bark at mount unlit",twig_luma)
    result=frame|{"bird_native_visible_px":n,"bird_native_mask_box":list(bb),
                  "indexed_original_bird_luma_mean":b.mean[0],"indexed_original_bird_luma_stddev":b.stddev[0],
                  "whole_image_luma_mean":overall.mean[0],"whole_image_luma_stddev":overall.stddev[0],
                  "twig_native_visible_px_near_perch":twig_n,"twig_native_luma_near_perch":twig_luma,
                  "per_frame_receipt_sha256":sha(d/"native-frame.json")}
    print("WISTERIA_R11_VISUAL_GATE_FRAME",f,n,b.mean[0],b.stddev[0],twig_n,twig_luma,flush=True)
    return result


def write(p,x):
    with p.open("x",encoding="utf-8") as w:
        json.dump(x,w,indent=2,ensure_ascii=False,allow_nan=False)
        w.write("\n")


root=Path(sys.argv[1]).resolve(strict=True)
mode=sys.argv[2]
assert mode in ("pilot","all")
if mode=="pilot":
    pilot=[inspect(root,f) for f in PILOT]
    assert [x["shot"] for x in pilot]==["A","B"] and [x["native_frame"] for x in pilot]==[CUT-1,CUT]
    assert all(x["twig_native_visible_px_near_perch"]>=12 for x in pilot)
    assert pilot[0]["original_world_preserved"]==pilot[1]["original_world_preserved"]
    write(root/"pilot-gate.json",{"pilot_cleared":True,"source_sha256":MASTER,"geometry_sha256":GEOMETRY,
                                "accepted_cut":CUT,"frames":pilot,"scope":"Native pre/post-cut pilots; no full clip."})
    print("WISTERIA_R11_PILOT_CLEAR",list(PILOT),flush=True)
else:
    pilot_p=root/"pilot-gate.json"
    pilot=json.loads(pilot_p.read_text())
    assert pilot["pilot_cleared"] is True and pilot["source_sha256"]==MASTER and pilot["geometry_sha256"]==GEOMETRY
    frames=[inspect(root,f) for f in ALL]
    check={p["native_frame"]:p for p in frames}
    assert all(check[f]==pilot["frames"][i] for i,f in enumerate(PILOT))
    assert len({r["files_sha256"]["native.png"] for r in frames})==6
    assert len({r["original_world_preserved"] for r in frames})==1
    admitted=root.parent/"admitted"
    assert not admitted.exists()
    admitted.mkdir()
    for r in frames:
        f=r["native_frame"]; tag=r["shot"]
        source=root/f"{f:04}"
        native_names={"native.png":f"{tag}-f{f:04}.native.png",
                      f"bird-mask-{f:04}.png":f"{tag}-f{f:04}.bird-ID.png",
                      f"twig-mask-{f:04}.png":f"{tag}-f{f:04}.twig-ID.png"}
        for old,new in native_names.items():
            shutil.copyfile(source/old,admitted/new)
            assert sha(admitted/new)==r["files_sha256"][old]
        r["artifact_png_names"]=native_names
    write(admitted/"Wisteria-R11-Two-Fixed-Shots.native-witness.json",
          {"schema":"anuxeve-wisteria-r11-two-fixed-view-native-witness-v1","source_sha256":MASTER,
           "geometry_sha256":GEOMETRY,"accepted_cut":CUT,"pilot_pair":list(PILOT),
           "all_native_samples":list(ALL),"pilot_gate_receipt_sha256":sha(pilot_p),
           "timing":"Native 30 fps numbering, sampled stills only (no clip or continuous visibility claim).",
           "scope":"True native RGB and object-ID PNGs, source lights/world/plants/motion untouched, no master save or Git publication.",
           "frames":frames})
    assert len(list(admitted.iterdir()))==19
    print("WISTERIA_R11_SIX_NATIVE_WITNESSES_ADMITTED",list(ALL),flush=True)
