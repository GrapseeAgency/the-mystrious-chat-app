"""Exact accepted native Maple film; pin each shard and join only 360 real RGB frames."""
import argparse, hashlib, importlib.util, json, os, shutil, signal, struct, subprocess, time, zlib
from pathlib import Path
W,H,N,FPS=312,676,360,16
SCENE_SHA="fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012"
PROOF_SHA="d33b6f3363ea0ab3437048fcdc483d6b485258a67d03dfab0d12319627bfac68"
SCENE_BYTES=7548506
PROOF_BYTES=493016
PUBLIC_PROOF_SHA="f311653530129762cfc5c24c9d6339759923f71a7ca09daf5731cc08413ed7a7"
PUBLIC_PROOF_BYTES=492507
PUBLIC_PROOF_IDAT_SHA="03ca525c16c4c9b086fd69b68e4516c68207b9e7014354ca6647cf936697d545"
PNG_SIG=b"\x89PNG\r\n\x1a\n"
PNG_PRESERVE={b"IHDR",b"IDAT",b"IEND",b"oFFs",b"pHYs",b"cHRM",b"gAMA",b"sRGB",b"sBIT"}
PNG_DROP={b"tEXt",b"zTXt",b"iTXt",b"eXIf"}
RENDER_SHA="5896cd4e1cbb6a35608199c02d84f713da7ff5d9db8b386e687e66530099ce69"
GUARD_SHA="37e059d1993e4891229a226e34496acda5d814b6bad858c668f0c3c5cbb7adc0"
FMT="anuxeve-maple-v5-native-film-shard.v1"
ACK="approved-maple-v5-native-film"
MAX_FRAME=2**21
FF,FP=Path("/usr/bin/ffmpeg"),Path("/usr/bin/ffprobe")
CODE=Path(__file__).resolve().parent

def need(ok,msg):
    if not ok:raise ValueError(msg)
def ordinary(p):
    return not p.is_symlink() and p.is_file()
def sha(p):
    with p.open("rb") as r:return hashlib.file_digest(r,"sha256").hexdigest()
def matches(p,expected,bytes_=None):
    return ordinary(p) and (bytes_ is None or p.stat().st_size==bytes_) and sha(p)==expected
def guard():
    g=CODE/"guard_finish_maple.py"
    need(matches(g,GUARD_SHA),"approved isolation guard")
    sp=importlib.util.spec_from_file_location("maple_offline_isolation",g)
    o=importlib.util.module_from_spec(sp);sp.loader.exec_module(o);return o
def guarded_runtime(d,g):
    native=d/"blender";lib=d/"lib"
    need(matches(native,g.BIN_SHA,149268904),"exact official Blender binary pin")
    need(all(matches(lib/n,h) for n,h in g.OIDN.items()) and
         (lib/"libOpenImageDenoise.so.2").resolve(strict=True)==lib/"libOpenImageDenoise.so.2.3.0",
         "exact three CPU OIDN components and soname")
    return native
def inputs(s,p,proof_kind):
    need(matches(s,SCENE_SHA,SCENE_BYTES),"exact accepted V5 scene")
    if proof_kind=="local-raw":
        need(matches(p,PROOF_SHA,PROOF_BYTES),"exact local-only proof")
        got,content=clean_png(p.read_bytes(),False)
        need(content==PUBLIC_PROOF_IDAT_SHA,"same approved local proof pixel carrier")
        return PROOF_SHA
    need(proof_kind=="public-reviewed" and matches(p,PUBLIC_PROOF_SHA,PUBLIC_PROOF_BYTES),"exact published reviewed proof without text")
    _,content=clean_png(p.read_bytes(),False)
    need(content==PUBLIC_PROOF_IDAT_SHA,"same independently reviewed public proof pixel carrier")
    return PUBLIC_PROOF_SHA
def clean_png(raw,strict):
    need(1000<len(raw)<=MAX_FRAME and raw[:8]==PNG_SIG,"bounded PNG")
    off=8;preserved=bytearray(PNG_SIG); ids=hashlib.sha256();count=0;seen_end=False;idat_closed=False
    while off<len(raw):
        need(not seen_end and off+12<=len(raw),"strict PNG chunk boundaries")
        size,t=struct.unpack(">I4s",raw[off:off+8]);stop=off+size+12
        need(stop<=len(raw),"bounded PNG chunk")
        payload=raw[off+8:stop-4]
        need(zlib.crc32(t+payload)==struct.unpack(">I",raw[stop-4:stop])[0],"PNG CRC")
        if t==b"IHDR":need(off==8 and size==13,"exact PNG header")
        elif t==b"IDAT":
            need(off>8 and not idat_closed and size>0,"contiguous real compressed pixel stream")
            count+=1;ids.update(payload)
        elif count:
            idat_closed=True
        if t==b"IEND":
            need(size==0 and stop==len(raw) and count>0,"strict PNG terminator")
            seen_end=True
        if t in PNG_PRESERVE:preserved.extend(raw[off:stop])
        else:
            need(t in PNG_DROP and not strict,"private/unsupported PNG chunk")
        off=stop
    need(seen_end,"PNG requires complete IDAT stream")
    return bytes(preserved),ids.hexdigest()
def sanitize_frames(folder,indices):
    for i in indices:
        path=folder/pn(i)
        need(ordinary(path) and 1000<path.stat().st_size<=MAX_FRAME,"bounded raw render output")
        body=path.read_bytes(); public,idat=clean_png(body,False)
        rechecked,content=clean_png(public,True)
        need(public==rechecked and idat==content,"public PNG retains exact native image bytes")
        temp=path.with_suffix(".private-cleaning")
        with temp.open("xb") as f:f.write(public)
        temp.replace(path)
def make_directory(q):
    need(q.parent.is_dir() and not q.exists() and not q.is_symlink(),"fresh output directory")
    q.mkdir(mode=0o700)
def native_context(out,g,disk=768*2**20):
    cpus=sorted(os.sched_getaffinity(0))[:2]
    need(len(cpus)==2 and g.host()>=g.MIN_GO and shutil.disk_usage(out).free>disk,"exact host/disk preflight")
    home=out/"private-home";home.mkdir(mode=0o700)
    env={"PATH":"/usr/bin:/bin","HOME":str(home),"XDG_CONFIG_HOME":str(home),"TMPDIR":str(home),
         "BLENDER_USER_CONFIG":str(home),"BLENDER_USER_SCRIPTS":str(home),"LANG":"C.UTF-8",
         "OMP_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"2","MKL_NUM_THREADS":"2"}
    return cpus,env
def proc(argv,which,out,g,cpus,env,wall,stall,limit=8*2**20):
    now=time.monotonic; start=last=now();cursor=0
    hwm=0;reserve=g.host();flag=None
    log=out/(which+"-private.log")
    with log.open("xb") as f:
        p=subprocess.Popen([str(a) for a in argv],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,
            cwd=out,env=env,start_new_session=True,close_fds=True,preexec_fn=lambda:g.no_network_2cpu(cpus))
        try:
            while p.poll() is None:
                t=now()
                try:
                    lines=Path(f"/proc/{p.pid}/status").read_text().splitlines()
                    r=[int(z.split()[1]) for z in lines if z.startswith(("VmHWM:","VmRSS:"))]
                    if r:hwm=max(hwm,max(r))
                except FileNotFoundError:pass
                reserve=min(reserve,g.host());sz=f.tell()
                if sz!=cursor:cursor=sz;last=t
                if hwm>g.RSS_KIB:flag="RSS_LIMIT"
                elif reserve<g.HOST_FLOOR:flag="HOST_RESERVE"
                elif t-start>wall:flag="DEADLINE"
                elif t-last>stall:flag="NO_PROGRESS"
                elif sz>limit:flag="LOG_LIMIT"
                elif shutil.disk_usage(out).free<256*2**20:flag="DISK_RESERVE"
                if flag:break
                time.sleep(.3)
        finally:
            if p.poll() is None:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
        rc=p.wait()
    v={"rc":rc,"hold":flag,"seconds":round(now()-start,3),"peak_rss_kib":hwm,"min_host_kib":reserve}
    print(which,json.dumps(v,sort_keys=True),flush=True)
    need(rc==0 and not flag,"bounded "+which+" failed")
    return v
def frame_receipt(p,i):
    need(ordinary(p) and 1000<p.stat().st_size<=MAX_FRAME,"exact bounded real PNG")
    b=p.read_bytes();head=b[:29]
    need(head[:16]==b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR" and struct.unpack(">IIBB",head[16:26])==(W,H,8,2),"RGB reference raster size/format")
    _,content=clean_png(b,True)
    return [i,2*i+1,len(b),hashlib.sha256(b).hexdigest(),content]
def sealed(scope,proof_id,size,idx,rows):
    return {"schema":FMT,"scope":scope,"scene_sha256":SCENE_SHA,"proof_sha256":proof_id,
            "render_sha256":RENDER_SHA,"width":W,"height":H,"fps":FPS,
            "chunk_size":size,"index":idx,"frames":rows}
def pn(i):return f"{i:04d}.png"
def shard(i):return f"maple-shard-{i:02d}"
def check_shape(size,idx):
    need(size in (6,36) and 0<=idx<N//size and N%size==0,"bounded exact chunk size/index")
    return idx*size,(idx+1)*size
def render(a,g):
    proof_id=inputs(a.scene,a.proof,a.proof_kind)
    code=CODE/"render_maple_film_chunk.py";need(matches(code,RENDER_SHA),"exact Blender render script")
    r=a.runtime.resolve(strict=True);exe=guarded_runtime(r,g)
    start,stop=check_shape(a.chunk_size,a.index)
    out=a.output.absolute()
    make_directory(out);cpus,env=native_context(out,g)
    unpublished=out/"working";unpublished.mkdir(mode=0o700);png=unpublished/"frames";png.mkdir(mode=0o700)
    proc([exe,"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",code,
          "--",a.scene.absolute(),png,start,stop],"native",out,g,cpus,env,200 if a.chunk_size==6 else 690,115)
    expected=[pn(i) for i in range(start,stop)]
    need(sorted(q.name for q in png.iterdir())==expected,"all unique exact source indices")
    sanitize_frames(png,range(start,stop))
    rows=[frame_receipt(png/pn(i),i) for i in range(start,stop)]
    need(len({q[4] for q in rows})==len(rows),"no exactly duplicated pixels carrier")
    proof_id=inputs(a.scene,a.proof,a.proof_kind);need(matches(code,RENDER_SHA) and guarded_runtime(r,g)==exe,"immutable rendering inputs and tools after child")
    (unpublished/"complete.json").write_text(json.dumps(sealed(a.scope,proof_id,a.chunk_size,a.index,rows),sort_keys=True)+"\n")
    unpublished.rename(out/shard(a.index))
    print("SEALED_NATIVE_SHARD",shard(a.index),len(rows),flush=True)
def assemble(a,g):
    proof_id=inputs(a.scene,a.proof,a.proof_kind)
    base=a.shards.absolute();out=a.output.absolute()
    need(base.is_dir() and not base.is_symlink() and a.chunk_size in (6,36),"exact batch directory")
    need(all(ordinary(p) and os.access(p,os.X_OK) for p in (FF,FP)),"standard FFmpeg executable and probe")
    ff={p.name:sha(p) for p in (FF,FP)}
    count=N//a.chunk_size
    need(sorted(p.name for p in base.iterdir())==[shard(i) for i in range(count)],"all sealed shards exactly once")
    make_directory(out);cpus,env=native_context(out,g,1250*2**20)
    frames=out/"verified_frames";frames.mkdir(mode=0o700);order=hashlib.sha256(); digests=set()
    for i in range(count):
        start,stop=check_shape(a.chunk_size,i);s=base/shard(i)
        need(s.is_dir() and not s.is_symlink() and sorted(q.name for q in s.iterdir())==["complete.json","frames"],"strict shard allowlist")
        r=s/"complete.json";png=s/"frames"
        need(ordinary(r) and 500<r.stat().st_size<16384 and png.is_dir() and not png.is_symlink(),"bounded shard metadata")
        need(sorted(p.name for p in png.iterdir())==[pn(j) for j in range(start,stop)],"exact non-overlapping shard frame set")
        rows=[frame_receipt(png/pn(j),j) for j in range(start,stop)]
        need(json.loads(r.read_text())==sealed(a.scope,proof_id,a.chunk_size,i,rows),"all bytes, source clock, code and seal verified")
        for j,f,n,h,content in rows:
            need(content not in digests,"no duplicated native pixel stream")
            digests.add(content);order.update(struct.pack(">ii",j,f)+bytes.fromhex(h))
            p=frames/pn(j)
            shutil.copyfile(png/pn(j),p)
            need(p.stat().st_size==n and sha(p)==h,"ordered assembly bytes")
    temp=out/"unsealed.mp4";result=out/"final-publish";make_directory(result)
    er=proc([FF,"-nostdin","-n","-xerror","-threads","2","-framerate",FPS,"-start_number",0,
             "-i",frames/"%04d.png","-frames:v",N,"-c:v","libx264","-preset","medium","-crf","18",
             "-pix_fmt","yuv420p","-threads","2","-movflags","+faststart",temp],"encode",out,g,cpus,env,240,125)
    probe=subprocess.run([str(FP),"-v","error","-count_frames","-show_entries",
        "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames,duration","-of","json",str(temp)],
        timeout=120,cwd=out,env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True,close_fds=True,
        preexec_fn=lambda:g.no_network_2cpu(cpus))
    need(json.loads(probe.stdout)["streams"]==[{"codec_name":"h264","width":W,"height":H,"pix_fmt":"yuv420p",
           "r_frame_rate":"16/1","duration":"22.500000","nb_read_frames":"360"}],"actual fully counted exact one-stream film")
    dr=proc([FF,"-nostdin","-v","error","-xerror","-threads","2","-i",temp,"-map","0:v:0","-f","null","-"],
        "decode",out,g,cpus,env,115,110)
    need(all(sha(p)==ff[p.name] for p in (FF,FP)) and len(digests)==N and 1000<temp.stat().st_size<=128*2**20,"exact final validated bytes")
    proof_id=inputs(a.scene,a.proof,a.proof_kind)
    final=result/"Maple-Through-Its-Years-Native.mp4";temp.rename(final)
    serial={"schema":"anuxeve-maple-v5-native-film.v1","scene_sha256":SCENE_SHA,"approved_f484_sha256":proof_id,"approved_f484_idat_sha256":PUBLIC_PROOF_IDAT_SHA,
            "render_source_sha256":RENDER_SHA,"queue_sha256":sha(Path(__file__).resolve()),"guard_sha256":GUARD_SHA,
            "ordered_original_png_sha256":order.hexdigest(),"unique_original_frames":N,"output_sha256":sha(final),
            "output_bytes":final.stat().st_size,"fps":FPS,"duration_s":22.5,"size_px":[W,H],
            "source_frame_range":[1,719,2],"encoder_binary_sha256":ff,"verification":{"encode":er,"full_h264_decode":dr},
            "scope":"Additive authored native Blender scene playback. Exact samples, no frame interpolation, no original master or app claim."}
    (result/"maple-film-receipt.json").write_text(json.dumps(serial,sort_keys=True,indent=2)+"\n")
    print("SEALED_NATIVE_FILM",json.dumps(serial,sort_keys=True),flush=True)
def main():
    p=argparse.ArgumentParser()
    modes=p.add_subparsers(dest="mode",required=True)
    for mode in ("render","assemble"):
        q=modes.add_parser(mode)
        for n in ("scene","proof","output"):q.add_argument("--"+n,required=True,type=Path)
        q.add_argument("--scope",choices=[ACK],required=True)
        q.add_argument("--proof-kind",required=True,choices=["local-raw","public-reviewed"])
        q.add_argument("--chunk-size",required=True,type=int,choices=[6,36])
        if mode=="render":
            q.add_argument("--index",required=True,type=int)
            q.add_argument("--runtime",required=True,type=Path)
        else:q.add_argument("--shards",required=True,type=Path)
    a=p.parse_args();g=guard();(render if a.mode=="render" else assemble)(a,g)
if __name__=="__main__":main()
