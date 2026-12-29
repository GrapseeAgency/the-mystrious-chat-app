"""Actual f166 root flare shape beyond prior centerline sinking:
source-fixed asymmetric dorsal shoulder recession from real cross-section
and developmental station, no fake added soil or overlaid geometry.
Preserve old stem/root/lateral shared apertures, buried cap, all XY,
actual crest height and all subcambial/underside vertices. Local physical
candidate only; original source and prior crest qualification untouched."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_f166_root_crown_habitat_source_dec29_v1 import terrain_surface
D=Path(__file__).resolve().parent
C='d75dfc6c8e71b7cfaac686ae663a003ea4f05c0881ca4bf3ef83f44dbe192d19';B='acdb7894f02c07a2dc58b87cc4f910e89da74ba7680103ecc215747343a89f12';R='a54581df4057648b4f0290e360cb50483b76c1050d76b26f1e2800a6fb2fd842'
def main():
 p=argparse.ArgumentParser()
 for k in ('compound','receipt','crest','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.compound,a.receipt,a.crest))==(B,R,C),'exact prior coherent f166 and corrected roots')
 with np.load(a.compound,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 q=json.loads(a.receipt.read_text());need({**q['actualOriginalArraySHA256'],**q['actualAddedArraySHA256']}=={k:F(v,v.dtype.str) for k,v in d.items()},'actual all original source arrays')
 r=json.loads(a.crest.read_text());X=d['actual_root_corrected_wood_xyz'];Y=X.copy();ids=d['wood_original_ids'];faces=np.split(d['terrain_vertices'],d['terrain_offsets'][1:-1]);G=[terrain_surface(d['terrain_xyz'],faces),terrain_surface(d['terrain_xyz'],[np.roll(f,-1) if len(f)==4 else f for f in faces])];rows=[]
 for jj,z in enumerate(r['actualRows']):
  I=np.asarray(z['actualOriginalRingIDs']);J=np.searchsorted(ids,I);A=X[J].astype(float);need(F(X[J],'<f4')==z['actualCorrectedRootXYZSHA256'],'actual previous physical root crest')
  old= np.asarray([A[:,:,2]-g(A[:,:,0],A[:,:,1]) for g in G]);center=A.mean(1);radius=np.max(A[:,:,2]-center[:,None,2],axis=1);rootxy=center[-1,:2]-center[0,:2];rootxy/=np.linalg.norm(rootxy);side=np.array([-rootxy[1],rootxy[0]]);lr=(A[:,:,:2]-center[:,None,:2])@side;sidel=np.maximum(np.max(np.abs(lr),axis=1),1e-8);lr/=sidel[:,None]
  u=np.clip((A[:,:,2]-center[:,None,2])/np.maximum(radius[:,None],1e-8),0,1)
  # Zero displacement at underside, actual highest ridge and both exact
  # shared boundary stations; shoulder shape from actual left/right
  # root material coordinates, not global noise.
  shape=4*u*(1-u);w=np.zeros(len(A));shared=z['actualOriginalSharedMaterialRings'];h=min(v for v in shared if v>0);s=np.arange(2,h+1);w[s]=np.sin(np.pi*(s-2)/(h-2))**2;w[2]=w[h]=0
  asym=(.78+.22*lr)*(1+.06*jj);shift=-.11*radius[:,None]*shape*w[:,None]*asym
  # Leave exact maximum local crown on BOTH original terrain diagonal
  # surfaces and all actual buried support. Ensure no new root overlap
  # outside old whole section AABB (lowered dorsal point cannot cross its
  # unchanged own section center, which is itself above lowest source).
  protect=(u<=0)|np.any(old<=0,axis=0)
  for gg in old:
   protect[np.arange(len(A)),np.argmax(gg,axis=1)]=True
  shift[protect]=0
  V=A.copy();V[:,:,2]+=shift;V=V.astype('<f4')
  need(np.array_equal(V[:,:,:2],X[J][:,:,:2]) and np.array_equal(V[shared],X[J][shared]) and np.array_equal(V[-1],X[J][-1]) and np.array_equal(V[protect],X[J][protect]),'literal original host and underside material, shared cuts, cap and XY')
  new=np.asarray([V[:,:,2].astype(float)-g(V[:,:,0],V[:,:,1]) for g in G]);need(np.max(np.abs(new.max(2)-old.max(2)))<2e-7 and np.all(new<=old+2e-7),'actual original two fan grade crest exact')
  need(np.all(V[:,:,2]>=A[:,:,2].min(1)[:,None]-1e-8),'actual source per-ring material envelope remains conservative')
  m=np.any(V!=X[J],axis=2);need(m.any(),'actual new physical shoulder relief');Y[J]=V
  rows.append({'actualRoot':z['actualRoot'],'actualOriginalRingIDs':I.tolist(),'actualPriorRootXYZSHA256':z['actualCorrectedRootXYZSHA256'],'actualNewRootXYZ':V.tolist(),'actualNewRootXYZSHA256':F(V,'<f4'),'actualChangedOriginalPointCount':int(m.sum()),'actualOriginalAllSharedAndBuriedPointsExact':True,'actualMaximumDorsolateralRecessionM':float(-shift.min()),'actualPriorRootCrestBothFansM':old.max(2).tolist(),'actualNewRootCrestBothFansM':new.max(2).tolist(),'actualHeldStrictSourceAndHabitatPending':True,'held':True})
 need(np.array_equal(X[:,:2],Y[:,:2]),'all source true root XY and old crown unchanged')
 o={'kind':'Actual Copper source f166 rounded asymmetric dorsolateral root shoulder developmental geometry, same prior crest, grade and all shared and buried physical supports exact. No soil hiding. Strict and habitat source gates pending.','actualPriorCompoundSHA256':B,'actualPriorFullRootGeometrySHA256':F(X,'<f4'),'actualNewRootGeometrySHA256':F(Y,'<f4'),'actualRows':rows,'nativeStarted':False}
 a.out.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(H(a.out),o['actualNewRootGeometrySHA256'],[(x['actualRoot'],x['actualChangedOriginalPointCount'],x['actualMaximumDorsolateralRecessionM']) for x in rows])
if __name__=='__main__':main()
