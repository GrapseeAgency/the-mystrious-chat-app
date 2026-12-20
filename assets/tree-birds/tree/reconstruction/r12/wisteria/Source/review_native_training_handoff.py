"""Independent Pillow receipt/mask verification. Unreadable media never enters retained directory."""
import hashlib,json,math,shutil,sys
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
W,H=390,640
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
ROLES=("stake","left","right","upper","stem","collar")
ROI=(225,485,326,591)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def rgb(p,mask=False):
    with Image.open(p) as a:
        assert a.format=="PNG" and a.size==(W,H) and a.n_frames==1
        return a.convert("L").point(lambda x:255 if x>=127 else 0) if mask else a.convert("RGB")
def stats(m,pic):
    b=m.getbbox();n=m.histogram()[255]
    if not b:return {"pixels":0,"box":None,"rows_at_least_3_pixels":0,"center":None}
    w=b[2]-b[0];h=b[3]-b[1]
    pts=m.load();sx=sy=rows=0
    for y in range(b[1],b[3]):
        q=[x for x in range(b[0],b[2]) if pts[x,y]]
        rows+=len(q)>=3;sx+=sum(q);sy+=y*len(q)
    l=ImageStat.Stat(pic.convert("L"),mask=m)
    pic_l=ImageStat.Stat(pic.convert("L").crop(b)).mean[0]
    return {"pixels":n,"box":list(b),"width":w,"height":h,"center":[sx/n,sy/n],
            "rows_at_least_3_pixels":rows,"luma_mean":l.mean[0],"luma_deviation":l.stddev[0],
            "surrounding_box_luma_mean":pic_l,"edge_margin":min(b[0],b[1],W-b[2],H-b[3])}
def distance(a,b):
    return math.dist(a["center"],b["center"]) if a["center"] and b["center"] else None
def verify_frame(work,f):
    own=work/f"f{f}"; proof=json.loads((own/"native-frame.json").read_bytes())
    assert proof["source_sha256"]==MASTER and proof["native_frame"]==f and proof["fps"]==[30,1]
    assert proof["offset_from_native_start_seconds_fraction"]==f"{f-1}/30"
    assert proof["dimensions"]==[W,H] and proof["samples"]==12 and not proof["geometry_master_or_camera_changed"]
    assert proof["scene"]=="Ochiba • Japanese wisteria" and proof["actual_camera"]["raw"]==proof["actual_camera"]["evaluated"]
    assert proof["actual_camera"]["raw"][0]=="Fujidana · matched front"
    assert proof["native_support_stage"]=={"stake":f==319,"three_young_loops":[f==319]*3,
        "front_posts":[f==320]*2,"native_headers":[f==320]*2}
    assert 0<proof["cgroup_peak_bytes"]<=11*1024**3
    names={"native.png",*[f"{k}-ID-{f:04}.png" for k in ROLES]}
    assert set(proof["files"])==names and {p.name for p in own.iterdir()}==names|{"native-frame.json"}
    for name in names:
        p=own/name
        assert p.stat().st_size==proof["files"][name]["bytes"] and sha(p)==proof["files"][name]["sha256"]
    a=rgb(own/"native.png"); m={k:rgb(own/f"{k}-ID-{f:04}.png",True) for k in ROLES}
    # Stage and identity gate: no impossible nonzero opposing support mask on either side.
    assert (all(not m[k].getbbox() for k in ("left","right","upper")) if f==319 else not m["stake"].getbbox())
    # ROI is a fixed phone-screen collar/lower-stem window, not an image crop deliverable.
    original={}
    for role in ("stem","collar"):
        mm=Image.new("L",(W,H));mm.paste(m[role].crop(ROI),(ROI[0],ROI[1]));original[role]=stats(mm,a)
    whole=ImageStat.Stat(a.convert("L"))
    return proof,a,m,{"full_frame_luma":[whole.mean[0],whole.stddev[0]],"native_masks":{k:stats(v,a) for k,v in m.items()},
                     "shared_landmarks_original_fixed_roi":original}
def presence(s,n,width,height,rows=0):
    return bool(s["pixels"]>=n and s.get("width",0)>=width and s.get("height",0)>=height and s.get("rows_at_least_3_pixels",0)>=rows)
def review(work,admitted):
    assert not admitted.exists()
    p0,a0,m0,st0=verify_frame(work,319);p1,a1,m1,st1=verify_frame(work,320)
    assert p0["actual_camera"]==p1["actual_camera"] and p0["native_original_world"]==p1["native_original_world"]
    assert p0["true_id_assignment"]==p1["true_id_assignment"] and len(p0["native_original_lights"])==len(p1["native_original_lights"])==4
    assert [z[:2] for z in p0["native_original_lights"]]==[z[:2] for z in p1["native_original_lights"]]
    k0=st0["native_masks"];k1=st1["native_masks"]
    left_right=abs(k1["left"]["center"][0]-k1["right"]["center"][0]) if k1["left"]["center"] and k1["right"]["center"] else None
    s0=st0["shared_landmarks_original_fixed_roi"];s1=st1["shared_landmarks_original_fixed_roi"]
    common={k:distance(s0[k],s1[k])for k in s0}
    needs={"stake_f319":presence(k0["stake"],150,3,30,30),"left_f320":presence(k1["left"],250,3,40),
           "right_f320":presence(k1["right"],250,3,40),"upper_f320":presence(k1["upper"],100,42,2),
           "separate_front_uprights":left_right is not None and left_right>=100,
           "common_lower_stem_both":all(presence(a["stem"],24,2,20)for a in (s0,s1)),
           "common_native_root_collar_both":all(presence(a["collar"],20,20,12)for a in (s0,s1)),
           "matched_original_landmark_centers":all(v is not None and v<=3 for v in common.values()),
           "safe_edges":all(a.get("edge_margin",0)>=12 for a in (k0["stake"],k1["left"],k1["right"],k1["upper"])),
           "nonblank_native_both":all(10<v["full_frame_luma"][0]<246 and v["full_frame_luma"][1]>5 for v in (st0,st1))}
    same_lights=p0["native_original_lights"]==p1["native_original_lights"]
    diff=ImageStat.Stat(ImageChops.difference(a0,a1))
    aggregate={"schema":"wisteria-r12-native-f319-f320-handoff-readonly-v1",
               "source_sha256":MASTER,"fps":[30,1],"native_frames":[319,320],"duration_between_exact_frames":"1/30",
               "status":"native_images_pass_machine_visibility_review_required" if all(needs.values()) else "native_images_measured_incomplete_phone_visibility_no_media_retained",
               "native_stage_proven":True,"same_original_camera_world":True,"authored_lights_exactly_equal":same_lights,
               "geometry_master_or_camera_changed":False,"native_frame_evidence":[p0,p1],
               "foreground_phone_size_classifiers":needs,"native_full_frame_RGB_difference_mae":sum(diff.mean)/3,
               "common_lower_stem_collar_ROI":[*ROI],"same_landmark_pixel_center_shifts":common,
               "front_post_horizontal_separation_px":left_right,"measured_native_phone_frames":[st0,st1],
               "scope":"One adjacent original stage switch, not continuous construction or season proof. Native beauty still requires visually inspecting both images at 390px before any durable media decision. No media retained on a negative machine classification."}
    admitted.mkdir()
    (admitted/"Wisteria-R12-Training-Handoff.native-witness.json").write_text(json.dumps(aggregate,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    if all(needs.values()):
        for f,p in ((319,p0),(320,p1)):
            for name,fields in p["files"].items():
                out=admitted/f"f{f}.{name}"
                shutil.copyfile(work/f"f{f}"/name,out)
                assert sha(out)==fields["sha256"]
    print("WISTERIA_TRAINING_CLASSIFICATION",aggregate["status"],json.dumps(needs,sort_keys=True),flush=True)
if __name__=="__main__":review(*map(Path,sys.argv[1:]))
