#!/usr/bin/env python3
"""Targeted compact re-construction of actual held f18..28 span.
No full scan: only old/new changed indexed polygons and true primary caps.
No relaxation of prior orientation/grade predicate or new native claim.
"""
from pathlib import Path
import hashlib,json,sys,collections
import numpy as np
HERE=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=HERE/'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py';Q=HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json';N=HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-CHRONOLOGY-DEC28-V3-PARTIAL-HOLD.json'
assert H(P)=='8c4d24614ba1596357d50988b55ff08c8906cc40c98467d1064c977a81514b60' and H(Q)=='83fe61089ad27d4b6bbc464c411f30adb137f77810977b8985067a6be7eb50f5' and H(N)=='8161de7c645f0f9003d50fbc0f4ca14159a95e81013a7a8285a278ec354c804c'
src=P.read_text();env={'__file__':str(P),'__name__':'source_setup'};exec(compile(src[:src.index('records=[];held=[]')],str(P),'exec'),env)
cw,g,L,faces,meta,grade,roots,F=(env[n] for n in ('cw','g','L','faces','meta','grade','roots','F'))
from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import shaft_ids
from copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2 import apply_weights
w=json.loads(Q.read_text())['actualStableWeights'];deck={};changes=[]
for f in (18,28):
    x=cw.wood_at(g,L,f);y,m=apply_weights(g,L,x,grade,f,w);deck[f]=(x,y);changes.append(np.any(x!=y,axis=1));print('COLD_KEY',f,F(x),F(y),flush=True)
changed=np.any(changes,axis=0);fans=[[],[]];fa=[[],[]];fz=[[],[]];fid=[[],[]]
for i,p in enumerate(faces):
    v=tuple(p[:-1]);
    if not changed[list(v)].any():continue
    for d,u in enumerate((v,v[1:]+v[:1])):
        for j in range(1,len(u)-1):fans[d].append((u[0],u[j],u[j+1]));fa[d].append(L.face_start[i]);fz[d].append(L.face_end[i]);fid[d].append(i)
fans=[np.asarray(q,int) for q in fans];capids={k:shaft_ids(L,k)[-1] for k in roots};used=np.unique(np.r_[fans[0].ravel(),fans[1].ravel(),*capids.values()]);remap=np.full(L.vertex_count,-1,int);remap[used]=np.arange(len(used));local=[remap[f] for f in fans];a0,a1=(v[used] for v in deck[18]);b0,b1=(v[used] for v in deck[28]);records=[];held=[]
for f in np.arange(18,28.5,0.5):
    t=float((f-18)/10);x=((1-t)*a0+t*b0).astype('<f4');y=((1-t)*a1+t*b1).astype('<f4');caps={}
    for k,ids in capids.items():
        q=y[remap[ids]];caps[k]=float(np.max(q[:,2].astype(float)-grade(q[:,0],q[:,1])))
    badcap={k:v for k,v in caps.items() if v>2e-7};faults=[]
    for d,loc in enumerate(local):
        active=(np.asarray(fa[d])<=f)&(f<np.asarray(fz[d]));ids=loc[active];a=x[ids].astype(float);b=y[ids].astype(float);an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bn=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);al=np.linalg.norm(an,axis=1);bl=np.linalg.norm(bn,axis=1);ok=al>1e-14;dot=np.sum(an[ok]*bn[ok],axis=1)/np.maximum(1e-30,al[ok]*bl[ok]);ratio=bl[ok]/al[ok];ii=np.flatnonzero(active)[ok][(dot<=0)|(ratio<=0)];rows=[]
        for j in ii:
            rows.append({'face':int(fid[d][j]),'sourceVertexIDs':fans[d][j].tolist(),'sourceOwners':sorted({str(meta[z][0]) for z in fans[d][j]})})
        if rows:faults.append({'fan':d,'triangleRows':rows,'minNormalDot':float(dot.min()),'minAreaRatio':float(ratio.min())})
    rec={'frame':float(f),'capsM':caps,'capAboveGroundM':badcap,'orientationFaults':faults};records.append(rec)
    if badcap or faults:held.append(rec)
report={'kind':'Actual compact source f18..28 halfdate hold diagnosis, original local predicates unchanged','priorPartialHoldSHA256':H(N),'sourceV2ReceiptSHA256':H(Q),'actualLocalRows':len(used),'sourceEndpointSHA256':{str(k):[F(x) for x in v] for k,v in deck.items()},'actualHalfDateCount':len(records),'records':records,'heldStates':held,'nativeStarted':False,'fullChronologyAccepted':False}
p=Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('ACTUAL_HELD_DIAG',len(held),H(p),flush=True)
