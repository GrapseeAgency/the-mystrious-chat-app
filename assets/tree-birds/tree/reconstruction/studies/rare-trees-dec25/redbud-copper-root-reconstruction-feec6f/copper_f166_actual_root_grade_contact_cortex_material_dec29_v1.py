"""Actual rooted Copper Beech cortex optical field based on finished local
wood/tip compound, actual triangulated source grade and rooted soil aggregate.
No invented terrain or world-height bands. The original bark source material,
root weights, biological age, wood/soil/leaf geometry and native stock remain
unchanged. Add only actual grade evidence and restrained local substrate tint
for a future native scene. Parameters are artistic, not measured moisture.
Reference: European beech generally smooth gray bark, unusually shallow roots
(https://www.arboretum.purdue.edu/explorer/plants/225/). No moss/soil texture
invented. No native or network operation."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
P='777f8cdefe77e7d2d39a1d741cb30ec55a008261adfedbef771dce8075f06e86'
R='f23dd2b228c8452b3dc9e63e76c1abbf61fea12c492d26bb986051035cfc49ea'
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def grade(V,offset,flat,xy,fan):
 """Use actual polar mesh topology and exact barycentric grade of both
 original polygon triangulations, not ideal analytic grade or nearest sample."""
 count=np.diff(offset);N=int(np.count_nonzero(count==3));need(N==126 and np.all(count[:N]==3) and np.all(count[N:]==4),'actual original source polar terrain topology')
 rings=(len(V)-1)//N;need(rings*N==len(V)-1 and len(count)==N*rings,'literal actual polar terrain rings')
 radii=np.linalg.norm(V[1::N,:2],axis=1);theta=np.arctan2(xy[:,1],xy[:,0])%(2*np.pi);step=2*np.pi/N;sector=np.floor(theta/step).astype(int);r=np.linalg.norm(xy,axis=1)*np.cos(theta-(sector+.5)*step)/np.cos(step/2);ring=np.searchsorted(radii,r,side='left');ring=np.clip(ring,0,rings-1)
 P0=np.empty((len(count),4),int);P0[:N,:3]=flat[offset[:N,None]+np.arange(3)];P0[:N,3]=P0[:N,0];P0[N:]=flat[offset[N:-1,None]+np.arange(4)]
 best=np.full(len(xy),-np.inf);height=np.full(len(xy),np.nan);face=np.full(len(xy),-1,int)
 for dr in (-1,0,1):
  rr=np.clip(ring+dr,0,rings-1)
  for ds in (-1,0,1):
   sec=(sector+ds)%N;fi=rr*N+sec
   IDs=P0[fi];tt=(np.array([0,1,2]),np.array([0,2,3])) if fan==0 else (np.array([1,2,3]),np.array([1,3,0]))
   for j,ids in enumerate(tt):
    T=V[IDs[:,ids]];a,b,c=T[:,0,:2],T[:,1,:2],T[:,2,:2];u=b-a;v=c-a;q=xy-a;det=u[:,0]*v[:,1]-u[:,1]*v[:,0];good=np.abs(det)>1e-20;det=np.where(good,det,1.)
    U=(q[:,0]*v[:,1]-q[:,1]*v[:,0])/det;W=(u[:,0]*q[:,1]-u[:,1]*q[:,0])/det;J=1-U-W;m=np.minimum(np.minimum(U,W),J);take=good&(m>=-1e-8)&(m>best)
    best[take]=m[take];height[take]=((J*T[:,0,2]+U*T[:,1,2]+W*T[:,2,2]))[take];face[take]=fi[take]
 need(np.isfinite(height).all() and (face>=0).all(),'all actual source material seats above literal source terrain interpolated')
 return height,face,best
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('receipt',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and not a.out.with_suffix('.npz').exists() and H(a.source)==P and H(a.receipt)==R,'exact actual prior combined root/tip source and physical receipts')
 q=json.loads(a.receipt.read_text())
 with np.load(a.source,allow_pickle=False) as z:
  W=z['actual_tip_compound_wood_xyz'].astype(float);I=z['actual_tip_compound_wood_original_ids'];T=z['terrain_xyz'].astype(float);O=z['terrain_offsets'];F0=z['terrain_vertices'];root=z['actual_tip_compound_bark_root'].astype(float);start=z['actual_tip_compound_bark_start'];span=z['actual_tip_compound_bark_span'];old=z['actual_root_corrected_wood_xyz'];soil=z['actual_soil_xyz'].reshape(-1,18,3).astype(float);C=z['actual_soil_tint'].reshape(-1,18,4).astype(float)
 need(W.shape==(31021,3) and old.shape==(30956,3) and len(soil)==220 and np.array_equal(C,np.repeat(C[:,:1],18,axis=1)) and ((root>=0)&(root<=1)).all(),'actual prior exact compound mesh and real 220 clod tint source')
 # Actual terrain test uses real mesh vertices, not fabricated geometry.
 sample=np.r_[0,np.arange(1,1000,19),np.arange(1000,len(T),251)];test=T[sample]
 for f in (0,1):
  g,_,_=grade(T,O,F0,test[:,:2],f);need(np.max(np.abs(g-test[:,2]))<2e-7,'literal source vertex grade interpolation')
 g0,f0,b0=grade(T,O,F0,W[:,:2],0);g1,f1,b1=grade(T,O,F0,W[:,:2],1)
 low=W[:,2]-np.maximum(g0,g1);high=W[:,2]-np.minimum(g0,g1)
 # Material follows actual physical grade and original soil-facing root
 # tissue, no world-Z ring on the upright stem or false blanket moss.
 # Conservative upper terrain defines contact zone; two recorded
 # triangulations retained as source physical bounds, not hidden.
 above=1-smooth((low-.004)/.14);contact=root*above
 # Local actual substrate clod tint with continuous distance confidence.
 # Real clod colors only, no painting arbitrary new hue on the trunk.
 ctr=soil.mean(1)[:,:2];c0=C[:,0,:3];near=np.zeros(len(W));tint=np.ones((len(W),4));ix=np.flatnonzero(contact>1e-12)
 for j in range(0,len(ix),512):
  v=ix[j:j+512];dist=np.linalg.norm(W[v,None,:2]-ctr[None],axis=2);order=np.argsort(dist,axis=1,kind='stable')[:,:4];d=np.take_along_axis(dist,order,axis=1);w=np.exp(-(d/.22)**2);ws=w.sum(1);near[v]=1-smooth(d[:,0]/.48);tint[v,:3]=np.sum(c0[order]*w[:,:,None],axis=1)/np.maximum(ws,1e-300)[:,None]
  tint[v[ws<1e-300],:3]=1
 # Slight grade-conditioned tonal transfer and conservative root surface
 # shade. These are author controls, not an observed moisture measurement.
 mix=.25*contact*near;dark=1-.14*contact
 cortex_age=smooth((166.-start)/span);need(np.isfinite(cortex_age).all(),'finite exact original biological age controls')
 need(np.all(mix[root==0]==0) and np.all(dark[root==0]==1) and np.all(contact[low>=.144]<1e-12),'no fake tint on original bark above contact or nonroot')
 arr={'actual_wood_original_ids':I.astype('<i8'),'actual_grade_world_z_both_fans':np.c_[g0,g1].astype('<f4'),'actual_grade_face_ids_both_fans':np.c_[f0,f1].astype('<i8'),'actual_signed_grade_exposure_interval':np.c_[low,high].astype('<f4'),'actual_root_contact_weight':contact.astype('<f4'),'actual_local_substrate_color_rgba':tint.astype('<f4'),'actual_root_substrate_mix':mix.astype('<f4'),'actual_root_contact_dark_factor':dark.astype('<f4'),'actual_original_cortex_age_at_f166':cortex_age.astype('<f4')}
 np.savez_compressed(a.out.with_suffix('.npz'),**arr)
 o={'kind':'Actual whole source f166 Copper Beech grade-conditioned material with real rooted source clod tint, source bark original age and root material retained. Not new geometry, measured environmental moisture, native or art acceptance.','actualPriorSourceSHA256':P,'actualPriorReceiptSHA256':R,'actualWoodVertices':len(W),'actualOriginalRootCorrectedVertexCount':len(old),'actualGradeVertexReadbackWitnesses':len(sample),'actualGradeBothFanSourceCoverageCount':len(W),'actualGradeFanDifferenceMaxM':float(np.max(abs(g0-g1))),'actualRootContactMaterialCount':len(ix),'actualRootContactAboveGradeCount':int(np.count_nonzero((contact>0)&(low>0))),'actualRootSubstrateTransferCount':int(np.count_nonzero(mix>0)),'actualRootSubstrateMixRange':[float(mix.min()),float(mix.max())],'actualRootContactDarkRange':[float(dark.min()),float(dark.max())],'artisticControlExplanation':'0–14% source bark darkening and at most25% color transfer from actual local rooted substrate near physical grade; no observed wetness measurement; original age controls and bark shader remain as previous base','actualNewArraySHA256':{k:F(v,v.dtype.str) for k,v in arr.items()},'actualNewCompactBundleSHA256':H(a.out.with_suffix('.npz')),'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(H(a.out),o['actualNewCompactBundleSHA256'],len(ix),o['actualRootSubstrateTransferCount'],o['actualGradeFanDifferenceMaxM'])
if __name__=='__main__':main()
