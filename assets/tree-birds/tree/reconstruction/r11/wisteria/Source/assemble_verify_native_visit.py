"""Assemble real Wisteria native visit, no invented/filled frames, read-only proof."""
import argparse
from collections import Counter, defaultdict
import hashlib
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess
import time

from PIL import Image, ImageChops, ImageStat

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
GEOMETRY="253dfc6b8a23b028e7797f7b75817da4963f3c69638c9a668d177a434aafe28c"
SIGNED_WITNESS="dcf6f3518ffc5ba1713e593848e0a85b45cd038a613dbad26af0051ba4f4649c"
PUBLISHED_COMMIT="c1a8ff2a796891ac935bbf5608fd905031a9df07"
SOURCE_COMMIT="132e22928a3ee7e3981af66b7e35f8f9a3cb076b"
REUSED=(714,726,736,737,751,759)
SEATED=(726,736,737)
FRAMES=tuple(range(708,763))
CUT=737
FPS=30
CLOCK=30000
W,H=576,324
CENTER_DISTANCE=18


def read_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def write(p,v):
    with p.open("x",encoding="utf-8") as f:
        json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write("\n")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def rgb_hash(im):
    return hashlib.sha256(im.tobytes()).hexdigest()


def shot(f):
    return "A" if f<CUT else "B"


def configured(root):
    paths={k: root/name for k,name in (("master","wisteria-r10.blend"),("geometry","geometry.json"),
                                     ("prior","prior-geometry.json"),("published","published"),("renderer","render.py"))}
    assert sha(paths["master"])==MASTER and paths["master"].stat().st_size==104719949
    assert sha(paths["geometry"])==GEOMETRY
    g=read_json(paths["geometry"]); old=read_json(paths["prior"])
    assert g["source_commit"]==SOURCE_COMMIT and g["source_sha256"]==MASTER and g["native_fps"]==FPS
    assert g["passed_full_existing_geometry_gates"] and all(g["geometry_gate"].values())
    assert g["tested_earlier_cut_at_native_frame"]==CUT and g["cut_while_planted"]
    assert sha(paths["prior"])==g["initial_two_view_receipt_sha256"]
    assert g["fixed_cameras"]==old["fixed_cameras"]
    assert tuple(sorted(int(f) for f in g["per_frame"]))==FRAMES
    proof=paths["published"]/"Wisteria-R11-Two-Fixed-Shots.native-witness.json"
    assert sha(proof)==SIGNED_WITNESS
    signed=read_json(proof)
    assert signed["source_sha256"]==MASTER and signed["geometry_sha256"]==GEOMETRY
    assert signed["accepted_cut"]==CUT and tuple(signed["all_native_samples"])==REUSED
    assert tuple(signed["pilot_pair"])==(736,737),signed["pilot_pair"]
    return paths,g,signed


def put_inputs(work,paths,signed):
    for frame in signed["frames"]:
        f=frame["native_frame"]
        assert f in REUSED and frame["shot"]==shot(f)
        native=work/f"{f:04}"
        native.mkdir()
        assert set(frame["artifact_png_names"])=={"native.png",f"bird-mask-{f:04}.png",f"twig-mask-{f:04}.png"}
        for k, alternate in frame["artifact_png_names"].items():
            assert alternate==Path(alternate).name
            src=paths["published"]/alternate
            dest=native/k
            assert sha(src)==frame["files_sha256"][k],(f,alternate)
            shutil.copyfile(src,dest)
            assert sha(dest)==frame["files_sha256"][k]
        assert frame["source_sha256"]==MASTER and frame["geometry_sha256"]==GEOMETRY
        assert frame["samples"]==12 and not frame["denoised"] and frame["coordinates_px"]==[W,H]
        assert frame["master_saved"] is False and frame["geometry_changed"] is False
        native_info={"origin":"published_signed_native_exact_reuse","signed_witness_sha256":SIGNED_WITNESS,
                     "published_visual_commit":PUBLISHED_COMMIT,**frame}
        write(native/"native-frame.json",native_info)
    print("VISIT_REUSED_SIX_PUBLISHED_NATIVE_PNGS_WITH_TRUE_IDS",list(REUSED),flush=True)


def render(root,work):
    paths,g,signed=configured(root)
    work.mkdir()
    put_inputs(work,paths,signed)
    timing=[]
    for f in FRAMES:
        if f in REUSED:
            continue
        assert not (work/f"{f:04}").exists()
        log=work/f"render-{f:04}.log"
        cmd=["timeout","--kill-after=12s","100s","blender","--background","--factory-startup",
             "--disable-autoexec","-t","2",str(paths["master"]),"--python-exit-code","17","--python",
             str(paths["renderer"]),"--",str(work),str(paths["geometry"]),str(paths["prior"]),str(f),"native-visit"]
        t=time.monotonic_ns()
        with log.open("x",encoding="utf-8") as dst:
            r=subprocess.run(cmd,stdout=dst,stderr=subprocess.STDOUT,check=False)
        elapsed=(time.monotonic_ns()-t)//1_000_000
        if r.returncode:
            print("\n".join(log.read_text(errors="replace").splitlines()[-60:]),flush=True)
            raise RuntimeError((f,"native render process failed before admission",r.returncode,elapsed))
        proof=read_json(work/f"{f:04}"/"native-frame.json")
        assert proof["origin"]=="fresh_exact_r10_native_render" and proof["native_frame"]==f
        row={"frame":f,"render_process_wall_ms":elapsed,"worker_wall_ms_after_file_load":proof["native_worker_monotonic_ms"],
             "peak_rss_kib":proof["process_peak_rss_kib"],"cgroup_peak_bytes":proof["cgroup_peak_bytes"],
             "render_process_exit":r.returncode,"log_sha256":sha(log)}
        timing.append(row)
        print("WISTERIA_R11_VISIT_FRAME_TIMING",json.dumps(row,sort_keys=True),flush=True)
    assert [x["frame"] for x in timing]==[f for f in FRAMES if f not in REUSED]
    write(work/"measured-frame-timings.json",timing)


def load_img(p):
    with Image.open(p) as im:
        assert im.format=="PNG" and im.size==(W,H) and im.n_frames==1,(p,im.format,im.size)
        return im.convert("RGB")


def mask(p):
    with Image.open(p) as im:
        assert im.format=="PNG" and im.size==(W,H) and im.n_frames==1
        return im.convert("L").point(lambda x:255 if x>=127 else 0)


def compare_rgb(a,b):
    return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3


def evaluate_frame(work,f,g,signed):
    native=work/f"{f:04}"; receipt=read_json(native/"native-frame.json")
    assert receipt["native_frame"]==f and receipt["shot"]==shot(f) and receipt["accepted_cut"]==CUT
    assert receipt["source_sha256"]==MASTER and receipt["geometry_sha256"]==GEOMETRY
    assert receipt["native_fps"]==FPS and receipt["samples"]==12 and receipt["coordinates_px"]==[W,H]
    assert receipt["master_saved"] is False and receipt["geometry_changed"] is False and receipt["denoised"] is False
    assert receipt["fixed_camera"]==g["fixed_cameras"][shot(f)]
    assert len(receipt["original_lights_preserved"])==4 and receipt["original_world_preserved"]
    if f in REUSED:
        corroborated=next(v for v in signed["frames"] if v["native_frame"]==f)
        assert receipt["origin"]=="published_signed_native_exact_reuse" and receipt["signed_witness_sha256"]==SIGNED_WITNESS
        assert all(receipt[k]==v for k,v in corroborated.items()),f
    else:
        assert receipt["origin"]=="fresh_exact_r10_native_render" and int(receipt["cgroup_limit_bytes"])==11*1024**3
        assert int(receipt["cgroup_peak_bytes"])<=11*1024**3
    files=("native.png",f"bird-mask-{f:04}.png",f"twig-mask-{f:04}.png")
    assert set(receipt["files_sha256"])==set(files)
    for name in files:
        assert sha(native/name)==receipt["files_sha256"][name],(f,name)
    im=load_img(native/"native.png"); b=mask(native/files[1]); t=mask(native/files[2])
    luma=im.convert("L")
    whole=ImageStat.Stat(luma)
    assert 10<whole.mean[0]<246 and whole.stddev[0]>5,(f,"blank/unusable overall native frame",whole.mean,whole.stddev)
    visible=b.histogram()[255]
    pix_box=b.getbbox()
    lum=None
    if visible:
        lum=ImageStat.Stat(luma,mask=b)
    elif receipt["body_rays"][0]>=3 and receipt["bird_surface_rays"][0]>=7:
        # A fully absent mask in a geometrically open view indicates a
        # rendering/ID mismatch, not ordinary physical leaf occlusion.
        raise RuntimeError((f,"missing native ID where both probes see bird",receipt["body_rays"],receipt["bird_surface_rays"]))
    twig=None
    if f in SEATED:
        x,y=(round(receipt["mount_xy_from_top"][0]*W),round(receipt["mount_xy_from_top"][1]*H))
        twig=t.crop((x-14,y-14,x+15,y+15)).histogram()[255]
        assert receipt["twig_rays_when_seated"][0]>=3 and twig>=12
    if f in REUSED:
        assert receipt["body_rays"][0]>=3 and receipt["bird_surface_rays"][0]>=7
        assert visible>=40 and pix_box and pix_box[2]-pix_box[0]>=10 and pix_box[3]-pix_box[1]>=8
        assert 10<lum.mean[0]<246 and lum.stddev[0]>3.5
        assert visible==receipt["bird_native_visible_px"] and twig==receipt["twig_native_visible_px_near_perch"]
    return im,{"native_frame":f,"shot":shot(f),"native_source_time_numerator":f-708,"native_source_time_denominator":FPS,
               "provenance":receipt["origin"],"native_source_sha256":MASTER,
               "native_frame_receipt_sha256":sha(native/"native-frame.json"),
               "png_sha256":receipt["files_sha256"]["native.png"],"normalized_rgb_pixel_sha256":rgb_hash(im),
               "native_png_bytes":(native/"native.png").stat().st_size,
               "object_index_png_hashes":{name:receipt["files_sha256"][name] for name in files[1:]},
               "whole_luma_mean":whole.mean[0],"whole_luma_deviation":whole.stddev[0],
               "visible_bird_object_index_pixels":visible,"bird_object_index_box":pix_box,
               "bird_mask_mean_luma_if_visible":lum.mean[0] if lum is not None else None,
               "body_rays":receipt["body_rays"],"bird_surface_rays":receipt["bird_surface_rays"],
               "native_leaf_or_other_bird_occluder_counts":receipt["bird_occluders"],
               "true_mask_twig_pixels_near_perch_if_sampled":twig}


def encode_sequence(seq,dst):
    subprocess.run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-n","-framerate","30",
                    "-start_number","708","-i",str(seq/"f%04d.png"),"-map","0:v:0","-an",
                    "-frames:v","55","-c:v","libx264","-preset","medium","-crf","13",
                    "-pix_fmt","yuv420p","-threads","2","-fps_mode","passthrough",
                    "-video_track_timescale","30000","-movflags","+faststart","-map_metadata","-1",
                    str(dst)],check=True,timeout=90)


def probe_clip(clip):
    cmd=["ffprobe","-v","error","-select_streams","v:0","-count_frames","-show_streams","-show_frames",
           "-show_entries","stream=codec_name,pix_fmt,width,height,nb_frames,nb_read_frames,r_frame_rate,avg_frame_rate,time_base,start_pts,duration_ts:frame=best_effort_timestamp",
           "-of","json",str(clip)]
    p=json.loads(subprocess.check_output(cmd,text=True,timeout=60))
    assert len(p["streams"])==1
    s=p["streams"][0]
    for k,w in {"codec_name":"h264","pix_fmt":"yuv420p","width":W,"height":H,"nb_frames":"55","nb_read_frames":"55",
                "r_frame_rate":"30/1","avg_frame_rate":"30/1","time_base":"1/30000","start_pts":0,
                "duration_ts":55000}.items():
        assert s[k]==w,(k,s[k],w)
    timeline=[t["best_effort_timestamp"] for t in p["frames"]]
    assert timeline==[i*(CLOCK//FPS) for i in range(len(FRAMES))]
    return s,timeline


def decode_clip(clip,output):
    output.mkdir()
    subprocess.run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-n","-threads","2","-i",str(clip),
                    "-map","0:v:0","-fps_mode","passthrough","-threads","2","-start_number","708",
                    str(output/"f%04d.png")],check=True,timeout=90)
    assert sorted(x.name for x in output.glob("*.png"))==[f"f{f:04}.png" for f in FRAMES]


def verify_video(seq,clip,decode,rows):
    stream,timeline=probe_clip(clip)
    decode_clip(clip,decode)
    old_rgb={}; new_rgb={}; old_cache={}; new_cache={}; deviations=[]
    for f,row,pts in zip(FRAMES,rows,timeline):
        assert row["native_frame"]==f and row["shot"]==shot(f)
        n=load_img(seq/f"f{f:04}.png")
        d=load_img(decode/f"f{f:04}.png")
        a=rgb_hash(n); b=rgb_hash(d)
        assert a==row["normalized_rgb_pixel_sha256"],f
        drift=compare_rgb(n,d)
        assert drift<8,(f,"decoded pose/image does not sufficiently match its exact native source",drift)
        m=ImageStat.Stat(d.convert("L"))
        assert 10<m.mean[0]<246 and m.stddev[0]>5,(f,"blank decoded output")
        row["decoded_rgb_sha256"]=b
        row["rgb_lossy_encode_mean_abs_error_per_channel"]=drift
        row["decoded_media_pts_ticks_1_over_30000"]=pts
        old_rgb[f]=a;new_rgb[f]=b
        if f in (736,737):
            old_cache[f]=n; new_cache[f]=d
        deviations.append(drift)
    # Identical decoded pixels can be a legitimate held native pose.
    # They are never substituted. Only reject if a repeated decoded image
    # collapsed materially different measured source RGB frames.
    dups=defaultdict(list)
    for f,digest in new_rgb.items():
        dups[digest].append(f)
    held=[]
    for group in dups.values():
        if len(group)<2:
            continue
        distinct={old_rgb[f] for f in group}
        delta=0.0
        if len(distinct)>1:
            ref=load_img(seq/f"f{group[0]:04}.png")
            delta=max(compare_rgb(ref,load_img(seq/f"f{f:04}.png"))for f in group[1:])
            assert delta<.35,(group,"encoding collapsed different native pixels",delta)
        held.append({"independently_witnessed_native_frames":group,"unique_native_rgb_count":len(distinct),
                     "max_native_mean_abs_difference":delta})
    raw_cut=compare_rgb(old_cache[736],old_cache[737]); encoded_cut=compare_rgb(new_cache[736],new_cache[737])
    assert raw_cut>20 and abs(raw_cut-encoded_cut)<7,(raw_cut,encoded_cut,"cut not preserved")
    return {"stream":stream,"native_30fps_indices":list(FRAMES),"expected_pts_1_over_30000":timeline,
            "duration_exact_fraction_seconds":str(Fraction(len(FRAMES),FPS)),
            "native_cut_frame":CUT,"cut_presentation_ticks":timeline[CUT-708],
            "cut_image_difference":{"native_rgb_mae":raw_cut,"decoded_rgb_mae":encoded_cut},
            "native_distinct_rgb_hashes":len(set(old_rgb.values())),"decoded_distinct_rgb_hashes":len(set(new_rgb.values())),
            "verified_holds_or_near_identical_encoding_groups":held,
            "maximum_decode_mean_abs_rgb_error":max(deviations)}


def admit(root,work,output,verifydir):
    _,g,signed=configured(root)
    timings=read_json(work/"measured-frame-timings.json")
    assert [a["frame"] for a in timings]==[f for f in FRAMES if f not in REUSED]
    assert all(a["render_process_exit"]==0 and 0<a["render_process_wall_ms"]<=100000 for a in timings)
    assert set(int(p.name) for p in work.iterdir() if p.is_dir())==set(FRAMES)
    seq=verifydir/"native"
    seq.mkdir(parents=True)
    rows=[]
    for f in FRAMES:
        im,row=evaluate_frame(work,f,g,signed)
        src=work/f"{f:04}"/"native.png"; dst=seq/f"f{f:04}.png"
        shutil.copyfile(src,dst)
        assert sha(dst)==row["png_sha256"] and rgb_hash(im)==row["normalized_rgb_pixel_sha256"]
        rows.append(row)
    clip=verifydir/"Wisteria-R11-native-visit.mp4"
    encode_sequence(seq,clip)
    decoded=verify_video(seq,clip,verifydir/"decoded",rows)
    assert not output.exists()
    target=output/"native"
    masks=output/"native-ids"
    source_receipts=output/"native-release-evidence"
    for p in (target,masks,source_receipts):
        p.mkdir(parents=True)
    shutil.copyfile(clip,output/clip.name)
    shutil.copyfile(work/"measured-frame-timings.json",output/"measured-frame-timings.json")
    for f,row in zip(FRAMES,rows):
        named=f"f{f:04}.png"
        shutil.copyfile(seq/named,target/named)
        assert sha(target/named)==row["png_sha256"]
        for k,h in row["object_index_png_hashes"].items():
            shutil.copyfile(work/f"{f:04}"/k,masks/k)
            assert sha(masks/k)==h
        proof=source_receipts/f"f{f:04}.json"
        shutil.copyfile(work/f"{f:04}"/"native-frame.json",proof)
        assert sha(proof)==row["native_frame_receipt_sha256"]
    assert len(list(target.glob("*.png")))==55 and len(list(masks.glob("*.png")))==110
    assert sha(output/clip.name)==sha(clip)
    published=output/"Wisteria-R11-native-visit.receipt.json"
    write(published,{"schema":"anuxeve-wisteria-r11-native-visit-readonly-v1","source_commit":SOURCE_COMMIT,
                      "source_sha256":MASTER,"approved_two_view_geometry_sha256":GEOMETRY,
                      "six_signed_native_inputs_commit":PUBLISHED_COMMIT,"six_signed_native_witness_sha256":SIGNED_WITNESS,
                      "exact_published_frames_reused":list(REUSED),"fresh_native_frame_count":49,
                      "full_native_frame_range":[708,762],"native_frame_count":55,"encoded_clip_bytes":clip.stat().st_size,
                      "encoded_clip_sha256":sha(clip),"decoded_cadence_and_order":decoded,
                      "measured_frame_timings_sha256":sha(work/"measured-frame-timings.json"),
                      "scoped_original_bark_witnesses":list(SEATED),
                      "human_visibility_review":"Watch at original 576x324, then at typical 390px phone width. Check f714/726 wide approach/perch, f736/f737 adjacent fixed views, f751 lift-off, f759 departure. Match frame IDs against the bird/twig masks; limbs and leaves can naturally obscure the small bird. Do not interpret a zero mask or brief obstruction as removed foliage. The MP4 is a short real proof, not polished hero footage.",
                      "scope":"Native frames only, unchanged foliage/lighting/master and original 30 fps with f737 cut; no interpolated frames, retiming, camera moves or pan on stills; no app change.",
                      "frames":rows})
    (output/"REVIEW.txt").write_text(
        "Wisteria native proof, 55 separately witnessed frames at 30 fps.\\n"
        "Watch at 576 x 324, then at 390px width. The f736/f737 edit is a hard cut during the original perch.\\n"
        "Before claiming visibility, cross-reference visible bird/twig ID masks with f714, f726, f736, f737, f751 and f759.\\n"
        "Expect brief actual leaf occlusion and low-sample noise. This is not polished footage.\\n",encoding="utf-8")
    print("WISTERIA_R11_NATIVE_VISIT_ADMITTED",len(FRAMES),sha(clip),len(set(r["normalized_rgb_pixel_sha256"] for r in rows)),sha(published),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("render","admit"))
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--verify",type=Path)
    p.add_argument("--admitted",type=Path)
    a=p.parse_args()
    if a.mode=="render":
        render(a.input,a.work)
    else:
        assert a.verify and a.admitted
        a.verify.mkdir()
        admit(a.input,a.work,a.admitted,a.verify)


if __name__=="__main__":
    main()
