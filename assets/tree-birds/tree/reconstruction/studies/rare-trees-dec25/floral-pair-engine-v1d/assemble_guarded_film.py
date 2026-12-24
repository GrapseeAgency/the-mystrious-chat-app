"""Strict gate before silent film assembly: require all 60 native chunk guard receipts.
No native Blender execution and no network. Output creation must be separately coordinated.
"""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
PINS={"guard_native_render.py":"583a238c4d90b28fed2d9996eacbdb5d7899a4c5e46de58774a284dc260aabb0",
      "native-film-queue.json":"9dbfd73f85381950f55a4719031a8773af1cf2e4699c11355916982de754f219",
      "assemble_film.py":"f6afe396ebf522f9b80b1e3b076cd24c8fb6ac0521a5697d823d1fe973c6e060"}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pins():
 for n,h in PINS.items():need(sha(BASE/n)==h,"assembly closure changed: "+n)
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--species",choices=["rhododendron-arboreum","camellia-japonica"],required=True);p.add_argument("--chunks",required=True);p.add_argument("--states",required=True);p.add_argument("--output",required=True);p.add_argument("--verify-only",action="store_true")
a=p.parse_args();pins();j=json.loads((BASE/"native-film-queue.json").read_text());s=j["clean_sources"][a.species];c=Path(a.chunks);t=Path(a.states);o=Path(a.output)
need(c.is_dir() and t.is_dir() and not o.exists() and o.parent.is_dir(),"fresh film output and actual frame/state directories required")
expected={x["directory"] for x in j["chunks"]}
need({x.name for x in c.iterdir() if x.is_dir()}==expected and {x.name for x in t.iterdir() if x.is_dir()}==expected,"exact 60 chunk and state directory names required")
reh=set();ch=[]
for k in j["chunks"]:
 d=k["directory"];gr=t/d/"render-guard-receipt.json";r=c/d/"complete.json"
 need(gr.is_file() and r.is_file() and not gr.is_symlink() and not r.is_symlink(),"missing exact native receipt for "+d)
 q=json.loads(gr.read_bytes());fr=json.loads(r.read_bytes());rh=sha(r)
 need(q["species"]==a.species and q["mode"]=="film" and q["source_sha256"]==s and q["frame_receipt_sha256"]==rh and q["frames"]==k["frames"] and q["samples"]==24,"incorrect exact native film chunk "+d)
 need(q["guard_proof"]["rc"]==0 and q["guard_proof"]["guard"]["blocked_syscalls"]==21 and q["guard_proof"]["guard"]["socket_eperm_proofs"]==3 and q["guard_proof"]["peak_rss_kib"]<2800*1024 and q["guard_proof"]["min_host_kib"]>=4608*1024,"guard proof missing or out of bounds")
 need(fr["scene_sha256"]==s and fr["camera"]==j["camera"] and fr["samples"]==24 and [x["frame"] for x in fr["outputs"]]==k["frames"],"native frame receipt disagreement")
 need(re.fullmatch("[a-f0-9]{64}",q["reopen_receipt_sha256"]),"bad native reopen receipt pin")
 reh.add(q["reopen_receipt_sha256"]);ch.append(dict(chunk=d,guard_sha256=sha(gr),frame_receipt_sha256=rh))
need(len(reh)==1,"all real frame chunks must share one independent native clean-source reopen receipt")
cmd=[sys.executable,"-I","-B",str(BASE/"assemble_film.py"),"--chunks",str(c),"--sha256",s,"--output",str(o)]
if a.verify_only:cmd+=["--verify-only"]
subprocess.run(cmd,check=True,timeout=420)
pins()
if not a.verify_only:
 r=o/"film-receipt.json";need(r.is_file(),"movie verification receipt missing")
 (o/"guarded-film-assembly-receipt.json").write_text(json.dumps(dict(species=a.species,clean_source_sha256=s,independent_reopen_receipt_sha256=next(iter(reh)),frame_count=360,chunk_count=60,render_samples=24,actual_film_receipt_sha256=sha(r),ordered_chunks=ch,scope="All native exact frame guard receipts and silent encode verified; not app integration or production photorealism"),indent=2)+"\n")
 print("SEALED_GUARDED_FILM_ASSEMBLY",sha(o/"guarded-film-assembly-receipt.json"))
