#!/usr/bin/env python3
"""Fresh G source stage with embedded Python bytecode cache writes
disabled inside the actual authored entry before imports, rather than
relying on PYTHONDONTWRITEBYTECODE environment in Blender. S actual host
stage roster showed embedded Python ignores the env while writing
benign imported source caches. No geometry/clock/bark/guard weakening."""
import argparse,hashlib,json
from pathlib import Path
OLD="a190bd0ef238646f1b26edfe518d0b7eb5213d6ea7697ba1890d491ef0a506f9"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--stage",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 m=a.stage/"source-stage-manifest.json";need=sha(m)==OLD and not a.out.exists()
 if not need:raise RuntimeError("exact original G V3 stage and fresh output")
 j=json.loads(m.read_bytes())
 if set(x.name for x in a.stage.iterdir())!=set(j["files"])|{m.name}:raise RuntimeError("strict source roster")
 a.out.mkdir(mode=0o700);new={}
 for n,r in j["files"].items():
  src=a.stage/n
  if src.is_symlink() or src.stat().st_size!=r["bytes"] or sha(src)!=r["sha256"]:raise RuntimeError("exact original source "+n)
  b=src.read_bytes()
  if n=="author_rare_tree.py":
   anchor=b"import argparse,hashlib,json,math,random,sys\n"
   if b.count(anchor)!=1:raise RuntimeError("exact early author import anchor")
   b=b.replace(anchor,anchor+b"sys.dont_write_bytecode=True  # embedded CPython ignores launch environment; preserve exact stage roster\n")
   compile(b,n,"exec")
  dst=a.out/n
  with dst.open("xb") as f:f.write(b)
  new[n]={"bytes":dst.stat().st_size,"sha256":sha(dst)}
 j["files"]=new;j["prior_exact_source_stage_sha256"]=OLD
 j["embedded_python_bytecode_policy"]="author sets sys.dont_write_bytecode=True before its local imports; all other source modules identical"
 x=a.out/m.name;x.write_text(json.dumps(j,sort_keys=True,indent=2)+"\n")
 print(sha(x))
if __name__=="__main__":main()
