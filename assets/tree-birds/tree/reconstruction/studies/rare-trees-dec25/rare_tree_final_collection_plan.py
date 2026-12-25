#!/usr/bin/env python3
"""Read-only final collection planner for Sweetgum V3 and Ginkgo V4.

Consumes an independently pinned, complete index of actual published shard ZIPs.
Verifies every archive and all 288 source frame identities; produces exact restore
commands for absent aliases and one exact original assembler argv. Never runs
Blender, writes files, fetches Git, runs ffmpeg, or invents missing frames.
"""
import argparse, hashlib, json, shlex, sys
from pathlib import Path

HELPER=(14099,"c23ced963958a204b9be84844e631027d8a6a5b627fa6c11d1252392cf842bbd")
SCHEMA="anuxeve.rare-tree-published-film-shard-index.v1"
TOOLS={Path("/usr/bin/ffmpeg"):"51ed6e2755d9e0a99607670e0783784be02bde417c933e7fc41ec5693b450983",
       Path("/usr/bin/ffprobe"):"026397cbb06826b42acfaf121526b77b4b08645ef4dd394a43ac0d0b8233f5b1"}
N=288
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin_file(p,sz,digest):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size==sz,"exact file size: "+p.name)
 b=p.read_bytes();need(sha(b)==digest,"exact file hash: "+p.name);return b
def helper(p):
 b=pin_file(p,*HELPER);n={"__name__":"read_only_native_shard_planner","__file__":str(p)}
 exec(compile(b,p.name,"exec"),n);return n
def collect(kind,n,stage,zipdir,root,out,ledger,ledger_sha):
 c=n["CONFIG"][kind];folder=n["folder"];folder(stage);folder(zipdir);folder(root)
 need(out.parent.is_dir() and not out.parent.is_symlink() and not out.exists() and not out.is_symlink(),"fresh explicit final output directory only")
 need(n["hex64"](ledger_sha) and ledger.is_file() and not ledger.is_symlink() and 0<ledger.stat().st_size<96*1024,"independently pinned complete ledger")
 data=ledger.read_bytes();need(sha(data)==ledger_sha,"ledger changed or wrong independent identity");ls=n["doc"](data)
 need(ls["schema"]==SCHEMA and ls["species"]==kind and ls["edition"]==c["edition"] and ls["master_sha256"]==c["master"] and
      ls["source_manifest_sha256"]==c["manifest"],"ledger exact approved species/source")
 # These fields identify the operator's already verified immutable published ref.
 # The local planner checks exact bytes against its separately provided index; it does NOT itself access Git.
 need(ls["repository"]=="GrapseeAgency/the-mystrious-chat-app" and isinstance(ls["commit"],str) and
      len(ls["commit"])==40 and all(q in "0123456789abcdef" for q in ls["commit"]),"explicit immutable published source ref")
 entries=ls["shards"];need(isinstance(entries,list) and len(entries)==72,"complete 72 published shard entries required")
 starts=[r["start"] for r in entries];need(starts==list(range(0,N,4)),"ordered, complete, unique exact film indices, no guessed gaps")
 need(len({r["sha256"] for r in entries})==len({r["guard_sha256"] for r in entries})==72,"unique archive and guard seals")
 # Assemble only via the immutable previously reviewed assembler and its pinned binaries.
 for p,h in TOOLS.items():need(p.is_file() and not p.is_symlink() and hashlib.file_digest(p.open("rb"),"sha256").hexdigest()==h,"exact previously reviewed encoder/probe")
 argv=[sys.executable,"-B",str(stage/c["assembler"][0]),"--species",kind,"--source-kind","portable-clean",
   "--master-sha",c["master"],"--author-receipt-sha",c["author"],"--metadata-receipt-sha",c["metadata"],
   "--reopen-receipt-sha",c["reopen"],"--readback-sha",c["readback"],"--proof-receipt-sha",c["proof"],"--out",str(out)]
 aliases=[];restore=[];source_mapping=[];originals=set();images=set();macro=set()
 for e in entries:
  start=e["start"];sp=n["specs"](kind,stage,start);z=zipdir/e["file"]
  need(e["file"]==f"native-film-shard-{start:03d}-{start+3:03d}.zip" and type(e["bytes"])==int and
       0<e["bytes"]<n["ZIP_LIMIT"] and n["hex64"](e["sha256"]) and n["hex64"](e["guard_sha256"]),"exact published shard identity")
  raw=pin_file(z,e["bytes"],e["sha256"])
  m=n["archive_check"](kind,sp,raw,e["guard_sha256"],{"bytes":e["bytes"],"sha256":e["sha256"]})
  rows=n["verify_members"](kind,sp,m,e["guard_sha256"])
  for r in rows["frames"]:
   ri,oi=r["sanitized"]["sha256"],r["original"]["sha256"]
   need(ri not in images and oi not in originals,"duplicate native frame pixels or raw source")
   images.add(ri);originals.add(oi)
   source_mapping.append([r["film_index"],r["source_frame"],r["view"]])
   if r["view"]=="detail":
    q=r["macro"];macro.add((q["evaluated_parent"],tuple(q["stable_instance_persistent_id"]),q["reference_source_frame"]))
  a=root/f'{c["alias"]}-film-out-{start:03d}';w=root/f'{c["alias"]}-film-state-{start:03d}'
  need(not a.is_symlink() and not w.is_symlink(),"symlink alias")
  if a.exists() or w.exists():
   need(a.exists() and w.exists(),"partial existing alias; never merge")
   n["check_aliases"](c,start,a,w,False);m2=n["local_members"](sp,a,w)
   need(m2==m,"existing alias differs from exact published shard")
   n["verify_members"](kind,sp,m2,e["guard_sha256"])
   aliases.append(start)
  else:
   n["check_aliases"](c,start,a,w,True)
   restore.append({"start":start,"argv":[sys.executable,"-B",str(Path(n["__file__"])),"--mode","restore","--species",kind,
    "--stage",str(stage),"--start",str(start),"--guard-sha",e["guard_sha256"],"--zip",str(z),"--zip-sha",e["sha256"],"--zip-bytes",str(e["bytes"]),
    "--out-dir",str(a),"--state-dir",str(w)]})
  argv += ["--batch",str(a),str(w),e["guard_sha256"]]
 pl=n["specs"](kind,stage,0)[1]
 need(source_mapping==[[i,f,v] for i,(f,v) in enumerate(pl["FRAMES"][kind])] and len(images)==len(originals)==N and
      len(macro)==1 and sum(1 for _,_,v in source_mapping if v=="detail")==16,"all unique authored source dates and one attached macro")
 return {"schema":"anuxeve.rare-tree-native-final-collection-plan.v1","species":kind,"source_sha256":c["master"],
  "operator_verified_published_ref":ls["commit"],"pinned_ledger_sha256":ledger_sha,"archives_verified":72,"unique_native_frames":288,
  "exact_mapping":source_mapping,"native_macro_camera_ids":[{"parent":v[0],"persistent_id":list(v[1]),"reference_source_frame":v[2]} for v in macro],
  "existing_exact_alias_starts":aliases,"restore_commands":restore,"assembler_argv":argv,
  "assembler_command_if_all_aliases_verified":shlex.join(argv),"ready_to_assemble_now":not restore,
  "scope":"Read-only exact collection validation only. Operator must run listed fresh restore commands then rerun planner; create fresh final output directory only after ready. Previously reviewed assembly independently rechecks all frame and receipt pins; no native or encoder process has run here."}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--species",choices=("sweetgum","ginkgo"),required=True)
 for k in ("helper","stage","zip-dir","alias-root","out","ledger"):p.add_argument("--"+k,type=Path,required=True)
 p.add_argument("--ledger-sha",required=True)
 a=p.parse_args();n=helper(a.helper)
 result=collect(a.species,n,a.stage.resolve(),a.zip_dir.resolve(),a.alias_root.resolve(),a.out,a.ledger,a.ledger_sha)
 print(json.dumps(result,sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
