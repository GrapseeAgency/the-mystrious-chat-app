#!/usr/bin/env python3
"""Resolve actual inherited root1/root7 juvenile collar contact.
V2 root7 late cap is fixed, but at source age .18 both roots' radii
are artificially capped by parent at identical 12.1 mm despite
root7's later birth and shorter juvenile body. Give root7 a more
natural secondary growth taper during establishment, without changing
its measured centerline, root aperture, birth clock or mature shape."""
import argparse,hashlib
from pathlib import Path
V2="da1d9cd76dab85053fa06b97471511786b0c6ab7771cecf6d4c9f2a4b2d960bd"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--v2",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.v2)!=V2:raise RuntimeError("exact V2 source")
 s=a.v2.read_text();old='      rr=r0*max(.025,(1-x)**(1.12+.12*sin(b.phase)))*(1+.10*sin(pi*x))'
 if s.count(old)!=1:raise RuntimeError("unique root radial growth operation")
 s=s.replace(old,old+'''
      # Root7 has a later established source birth and smaller initial
      # radial cambium than neighboring root1; the old parent cap forced
      # their young radii to be equal and their collars intersected.
      # The continuous delay reaches exactly 1 before the adult body.
      # Root centreline/seat stays immutable; no pop, removal, or cap trick.
      if self.is_g and b.id==7:rr*=.68+.32*sm(.20,.34,age)''')
 s=s.replace('Ginkgo V2 exact lower-root aperture correction from the held V1 source.','Ginkgo V3 exact juvenile root radius correction from the V2 source.',1)
 compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
