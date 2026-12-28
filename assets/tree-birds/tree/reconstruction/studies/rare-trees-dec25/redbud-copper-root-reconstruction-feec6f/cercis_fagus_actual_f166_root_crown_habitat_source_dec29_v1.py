#!/usr/bin/env python3
"""Distinct actual fixed f166 near-field habitat, not a reconstructed
historical full-life groundcover. Preserve exact actual wood, foliage,
terrain and previous held corrections. Rooted individual bent grass
laminae use unchanged original groundcover artist dimensions/seed.
Conservative static XY footprint avoids every actual nearby wood and
existing foliage envelope expanded by prior source wind bound. No native,
no continuous lifecycle claim and no new root geometry.
"""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_f166_new_leaf_source_pose_dec29_v1 import world_existing
HERE=Path(__file__).resolve().parent
SPECS={'rising-sun-redbud':('eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32',.014,2.3,.084,(.105,.050,.009),5200,912507,.013),'copper-beech':('8dc65aa12382370f460bcf25cf281c55c7339a14a3dd6b919fc41c19c6f8fb65',.032,6.2,.105,(.650,.240,.030),7400,761204,.023)}
def terrain_surface(terrain,faces):
    src=HERE.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py'
    need(H(src)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact prior stored-terrain triangle plane source')
    cl=next(q for q in ast.parse(src.read_text()).body if isinstance(q,ast.ClassDef) and q.name=='ActualPolarGround')
    ns={'np':np,'math':math};exec(compile(ast.Module(body=[cl],type_ignores=[]),str(src),'exec'),ns)
    radii=np.r_[np.linspace(.035,3.,55),np.geomspace(3.12,26.,26),np.geomspace(26.6,632.,36)]
    return ns['ActualPolarGround'](terrain,faces,radii)
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=SPECS);p.add_argument('source',type=Path);p.add_argument('terrain',type=Path);p.add_argument('out',type=Path);p.add_argument('--override',type=Path);a=p.parse_args();bh,cell,rad,maxh,wind,want,seed,spread=SPECS[a.species];bundle=a.out.with_suffix('.npz');need(not a.out.exists() and not bundle.exists() and H(a.source)==bh,'exact original fixed f166 source')
 terrainhash={'rising-sun-redbud':'e0f0ffce71c96669a085a2f525b7653e190844c5ced34d35c1a0e1b289a5026e','copper-beech':'00d328a75d66aa3e1008952eeda6425cbb75fb23164d23f5b39b5ed367505664'}[a.species];need(H(a.terrain)==terrainhash,'exact original fixed f166 terrain and material source')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(a.terrain,allow_pickle=False) as z:terrain=z['terrain_xyz'];toff=z['terrain_offsets'];tf=z['terrain_vertices']
 faces=[tuple(map(int,tf[l:r])) for l,r in zip(toff[:-1],toff[1:])];grade=terrain_surface(terrain,faces)
 X=d['wood_xyz'].astype(float);ids=d['wood_original_ids'];off=d['wood_offsets'];flat=d['wood_poly_vertices'];ix=np.searchsorted(ids,flat);need(np.array_equal(ids[ix],flat),'exact original wood indexed closure')
 W=X[ix];lower=np.minimum.reduceat(W,off[:-1],axis=0)-np.asarray(wind);upper=np.maximum.reduceat(W,off[:-1],axis=0)+np.asarray(wind)
 ov=None
 if a.species=='rising-sun-redbud':
  need(a.override and H(a.override)=='8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05','exact existing original leaf98 fixed qualification')
  with np.load(a.override,allow_pickle=False) as z:ov=z['actual_actor_local_override_xyz']
 near=[];lim=int(math.ceil(rad/cell));extent=lim*cell;dim=lim*2;highest=float(terrain[(np.abs(terrain[:,:2])<=extent+1.5).all(1),2].max())
 for i in range(len(d['actor_group'])):
  P=world_existing(d,i,ov if i==58 and ov is not None else None);lo=P.min(0)-np.asarray(wind);hi=P.max(0)+np.asarray(wind)
  if lo[2]<=highest+maxh+.008 and (lo[:2]<=extent).all() and (hi[:2]>=-extent).all():near.append((lo,hi,i))
 keep=(lower[:,2]<=highest+maxh+.008)&(lower[:,:2]<=extent).all(1)&(upper[:,:2]>=-extent).all(1);lo=lower[keep,:2]-.004;hi=upper[keep,:2]+.004
 if near:lo=np.r_[lo,[x[0][:2]-.004 for x in near]];hi=np.r_[hi,[x[1][:2]+.004 for x in near]]
 acc=np.zeros((dim+1,dim+1),np.int32);i0=np.clip(np.floor((lo+extent)/cell).astype(int),0,dim-1);i1=np.clip(np.floor((hi+extent)/cell).astype(int),0,dim-1)+1
 np.add.at(acc,(i0[:,0],i0[:,1]),1);np.add.at(acc,(i1[:,0],i0[:,1]),-1);np.add.at(acc,(i0[:,0],i1[:,1]),-1);np.add.at(acc,(i1[:,0],i1[:,1]),1);blocked=acc.cumsum(0).cumsum(1)[:-1,:-1]>0
 # Actual central stem near grade exposed soil. Do not hide root flare
 # beneath grass; preserve soil inside actual basal stem radius plus
 # previous source blade maximum height. This is an artist habitat rule.
 stem_limit=8844 if a.species=='rising-sun-redbud' else 5952
 S=X[(ids<stem_limit)&(d['bark_root']==0)] if 'bark_root' in d else X[ids<stem_limit]
 nearstem=S[np.abs(S[:,2]-grade(S[:,0],S[:,1]))<=maxh]
 need(len(nearstem)>0,'actual basal stem envelope')
 bare=float(np.linalg.norm(nearstem[:,:2],axis=1).max()+maxh)
 rng=np.random.default_rng(seed);N=want*12
 # Generate deterministic tuft centers then blades vectorized. Original
 # old groundcover distribution/no harsh circular boundary preserved.
 r=rad*np.sqrt(rng.random(N));th=rng.uniform(0,math.tau,N);x=r*np.cos(th);y=r*np.sin(th);field=.55+.20*np.sin(4.7*x+2.4*y)+.13*np.sin(-3.9*x+5.3*y)+.09*np.cos(8.1*x-1.7*y)
 use=(rng.random(N)<=field)&(rng.random(N)<=(1.-.45*(r/rad)**4))&(r>bare);cent=np.stack((x[use],y[use]),axis=1);h0=rng.uniform(.026,maxh*.90,len(cent));count=rng.integers(4,9,len(cent));tuft=np.repeat(np.arange(len(cent)),count)
 # Bound the candidate vectorized sample to twice the desired size;
 # additional chunks may be consumed deterministically only if needed.
 accepted=[];mat=[];tufts=[]
 for l in range(0,len(tuft),want*2):
  q=tuft[l:l+want*2];xy=cent[q]+rng.normal(0,spread,(len(q),2));xx,yy=xy.T;h=np.minimum(maxh,h0[q]*rng.uniform(.55,1.1,len(q)));w=rng.uniform(.0016,.0035,len(q));az=rng.uniform(0,math.tau,len(q));lean=rng.uniform(.18,.56,len(q));u=np.stack((np.cos(az),np.sin(az),np.zeros(len(q))),axis=1);v=np.stack((-u[:,1],u[:,0],u[:,2]),axis=1);z=np.array((0.,0.,1.));P=np.c_[xy,grade(xx,yy)-.0008];Q=P+h[:,None]*(.36*z+.12*lean[:,None]*v);R=P+h[:,None]*(.72*z+.50*lean[:,None]*v);tip=P+h[:,None]*(.97*z+lean[:,None]*v);V=np.stack((P-u*w[:,None],P+u*w[:,None],Q+u*w[:,None]*.71,Q-u*w[:,None]*.71,R+u*w[:,None]*.31,R-u*w[:,None]*.31,tip),axis=1).astype('<f4');V[:,:2,2]=grade(V[:,:2,0],V[:,:2,1])-.0008
  l0=np.floor((V[:,:,:2].min(1)+extent)/cell).astype(int);l1=np.floor((V[:,:,:2].max(1)+extent)/cell).astype(int);valid=((l0>=0)&(l1<dim)).all(1)&(np.linalg.norm(V[:,:,:2],axis=2).min(1)>bare)
  # Exact conservative summed occupancy integral for each footprint.
  integral=np.pad(blocked.astype(np.int64).cumsum(0).cumsum(1),((1,0),(1,0)));I=np.flatnonzero(valid);a0=l0[I];a1=l1[I]+1;occupied=integral[a1[:,0],a1[:,1]]-integral[a0[:,0],a1[:,1]]-integral[a1[:,0],a0[:,1]]+integral[a0[:,0],a0[:,1]];I=I[occupied==0]
  margin=V[I,:,2].astype(float)-grade(V[I,:,0],V[I,:,1]);need((np.abs(margin[:,:2]+.0008)<1e-6).all() and (margin[:,2:]>0).all(),'actual original terrain root seats exact')
  accepted.extend(V[I]);tufts.extend(q[I]);mat.extend(rng.choice(4,len(I),p=[.13,.31,.4,.16]).tolist())
  if len(accepted)>=want:break
 need(len(accepted)>=want,'actual fixed habitat target blade count');V=np.asarray(accepted[:want],dtype='<f4');T=np.asarray(tufts[:want],dtype='<i8');M=np.asarray(mat[:want],dtype='u1')
 # Final independent exact footprint readback.
 l0=np.floor((V[:,:,:2].min(1)+extent)/cell).astype(int);l1=np.floor((V[:,:,:2].max(1)+extent)/cell).astype(int)+1;need(((l0>=0)&(l1<=dim)).all(),'actual source bounds');o=integral[l1[:,0],l1[:,1]]-integral[l0[:,0],l1[:,1]]-integral[l1[:,0],l0[:,1]]+integral[l0[:,0],l0[:,1]];need((o==0).all(),'all actual source blade wood/leaf footprint exclusion')
 margin=V[:,:,2].astype(float)-grade(V[:,:,0],V[:,:,1]);np.savez_compressed(bundle,blade_xyz=V,blade_tuft=T,blade_material=M)
 out={'kind':'Actual fixed f166 original root/crown habitat with rooted near-field blades, conservative exact static wood/leaf exclusion using previous source wind bound, no old geometry changed','species':a.species,'actualSourceBundleSHA256':H(a.source),'actualTerrainBundleSHA256':H(a.terrain),'actualTerrainXYZSHA256':F(terrain,'<f4'),'actualOriginalWoodFaceCount':len(off)-1,'actualOriginalFoliageCount':len(d['actor_group']),'actualNearGradeWoodFaceEnvelopes':int(keep.sum()),'actualNearGradeFoliageEnvelopeActorIDs':[r[2] for r in near],'actualPreviousSourceWindXYZBoundM':list(wind),'actualVisibleBareRootCollarRadiusM':bare,'actualTerrainFacetNormalsDotMin':grade.minQuadDefaultTriangleNormalsDot,'actualGroundcoverBladeCount':len(V),'actualTuftCount':len(np.unique(T)),'actualMaxGroundRootSeatErrorM':float(np.max(np.abs(margin[:,:2]+.0008))),'actualMinUpperGroundClearanceM':float(margin[:,2:].min()),'actualAllBladeStaticWoodFoliageFootprintsClear':True,'actualOriginalTerrainWoodAndFoliageGeometryUnchanged':True,'actualArraySHA256':{'blade_xyz':F(V,'<f4'),'blade_tuft':F(T,'<i8'),'blade_material':F(M,'u1')},'actualSourceGeometryBundleSHA256':H(bundle),'actualSourceGeometryBundleBytes':bundle.stat().st_size,'nativeStarted':False,'allAcrossAgeAndArtAcceptancePending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),H(bundle),len(V),len(np.unique(T)),flush=True)
if __name__=='__main__':main()
