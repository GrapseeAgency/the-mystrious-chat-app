#!/usr/bin/env python3
"""Distinct correction of exact pre-render renderer 61-character
transcription typo in immutable historical review SHA. Host guard had
already checked actual correct 64-character source. No optical settings,
resource caps, or proof predicates relaxed. Preserve failed old attempt."""
import argparse,ast,hashlib
from pathlib import Path
OLD_RENDER="c77b3874040ce8f84c220bf7d03f7457097eb46250273a746b5a0da5d41baeef"
OLD_GUARD="f15b3ed49dd6893a12c7b9cf82f1f3c16f5d1f99ef0bc7f3f336783fd3573142"
OLD="77fac29fc899614d66c0ace2cd4b4396197dc9640886787680a81571f4755"
ACTUAL="77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--renderer",type=Path,required=True);p.add_argument("--guard",type=Path,required=True);p.add_argument("--actual-review",type=Path,required=True);p.add_argument("--new-renderer",type=Path,required=True);p.add_argument("--new-guard",type=Path,required=True);a=p.parse_args()
 if sha(a.renderer)!=OLD_RENDER or sha(a.guard)!=OLD_GUARD or sha(a.actual_review)!=ACTUAL:raise RuntimeError("exact old failed source and previously verified historical input")
 s=a.renderer.read_text()
 if s.count(OLD)!=1 or len(OLD)!=61 or len(ACTUAL)!=64:raise RuntimeError("unique malformed digest source anchor")
 r=s.replace(OLD,ACTUAL);compile(r,str(a.new_renderer),"exec")
 with a.new_renderer.open("x") as f:f.write(r)
 g=a.guard.read_text()
 if g.count(OLD_RENDER)!=1 or g.count(a.renderer.name)!=1:raise RuntimeError("unique old renderer source binding")
 g=g.replace(OLD_RENDER,sha(a.new_renderer)).replace(a.renderer.name,a.new_renderer.name);compile(g,str(a.new_guard),"exec")
 with a.new_guard.open("x") as f:f.write(g)
 # Both actual renderer and host guard still require exact same actual
 # immutable 64-character review source hash.
 for q in (a.new_renderer,a.new_guard):
  tree=ast.parse(q.read_text());v=next(n.value.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="REVIEW_SHA")
  if v!=ACTUAL:raise RuntimeError("unchanged exact real review pin")
 print("renderer",sha(a.new_renderer),"guard",sha(a.new_guard))
if __name__=="__main__":main()
