#!/usr/bin/env python3
"""A source-only, both-triangulation assay of measured root bridge weights.
No native, no binary inputs, no claims of exact unpublished native recovery.
"""
from pathlib import Path
import hashlib,sys,ast,json,math,itertools
import numpy as np
HERE=Path(__file__).resolve().parent
P=HERE/'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py'
OLD=HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-FACTORY-DEC28-V1.json'
H0=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H0(P)=='8c4d24614ba1596357d50988b55ff08c8906cc40c98467d1064c977a81514b60'
assert H0(OLD)=='410e6e5841e0d4fc843449359378c35efc805d36daeac47106e869f1efdaf471'
q=json.loads(OLD.read_text());assert q['heldFrames']==[9]
# Reuse exact verified factory setup only; no V1 run or output statements.
source=P.read_text();stop=source.index('records=[];held=[]')
env={'__file__':str(P),'__name__':'cold_factory_setup'}
exec(compile(source[:stop],str(P),'exec'),env)
cw,g,L,faces,grade,roots,F,caps=(env[n] for n in ('cw','g','L','faces','grade','roots','F','caps'))
from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import root_descent
from copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2 import bridge_indices,bridge_arclength,apply_weights
deck={};baseline={};active={};rows={r['frame']:r for r in q['records']}
for f in (1,9,48):
    x=cw.wood_at(g,L,f);assert F(x)==rows[f]['oldSHA256']
    y,m=root_descent(g,L,x,grade,f);assert F(y)==rows[f]['candidateSHA256']
    deck[f]=x;baseline[f]=y;active[f]={r.axis:r for r in m};print('PREPARED_FACTORY_DATE',f,flush=True)

def local_triangles(key,f):
    selector=set(map(int,np.concatenate(bridge_indices(L,key))));out=[[],[]]
    for i,p in enumerate(faces):
        if not L.face_start[i]<=f<L.face_end[i]:continue
        v=tuple(p[:-1]);
        if not selector.intersection(v):continue
        out[0].extend((v[0],v[n],v[n+1]) for n in range(1,len(v)-1))
        w=v[1:]+v[:1];out[1].extend((w[0],w[n],w[n+1]) for n in range(1,len(w)-1))
    return tuple(np.asarray(r,int) for r in out)

def triangles_metrics(x,y,tri):
    a=x[tri].astype(float);b=y[tri].astype(float)
    na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);al=np.linalg.norm(na,axis=1);bl=np.linalg.norm(nb,axis=1)
    use=al>1e-14;dot=np.sum(na[use]*nb[use],axis=1)/np.maximum(1e-30,al[use]*bl[use]);ratio=bl[use]/al[use]
    return {'triangles':int(len(tri)),'minNormalDot':float(min(dot)),'minAreaRatio':float(min(ratio)),'reversedFaces':int(np.count_nonzero(dot<=0.))}

weights={};reports=[];held=[]
for key in sorted({k for m in active.values() for k in m}):
    date_rows=[f for f in sorted(deck) if key in active[f]]
    lens=[];targets=[];witness={}
    for f in date_rows:
        lens0,trg=bridge_arclength(L,key,deck[f]);lens.append(lens0);targets.append(trg);witness[f]=local_triangles(key,f)
    mean=np.mean(targets,axis=0);old=np.array([7/27.,20/27.])
    # Stable across all examined ages: fixed candidate weights per root.
    # Include actual arclength target and original profile plus a finite
    # local monotone grid. Rank only by physical-stage departure, never
    # projected/camera evidence.
    candidates={tuple(mean),tuple(old),*(tuple(t) for t in targets)}
    candidates.update((float(a),float(b)) for a,b in itertools.product(np.linspace(.06,.48,8),np.linspace(.52,.94,8)))
    eligible=[];negative=0
    for pair in sorted(candidates):
        if not 0.<pair[0]<pair[1]<1.:continue
        rec=[]
        for f in date_rows:
            x=deck[f]; y=baseline[f].copy();depth=active[f][key].depth_m
            for ids,w in zip(bridge_indices(L,key),pair):y[ids,2]=(x[ids,2].astype(float)-depth*w).astype('<f4')
            rec.extend({'frame':f,'diagonal':i,**triangles_metrics(x,y,t)} for i,t in enumerate(witness[f]))
        if min(r['minNormalDot'] for r in rec)<=.05 or min(r['minAreaRatio'] for r in rec)<=.10:
            negative+=1;continue
        score=float(np.mean(np.sum((np.asarray(pair)[None,:]-np.asarray(targets))**2,axis=1)))
        eligible.append((score,tuple(map(float,pair)),rec))
    if not eligible:
        held.append(key);reports.append({'axis':key,'held':True,'negativeCandidates':negative});continue
    # Preserve the V1 profile on every original joint that already meets
    # the stronger local check. Modify only a genuine failed joint.
    exactold=[z for z in eligible if z[1]==tuple(old)]
    score,pair,rec=exactold[0] if exactold else min(eligible,key=lambda z:z[0]);weights[key]=pair
    reports.append({'axis':key,'fixedWeights':pair,'actualArcLengthsM':[l.tolist() for l in lens],'actualMeasuredTargets':[t.tolist() for t in targets],'physicalScore':score,'eligibleCandidateCount':len(eligible),'negativeCandidates':negative,'localProof':rec})
    print('BRIDGE_WEIGHT',key,pair,min(r['minNormalDot'] for r in rec),flush=True)

out=[]
for f,x in deck.items():
    y,m=apply_weights(g,L,x,grade,f,weights)
    # V2 affects only the two original root transition rings. The full
    # shaft, other wood and exact V1 cap/grade solution are unchanged.
    indices=set(map(int,np.concatenate([np.concatenate(bridge_indices(L,k)) for k in weights])))
    outside=np.ones(len(x),bool);outside[list(indices)]=False
    assert np.array_equal(y[outside],baseline[f][outside]);assert caps(y)==caps(baseline[f]);assert np.array_equal(y[:,:2],x[:,:2])
    out.append({'frame':f,'oldSHA256':F(x),'v1SHA256':F(baseline[f]),'candidateSHA256':F(y),'allV1OtherGeometryExact':True,'allOldCapGradeExactV1':True,'changedRowsVsV1':int(np.count_nonzero(np.any(y!=baseline[f],axis=1)))})
report={'kind':'Actual exact C2.9 factory three-date bridge weight screening; no native','sourceV1ReceiptSHA256':H0(OLD),'sourceV2SHA256':H0(HERE/'copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2.py'),'actualStableWeights':weights,'reports':reports,'heldRoots':held,'dates':out,'fullContinuousSweptClearance':False,'nativeStarted':False,'visualAcceptance':False}
p=Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print('V2_SOURCE_OUT',H0(p),flush=True)
