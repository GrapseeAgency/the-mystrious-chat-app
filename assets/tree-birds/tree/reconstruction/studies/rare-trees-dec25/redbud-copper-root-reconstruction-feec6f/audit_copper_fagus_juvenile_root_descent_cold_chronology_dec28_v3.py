#!/usr/bin/env python3
"""Cold source-key trajectory check for actual recovered C2.9 Fagus roots.

Evaluate original nine early shape keys and their linear half-date spans.
No native, no prior missing raw or scene; material and whole-tree contact
proof are distinct gates. Preserve all V1 and V2 negatives and witnesses.
"""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
HERE=Path(__file__).resolve().parent
P=HERE/'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py'
R2=HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(P)=='8c4d24614ba1596357d50988b55ff08c8906cc40c98467d1064c977a81514b60'
assert H(R2)=='83fe61089ad27d4b6bbc464c411f30adb137f77810977b8985067a6be7eb50f5'
proof=json.loads(R2.read_text());assert not proof['heldRoots'];w=proof['actualStableWeights']
source=P.read_text();env={'__file__':str(P),'__name__':'cold_factory_setup'}
exec(compile(source[:source.index('records=[];held=[]')],str(P),'exec'),env)
cw,g,L,faces,grade,roots,F,caps=(env[n] for n in ('cw','g','L','faces','grade','roots','F','caps'))
from copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2 import apply_weights,bridge_indices
from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import shaft_ids
keys=[f for f in cw.AGE_FRAMES if f<=82];assert keys==[1,9,18,28,38,48,58,70,82]
old={};new={};rows=[]
for f in keys:
    x=cw.wood_at(g,L,f);y,m=apply_weights(g,L,x,grade,f,w);old[f]=x;new[f]=y
    rows.append({'frame':f,'oldSHA256':F(x),'newSHA256':F(y),'changedRows':int(np.count_nonzero(np.any(x!=y,axis=1))),'oldCapM':caps(x),'newCapM':caps(y)})
    print('KEY',f,rows[-1]['changedRows'],flush=True)
assert np.array_equal(new[82],old[82]);assert all(g[k]['birth']>=88 for k in g if g[k]['host'] in roots)
changed=np.any(np.stack([np.any(old[f]!=new[f],axis=1) for f in keys]),axis=0)
triangles=[[],[]];fa=[[],[]];fz=[[],[]]
for i,p in enumerate(faces):
    ids=tuple(p[:-1]);
    if not changed[list(ids)].any():continue
    for q,v in enumerate((ids,ids[1:]+ids[:1])):
        for j in range(1,len(v)-1):triangles[q].append((v[0],v[j],v[j+1]));fa[q].append(L.face_start[i]);fz[q].append(L.face_end[i])
triangles=[np.asarray(t,int) for t in triangles];fa=[np.asarray(t) for t in fa];fz=[np.asarray(t) for t in fz]
worst_normal=1.;worst_ratio=1.;tri_cnt=0;held=[];grade_samples=[]
for j,(a,b) in enumerate(zip(keys[:-1],keys[1:])):
    for f in np.arange(a,b+(0.5 if j==len(keys)-2 else 0),0.5):
        t=float((f-a)/(b-a));x=((1-t)*old[a]+t*old[b]).astype('<f4');y=((1-t)*new[a]+t*new[b]).astype('<f4')
        # All selected geometry changed vertically only; preserve the old
        # stem aperture and root-child IDs across actual source key spans.
        assert np.array_equal(x[:,:2],y[:,:2]);assert all(np.array_equal(x[L.sockets[k]['boundary']],y[L.sockets[k]['boundary']]) for k in roots)
        cap=caps(y);badcap={k:v for k,v in cap.items() if v>2e-7}
        maxh=max(cap.values());grade_samples.append({'frame':float(f),'maxCapHeightM':maxh})
        faults=[]
        for d in (0,1):
            ids=triangles[d][(fa[d]<=f)&(f<fz[d])];p=x[ids].astype(float);q=y[ids].astype(float)
            pn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);qn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14
            dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];tri_cnt+=len(ids)
            if len(dot):
                worst_normal=min(worst_normal,float(min(dot)));worst_ratio=min(worst_ratio,float(min(ratio)))
                if min(dot)<=0 or min(ratio)<=0: faults.append({'diagonal':d,'minNormalDot':float(min(dot)),'minAreaRatio':float(min(ratio)),'reversed':int(np.count_nonzero(dot<=0))})
        if badcap or faults:held.append({'frame':float(f),'capAboveGroundM':badcap,'orientationFaults':faults})
    print('SPAN',a,b,'held',len(held),flush=True)
report={'kind':'Actual Git-sourced C2.9 factory early linear key-span geometry diagnostic; no native claim','priorBridgeReceiptSHA256':H(R2),'nineOriginalSourceKeyRecords':rows,'allSourceOriginalFrame82Exact':True,'originalChildBirthEarliest':min(g[k]['birth'] for k in g if g[k]['host'] in roots),'halfDateCount':len(grade_samples),'actualLocalTriangleWitnesses':tri_cnt,'actualWorstNormalDot':worst_normal,'actualWorstAreaRatio':worst_ratio,'gradeSamples':grade_samples,'heldStates':held,'fullSweptContactVerified':False,'nativeStarted':False,'visualAcceptance':False}
p=Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print('CHRONOLOGY_SOURCE_OUT',H(p),flush=True)
