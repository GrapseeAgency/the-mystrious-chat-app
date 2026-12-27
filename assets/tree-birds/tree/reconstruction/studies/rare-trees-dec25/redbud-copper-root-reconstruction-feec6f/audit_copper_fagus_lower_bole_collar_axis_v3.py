#!/usr/bin/env python3
"""Independent official bundled NumPy source parity and measured
Fagus collar fairness / mature material axis coordinates. No native.
Reports actual physical surface changes, not optical acceptance."""
import argparse,hashlib,importlib.util,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def metrics(x,L,k):
 s=L.sockets[k];v=x[np.asarray(s['boundary'],int)].astype(float);b,n,t=L[k];shaft=x[b:b+n].astype(float);u=np.arange(len(v))*n/len(v);i=np.floor(u).astype(int);a=(u-i)[:,None];end=shaft[i]*(1-a)+shaft[(i+1)%n]*a
 rs=[]
 for j,ix in enumerate(s['transitionRings']):
  q=x[np.asarray(ix,int)].astype(float);d=q-q.mean(0);r=np.linalg.norm(d,axis=1);normal=d/np.maximum(r[:,None],1e-15);w=(j+1)/3.;chord=(1-w)*v+w*end;residual=np.sum((q-chord)*normal,axis=1);angular=residual-(np.roll(residual,1)+np.roll(residual,-1))*.5
  rs.append({'transition':j+1,'physicalAngularShoulderResidualRmsM':float(np.sqrt(np.mean(angular**2))),'physicalAngularShoulderResidualMaxAbsM':float(np.max(abs(angular))),'meanPhysicalRingRadiusM':float(r.mean()),'originalBoundaryHeightM':float(np.ptp(v[:,2]))})
 return rs
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args()
 need(not a.out.exists() and np.__version__=='1.24.3' and H(a.proof)==a.proof_sha,'actual complete source proof, official bundled NumPy')
 q=json.loads(a.proof.read_text());need(q['actualAllAffectedRestWindGradeAndContactClear'] and not q['held'] and not q['nativeStarted'],'complete actual Fagus source gate')
 from build_root_clear_near_groundcover_source_v3 import model
 from copper_beech_lower_bole_collar_source_v3 import FagusLowerBoleCollar,interp,seat_compare
 old,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)==q['actualParentFourSectorSourceProofSHA256'],'exact actual parent source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T
 failed=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V1.json';need(H(failed)==q['actualPreservedRejectedV1SourceProofSHA256']=='dd9872eb3acd2c04d2c1578e5f9006c0d7d236315d5e197e887cf0f4a94b0c44','preserved actual V1 negative geometry scope')
 f2=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V2.json';need(H(f2)==q['actualPreservedRejectedV2SourceProofSHA256']=='376725a44129c0c41be29cd232a5f24429cc10bc2c92f5745b0475e4663ba90f','preserved actual V2 negative source')
 fb=json.loads(failed.read_text());fb2=json.loads(f2.read_text());badtri=sorted({i for f in (fb,fb2) for z in f['actualContactIntervalWitnesses'] for e in z['newContactOrGradeIssues'] for n in ('new_rest_pairs','new_wind_pairs') for pair in e[n] for i in pair});need(badtri==q['actualV1V2ConflictTriangleIDs'],'actual same conflict triangle IDs')
 badverts=np.unique(T[np.asarray(badtri,int)].ravel());protect=np.unique(T[np.isin(T,badverts).any(1)].ravel());need(len(protect)==q['actualConflictAndOneHopProtectedPoints'],'actual exact corrected conflict neighborhood scope')
 shape=FagusLowerBoleCollar(tree,L,org,old,cw,protect)
 records=[];new={};changed=set();exp={r['frame']:r for r in q['newShapeKeyHashes']}
 for fr,x in old.items():
  y,w=shape.apply(x,fr);ii=np.flatnonzero(np.any(x!=y,axis=1));r=exp[fr];need(F(x)==r['old'] and F(y)==r['new'] and len(ii)==r['actualChangedRows'],'actual exact original/new source independent official NumPy shape key f'+str(fr))
  records.append({'frame':fr,'old':F(x),'new':F(y),'actualChangedRows':len(ii)});new[fr]=y;changed.update(map(int,ii))
 need(len(changed)==q['actualChangedUniqueWoodPoints'],'actual complete geometry scope')
 # Re-measure true material seats independently under official bundled
 # runtime at all original affected half-date and fractional event times.
 maxd=maxr=0.;margin=float('inf');current=None
 for g,i,f in shape.witness_roster:
  if current!=f:x=interp(old,f);y=interp(new,f);current=f
  d,r,m=seat_compare(x,y,tree,L,shape.actor_by[g,i],f,cw);need(d<=2e-7 and r<=1e-5 and(m is None or m>0.),'actual source Fagus actor material seat parity')
  maxd=max(maxd,d);maxr=max(maxr,r)
  if m is not None:margin=min(margin,m)
 oldm,newm=old[282],new[282];measured={}
 for k in shape.selected:
  measured[k]={'old':metrics(oldm,L,k),'new':metrics(newm,L,k)}
  need(np.array_equal(oldm[L.sockets[k]['boundary']],newm[L.sockets[k]['boundary']]),'actual original host aperture remains exact')
  b,n,t=L[k];need(np.array_equal(oldm[b:b+n*len(t)],newm[b:b+n*len(t)]),'actual whole selected original branch owner geometry rings exact')
 ap=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py';need(H(ap)=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','exact shared generic ring-local material coordinate helper')
 spec=importlib.util.spec_from_file_location('generic_ring_local_bark_coordinates',ap);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 values,witness=m.bark_axis_coordinates(tree,L,newm);need(values.shape==newm.shape and np.isfinite(values).all() and len(witness)==len(L.sockets),'actual full native-derived Fagus local measured bark coordinate coverage')
 out={'kind':'Independent official Blender bundled NumPy Fagus physical bole/collar source parity and actual local mature bark coordinate field; no native Blender execution','actualPhysicalSourceProofSHA256':H(a.proof),'actualFourSectorParentSourceProofSHA256':H(parent),'actualAll23OriginalSourceKeyHashesExact':True,'actualSourceKeyRecords':records,'actualNewMatureGeometrySHA256':F(newm),'actualNewMatureLocalBarkFieldSHA256':F(values),'actualBarkMaterialPointCount':len(values),'actualSharedSocketCoordinateWitnessCount':len(witness),'actualUniqueChangedVertices':len(changed),'actualActorMaterialSeatWitnessCount':len(shape.witness_roster),'actualMaximumMaterialSeatErrorM':maxd,'actualMaximumOrientationComponentError':maxr,'actualMinimumInsideRingMarginM':margin,'actualMeasuredCollarAngularShoulderFairness':measured,'nativeStarted':False,'numpy':np.__version__,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('FAGUS_OFFICIAL_PHYSICAL_AND_BARK_SOURCE_PARITY',H(a.out),flush=True)
if __name__=='__main__':main()
