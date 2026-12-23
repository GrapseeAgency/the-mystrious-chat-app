"""Exact 18-second Wisteria film: one approved render shard or verify complete shards."""
import argparse,ast,hashlib,json,os,selectors,shutil,signal,struct,subprocess,time,zlib
from pathlib import Path

H=Path(__file__).resolve().parent
SCENE="a5755deb1b941b8ce5a3d7c118366dd4e15377087f40bc335caa6d0ec643336e"
SCENE_NAME="Wisteria-Orchard-Native-Lifecycle-v3.blend"
RENDER="12d810f2c95e5085d06397e7faa91396e9adaa01169b3ca4336e286e446880bd"
GUARD="6d6194e96f45bdd15e2321abbb8bf6eaa244e15aa2a9ba103a6d88bd10c6a542"
NATIVE=(
 ("blender",149268904,"23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"),
 ("lib/libOpenImageDenoise.so.2.3.0",115272,"008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8"),
 ("lib/libOpenImageDenoise_core.so.2.3.0",46988104,"09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64"),
 ("lib/libOpenImageDenoise_device_cpu.so.2.3.0",527928,"5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c"),
)
FRAME_MAX=3*2**20
LOG_PER_FRAME=512*1024
WIDTH=384;HEIGHT=682;COUNT=288;STRIDE=5;FPS=16
SUM_MAX=COUNT*FRAME_MAX

def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def read(p,maximum):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=maximum,p.name+" invalid/bounded input")
 return p.read_bytes()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p,maximum):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=maximum,p.name+" invalid/bounded input")
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def shard(n):
 need(0<=n<(COUNT+STRIDE-1)//STRIDE,"Unknown film shard")
 return n*STRIDE,min(STRIDE,COUNT-n*STRIDE)
def frame_map():
 p=H/"render_orchard_v3.py";b=read(p,32*1024)
 need(digest(b)==RENDER,"Exact verified Blender render entry required")
 f=next(n for n in ast.parse(b).body if isinstance(n,ast.FunctionDef) and n.name=="film_map")
 var={};exec(compile(ast.Module(body=[f],type_ignores=[]),str(p),"exec"),var)
 m=[var["film_map"](i) for i in range(COUNT)]
 need(1==m[0]<m[-1]==809 and m[99]==272 and all(a<b for a,b in zip(m,m[1:])),"Exact growth timeline")
 return m
def png(path, native=False):
 # Bounded whole-PNG CRC walk, exact native RGB resolution, no trailing bytes or metadata chunks.
 data=read(path,FRAME_MAX);need(data[:8]==bytes.fromhex("89504e470d0a1a0a"),"PNG header")
 ofs=8;kinds=[];clean=[data[:8]]
 safe=(b"IHDR",b"IDAT",b"IEND",b"sRGB",b"gAMA",b"cHRM")
 source_metadata=(b"pHYs",b"tIME",b"iTXt",b"tEXt",b"iCCP",b"sBIT",b"bKGD",b"eXIf",b"oFFs",b"zTXt",b"pCAL")
 while ofs<len(data):
  need(ofs+12<=len(data),"Truncated PNG chunk")
  siz=struct.unpack_from(">I",data,ofs)[0];k=data[ofs+4:ofs+8];end=ofs+12+siz
  need(end<=len(data) and (k in safe or (native and k in source_metadata)),
       "Unexpected PNG structure")
  need(zlib.crc32(data[ofs+4:end-4])==struct.unpack_from(">I",data,end-4)[0],"PNG CRC mismatch")
  if k==b"IHDR":
   need(not kinds and siz==13 and struct.unpack(">IIBBBBB",data[ofs+8:end-4])==(WIDTH,HEIGHT,8,2,0,0,0),"Unexpected PNG dimensions/colors")
  elif k==b"IEND":need(siz==0 and end==len(data),"Unexpected PNG trailer")
  if k in safe:clean.append(data[ofs:end])
  kinds.append(k);ofs=end
 need(kinds[0]==b"IHDR" and kinds[-1]==b"IEND" and kinds.count(b"IHDR")==1 and b"IDAT" in kinds,"Unsealed PNG")
 return (len(data),digest(data),b"".join(clean)) if native else (len(data),digest(data))
def receipt(folder,n,mapping,native=False):
 need(folder.is_dir() and not folder.is_symlink(),"Missing exact shard directory")
 first,count=shard(n)
 expected={"receipt.json",*(f"v3-{i:04d}.png" for i in range(first,first+count))}
 need({x.name for x in folder.iterdir()}==expected,"Missing or extra output from shard")
 receipt=json.loads(read(folder/"receipt.json",16*1024))
 need({k:receipt.get(k) for k in ("width","height","samples","source_sha256","real_output_fps","mode")}
      ==dict(width=WIDTH,height=HEIGHT,samples=16,source_sha256=SCENE,real_output_fps=FPS,mode="film"),
      "Renderer receipt identity")
 rows=receipt["frames"];need(len(rows)==count,"Short shard")
 for i,r in zip(range(first,first+count),rows):
  name=f"v3-{i:04d}.png";p=folder/name
  need((r["film_index"],r["source_frame"],r["file"])==(i,mapping[i],name),"Frame ordering/identity mismatch")
  proof=png(p,native)
  need(proof[:2]==(r["bytes"],r["sha256"]),"Actual frame bytes disagree")
  if not native:need(r.get("native_png_sha256") and len(r["native_png_sha256"])==64,"Missing raw native PNG identity")
 return rows
def guard():
 p=H/"supervise_additive_native.py";raw=read(p,32768)
 need(digest(raw)==GUARD,"Exact exercised no-network launch helper")
 t={"__name__":"pinned_guard_only"};exec(compile(raw,str(p),"exec"),t)
 need((t["RSS"],t["FLOOR"],t["HEAD"],t["VA"],t["ALL"])==(2621440,1450000,5700000,6*2**30,180),"Hard resource limits")
 return t
def verify_inputs(scene,rt):
 need(scene.name==SCENE_NAME and scene.stat().st_size==8755176 and sha(scene,8755176)==SCENE,"Wrong exact additive v3 scene")
 need(rt.is_dir() and not rt.is_symlink(),"Expected official local runtime")
 need(all((rt/p).stat().st_size==n and sha(rt/p,n)==d for p,n,d in NATIVE),"Wrong Blender/OIDN binary")
 od=rt/"lib";a=od/"libOpenImageDenoise.so.2";b=od/"libOpenImageDenoise.so"
 need(a.is_symlink() and b.is_symlink() and a.resolve()==b.resolve()==od/"libOpenImageDenoise.so.2.3.0","Unverified OIDN loader path")
def render(a):
 need(a.scope=="reviewed-wisteria-orchard-v3-film-shard-one-attempt","Separate authorized film scope")
 mapping=frame_map();first,count=shard(a.shard)
 scene=a.scene.absolute();rt=a.runtime.absolute();out=a.out.absolute()
 verify_inputs(scene,rt)
 need(out.name==f"shard-{a.shard:02d}" and out.parent.is_dir() and not out.parent.is_symlink()
      and not out.exists() and not out.is_symlink(),"Fresh bounded shard destination")
 t=guard();mem=t["mem"];h=mem(Path("/proc/meminfo"),"MemAvailable:")
 need(h>=t["HEAD"] and shutil.disk_usage(out.parent).free>=512*2**20,"Fresh host/disk floors")
 # State lives outside the exported image directory. A crash never marks a shard complete.
 out.mkdir(mode=0o700);scratch=out/"scratch";scratch.mkdir(mode=0o700)
 dest=out/"frames";dest.mkdir(mode=0o700)
 env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","HOME":str(scratch),"TMPDIR":str(scratch),
      "XDG_CONFIG_HOME":str(scratch),"XDG_CACHE_HOME":str(scratch),"BLENDER_USER_CONFIG":str(scratch)}
 cmd=[str(rt/"blender"),"--background","--factory-startup","--disable-autoexec","--threads","2",
      "--python-exit-code","17","--python",str(H/"render_orchard_v3.py"),"--","film",str(scene),SCENE,str(dest),
      "--first",str(first),"--count",str(count)]
 start=time.monotonic();deadline=start+t["ALL"];progress=start+10
 process=None;peak=total=since=seen=0;floor=h;pending=tail=b"";ok=False
 try:
  process=t["launch"](cmd,scratch,env,FRAME_MAX)
  with selectors.DefaultSelector() as sel:
   sel.register(process.stdout,selectors.EVENT_READ)
   while sel.get_map() or process.poll() is None:
    now=time.monotonic()
    need(now<deadline,"180s shard cap")
    try:peak=max(peak,mem(Path(f"/proc/{process.pid}/status"),"VmRSS:"))
    except FileNotFoundError:pass
    floor=min(floor,mem(Path("/proc/meminfo"),"MemAvailable:"))
    need(peak<=t["RSS"] and floor>=t["FLOOR"],"Native memory guard")
    if now>=progress:
     print(json.dumps(dict(shard=a.shard,complete_frames=seen,rss_kib=peak,elapsed=round(now-start,2))),flush=True)
     progress=now+10
    for key,_ in sel.select(.12):
     block=os.read(key.fd,8192)
     if not block:sel.unregister(key.fileobj);continue
     total+=len(block);since+=len(block);tail=(tail+block)[-8192:]
     need(total<=count*LOG_PER_FRAME+65536 and since<=LOG_PER_FRAME+8192,"Bounded native diagnostics")
     *lines,pending=(pending+block).replace(b"\r",b"\n").split(b"\n");pending=pending[-8192:]
     for line in lines:
      if line.startswith(b"V3_RENDER_FRAME "):
       row=json.loads(line.split(b" ",1)[1])
       need(seen<count and row["film_index"]==first+seen and row["source_frame"]==mapping[first+seen],"Wrong native live progress")
       seen+=1;since=len(pending)
  need(process.wait(timeout=max(.05,deadline-time.monotonic()))==0 and time.monotonic()<deadline and seen==count,"Native shard incomplete")
  rows=receipt(dest,a.shard,mapping,native=True)
  # The genuine art's first proof included a PNG File text chunk with a local
  # path. Never publish native metadata. Keep every original compressed IDAT
  # byte in order; carry its native checksum only, and discard source metadata.
  rawinfo=json.loads(read(dest/"receipt.json",16*1024))
  clean=out/"audited";clean.mkdir(mode=0o700)
  for row in rows:
   _,native_sha,stripped=png(dest/row["file"],native=True)
   final=clean/row["file"];final.write_bytes(stripped)
   row["native_png_sha256"]=native_sha
   row["bytes"],row["sha256"]=png(final)
  rawinfo["frames"]=rows
  (clean/"receipt.json").write_text(json.dumps(rawinfo,sort_keys=True)+"\n")
  shutil.rmtree(dest);clean.rename(dest)
  rows=receipt(dest,a.shard,mapping)
  verify_inputs(scene,rt)
  report=dict(index=a.shard,receipt_sha256=sha(dest/"receipt.json",16*1024),scene_sha256=SCENE,
              renderer_sha256=RENDER,peak_rss_kib=peak,minimum_host_kib=floor,
              raw_log_bytes=total,elapsed=round(time.monotonic()-start,3),bytes=sum(r["bytes"] for r in rows))
  with (out/"complete.json").open("x") as f:json.dump(report,f,sort_keys=True)
  print(json.dumps(report,sort_keys=True),flush=True);ok=True
 finally:
  if process is not None and process.poll() is None:
   try:os.killpg(process.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   try:process.wait(timeout=4)
   except subprocess.TimeoutExpired:pass
  if not ok:
   print("Unsealed; do not upload scratch or partial frames.",repr(tail),flush=True)

def collect(parent):
 mapping=frame_map();nshards=(COUNT+STRIDE-1)//STRIDE
 need(parent.is_dir() and not parent.is_symlink() and {x.name for x in parent.iterdir()}=={f"shard-{n:02d}" for n in range(nshards)},"Missing/extra shard")
 rows=[]
 for i in range(nshards):
  folder=parent/f"shard-{i:02d}"
  need(folder.is_dir() and not folder.is_symlink(),"Unexpected shard folder")
  done=json.loads(read(folder/"complete.json",8*1024));frames=folder/"frames"
  need(done.get("index")==i and done.get("renderer_sha256")==RENDER and done.get("scene_sha256")==SCENE
       and done.get("receipt_sha256")==sha(frames/"receipt.json",16*1024),"Invalid outer shard seal")
  rows.extend((frames/r["file"],r) for r in receipt(frames,i,mapping))
 need(len(rows)==COUNT and len({r["sha256"] for _,r in rows})==COUNT and sum(r["bytes"] for _,r in rows)<=SUM_MAX,
      "Missing or duplicate render or total cap")
 return rows
def main():
 p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="op",required=True)
 s=q.add_parser("render");s.add_argument("--scope",required=True);s.add_argument("--shard",type=int,required=True)
 for x in ("scene","runtime","out"):s.add_argument("--"+x,type=Path,required=True)
 s=q.add_parser("verify");s.add_argument("root",type=Path)
 a=p.parse_args()
 if a.op=="render":render(a)
 else:
  rows=collect(a.root);print(json.dumps(dict(verified_native_frames=len(rows),bytes=sum(r["bytes"] for _,r in rows),first=1,last=809)))
if __name__=="__main__":main()
