#!/usr/bin/env python3
"""Assemble only the complete 288 genuine Open Sky native frames. No duplication/interpolation."""
import argparse,hashlib,json,os,resource,struct,subprocess,sys
from pathlib import Path
from fractions import Fraction
FPS=16
W,H=384,682
FRAMES=tuple(f for n,lo,hi in ((72,1,400),(36,401,508),(18,509,526),(42,527,658),(48,659,793),(36,794,865),(36,866,960))
             for f in (lo+round((hi-lo)*i/(n-1)) for i in range(n)))
assert len(FRAMES)==288 and len(set(FRAMES))==288
BLENDER_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
ART_SHA="519cd77dcfbd6f7e1d4cc3d0f08db04f15471b146f669bc25864e9d4caa5d47f"
TOOLS={Path("/usr/bin/ffmpeg"):"51ed6e2755d9e0a99607670e0783784be02bde417c933e7fc41ec5693b450983",
       Path("/usr/bin/ffprobe"):"026397cbb06826b42acfaf121526b77b4b08645ef4dd394a43ac0d0b8233f5b1"}
REC="Yoshino-Open-Sky-Native-Frames.json"
GUARDED="Yoshino-Open-Sky-Guard-Receipt.json"
NAME="Yoshino-One-Root-Many-Springs-Open-Sky.mp4"
ENV={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","TZ":"UTC"}
def need(x,m):
    if not x:raise RuntimeError(m)
def sha(q):
    with q.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def bounded(p,l=96*1024):
    need(p.is_file() and not p.is_symlink() and 1<p.stat().st_size<l,"unbounded or missing input")
    return p
def decode(p):
    return json.loads(bounded(p).read_bytes())
def checked_chunks(args):
    # Each argument supplies already fixed official native output, state and independent guard SHA.
    seen={};digests=set();guard_set=set()
    for out,state,h in args.batch:
        out=Path(out);state=Path(state);q=bounded(state/GUARDED)
        need(q.parent.is_dir() and len(h)==64 and sha(q)==h and h not in guard_set,"independent exact shard receipt pin")
        guard_set.add(h);g=decode(q)
        need(g["mode"]=="film" and g["result"]=="success" and g["schema"]=="anuxeve.yoshino.open-sky-native-slot.v3" and
             g["native_binary_sha256"]==BLENDER_SHA and g["source_script_sha256"]==ART_SHA and g["source_unchanged"] is True and
             g["editable_sha256"]==args.blend_sha and g["guards"]["network_seccomp_deny_rules"]==21 and g["guards"]["socket_eperm_proofs"]==3,
             "only actual independently sealed Open Sky native film")
        rec=out/REC;c=decode(rec);r=g["outputs"][REC]
        need(sha(rec)==r["sha256"] and rec.stat().st_size==r["bytes"] and
             c["editable_sha256"]==args.blend_sha and c["owner_source_unchanged"] is True and c["denoiser"]=="OPENIMAGEDENOISE" and
             (c["width"],c["height"],c["frame_rate"],c["samples"])==(W,H,FPS,16),"native film receipt mismatch")
        frames=c["frames"]
        need(1<=len(frames)<=8 and [t["film_index"] for t in frames]==g["indices"] and [t["frame"] for t in frames]==g["frames"] and
             set(g["outputs"])=={REC}|{t["file"] for t in frames},"wrong exact native shard")
        for row in frames:
            i=row["film_index"];expected=f"Yoshino-Open-Sky-{i:04d}.png"
            need(i not in seen and 0<=i<len(FRAMES) and FRAMES[i]==row["frame"] and row["file"]==expected and row["sha256"] not in digests,
                 "duplicate, wrong, missing or fake native timestamp")
            p=bounded(out/expected,4_000_000);n=g["outputs"][expected]
            need(p.stat().st_size==n["bytes"]==row["bytes"] and sha(p)==n["sha256"]==row["sha256"],"frame bytes differ from guarded output")
            with p.open("rb") as f:k=f.read(24)
            need(k[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack_from(">II",k,16)==(W,H),"unexpected native PNG")
            seen[i]=(p,row.copy());digests.add(row["sha256"])
    need(set(seen)==set(range(len(FRAMES))),"full 288 native-frame set not yet available")
    return [seen[i] for i in range(len(FRAMES))],len(guard_set)
def configure_process():
    cpus=sorted(os.sched_getaffinity(0));need(len(cpus)>=2,"two cores required")
    os.sched_setaffinity(0,set(cpus[:2]))
    for k,v in ((resource.RLIMIT_FSIZE,36_000_000),(resource.RLIMIT_AS,2*1024**3),(resource.RLIMIT_CPU,85),(resource.RLIMIT_CORE,0)):
        resource.setrlimit(k,(v,v))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--blend-sha",required=True)
    p.add_argument("--batch",action="append",nargs=3,metavar=("OUTPUT","STATE","RECEIPT_SHA"),required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    need(len(a.blend_sha)==64 and a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()),"fresh film output only")
    for q,h in TOOLS.items():need(sha(q)==h,"local signed encoder/probe pin")
    rows,n=checked_chunks(a)
    hold=a.out/"Yoshino-Open-Sky-incomplete-staging.mp4.part"
    argv=["/usr/bin/ffmpeg","-nostdin","-hide_banner","-loglevel","error","-n","-protocol_whitelist","pipe,file",
          "-f","image2pipe","-framerate",str(FPS),"-c:v","png","-i","pipe:0","-map","0:v:0","-an","-sn","-dn",
          "-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-fps_mode","passthrough",
          "-threads","2","-movflags","+faststart","-f","mp4",str(hold)]
    with (a.out/"encoder-private.log").open("xb") as err:
        sub=subprocess.Popen(argv,env=ENV,stdout=subprocess.DEVNULL,stdin=subprocess.PIPE,stderr=err,
                             close_fds=True,preexec_fn=configure_process)
        try:
            for q,r in rows:
                b=q.read_bytes()
                need(hashlib.sha256(b).hexdigest()==r["sha256"],"native PNG changed during final encoding")
                sub.stdin.write(b)
            sub.stdin.close()
            need(sub.wait(timeout=100)==0,"H264 encode did not complete")
        except BaseException:
            sub.kill();sub.wait()
            raise
    z=json.loads(subprocess.check_output(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","file","-count_frames",
      "-show_entries","stream=codec_type,codec_name,width,height,nb_read_frames,r_frame_rate,avg_frame_rate:format=duration",
      "-of","json",str(hold)],env=ENV,stdin=subprocess.DEVNULL,timeout=100))
    need(len(z["streams"])==1,"only the locally authored tree footage")
    v=z["streams"][0]
    need((v["codec_type"],v["codec_name"],v["width"],v["height"],int(v["nb_read_frames"]))==("video","h264",W,H,len(FRAMES)) and
         Fraction(v["r_frame_rate"])==FPS and Fraction(v["avg_frame_rate"])==FPS and Fraction(z["format"]["duration"])==18,"actual MP4 decoded frame/rate checks")
    dst=a.out/NAME;need(not dst.exists() and 100_000<hold.stat().st_size<36_000_000,"recording output size")
    hold.rename(dst)
    with (a.out/"Yoshino-Open-Sky-Film-Receipt.json").open("x") as f:
        json.dump({"schema":"anuxeve.yoshino.open-sky-native-film.v3","file":NAME,"sha256":sha(dst),"bytes":dst.stat().st_size,
          "editable_sha256":a.blend_sha,"decoded_by_ffprobe":z,"native_count":len(rows),"verified_batch_count":n,
          "native_frames":[r for _,r in rows],"scope":"One 18-second native editorial cut, 288 unique Blender-evaluated PNGs; no frame duplication/interpolation."},
          f,sort_keys=True,indent=2)
if __name__=="__main__":main()
