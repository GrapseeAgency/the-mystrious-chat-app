#!/usr/bin/env python3
"""Actual original Redbud donor AST, native-calibrated same calyx and petal
triangles, own tissue attachment separate from NO NEW inter-flower contacts.
Three finite fold fractions across actual 20-flower source, both fans.
"""
import argparse,ast,json,random,sys
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from audit_cercis_calyx_corolla_axis_material_dec29_v1 import Soup,Vec,H,need
from cercis_calyx_corolla_axis_material_dec29_v1 import orient_points
from cercis_fruit_roll_invariant_axial_radial_clearance_dec28_v2 import triangulate
from readback_redbud_f82_compact_station_v4_1_dec28 import onlyfn
HERE=Path(__file__).resolve().parent;B=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
def load():
 S=B/'species_anatomy.py';Q=B/'season_handoff.py';need(H(S)=='a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334' and H(Q)=='98ef93a1fba0f090b97e29ef96bf9dd7913213443679a641af859204b0d900f5','exact original donor')
 sys.path.insert(0,str(B));from season_handoff import folded_corolla_local
 fn=next(q for q in ast.parse(S.read_text()).body if isinstance(q,ast.FunctionDef) and q.name=='redbud_clusters');env={'Soup':Soup,'Vector':Vec,'random':random,'sin':sin,'cos':cos,'pi':pi,'folded_corolla_local':folded_corolla_local,'lin':lambda x:x,'slerp':lambda *a:None,'pack':lambda x:[float(v) for v in x],'assign_key':lambda *a:None}
 exec(compile(ast.Module(body=[fn],type_ignores=[]),str(S),'exec'),env)
 return [env['redbud_clusters'](None,g,None,None) for g in range(3)]
def scan(A,W,exact):
 lo=A.min(1);hi=A.max(1);wl=W.min(1);wh=W.max(1)
 near=np.flatnonzero(((wl<=hi.max(0)+1e-9)&(wh>=lo.min(0)-1e-9)).all(1));out=set();count=0
 for k in range(0,len(A),24):
  x,y=np.nonzero(((lo[k:k+24,None]<=wh[near][None]+1e-9)&(hi[k:k+24,None]>=wl[near][None]-1e-9)).all(2));x+=k;y=near[y];count+=len(x);need(count<4_000_000,'same finite source cap')
  for l in range(0,len(x),4096):
   a,b=x[l:l+4096],y[l:l+4096];ok=exact(A[a],W[b]);out.update((int(i),int(j)) for i,j in zip(a[ok],b[ok]))
 return out,count
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();sat=B/'root_collar_fairing.py';prior=HERE/'CERCIS-CALYX-COROLLA-AXIS-MATERIAL-V1-DEC29.json';need(not a.out.exists() and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4' and H(prior)=='6b6219bf65f2bf7d1b9ba9da4dcae570e5ca161cb03b9a81a79cac267e76fcc7','exact actual materials/predicate')
 exact=onlyfn(sat,'exact_sat');rows=[]
 for g,s in enumerate(load()):
  X=np.asarray(s.v,float);Y=np.asarray(s.alt,float);C=[];P=[]
  for i,r in enumerate(s.organs):
   th=i*2.399963+.29*g;z=np.array((cos(th)*.63,sin(th)*.63,.66));z/=np.linalg.norm(z);u=np.cross(z,(0,0,1));u/=np.linalg.norm(u);v=np.cross(z,u)
   C.append((r['calyx'],orient_points(r['calyx'],r['center'],u,v,z),r['faces']))
   fs=[]
   for grid in r['petalBaseGrids']:
    for i0 in range(len(grid)-1):
     for j0 in range(len(grid[0])-1):fs.append((grid[i0][j0],grid[i0][j0+1],grid[i0+1][j0+1],grid[i0+1][j0]))
   P.append(fs)
  for fan in (0,1):
   old=[V[triangulate(F,fan)] for V,_,F in C];new=[V[triangulate(F,fan)] for _,V,F in C];pet=[triangulate(F,fan) for F in P]
   # Calyx-to-calyx geometry unchanged by local petals' clocks. Compare
   # real peer calyx once. Own calyx/petal attachment deliberately separate.
   for i in range(len(C)):
    for j in range(i):
     o,b0=scan(old[i],old[j],exact);n,b1=scan(new[i],new[j],exact)
     rows.append({'group':g,'fan':fan,'fold':None,'interaction':'peer calyx','sourceFlowerPair':[i,j],'oldPairs':len(o),'newPairs':len(n),'introducedPairs':sorted(n-o),'candidateBroadphase':b1})
   for f in (0.,.5,1.):
    V=(1-f)*X+f*Y
    for i in range(len(C)):
     for j in range(len(C)):
      W=V[pet[j]];o,b0=scan(old[i],W,exact);n,b1=scan(new[i],W,exact)
      rows.append({'group':g,'fan':fan,'fold':f,'interaction':'own calyx/petal' if i==j else 'peer calyx/petal','sourceFlowerPair':[i,j],'oldPairs':len(o),'newPairs':len(n),'introducedPairs':sorted(n-o),'candidateBroadphase':b1})
   print('CERCIS_CALYX_SOURCE_PEERS',g,fan,flush=True)
 peers=[r for r in rows if r['interaction'].startswith('peer')];own=[r for r in rows if r['interaction'].startswith('own')]
 report={'kind':'Three actual local fold fractions and both fans original/axis calyx strict triangle contacts; unchanged true petal geometry, no native','priorSourceSHA256':H(prior),'actualRows':rows,'actualPeerIntroducedPairCount':sum(len(r['introducedPairs']) for r in peers),'ownAttachmentStrictPairsOld':sum(r['oldPairs'] for r in own),'ownAttachmentStrictPairsNew':sum(r['newPairs'] for r in own),'held':any(r['introducedPairs'] for r in peers),'continuousAndRealHostPending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n');print('CERCIS_CALYX_PEERS',H(a.out),report['actualPeerIntroducedPairCount'],report['held'],flush=True)
if __name__=='__main__':main()
