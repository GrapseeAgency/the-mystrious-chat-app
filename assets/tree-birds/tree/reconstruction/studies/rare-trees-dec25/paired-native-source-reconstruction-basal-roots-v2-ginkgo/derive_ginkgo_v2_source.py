#!/usr/bin/env python3
"""Causal additive Ginkgo correction: actual V1 root-7 collar face 4823
crosses the original stem bottom cap face 3333 at 11 late shape samples.
Keep the large root's biological identity, aperture upper edge and all
existing outer architecture. Lift the aperture's bottom edge one real
station to keep the actual collar away from the buried stem cap."""
import argparse,hashlib
from pathlib import Path
V1="f1cbf956abc7b5de86c64159af77c5259f5b1e0487bf658109695de205ee4cd8"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--v1",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.v1)!=V1:raise RuntimeError("exact actual held V1 source")
 s=a.v1.read_text();old='   ka=[(0,3),(1,2)] if b.radius>=.135 else [(1,2),(0,2),(0,3)]'
 if s.count(old)!=1:raise RuntimeError("unique source operation")
 s=s.replace(old,old+'''
   # Exact V1 stock contact witness: root7 radius .1483m was seated at
   # k=0,a=3; its lower collar 4823 intersected original bottom cap 3333.
   # Preserve its real upper aperture ring and actual radial orientation.
   if self.is_g and b.id==7:ka=[(1,2)]''')
 s=s.replace('Reconstructed basal root architecture from the exact original cambial source.','Ginkgo V2 exact lower-root aperture correction from the held V1 source.',1)
 compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
