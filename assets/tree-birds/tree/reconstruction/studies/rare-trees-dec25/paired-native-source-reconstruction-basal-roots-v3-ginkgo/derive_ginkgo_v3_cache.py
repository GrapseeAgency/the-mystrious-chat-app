#!/usr/bin/env python3
"""Bind exact whole-geometry source cache preparation to actual G V3
adult and 39-date source positive; no native launch."""
import argparse,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--v1-cache-source",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.v1_cache_source)!="0ea00ed0ec3066d2689a3162b82da05c5bf5456df2ba4f25549ed2b73c310ca6":raise RuntimeError("exact original pair V1 cache source")
 s=a.v1_cache_source.read_text()
 for o,n,expected in [('f1cbf956abc7b5de86c64159af77c5259f5b1e0487bf658109695de205ee4cd8','6584e881c827799b022c0c0979e124aa83c1a7f3e9eff954f19aaf89eaa6e1ce',1),
 ('(529987,572830,19092,82374,754)','(529990,572844,19092,82374,754)',1),
 ('anuxeve.source-reconstruction.basal-roots-v1.cache','anuxeve.source-reconstruction.basal-roots-v3-ginkgo.cache',2)]:
  if s.count(o)!=expected:raise RuntimeError("exact source anchor "+o)
  s=s.replace(o,n)
 s=s.replace('choices=tuple(STOCK),required=True','choices=("ginkgo",),required=True')
 compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
