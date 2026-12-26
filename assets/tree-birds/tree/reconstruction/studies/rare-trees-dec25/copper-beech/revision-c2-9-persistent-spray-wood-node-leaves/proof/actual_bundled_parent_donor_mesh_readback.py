#!/usr/bin/env python3
"""Read exact native stored float32 donor coordinate arrays (not bpy)."""
from pathlib import Path
import hashlib,json,mmap,random,struct,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix'
sys.path.insert(0,str(D/'src'))
from persistent_spray_wood import reseat_support,h32

def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
raw=P/'sanitized-v1/Copper-Beech-Cambial-Rootplate-C2-8-1-True-Host-Wind-Agefill-Continuity.portable.blend'
assert H(raw)=='0162c2225f0207a3bea4a7bac96f62f80fb9b6666e3dc3e1ab5beca190c2b3d2'
N=795;found={g:{} for g in range(4)};centers={};seats={}
for g in found:
 r=random.Random(88593+g);w=r.uniform(.38,.51);end=np.array((r.uniform(-.041,.041),w,r.uniform(.008,.07)),dtype='<f4')
 centers[g]=np.asarray(((0.,0.,0.),(.013,w*.49,.015),end),dtype='<f4')
 # Mathutils' Vector.lerp uses the float32 source factor in C. Actual parent
 # petiole base centers are independently measured below, not inferred alone.
 seats[g]=np.asarray([end*np.float32((j+.39)/10.) for j in range(10)],dtype='<f4')
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  pos=12
  while pos+24<=len(m):
   code,n,pointer,sd,nr=struct.unpack_from('<4sIQii',m,pos);p=pos+24;end=p+n;assert end<=len(m)
   if code==b'DATA' and n==N*12:
    x=np.frombuffer(m[p:end],dtype='<f4').reshape(N,3).copy()
    if np.isfinite(x).all():
     c=x[:15].astype('f8').reshape(3,5,3).mean(axis=1)
     for g,center in centers.items():
      if np.max(np.linalg.norm(c-center,axis=1))>1e-7:continue
      leafcenters=np.array([x[15+78*j+63:15+78*j+68].astype('f8').mean(axis=0) for j in range(10)])
      assert np.max(np.linalg.norm(leafcenters-seats[g],axis=1))<1e-7
      found[g][h32(x)]=x
   if code==b'ENDB':assert n==0 and end==len(m);break
   pos=end
r={}
for g,blocks in found.items():
 assert len(blocks)==2,(g,len(blocks))
 def breadth(x):
  # Actual open blade grid has larger across-lamina width than folded alt.
  return sum(np.linalg.norm(x[15+78*j+28].astype('f8')-x[15+78*j+34]) for j in range(10))
 basis,alt=sorted(blocks.values(),key=breadth,reverse=True)
 assert breadth(basis)>breadth(alt) and np.array_equal(basis[:15],alt[:15])
 fixed,proof=reseat_support(basis[:15],seats[g]);assert np.array_equal(fixed[:5],basis[:5]) and np.array_equal(fixed[10:],basis[10:15])
 proof.update(originalActualNativeFullBasisSHA256=h32(basis),originalActualNativeFoldedSHA256=h32(alt),originalNativeMatchedCoordinateBlocks=sorted(blocks),originalFullNativeBladeBasisAndFoldedSubsetsPreserveExactSHA256=[dict(j=j,basis=h32(basis[15+78*j:15+78*(j+1)]),alternate=h32(alt[15+78*j:15+78*(j+1)])) for j in range(10)],pureSourceExpectedOriginalLerpPivots=[[float(t) for t in v] for v in seats[g]])
 r[str(g)]=proof
out=dict(kind='Exact stored C2.8.1 native donor coordinate readback, conservative local twig and root-ring interior geometry; not native Blender evaluation or optics',actualParentNeutralRawSHA256=H(raw),actualOriginalSourceFourDonorProof=r,nativeLaunched=False)
f=Q/'BUNDLED-PYTHON-PARENT-DONOR-MESH-CLOSED-SHELL-READBACK.json'
with f.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write('\n')
print('PROOF',H(f));
for g,a in r.items():print(g,'old minimum mm',min(a['originalPetioleInteriorFacePlaneMarginsM'])*1000,'new',min(a['correctedPetioleInteriorFacePlaneMarginsM'])*1000,'retained curvature fraction',a['originalCurvatureFractionRetained'],'moved mm',a['maximumActualMidRingDisplacementM']*1000)
