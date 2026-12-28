#!/usr/bin/env python3
"""Bounded exact Git-source factory diagnostic, not a native readback.

No binary cache, native program, or prior missing scene is used. Four saved
source calendar ages examine physical caps, aperture identity and changed
face local orientation. This cannot establish swept clearance or release.
"""
from pathlib import Path
import ast,sys,hashlib,json,math,dataclasses
import numpy as np
HERE=Path(__file__).resolve().parent; R=HERE.parent
B=R/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src'
T=R/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
PINS={'cambial_wood.py':'dbfef2c55b099894153bebb5cfe76841e896520ecd16c6bb5749ec11d3970a2d','plant_model.py':'cd436c7d069fe4904f4cbf76b64166db2062315f079d1ac4af9ad71f636d6c69','apical_growth.py':'acef106c6b35e322754a8da2d14c2747bb9ef17792c1db36548dbb841bbeb08c','season_handoff.py':'98ef93a1fba0f090b97e29ef96bf9dd7913213443679a641af859204b0d900f5','juvenile_node_coverage.py':'484ddf3450f9f168099e371d2418e3fa247c5704df6b0c6dc15ab63e1b74c54f'}
for p,h in PINS.items():assert H(B/p)==h,p
assert H(T)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a'
sys.path.insert(0,str(B)); import cambial_wood as cw
from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import root_descent,shaft_ids
# Extract only the exact unmodified terrain definitions from the pinned
# source; import-time foliage modules are irrelevant to this grade assay.
tree=ast.parse(T.read_text()); names={'exact_terrain_grid','ActualPolarGround'}
nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
assert len(nodes)==2; namespace={'np':np,'math':math}
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(T),'exec'),namespace)
v,ff,r=namespace['exact_terrain_grid']();grade=namespace['ActualPolarGround'](v,ff,r)
_,g=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(g)
assert L.vertex_count==len(meta)
roots=[k for k,a in g.items() if a.get('c1_root_class')=='primary' and a['host']=='stem']
def caps(x):
    return {k:float(np.max(x[ix,2].astype(float)-grade(x[ix,0],x[ix,1]))) for k in roots for ix in [shaft_ids(L,k)[-1]]}
def faces_local(x,y,f):
    changed=np.any(x!=y,axis=1);tri=[]
    for i,q in enumerate(faces):
        if not (L.face_start[i]<=f<L.face_end[i]): continue
        ids=tuple(q[:-1]);
        if not changed[list(ids)].any():continue
        tri.extend((ids[0],ids[j],ids[j+1]) for j in range(1,len(ids)-1))
    if not tri:return {'triangles':0,'nonpositiveOrientation':0,'minNormalDot':None,'minAreaRatio':None}
    q=np.asarray(tri,int); a=x[q].astype(float); b=y[q].astype(float)
    an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bn=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);al=np.linalg.norm(an,axis=1);bl=np.linalg.norm(bn,axis=1)
    use=al>1e-14; dot=np.sum(an[use]*bn[use],axis=1)/np.maximum(1e-30,al[use]*bl[use]);ratio=bl[use]/al[use]
    return {'triangles':len(q),'nonpositiveOrientation':int(np.count_nonzero(dot<=0)), 'minNormalDot':float(dot.min()) if len(dot) else None,'minAreaRatio':float(ratio.min()) if len(ratio) else None}
records=[];held=[]
for f in (1,9,48,82):
    x=cw.wood_at(g,L,f);print('SOURCE_FRAME',f,F(x),flush=True)
    try:
        y,moves=root_descent(g,L,x,grade,f)
        # All old root collars are explicitly left intact at the stem.
        assert all(np.array_equal(x[L.sockets[k]['boundary']],y[L.sockets[k]['boundary']]) for k in roots)
        witness=faces_local(x,y,f);before=caps(x);after=caps(y)
        if witness['nonpositiveOrientation'] or (f==82 and any(a>-.0008+2e-7 for a in after.values())):
            held.append(f)
        rows=[]
        for m in moves:
            d=dataclasses.asdict(m);d['last_pre_child_frame']=None if not math.isfinite(d['last_pre_child_frame']) else d['last_pre_child_frame'];rows.append(d)
        records.append({'frame':f,'oldSHA256':F(x),'candidateSHA256':F(y),'capsBeforeM':before,'capsAfterM':after,'moves':rows,'changedRows':int(np.count_nonzero(np.any(x!=y,axis=1))),'localOrientation':witness})
        print('SOURCE_RESULT',f,len(rows),witness,flush=True)
    except Exception as e:
        held.append(f);records.append({'frame':f,'oldSHA256':F(x),'heldReason':str(e)})
        print('SOURCE_HELD',f,str(e),flush=True)
report={'kind':'Recovered exact ordinary C2.9 factory geometry diagnostic, not prior native raw or full lifecycle proof','factorySourceSHA256':PINS,'terrainSourceSHA256':H(T),'candidateSourceSHA256':H(HERE/'copper_fagus_juvenile_root_descent_reconstruction_dec28_v1.py'),'actualFactoryVertices':L.vertex_count,'actualFactoryFaces':len(faces),'terrainSHA256':F(v),'records':records,'heldFrames':held,'nativeStarted':False,'fullSweptClearance':False,'nativeVisualAcceptance':False}
out=Path(sys.argv[1]);assert not out.exists();out.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print('SOURCE_OUT',H(out),flush=True)
