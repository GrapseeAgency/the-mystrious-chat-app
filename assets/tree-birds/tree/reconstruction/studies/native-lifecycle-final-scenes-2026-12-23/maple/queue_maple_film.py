"""Guard and verify one 22.50s film after its exact official f484 proof is reviewed."""
import hashlib,importlib.util,json,os,re,resource,shutil,signal,struct,subprocess,sys,time
from pathlib import Path
BASE_GUARD_SHA="37e059d1993e4891229a226e34496acda5d814b6bad858c668f0c3c5cbb7adc0"
FF=Path("/usr/bin/ffmpeg")
FP=Path("/usr/bin/ffprobe")
EXT={FF:"51ed6e2755d9e0a99607670e0783784be02bde417c933e7fc41ec5693b450983", FP:"026397cbb06826b42acfaf121526b77b4b08645ef4dd394a43ac0d0b8233f5b1"}
PINS=("guard_finish_maple.py","render_maple_film.py","queue_maple_film.py")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def bound(log,argv,env,out,guard,cpu,max_s,stall,files=False):
    clock=time.monotonic;start=last=clock();pmax=0;minimum=guard.host();at=0;reason=None
    with log.open("xb") as lk:
        p=subprocess.Popen(argv,stdout=lk,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
            env=env,cwd=out,close_fds=True,start_new_session=True,preexec_fn=lambda:guard.no_network_2cpu(cpu))
        while p.poll() is None:
            now=clock()
            try:
                lines=Path(f"/proc/{p.pid}/status").read_text().splitlines()
                hwm=max(int(x.split()[1]) for x in lines if x.startswith(("VmRSS:","VmHWM:")))
                pmax=max(pmax,hwm)
            except (FileNotFoundError,ValueError):pass
            minimum=min(minimum,guard.host());size=lk.tell()
            if size!=at:at,last=size,now
            if pmax>guard.RSS_KIB:reason="RSS_CAP"
            elif minimum<guard.HOST_FLOOR:reason="HOST_RESERVE"
            elif now-start>max_s:reason="TIMEOUT"
            elif now-last>stall:reason="STALL"
            elif size>24*2**20:reason="LOG_CAP"
            elif files and shutil.disk_usage(out).free<768*2**20:reason="DISK_RESERVE"
            if reason:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                break
            time.sleep(.45)
        rc=p.wait()
    rec={"rc":rc,"hold":reason,"rss_kib":pmax,"host_floor_kib":minimum,"seconds":round(clock()-start,2)}
    if rc or reason:print(json.dumps(rec,sort_keys=True),flush=True)
    need(rc==0 and not reason,"NATIVE_FILM_PROCESS_HOLD")
    return rec
def main():
    need(len(sys.argv)==6,"PINNED_V5_BLEND ACCEPTED_V5_PNG APPROVAL_JSON APPROVAL_SHA FRESH_OUTPUT")
    scene,proof,permit,output=[Path(a).absolute() for a in (sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[5])]
    code=Path(__file__).resolve().parent
    need(permit.is_file() and 0<permit.stat().st_size<8192 and sha(permit)==sys.argv[4],"independent exact run approval")
    d=json.loads(permit.read_text())
    need(d.get("scope")=="maple-v5-native-film-360x16" and set(d["source_scripts"])==set(PINS),"exact new film scope and pin set")
    need(d["source_scripts"]["guard_finish_maple.py"]==BASE_GUARD_SHA and all(sha(code/f)==h for f,h in d["source_scripts"].items()),"source pins")
    need(0<scene.stat().st_size<24*2**20 and not scene.is_symlink() and sha(scene)==d["approved_v5_blend_sha256"] and
         0<proof.stat().st_size<2*2**20 and not proof.is_symlink() and sha(proof)==d["independently_viewed_f484_sha256"],"exact accepted V5 scene and proof")
    need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),"new outputs only")
    spec=importlib.util.spec_from_file_location("maple_never_launch_import",code/"guard_finish_maple.py")
    g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    lib=g.BIN.parent/"lib"
    def runtime():
        return sha(g.BIN)==g.BIN_SHA and all(sha(lib/n)==h for n,h in g.OIDN.items()) and (lib/"libOpenImageDenoise.so.2").resolve(strict=True)==lib/"libOpenImageDenoise.so.2.3.0" and all(sha(p)==h for p,h in EXT.items())
    need(runtime() and shutil.disk_usage(output.parent).free>=2*2**30,"exact Blender/OIDN/encoder and disk preflight")
    cpu=sorted(os.sched_getaffinity(0))[:2];need(len(cpu)==2 and g.host()>=g.MIN_GO,"exact host preflight")
    output.mkdir(mode=0o700);frames=output/"exact_native_frames";frames.mkdir(mode=0o700)
    home=output/"isolated_home";home.mkdir(mode=0o700)
    env={"PATH":"/usr/bin:/bin","HOME":str(home),"XDG_CONFIG_HOME":str(home),"BLENDER_USER_CONFIG":str(home),
        "BLENDER_USER_SCRIPTS":str(home),"TMPDIR":str(home),"LANG":"C.UTF-8","OMP_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"2"}
    b=[str(g.BIN),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17",
       "--python",str(code/"render_maple_film.py"),"--",str(scene),str(frames)]
    nr=bound(output/"native-private.log",b,env,output,g,cpu,4500,115,True)
    need(sha(scene)==d["approved_v5_blend_sha256"],"authored scene unchanged after render")
    expected=["%04d.png"%n for n in range(360)];need(sorted(x.name for x in frames.iterdir())==expected,"exact native frame indices")
    order=hashlib.sha256()
    for j,n in enumerate(expected):
        p=frames/n
        need(p.is_file() and not p.is_symlink() and 1000<p.stat().st_size<=2*2**20,"bounded PNG carrier")
        with p.open("rb") as png:
            header=png.read(29)
        need(header[:16]==b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" and struct.unpack(">IIBB",header[16:26])==(312,676,8,2),"exact RGB portrait dimensions")
        order.update(struct.pack(">ii",j,2*j+1)+bytes.fromhex(sha(p)))
    tmp=output/"Maple-Native-Lifecycle.unsealed.mp4";final=output/"Maple-Through-Its-Years-Native.mp4"
    e=[str(FF),"-nostdin","-n","-xerror","-threads","2","-framerate","16","-start_number","0","-i",str(frames/"%04d.png"),
       "-frames:v","360","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-threads","2","-movflags","+faststart",str(tmp)]
    er=bound(output/"encode-private.log",e,env,output,g,cpu,220,115)
    q=[str(FP),"-v","error","-count_frames","-show_entries","stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames,duration","-of","json",str(tmp)]
    probe=subprocess.run(q,timeout=90,cwd=output,env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True,close_fds=True,
                         preexec_fn=lambda:g.no_network_2cpu(cpu))
    streams=json.loads(probe.stdout)["streams"];need(len(streams)==1,"exactly one silent video stream")
    need(streams[0]=={"codec_name":"h264","width":312,"height":676,"pix_fmt":"yuv420p","r_frame_rate":"16/1",
        "duration":"22.500000","nb_read_frames":"360"},"decode/frame clock")
    dr=bound(output/"decode-private.log",[str(FF),"-nostdin","-v","error","-xerror","-threads","2","-i",str(tmp),
        "-map","0:v:0","-f","null","-"],env,output,g,cpu,110,106)
    need(sha(scene)==d["approved_v5_blend_sha256"] and sha(proof)==d["independently_viewed_f484_sha256"] and runtime(),"reviewed immutable native, proof and tools")
    need(not final.exists() and 1000<tmp.stat().st_size<128*2**20,"bounded verified film")
    tmp.rename(final)
    r={"video_sha256":sha(final),"bytes":final.stat().st_size,"source_scene_sha256":sha(scene),"approved_proof_sha256":sha(proof),
        "ordered_source_native_frames_sha256":order.hexdigest(),"source_frames":"1..719 step 2","fps":16,
        "resolution":[312,676],"frame_count":360,"seconds":22.50,"media_render":nr,"encode":er,"decode":dr,
        "scope":"new authored full native Blender lifecycle, no original master evaluation or app integration"}
    (output/"maple-film-receipt.json").write_text(json.dumps(r,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(json.dumps(r,sort_keys=True),flush=True)
if __name__=="__main__":main()
