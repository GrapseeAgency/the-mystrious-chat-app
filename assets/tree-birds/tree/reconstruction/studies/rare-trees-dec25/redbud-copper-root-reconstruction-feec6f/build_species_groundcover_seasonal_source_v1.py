#!/usr/bin/env python3
"""Species clock-linked seasonal near-field grass, actual original blade IDs,
grade seats and root-clear XY footprints preserved. No new grass or native
execution. Mature year only, smoothly green-up and dormant standing tips.
"""
import argparse,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
PROOFS={'rising-sun-redbud':'bb60d7dcfd7e3d33dd7c016447f1652e7d4a63e5ef8f9f79e732ad5351e35fa1','copper-beech':'6c0b8ccee3b4ffe96a188b8b750772c911861cc2e8c5ee842a3a56e061623922'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def lin(s):
 q=np.asarray([int(s[i:i+2],16)/255. for i in (0,2,4)])
 return np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4)
def ease(x):return x*x*(3-2*x)
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--species',choices=tuple(PROOFS),required=True)
 for n in ('grass-cache','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();S=a.root/a.species;need(not a.out.exists() and a.out.resolve().is_relative_to(S),'fresh additive source output')
 proof=a.grass_cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';need(a.grass_cache.resolve().is_relative_to(S) and H(proof)==PROOFS[a.species],'actual existing root-clear physical blade source');q=json.loads(proof.read_text());need(q['actual_all_blade_footprints_clear'] and q['actual_all_base_edge_seats_within_1micrometer_of_target'] and not q['nativeStarted'],'actual original grass full footprint and grade proof')
 for n,r in q['cache_files'].items():
  x=a.grass_cache/n;need(x.is_file() and not x.is_symlink() and H(x)==r['sha256'] and x.stat().st_size==r['bytes'],'exact original numeric blade fields')
 if a.species=='copper-beech':
  sys.path.insert(0,str(S/'revision-c2-9-persistent-spray-wood-node-leaves/src'));sys.path.insert(0,str(S/'revision-c2-10-2-exact-c29-local-transfer-patch/src'))
  from detached_petiole_transfer import exact_terrain_grid,ActualPolarGround
  # actual Fagus chronology: dormant f290, spring leaf burst 365,
  # summer 470, copper senescence 583, winter 651.
  knots=[(1,0.),(254,0.),(290,.78),(312,.78),(365,0.),(470,.06),(548,.22),(583,.48),(651,.88),(672,.88)]
  base,mid,tip=map(lin,('3c4a35','64724a','8d986b'));winterbase,wintermid,wintertip=map(lin,('49503a','77714e','a39466'))
 else:
  sys.path.insert(0,str(S/'revision-c3-9-true-root-collar-continuity/src'));sys.path.insert(0,str(S/'revision-c3-10-1-aperture-root-crest/src'))
  from leaf_mass_contact import exact_terrain_grid,ActualPolarGround
  # actual Cercis chronology: dormant 291, flowers 347, young leaf 410,
  # summer 515, autumn 560, winter 651. Ground vegetation greens early.
  knots=[(1,0.),(254,0.),(291,.72),(309,.72),(358,0.),(467,.04),(515,.10),(560,.48),(651,.88),(672,.88)]
  base,mid,tip=map(lin,('3c4c32','657748','909b65'));winterbase,wintermid,wintertip=map(lin,('48543a','7b7147','a99a6b'))
 import plant_model
 sourceclock=plant_model.SPECS[a.species]['clock'];need(set(sourceclock.values()).intersection({f for f,v in knots}) and max(f for f,v in knots)==672,'actual species source year and camera clock')
 terrain,faces,radii=exact_terrain_grid();need(F(terrain)==q['actual_terrain_sha256'],'actual same triangulated surface');grade=ActualPolarGround(terrain,faces,radii)
 V=np.load(a.grass_cache/'blade-vertices.npy',allow_pickle=False);mi=np.load(a.grass_cache/'blade-material.npy',allow_pickle=False);n=q['actual_real_blades'];need(V.shape==(n,7,3) and mi.shape==(n,),'actual complete grass roster')
 z=grade(V[:,:,0],V[:,:,1]);offset=V[:,:,2].astype(float)-z;need(np.max(abs(offset[:,:2]+.0008))<=1e-6 and np.min(offset[:,2:])>0.,'actual unchanged buried grass roots and positive upper blade grades')
 # Continuous terrain plane global slope bound over original source deck.
 # For every upper face triangle any point has at least its min vertex
 # gap minus this Lipschitz slope times XY diameter. If shortening cannot
 # conservatively retain positive grade throughout, keep that blade exact.
 L=float(max(np.linalg.norm(grade.tri0[...,:2],axis=-1).max(),np.linalg.norm(grade.tri1[...,:2],axis=-1).max()))
 center=V[:,:2,:2].astype(float).mean(1);x,y=center.T;patch=.5+.24*np.sin(2.81*x+1.95*y)+.19*np.cos(4.2*x-3.14*y)+.07*np.sin(18.2*x+8.6*y);patch=np.clip(patch,0,1)
 shrink=.65+.20*patch
 W=V.copy();W[:,2:,2]=(z[:,2:]+offset[:,2:]*shrink[:,None]).astype('<f4')
 upper=np.asarray([[3,2,4],[3,4,5],[5,4,6]],int);diam=np.linalg.norm(V[:,upper][:,:,:,None,:2]-V[:,upper][:,:,None,:,:2],axis=-1).max((2,3))
 c2=W[:,:,2].astype(float)-z;lower=c2[:,upper].min(-1)-L*diam;safe=np.all(lower>2e-6,axis=1);W[~safe]=V[~safe]
 need(np.array_equal(W[:,:,:2],V[:,:,:2]) and np.array_equal(W[:,:2],V[:,:2]) and np.all(W[:,:,2]<=V[:,:,2]) and np.all(W[:,2:,2].astype(float)-z[:,2:]>0.),'actual same root-clear horizontal footprint, unchanged buried bases and no blade lifted beyond original swept wood bound')
 changed=np.any(W!=V,axis=(1,2));need(changed.any() and np.all(safe[changed]),'actual only conservative grade-safe upper blade shortening')
 # Individual winter tint varies with actual blade station and retained
 # original four material index classes. Roots remain green, only
 # distal tips warm into restrained straw; same blade identities.
 weather=np.clip(.32+.56*patch+.08*(mi.astype(float)/3.),.25,.93);pal=np.asarray([base,base,mid,mid,mid,mid,tip]);dead=np.asarray([winterbase,winterbase,wintermid,wintermid,wintermid,wintermid,wintertip]);ramp=np.asarray([.32,.32,.57,.57,.76,.76,1.]);tint=pal[None]+(dead-pal)[None]*weather[:,None,None]*ramp[None,:,None]
 tint=np.concatenate((tint,np.ones((n,7,1))),axis=2).astype('<f4')
 # Smooth interpolation of every new seasonal key every 4 frames plus
 # original source landmarks. No saw-tooth, disappearance or clock reset.
 times=sorted(set(range(1,673,4))|{i for i,w in knots});key=[]
 for f in times:
  i=min(len(knots)-2,max(0,np.searchsorted([q[0] for q in knots],f,'right')-1));a0,v0=knots[i];b0,v1=knots[i+1];u=float(np.clip((f-a0)/(b0-a0),0,1));key.append([f,float(np.float32(v0+(v1-v0)*ease(u)))])
 need(key[0]==[1,0.] and key[-1][0]==672 and max(v for f,v in key)<=1. and all(b[0]>a[0] for a,b in zip(key,key[1:])),'actual exact independent smoothly sampled weight clock')
 a.out.mkdir(mode=0o700);np.save(a.out/'dormant-vertices.npy',W,allow_pickle=False);np.save(a.out/'dormant-tint.npy',tint,allow_pickle=False)
 out={'kind':'Species source-clock seasonal standing grass, same original individual root-clear grass blade identities, native material/shape author pending','species':a.species,'actualOriginalGrassSourceProofSHA256':H(proof),'actualOriginalGrassGeometrySHA256':F(V),'actualDormantGrassGeometrySHA256':F(W),'actualDormantIndividualTintSHA256':F(tint),'actualOriginalBladeCount':n,'actualRootClearXYAndBuriedBasesExact':True,'actualOriginalUpperBladeVerticesPositiveGrade':True,'actualConservativelyShortenedBlades':int(changed.sum()),'actualNonShortenedOriginalBlades':int((~changed).sum()),'actualOriginalAllSoilPlaneSlopeBound':L,'actualMinimumChangedUpperBladeTriangleConservativeGradeGapM':float(lower[changed].min()),'actualMaximumUpperBladeDormantDropM':float(np.max(V[:,:,2]-W[:,:,2])),'actualSpeciesSourceSeasonClock':sourceclock,'actualNewDormancySmoothSourceKnots':knots,'actualNativeExactSeasonWeights':key,'cache_files':{n:{'sha256':H(a.out/n),'bytes':(a.out/n).stat().st_size} for n in ('dormant-vertices.npy','dormant-tint.npy')},'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 (a.out/'SPECIES-GROUNDCOVER-SEASONAL-SOURCE.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('SPECIES_GROUNDCOVER_SEASONAL_SOURCE',a.species,H(a.out/'SPECIES-GROUNDCOVER-SEASONAL-SOURCE.json'),flush=True)
if __name__=='__main__':main()
