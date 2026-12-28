#!/usr/bin/env python3
"""Actual cold source f82 Redbud juvenile g1 lamina candidate seated on
42 original measured actor host rows, source rest attitude/open scale.
Strict all active wood and all selected living lamina contacts: compare
actor/original-face identities and actor pairs because donor tessellation
changes. No donor petiole/vein/cilia triangle contact, wind or native claim.
"""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_juvenile_true_cordate_lamina_dec28_v1 import params,shape,samples
import ast,math
from math import pi,sin
def oldshape(p):
 OLD=HERE.parent/"rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/species_anatomy.py"
 need(H(OLD)=="a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334","source donor pin")
 m=ast.parse(OLD.read_text());b=next(n for n in m.body if isinstance(n,ast.FunctionDef) and n.name=="blade_into");f=next(n for n in b.body if isinstance(n,ast.FunctionDef) and n.name=="shape")
 ns={"math":math,"pi":pi,"sin":sin,"bee":False,"variant":p["g"],**{k:p[k] for k in ("L","W","stem","R","u","d","v")}}
 exec(compile(ast.Module(body=[f],type_ignores=[]),str(OLD),"exec"),ns);return ns["shape"]
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import fold_value
from cercis_juvenile_true_cordate_palmate_rib_surface_dec28_v1 import blade,mesh
HERE=Path(__file__).resolve().parent
def unit(a):return a/np.linalg.norm(a)
def tris(a,fan):
 n,m=a.shape[:2];rows=[]
 for i in range(n-1):
  for j in range(m-1):
   q=[a[i,j],a[i,j+1],a[i+1,j+1],a[i+1,j]];q=q if fan==0 else q[1:]+q[:1]
   rows.extend((q[0],q[1],q[2]) for _ in [0]);rows.append((q[0],q[2],q[3]))
 return np.asarray(rows,float)
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('actors',type=Path);p.add_argument('out',type=Path);a=p.parse_args();sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';donor=HERE/'CERCIS-JUVENILE-TRUE-CORDATE-LAMINA-V1-DEC28.json'
 need(not a.out.exists() and H(a.npz)=='abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880' and H(a.actors)=='fd2d27d6aca8e5c0d51403771798c68b8deb564fe772c542ef9411a4990c7020' and H(donor)=='4eec08aaf3c12ef407b942305686e38c8749a282dc2e3aeadae0b23572db1e56' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact actual source actor/donor/geometry pins')
 exact_sat=onlyfn(sat,'exact_sat');q=json.loads(a.actors.read_text());actors=q['actualAllActorOriginalRowsAndHostMeasurements'];need(len(actors)==42 and not q['actualHeldHostRows'],'actual 42 clear original source hosts')
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_source_ids'];wood=d['original_raw_xyz'];fids=d['original_active_face_ids'];off=d['original_active_polygon_offsets'];flat=d['original_active_polygon_vertices']
 ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));p0=params(1);old=oldshape(p0);s=np.clip(np.linspace(0,1,16),.0004,.9996);q0=np.asarray([np.copysign(abs(v)**.93,v) for v in np.linspace(-1,1,11)]);oldV=np.asarray([[old(float(a0),float(b),1.) for b in q0] for a0 in s],dtype='<f4');S,Q=samples();newV=np.asarray([[shape(p0,float(t),float(q),1.) for q in Q] for t in S],dtype='<f4')
 leafproof=json.loads(donor.read_text())['actualVariants'][1]
 need(F(oldV,'<f4')==leafproof['actualOriginalOpenSHA256'] and F(newV,'<f4')==leafproof['actualCandidateOpenSHA256'],'exact actual g1 original/candidate donor geometry')
 correction=HERE/'CERCIS-ACTUAL-F82-TARGET-PETIOLE-EXTENSION-V1-DEC28.json';need(H(correction)=='731ccfc79ed5cc375603fa01c6b077a12eb646bf9285f345f81ff78ce0c040ec','exact three source corrections');shifts={tuple(r['actor']):np.asarray(r['actualLocalDonorExtensionXYZ'],float) for r in json.loads(correction.read_text())['actualSourceActorRows']}
 ss,qq,ov=blade(p0,1.);_,_,cv=blade(p0,.51);O,FF=mesh(ss,qq,ov);C,CC=mesh(ss,qq,cv);need(np.array_equal(FF,CC),'exact original corrected donor topology')
 worlds={'original':[],'new':[]};meta=[];skipped=[]
 for a0 in actors:
  name=(a0['group'],a0['originalGroupRowIndex']);scale=float(a0['actualOriginalSceneScaleF82'])
  if scale<=0:skipped.append(list(name));continue
  Y=unit(a0['originalActor']['axis']);X=unit(np.cross(Y,[0.,0.,1.]));Z=unit(np.cross(X,Y));Q=np.stack([X,Y,Z],axis=1);need(abs(np.linalg.det(Q)-1)<1e-9,'actual rest attitude proper rotation')
  P=np.asarray(a0['actualPhysicalHostSeatXYZ'],float);N=np.asarray(a0['actualPhysicalHostOutward'],float)
  u0=p0['u'];w0=float(np.ptp(oldV@u0,axis=1).max())*scale;w1=float(np.ptp(newV@u0,axis=1).max())*scale
  ow=(oldV.astype(float)*scale)@Q.T+P;u=fold_value(a0,82) if name in shifts else 0.;Vnow=(1-u)*O.astype(float)+u*C.astype(float)+shifts.get(name,np.zeros(3));nw=(Vnow*scale)@Q.T+P
  worlds['original'].append(ow);worlds['new'].append(nw)
  meta.append({'actor':list(name),'actualSourceScale':scale,'actualMeasuredHost':P.tolist(),'actualOriginalLaminaWidthM':w0,'actualCandidateLaminaWidthM':float(np.ptp(Vnow@u0))*scale,'actualLocalAgeFold':u,'actualOriginalLaminaMinimumOutwardTravelM':float(((ow-P)@N).min()),'actualNewLaminaMinimumOutwardTravelM':float(((nw-P)@N).min()),'actualSameOriginalHostSeatAttitudeScale':True,'actualLocalDonorExtensionXYZ':shifts.get(name,np.zeros(3)).tolist()})
 rows=[]
 for fan in (0,1):
  T=[];face=[]
  for f,l,r in zip(fids,off[:-1],off[1:]):
   v=flat[l:r];v=v if fan==0 else np.roll(v,-1)
   for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));face.append(int(f))
  T=np.asarray(T,int);wt=wood[ix[T]].astype(float);face=np.asarray(face,int);wl=wt.min(1);wh=wt.max(1);need((ix[T]>=0).all(),'all original actual source-active wood faces present')
  def scan(name):
   tri=[tris(v,fan) if name=='original' else v[np.roll(FF,-fan,axis=1)] for v in worlds[name]];boxes=[(t.min((0,1)),t.max((0,1))) for t in tri];TW=[(t.min(1),t.max(1)) for t in tri];wc=set();lc=set();cnt=0
   def sat_pairs(A,B,la,ha,lb,hb):
    nonlocal cnt
    out=set()
    for i in range(0,len(A),24):
     u,v=np.nonzero(((la[i:i+24,None]<=hb[None]+1e-9)&(ha[i:i+24,None]>=lb[None]-1e-9)).all(2));u=u+i;cnt+=len(u);need(cnt<=4_000_000,'original bounded exact source broadphase cap')
     for j in range(0,len(u),4096):
      p0,q0=u[j:j+4096],v[j:j+4096];yes=exact_sat(A[p0],B[q0]);out.update(zip(p0[yes].tolist(),q0[yes].tolist()))
    return out
   for i,A in enumerate(tri):
    lo,hi=boxes[i];near=np.flatnonzero(((wl<=hi+1e-9)&(wh>=lo-1e-9)).all(1));al,ah=TW[i]
    if len(near):
     h=sat_pairs(A,wt[near],al,ah,wl[near],wh[near]);wc.update((i,int(face[near[j]])) for _,j in h)
    for j in range(i+1,len(tri)):
     ll,hh=boxes[j]
     if not ((lo<=hh+1e-9)&(hi>=ll-1e-9)).all():continue
     bl,bh=TW[j];h=sat_pairs(A,tri[j],al,ah,bl,bh)
     if h:lc.add((i,j))
   return wc,lc,cnt
  o,ol,b0=scan('original');n,nl,b1=scan('new')
  woodrows=lambda v:[{'actor':meta[i]['actor'],'originalWoodFaceID':k} for i,k in sorted(v)]
  leafrows=lambda v:[[meta[i]['actor'],meta[j]['actor']] for i,j in sorted(v)]
  rows.append({'fan':fan,'actualAllActiveWoodTriangles':len(T),'actualBroadphasePairCounts':[b0,b1],'actualOriginalWoodActorFaceContactCount':len(o),'actualCandidateWoodActorFaceContactCount':len(n),'actualNewWoodActorFaceContacts':woodrows(n-o),'actualRemovedWoodActorFaceContacts':woodrows(o-n),'actualOriginalLeafActorPairCount':len(ol),'actualNewLeafActorPairCount':len(nl),'actualNewLeafActorPairs':leafrows(nl-ol),'actualRemovedLeafActorPairs':leafrows(ol-nl)})
  print('REDBUD_F82_LEAF_HOST',fan,len(o),len(n),len(n-o),len(ol),len(nl),len(nl-ol),flush=True)
 report={'kind':'Actual source-rest f82 complete young lamina with original non-target clock preserved and actual three targeted material petiole corrections on actual measured living source hosts, strict all active wood/selected leaf contacts; not native','originalActorReceiptSHA256':H(a.actors),'sourceNPZSHA256':H(a.npz),'candidateDonorReceiptSHA256':H(donor),'actualOriginalNonTargetGlobalFoldAtF82Preserved':True,'actualThreeSourceCorrectionSHA256':H(correction),'actualActorRowsTotal':len(actors),'actualPositiveScaleActorCount':len(meta),'actualZeroScaleActorRows':skipped,'actualOriginalDonorVariant':1,'actualSameSourceHostSeatScaleAttitudePreserved':True,'actualActorPlacements':meta,'actualStrictContactRows':rows,'actualNoNewWoodActorFaceOrLeafActorPairs':not any(r['actualNewWoodActorFaceContacts'] or r['actualNewLeafActorPairs'] for r in rows),'sourceNativeAttitudeAndWindNotProven':True,'donorPetioleVeinCiliaContactsNotChecked':True,'otherDonorAndReleaseInteractionsNotChecked':True,'wholeChronologyNotChecked':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_ACTUAL_F82_LEAF_HOST_CONTACTS',H(a.out),report['actualNoNewWoodActorFaceOrLeafActorPairs'],flush=True)
if __name__=='__main__':main()
