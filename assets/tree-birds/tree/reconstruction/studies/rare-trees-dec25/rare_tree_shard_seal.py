#!/usr/bin/env python3
"""Exact local shard sealing and restoration for two already approved native films.

No Blender, renderer, ffmpeg, network, Git, source rewrite or unverified extraction.
A shard contains only four sanitized PNGs, the native frame receipt and the guard
receipt in the existing out/ and state/ layout. All positive source pins below
are independently checked rather than inferred from a proposed ZIP.
"""
import argparse, hashlib, io, json, math, re, stat, zipfile
from pathlib import Path

STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
CONFIG={
 "sweetgum":{
  "edition":3,"alias":"sweetgum-v3",
  "master":"e94e70db790881a9f11fdbbaf236f1853e7a4af7a0a0e0569d870332d6a36e99",
  "manifest":"09f47530968479b546fae8179371614eef92239f7f7dc409d5892f8e52e0f1a9",
  "author":"b5aa283520e717e45fe15734f226fd4a74c08204a4ecdc55df28391bd3b6a993",
  "metadata":"a3f3fd98d55bc51edd95c1fca5355ed5c486100596aba27b6362d16f9cc13cb5",
  "reopen":"aadb71dc1a39a454d4c07ca169ae399d6224779cd9357b1ee10aaebc988bb3af",
  "readback":"a67b1f0a9378cb542b4a76559bb7b7e29366659feb788dcee3e391e2f7091ca3",
  "proof":"cfa24a9662a7d8bd0babf27393db108ca4769382d5ee7d142f46fb221d9daae9",
  "renderer":"4fbf665a4fc5056ae1fc4270aa27907d5fe080f773afd21fee8558efc5567c58",
  "plan":("rare_v3_frame_plan.py",2042,"21a8c137a401d88d08371b3a3fdb60f90370ffe6149c44c42d157abd6e0f35f4"),
  "assembler":("rare_v3_film_assemble.py",11938,"50b3e72350ca89e3a1820d305084f5de0d030b76e55570c6323549616fff11f8")},
 "ginkgo":{
  "edition":4,"alias":"ginkgo-v4",
  "master":"32fb53689ea155515115936ab19ac6156122c9a748dbef430824cfdd4a83fc4c",
  "manifest":"b523399e6ea3d95a45892fd934907b48185d8ade4d25b070e7e9c4c850240b8f",
  "author":"a6fa20395ee5341f9f2bf60000c7a451dc94767c1c9a2cd8ec8233c0867b01db",
  "metadata":"e9c9c6f572ab2a91205d289d0fc6d6fb80e4916c6b7153cfb46535316c308d2b",
  "reopen":"a1f9dba574532d7563da004e694b5dff3f1ec5c399dd96feadb295e90b6ee700",
  "readback":"71751b0f601e0f0813d0e06e27db93b393b43708851f31588241da69b718b925",
  "proof":"92ab54a13cb6a4342d5253bfb0abe23c4101362bb5c02ea594a7900ed892dafe",
  "renderer":"7143618c4c4d95867d5cf412756686617fcb1704418c2783faa90b38f67fddac",
  "plan":("rare_v4_frame_plan.py",1595,"110104e091f762ba83b08d0d11e98b1850c6c65b2e6afb3c3c3f4611af755557"),
  "assembler":("rare_v4_film_assemble.py",11774,"b50cd4a14b1819a839a82021b9d42371a5f60bc2beddb31d1c25919fe9091d02")}}
N,W,H,FPS=288,384,682,16
ZIP_LIMIT=17_000_000
JSON_LIMIT=96*1024
PNG_LIMIT=4_000_000

def need(ok,m):
 if not ok:raise RuntimeError(m)
def digest(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":digest(b)}
def hex64(x):return isinstance(x,str) and re.fullmatch(r"[0-9a-f]{64}",x) is not None
def obj_pairs(rows):
 d={}
 for k,v in rows:
  need(k not in d,"duplicate JSON field");d[k]=v
 return d
def doc(b):
 need(0<len(b)<JSON_LIMIT,"bounded receipt")
 return json.loads(b,object_pairs_hook=obj_pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON number")))
def regular(p,limit):
 need(p.is_file() and not p.is_symlink() and stat.S_ISREG(p.stat().st_mode) and 0<p.stat().st_size<limit,"regular bounded input: "+p.name)
 return p.read_bytes()
def folder(p):
 need(p.is_dir() and not p.is_symlink(),"real directory only: "+p.name)
 return p.resolve(strict=True)
def pinned_script(stage,identity):
 n,sz,sh=identity;p=stage/n;b=regular(p,JSON_LIMIT)
 need(rec(b)=={"bytes":sz,"sha256":sh},"exact immutable pinned script: "+n)
 q={"__name__":"rare_tree_shard_readback","__file__":str(p)}
 exec(compile(b,n,"exec"),q)
 return q
def specs(kind,stage,start):
 need(type(start)==int and start%4==0 and 0<=start<=N-4,"exact aligned four-frame shard")
 c=CONFIG[kind];stage=folder(stage)
 pl=pinned_script(stage,c["plan"]);ass=pinned_script(stage,c["assembler"])
 need((pl["N"],pl["W"],pl["H"],pl["FPS"])==(N,W,H,FPS),"locked native frame geometry")
 visits=pl["batch"](kind,"film",start,4,None)
 need(len(visits)==4 and [t[0] for t in visits]==list(range(start,start+4)),"four exact native source dates")
 f=ass["FREC"];g=ass["GREC"];files=[pl["fn"](kind,*t) for t in visits]
 names=tuple(sorted(["out/"+f]+["out/"+n for n in files]))+("state/"+g,)
 return c,pl,ass,visits,f,g,files,names
def verify_members(kind,sp,members,guard_sha):
 c,pl,ass,visits,f,g,files,names=sp
 need(tuple(members)==names and hex64(guard_sha),"exact ordered public inventory and independent guard hash")
 ar=members["state/"+g];br=members["out/"+f]
 need(digest(ar)==guard_sha,"exact native guard receipt mismatch")
 a,b=doc(ar),doc(br);e=c["edition"];schema=f"anuxeve.rare-trees.v{e}"
 locks={"schema":schema+".guarded-native-frames","species":kind,"mode":"film","result":"success",
  "source_kind":"portable-clean","source_sha256":c["master"],"source_manifest_sha256":c["manifest"],
  "author_receipt_sha256":c["author"],"metadata_receipt_sha256":c["metadata"],"source_reopen_receipt_sha256":c["reopen"],
  "source_readback_sha256":c["readback"],"art_reviewed_proof_sha256":c["proof"],
  "renderer_sha256":c["renderer"],"time_map_sha256":c["plan"][2],"native_binary_sha256":NATIVE}
 need(all(a.get(k)==v for k,v in locks.items()) and a["source_unchanged"] is True,"positive exact source, art, runtime and plan chain")
 need(a["frames"]==[list(t) for t in visits] and a["outputs"]=={n[4:]:rec(v) for n,v in members.items() if n.startswith("out/")},"exact chunk output receipt")
 gd=a["guards"];cp=gd["cpus"]
 need(type(cp)==list and len(cp)==2 and all(type(x)==int and x>=0 for x in cp) and len(set(cp))==2 and
  gd["mode"]=="film" and gd["address_space_bytes"]==6*1024**3 and gd["network_seccomp_deny_rules"]==21 and
  gd["no_new_privileges"] is True and gd["per_file_bytes"]==PNG_LIMIT and gd["socket_eperm_proofs"]==3,"actual bounded execution")
 need(0<a["native_wall_seconds"]<=330 and 0<a["peak_sampled_descendant_rss_kib"]<=2368*1024,"actual native envelope")
 need(b["schema"]==schema+".native-sanitized-frames" and b["species"]==kind and b["mode"]=="film" and
  b["source_sha256"]==c["master"] and b["source_unchanged"] is True and
  (b["width"],b["height"],b["fps"],b["samples"],b["denoiser"])==(W,H,FPS,16,"OPENIMAGEDENOISE"),"exact sanitized source and raster")
 rows=b["frames"]
 need(len(rows)==4 and [(r["film_index"],r["source_frame"],r["view"]) for r in rows]==visits,"native frame map")
 raw_hashes=set();clean_hashes=set();macro_ids=set()
 for row,n in zip(rows,files):
  raw=members["out/"+n];cl,idat,scan,rm=ass["clean_png"](raw)
  need(row["file"]==n and cl==raw and rm==[] and rec(raw)==row["sanitized"]==a["outputs"][n] and
   row["original_idat_chunks_crc_sha256"]==idat and row["same_filtered_scanline_sha256"]==scan,"native PNG exact CRC, pixels and privacy")
  orig=row["original"];need(type(orig["bytes"])==int and len(raw)<=orig["bytes"]<PNG_LIMIT and hex64(orig["sha256"]) and
   orig["sha256"] not in raw_hashes and digest(raw) not in clean_hashes and
   all(t.encode("ascii") in ass["DROP"] for t in row["removed_chunks"]),"no duplicate frame or unauthorized removal")
  raw_hashes.add(orig["sha256"]);clean_hashes.add(digest(raw))
  need(row["native_peak_leaf_instances"] is None and math.isfinite(row["seconds"]) and row["seconds"]>0,"not a repeated scout")
  if row["view"]=="full":
   need(row["camera"]=="Portrait | tracking one same rooted specimen" and row["macro"] is None,"exact portrait camera")
  else:
   m=row["macro"];sid=m["stable_instance_persistent_id"];seat=m["same_macro_seat_world_m"]
   need(row["view"]=="detail" and row["camera"]=="Detail | supported leaf and reproductive stations" and
    m["reference_source_frame"]==pl["DETAIL_REF"][kind] and m["evaluated_parent"].startswith("Capsule /" if kind=="sweetgum" else "Pollen /") and
    isinstance(sid,list) and sid and all(type(x)==int for x in sid) and len(seat)==3 and all(math.isfinite(x) for x in seat),"exact attached native macro scope")
   macro_ids.add((m["evaluated_parent"],tuple(sid),m["reference_source_frame"]))
 need(len(macro_ids)<=1,"same macro seat within shard")
 return b

def archive_bytes(members):
 s=io.BytesIO()
 with zipfile.ZipFile(s,"w",compression=zipfile.ZIP_STORED,allowZip64=False) as z:
  for name,raw in members.items():
   i=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=0o600<<16
   z.writestr(i,raw,compress_type=zipfile.ZIP_STORED)
 return s.getvalue()
def archive_check(kind,sp,raw,guard_sha,expected=None):
 need(0<len(raw)<ZIP_LIMIT and (expected is None or rec(raw)==expected),"exact externally verified ZIP size and hash")
 names=sp[-1];members={}
 with zipfile.ZipFile(io.BytesIO(raw),"r") as z:
  need(tuple(z.namelist())==names and z.comment==b"","unexpected, missing or duplicate ZIP member")
  for i in z.infolist():
   limit=PNG_LIMIT if i.filename.endswith(".png") else JSON_LIMIT
   need(i.filename in names and 0<i.file_size<limit and i.file_size==i.compress_size and i.compress_type==zipfile.ZIP_STORED and
    i.date_time==(1980,1,1,0,0,0) and i.create_system==3 and i.external_attr==0o600<<16 and i.flag_bits==0 and not i.extra and not i.comment,
    "unsafe or noncanonical ZIP entry")
   members[i.filename]=z.read(i)
  need(z.testzip() is None,"ZIP CRC")
 need(archive_bytes(members)==raw,"ZIP header/order/trailer must match exact existing deterministic format")
 verify_members(kind,sp,members,guard_sha)
 return members
def check_aliases(c,start,out,state,fresh):
 need(out.name==f'{c["alias"]}-film-out-{start:03d}' and state.name==f'{c["alias"]}-film-state-{start:03d}',"exact species and frame aliases")
 p,q=folder(out.parent),folder(state.parent);need(p==q and out.name!=state.name,"separate sibling aliases")
 if fresh:
  need(not out.exists() and not out.is_symlink() and not state.exists() and not state.is_symlink(),"never merge or overwrite restored aliases")
 else:
  folder(out);folder(state)
def local_members(sp,out,state):
 c,pl,ass,visits,f,g,files,names=sp
 need({p.name for p in out.iterdir()}=={f}|set(files),"exact existing sanitized output directory")
 return {n:regular((out if n.startswith("out/") else state)/n.split("/")[1],PNG_LIMIT if n.endswith(".png") else JSON_LIMIT) for n in names}
def check_private_native_if_present(sp,state,members,rows):
 rawdir=state/"original-native-pngs"
 if not rawdir.exists():return False
 folder(rawdir)
 need({q.name for q in rawdir.iterdir()}==set(sp[-2]),"partial/extra private raw native images")
 ass=sp[2]
 for row in rows["frames"]:
  raw=regular(rawdir/row["file"],PNG_LIMIT);clean,idat,scan,drops=ass["clean_png"](raw)
  need(rec(raw)==row["original"] and clean==members["out/"+row["file"]] and idat==row["original_idat_chunks_crc_sha256"] and
   scan==row["same_filtered_scanline_sha256"] and drops==row["removed_chunks"],"actual local raw-to-sanitized source mismatch")
 return True
def write_exact(path,b):
 with path.open("xb") as f:f.write(b)
 path.chmod(0o600)
 need(regular(path,ZIP_LIMIT)==b,"fresh file readback")
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--mode",choices=("seal","verify","restore"),required=True)
 p.add_argument("--species",choices=tuple(CONFIG),required=True);p.add_argument("--stage",type=Path,required=True)
 p.add_argument("--start",type=int,required=True);p.add_argument("--guard-sha",required=True);p.add_argument("--zip",type=Path,required=True)
 p.add_argument("--zip-sha");p.add_argument("--zip-bytes",type=int);p.add_argument("--out-dir",type=Path);p.add_argument("--state-dir",type=Path)
 a=p.parse_args();kind=a.species;sp=specs(kind,a.stage,a.start);c=sp[0]
 need(a.zip.name==f"native-film-shard-{a.start:03d}-{a.start+3:03d}.zip" and hex64(a.guard_sha),"explicit exact shard index and guarded receipt SHA")
 raw_checked=False
 if a.mode=="seal":
  need(a.out_dir is not None and a.state_dir is not None and a.zip_sha is None and a.zip_bytes is None,"seal uses exact existing aliases, not remote pins")
  check_aliases(c,a.start,a.out_dir,a.state_dir,False);folder(a.zip.parent)
  need(not a.zip.exists() and not a.zip.is_symlink(),"fresh separate ZIP only")
  need(a.zip.parent.resolve() not in (a.out_dir.resolve(),a.state_dir.resolve()),"ZIP must not modify native alias")
  m=local_members(sp,a.out_dir,a.state_dir);rows=verify_members(kind,sp,m,a.guard_sha)
  raw_checked=check_private_native_if_present(sp,a.state_dir,m,rows)
  z=archive_bytes(m);need(archive_check(kind,sp,z,a.guard_sha,rec(z))==m,"independent exact prewrite readback")
  write_exact(a.zip,z);need(archive_check(kind,sp,regular(a.zip,ZIP_LIMIT),a.guard_sha,rec(z))==m and local_members(sp,a.out_dir,a.state_dir)==m,"sealed ZIP readback and original output unchanged")
 else:
  need(hex64(a.zip_sha) and type(a.zip_bytes)==int and 0<a.zip_bytes<ZIP_LIMIT,"independently verified remote ZIP pins required")
  z=regular(a.zip,ZIP_LIMIT);m=archive_check(kind,sp,z,a.guard_sha,{"bytes":a.zip_bytes,"sha256":a.zip_sha})
  if a.mode=="restore":
   need(a.out_dir is not None and a.state_dir is not None,"explicit fresh aliases")
   check_aliases(c,a.start,a.out_dir,a.state_dir,True)
   a.out_dir.mkdir(mode=0o700);a.state_dir.mkdir(mode=0o700)
   for n,b in m.items():write_exact((a.out_dir if n.startswith("out/") else a.state_dir)/n.split("/")[1],b)
   m2=local_members(sp,a.out_dir,a.state_dir);verify_members(kind,sp,m2,a.guard_sha)
   need(m2==m and regular(a.zip,ZIP_LIMIT)==z,"exact restored alias and original remote ZIP unchanged")
  else:need(a.out_dir is None and a.state_dir is None,"verify is read-only")
 print(json.dumps({"schema":"anuxeve.rare-tree-native-shard-seal.v1","species":kind,"edition":c["edition"],"mode":a.mode,
  "start":a.start,"count":4,"source_sha256":c["master"],"guard_sha256":a.guard_sha,"zip":rec(z),
  "members":{n:rec(b) for n,b in m.items()},"local_original_native_pngs_rechecked":raw_checked,
  "scope":"Exact existing sanitized native frames and positive guarded receipts only. Restore does not recreate missing private raw renders or claim native re-evaluation."},sort_keys=True))
if __name__=="__main__":main()
