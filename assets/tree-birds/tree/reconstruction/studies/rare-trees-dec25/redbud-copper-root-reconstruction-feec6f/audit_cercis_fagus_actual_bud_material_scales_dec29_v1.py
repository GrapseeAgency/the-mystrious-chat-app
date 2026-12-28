#!/usr/bin/env python3
"""Actual original winter bud donor source replay, physical thin bract
surface in exact original body facet chart; both fans strict source
body/inter-scale contact and all original body rows retained. Original
actor timing untouched. No native or full-life source claim.
"""
import argparse,ast,json,collections
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from audit_fagus_cupule_basal_receptacle_peduncle_dec29_v1 import Vec as OldVec,lin
from cercis_fagus_actual_bud_material_scales_dec29_v1 import make,BODY,BODY_FACES
HERE=Path(__file__).resolve().parent
CASES={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334',False),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f',True)}
class Vec(OldVec):
 def lerp(self,v,t):return Vec(self*(1-t)+v*t)

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=CASES);p.add_argument('out',type=Path);a=p.parse_args();rev,sha,bee=CASES[a.species];B=HERE.parent/a.species/rev/'src';S=B/'species_anatomy.py';P=B/'botanical_primitives.py';pin=HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';m=json.loads(pin.read_text())[a.species];oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(not a.out.exists() and H(S)==sha and H(P)==m[str(P.relative_to(HERE.parent))] and H(pin)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3' and H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact original species bud and strict source')
 cl=next(q for q in ast.parse(P.read_text()).body if isinstance(q,ast.ClassDef) and q.name=='Soup');cl.body=[q for q in cl.body if isinstance(q,ast.FunctionDef) and q.name in ('__init__','pt','face','tube','ellipsoid')];cl.body.extend(ast.parse('def object(self,*a,**k):return self').body);fn=next(q for q in ast.parse(S.read_text()).body if isinstance(q,ast.FunctionDef) and q.name=='bud');env={'Vector':Vec,'sin':sin,'cos':cos,'pi':pi,'lin':lin};exec(compile(ast.Module(body=[cl,fn],type_ignores=[]),str(S),'exec'),env);o=env['bud'](None,bee,None);A=np.asarray(o.v,float);old=[tuple(P) for P in o.faces];V,faces,rows=make(A,old,bee);need(np.array_equal(V[:BODY],A[:BODY]) and faces[:BODY_FACES]==old[:BODY_FACES],'actual original bud body source exact');pairscan=onlyfn(oldscan,'pairscan');exact=onlyfn(sat,'exact_sat');owner=np.full(len(faces),-1,int);roots=set();faults=[]
 for r in rows:
  f0,f1=r['actualNewFaceRange'];owner[f0:f1]=r['scale'];v0,v1=r['actualNewVertexRange'];n=(v1-v0)//2;roots.update(v0+i for i,x in enumerate(r['actualMaterialRows']) if x['actualLowerLiftM']<1e-10);edge={}
  for P0 in faces[f0:f1]:
   for x,y in zip(P0,P0[1:]+P0[:1]):edge.setdefault(tuple(sorted((x,y))),[]).append((x,y))
  faults.extend((r['scale'],z,v) for z,v in edge.items() if len(v)!=2 or v[0]!=v[1][::-1])
 need(len(roots)>=2*len(rows),'actual direct body material attachment stations');out=[]
 for fan in (0,1):
  T=[];labs=[];loc=[]
  for i,P0 in enumerate(faces):
   Q=P0 if fan==0 else P0[1:]+P0[:1]
   for j in range(1,len(Q)-1):
    if i>=BODY_FACES:loc.append(len(T))
    T.append((Q[0],Q[j],Q[j+1]));labs.append((i,j-1,int(owner[i])))
  T=np.asarray(T,int);loc=np.asarray(loc,int);P0=V[T[loc]];area=np.linalg.norm(np.cross(P0[:,1]-P0[:,0],P0[:,2]-P0[:,0]),axis=1)*.5;hit,broad=pairscan(T,np.ones(len(T),bool),loc,V,exact);held=[];support=[]
  for i,j in hit:
   x,y=labs[i],labs[j]
   if x[2]<0 or y[2]<0:
    k=j if x[2]<0 else i
    if roots.intersection(T[k].tolist()):support.append((x,y));continue
   held.append((x,y))
  c=collections.Counter('body-other' if min(x[0][2],x[1][2])<0 else 'self' if x[0][2]==x[1][2] else 'peer-scale' for x in held);out.append({'fan':fan,'actualNewTriangleCount':len(loc),'actualMinNewTriangleAreaM2':float(area.min()),'actualDegenerateTriangleCount':int((area<=1e-18).sum()),'actualIntentionalRootContactPairs':len(support),'actualHeldPairs':held,'actualHeldByKind':dict(c),'actualBroadphasePairs':broad});print('ACTUAL_BUD_MATERIAL_SCALE',a.species,fan,len(held),flush=True)
 result={'kind':'Actual original winter bud body with physical thin protective scales placed on original measured source material facets; original actor clock untouched; no native','species':a.species,'actualOriginalBudXYZSHA256':F(A,'<f8'),'actualNewBudXYZSHA256':F(V,'<f8'),'actualOriginalBodyVertexCount':BODY,'actualOriginalBodyFaceCount':BODY_FACES,'actualOldDecorativeTubeVertexCount':len(A)-BODY,'actualNewVertexCount':len(V)-BODY,'actualNewFaceCount':len(faces)-BODY_FACES,'actualRootMaterialStationCount':len(roots),'actualScaleRows':rows,'actualOriginalBodyExact':True,'actualClosedScaleDirectedEdgeFaults':faults,'actualStrictSourceRows':out,'actualOriginalActorTimingUntouched':True,'held':bool(faults or any(x['actualHeldPairs'] or x['actualDegenerateTriangleCount'] for x in out)),'nativeStarted':False,'fullHostAndSeasonNativeOpticsPending':True};a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print('ACTUAL_BUD_SCALE_RECEIPT',a.species,H(a.out),result['held'],flush=True)
if __name__=='__main__':main()
