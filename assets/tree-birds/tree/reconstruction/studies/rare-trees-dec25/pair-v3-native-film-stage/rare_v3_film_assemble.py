#!/usr/bin/env python3
"""Exact sanitized V3 native films only: verify complete authored-source timeline and assemble."""
import argparse,hashlib,json,os,re,resource,struct,subprocess,sys,zlib
from fractions import Fraction
from pathlib import Path
W,H,FPS,N=384,682,16,288
PLAN=("rare_v3_frame_plan.py",2042,"21a8c137a401d88d08371b3a3fdb60f90370ffe6149c44c42d157abd6e0f35f4")
RENDER_SHA="4fbf665a4fc5056ae1fc4270aa27907d5fe080f773afd21fee8558efc5567c58"
NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
STAMP="anuxeve.rare-trees.v3.guarded-native-frames"
MANIFESTS={"sweetgum":"09f47530968479b546fae8179371614eef92239f7f7dc409d5892f8e52e0f1a9","ginkgo":"918c086433c6afe4d08c10a97625b87eb199e810d2423ec1311a8dd397e44c38"}
FREC="Rare-V3-Native-Frames.json"
GREC="Rare-V3-Native-Film-Guard-Receipt.json"
TOOLS={Path("/usr/bin/ffmpeg"):"51ed6e2755d9e0a99607670e0783784be02bde417c933e7fc41ec5693b450983",Path("/usr/bin/ffprobe"):"026397cbb06826b42acfaf121526b77b4b08645ef4dd394a43ac0d0b8233f5b1"}
ENV={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","TZ":"UTC"}
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
SIG=b"\x89PNG\r\n\x1a\n"
# Preserve numerical sample/color/aspect chunks if present; no opaque ancillary content.
NUM={b"cHRM":32,b"gAMA":4,b"sRGB":1,b"sBIT":3,b"pHYs":9,b"bKGD":6}
DROP={b"tEXt",b"zTXt",b"iTXt",b"eXIf",b"tIME",b"oFFs"}
PRE=8
LIMIT=4_000_000
def digest(b):return hashlib.sha256(b).hexdigest()
def clean_png(buf):
    """Return copied retained chunks, their IDAT CRC-window SHA and filtered scanline SHA."""
    need(1024<len(buf)<LIMIT and buf.startswith(SIG),"unexpected PNG size/signature")
    p=PRE;header=False;end=False;phase=0
    output=[SIG];image=[];comp=[];meta=[];seen=set()
    while p<len(buf):
        need(p+12<=len(buf) and not end,"PNG framing or trailing data")
        n,k=struct.unpack_from(">I4s",buf,p);q=p+n+12
        need(q<=len(buf) and re.fullmatch(b"[A-Za-z][A-Za-z][A-Z][A-Za-z]",k) is not None,"PNG chunk length/type")
        payload=buf[p+8:q-4]
        need(zlib.crc32(k+payload)==struct.unpack_from(">I",buf,q-4)[0],"PNG chunk CRC mismatch")
        whole=buf[p:q];p=q
        need(header or k==b"IHDR","PNG header must be first")
        if k==b"IHDR":
            need(not header and n==13 and struct.unpack(">IIBBBBB",payload)==(W,H,8,2,0,0,0),"not the exact native RGB8 dimensions/layout")
            header=True
        elif k==b"IDAT":
            need(phase<2 and n>0,"PNG IDAT ordering")
            phase=1;image.append(whole);comp.append(payload)
        elif k==b"IEND":
            need(phase>=1 and n==0 and p==len(buf),"PNG end or appended data")
            end=True
        elif k in NUM:
            need(phase==0 and k not in seen and n==NUM[k],"unsupported numerical ancillary PNG structure")
            seen.add(k)
        elif k in DROP:
            if phase==1:phase=2
            meta.append(k.decode("ascii"));continue
        else:
            # New color profiles (including iCCP), oversized/unknown ancillary, alpha and APNG
            # are outside the proved authored PNG format. Do not export on their appearance.
            raise RuntimeError("Unexpected PNG chunk not safe to remove or publish")
        output.append(whole)
    need(end and bool(comp),"PNG missing complete image")
    stream=b"".join(comp);expected=H*(1+3*W);z=zlib.decompressobj()
    raw=z.decompress(stream,expected+1)
    need(len(raw)==expected and z.eof and not z.unused_data and not z.unconsumed_tail and
         all(raw[i]<=4 for i in range(0,expected,1+3*W)),"PNG scanlines invalid, truncated or excessive")
    return b"".join(output),digest(b"".join(image)),digest(raw),meta
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def hex64(x):return isinstance(x,str) and bool(re.fullmatch("[0-9a-f]{64}",x))
def file(p,limit):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<limit,"regular bounded verified input")
 return p
def record(b):return {"bytes":len(b),"sha256":digest(b)}
def plan():
 p=file(Path(__file__).resolve().parent/PLAN[0],10_000);b=p.read_bytes()
 need(record(b)=={"bytes":PLAN[1],"sha256":PLAN[2]},"exact immutable frame plan")
 d={};exec(compile(b,p.name,"exec"),d);return d
def checked(a,pl):
 k=a.species;master=a.master_sha;mapping=pl["FRAMES"][k]
 need(all(hex64(n) for n in (a.master_sha,a.author_receipt_sha,a.readback_sha,a.reopen_receipt_sha,a.proof_receipt_sha)),"independent exact actual V3 master, author, reopen and proof SHA pins")
 need((a.source_kind=="authored-private" and a.metadata_receipt_sha is None) or (a.source_kind=="portable-clean" and hex64(a.metadata_receipt_sha)),"explicit exact private-authored or verified portable-clean source")
 got={};orig_hashes=set();image_hashes=set();receipts=set()
 for od,sd,h in a.batch:
  o=Path(od);s=Path(sd);p=file(s/GREC,96*1024);b=p.read_bytes();j=json.loads(b)
  need(hex64(h) and h==digest(b) and h not in receipts and j["schema"]==STAMP and j["mode"]=="film" and j["species"]==k and j["result"]=="success" and j["source_unchanged"] is True and
       j["source_sha256"]==master and j["source_kind"]==a.source_kind and j["source_manifest_sha256"]==MANIFESTS[k] and j["author_receipt_sha256"]==a.author_receipt_sha and j["metadata_receipt_sha256"]==a.metadata_receipt_sha and j["source_readback_sha256"]==a.readback_sha and j["source_reopen_receipt_sha256"]==a.reopen_receipt_sha and j["art_reviewed_proof_sha256"]==a.proof_receipt_sha and
       j["renderer_sha256"]==RENDER_SHA and j["time_map_sha256"]==PLAN[2] and j["native_binary_sha256"]==NATIVE_SHA,"exact positive guarded film chain")
  receipts.add(h);q=file(o/FREC,96*1024);d=q.read_bytes();rr=json.loads(d)
  need(j["outputs"][q.name]==record(d) and rr["schema"]=="anuxeve.rare-trees.v3.native-sanitized-frames" and rr["source_sha256"]==master and rr["source_unchanged"] is True and rr["mode"]=="film" and rr["species"]==k and
       (rr["width"],rr["height"],rr["fps"],rr["samples"],rr["denoiser"])==(W,H,FPS,16,"OPENIMAGEDENOISE"),"same native frame seal")
  rows=rr["frames"];items=[(r["film_index"],r["source_frame"],r["view"]) for r in rows]
  need(1<=len(items)<=4 and [list(t) for t in items]==j["frames"] and items==pl["batch"](k,"film",items[0][0],len(items),None) and set(j["outputs"])=={FREC}|{r["file"] for r in rows} and
       {n.name for n in o.iterdir()}==set(j["outputs"]),"exact shard inventory")
  for r in rows:
   i,frame,v=r["film_index"],r["source_frame"],r["view"];name=pl["fn"](k,i,frame,v);p=file(o/name,4_000_000)
   need(0<=i<N and i not in got and mapping[i]==(frame,v) and r["file"]==name,"duplicate or different timeline frame")
   raw=p.read_bytes();q,idat,scan,rm=clean_png(raw)
   need(q==raw and rm==[] and j["outputs"][name]==r["sanitized"]==record(raw) and r["original_idat_chunks_crc_sha256"]==idat and r["same_filtered_scanline_sha256"]==scan and
        r["original"]["bytes"]>=len(raw) and hex64(r["original"]["sha256"]) and r["original"]["sha256"] not in orig_hashes and digest(raw) not in image_hashes and
        all(t.encode("ascii") in DROP for t in r["removed_chunks"]),"only genuine scrubbed original raster/unique frame")
   orig_hashes.add(r["original"]["sha256"]);image_hashes.add(digest(raw))
   need((v=="detail" and r["camera"]=="Detail | supported leaf and reproductive stations" and r["macro"]["reference_source_frame"]==pl["DETAIL_REF"][k]) or
        (v=="full" and r["macro"] is None and r["camera"]=="Portrait | tracking one same rooted specimen"),"native camera scope mismatch")
   need(r["native_peak_leaf_instances"] is None,"film row is not a repeated optical scout")
   got[i]=(p,{**r,"guard_receipt_sha256":h})
 need(set(got)==set(range(N)),"the complete 288 actual frames are not available")
 ordered=[got[i] for i in range(N)];micro=[r["macro"] for _,r in ordered if r["view"]=="detail"]
 need(len(micro)==16 and len({(m["evaluated_parent"],tuple(m["stable_instance_persistent_id"]),m["reference_source_frame"]) for m in micro})==1,"matchedbody close-in insert switched attached source")
 return ordered,len(receipts),master
def conf():
 cpus=sorted(os.sched_getaffinity(0));need(len(cpus)>=2,"two encoder cores")
 os.sched_setaffinity(0,set(cpus[:2]))
 for k,v in ((resource.RLIMIT_FSIZE,36_000_000),(resource.RLIMIT_AS,2*1024**3),(resource.RLIMIT_CPU,120),(resource.RLIMIT_CORE,0)):
  resource.setrlimit(k,(v,v))
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("sweetgum","ginkgo"),required=True)
 p.add_argument("--source-kind",choices=("authored-private","portable-clean"),required=True)
 for k in ("master-sha","author-receipt-sha","readback-sha","reopen-receipt-sha","proof-receipt-sha"):p.add_argument("--"+k,required=True)
 p.add_argument("--metadata-receipt-sha")
 p.add_argument("--batch",action="append",nargs=3,metavar=("SANITIZED_OUT","PRIVATE_STATE","GUARDED_RECEIPT_SHA"),required=True);p.add_argument("--out",type=Path,required=True)
 a=p.parse_args();need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()),"fresh film output")
 for q,h in TOOLS.items():need(sha(q)==h,"exact host encoder/probe")
 rows,count,master=checked(a,plan())
 temp=a.out/"Native-Film-incomplete-staging.mp4.part";log=a.out/"encoder-private.log"
 argv=["/usr/bin/ffmpeg","-nostdin","-hide_banner","-loglevel","error","-n","-protocol_whitelist","pipe,file","-f","image2pipe","-framerate",str(FPS),"-c:v","png","-i","pipe:0",
       "-map","0:v:0","-map_metadata","-1","-an","-sn","-dn","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-fps_mode","passthrough","-threads","2","-movflags","+faststart","-f","mp4",str(temp)]
 with log.open("xb") as f:
  s=subprocess.Popen(argv,env=ENV,stdout=subprocess.DEVNULL,stdin=subprocess.PIPE,stderr=f,close_fds=True,preexec_fn=conf)
  try:
   for q,row in rows:
    b=q.read_bytes();need(record(b)==row["sanitized"],"native PNG changed during assembly")
    s.stdin.write(b)
   s.stdin.close();need(s.wait(timeout=150)==0,"video encoder failed")
  except BaseException:s.kill();s.wait();raise
 z=json.loads(subprocess.check_output(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","file","-count_frames",
      "-show_entries","stream=codec_type,codec_name,width,height,nb_read_frames,r_frame_rate,avg_frame_rate:format=duration","-of","json",str(temp)],env=ENV,stdin=subprocess.DEVNULL,timeout=100))
 need(len(z["streams"])==1,"silent native-only footage")
 t=z["streams"][0];need((t["codec_type"],t["codec_name"],t["width"],t["height"],int(t["nb_read_frames"]))==("video","h264",W,H,N) and
      Fraction(t["r_frame_rate"])==Fraction(t["avg_frame_rate"])==FPS and Fraction(z["format"]["duration"])==18,"all actual native frames decode at exactly 16 fps and 18 seconds")
 name="American-Sweetgum-Crown-of-Embers-V3-Native.mp4" if a.species=="sweetgum" else "Autumn-Gold-Ginkgo-A-Canopy-of-Gold-V3-Native.mp4"
 out=a.out/name;need(not out.exists() and 100000<temp.stat().st_size<36_000_000,"bounded native film");temp.rename(out)
 with (a.out/"Rare-V3-Final-Film-Receipt.json").open("x") as f:json.dump({"schema":"anuxeve.rare-trees.v3.native-film","species":a.species,"file":out.name,"bytes":out.stat().st_size,"sha256":sha(out),
       "native_master_sha256":master,"native_source_kind":a.source_kind,"native_source_manifest_sha256":MANIFESTS[a.species],"native_author_receipt_sha256":a.author_receipt_sha,"native_metadata_receipt_sha256":a.metadata_receipt_sha,
       "native_reopen_receipt_sha256":a.reopen_receipt_sha,"native_readback_sha256":a.readback_sha,
       "native_art_proof_sha256":a.proof_receipt_sha,"native_frames":len(rows),"guarded_shards":count,"decoded":z,"exact_rendered_samples":[r for _,r in rows],
       "scope":"Exactly 288 distinct original native evaluated renders, 18 s silent native motion, metadata-sanitized PNGs with exact IDAT, no substituted stills or interpolation."},f,sort_keys=True,indent=2)
if __name__=="__main__":main()
