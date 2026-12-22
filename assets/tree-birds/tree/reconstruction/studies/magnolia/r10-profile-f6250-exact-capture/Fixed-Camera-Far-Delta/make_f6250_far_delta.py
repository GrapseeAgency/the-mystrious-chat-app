"""Build the two-prototype f6250 far-view overlay from the exact archived source ZIP."""
import hashlib, json, sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.spatial import ConvexHull

BASE=Path(__file__).resolve().parent
assert len(sys.argv)==3
src=Path(sys.argv[1]); out=Path(sys.argv[2])
assert not out.exists() and src.resolve()!=out.resolve()
with src.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='28db0287a3d520e91961e70ceb408c0bb9c11c0f97def452f102c1895e6293ac'
delta={}
with ZipFile(src) as z:
    s=json.loads(z.read('stage.json'))
    rows=[json.loads(l) for l in z.read('actors.ndjson').splitlines()]
    camera=s['camera']
    CLIP=np.array(camera['projection_matrix']).reshape(4,4)@np.linalg.inv(np.array(camera['world_matrix']).reshape(4,4))
    lod_proof={}
    for ix in (1035,1037):
        info=s['prototype_table'][ix]; n=info['counts']
        def read(name,d,dim):return np.frombuffer(z.read(info['streams'][name]['path']),d).reshape(-1,dim)
        V=read('xyz_f32','<f4',3); CV=read('corner_vertex_i32','<i4',1).ravel(); TC=read('triangle_corner_i32','<i4',3)
        ROLES=read('face_material_i32','<i4',1).ravel()[read('triangle_face_i32','<i4',1).ravel()]
        T=CV[TC].astype(np.int64)
        lock=V[:,0]<=.003
        source_skin=T[ROLES==0]
        true_edges={tuple(sorted((int(a),int(b)))) for tris in source_skin for a,b in zip(tris,np.roll(tris,-1)) if lock[a] and lock[b] and a!=b}
        M=np.array([r['matrix_world'] for r in rows if r['mesh']==ix]).reshape(-1,4,4)
        orig_hull=V[ConvexHull(V).vertices]
        projections=(CLIP@M)[:,:2,:3]*np.array([752,1482])[None,:,None]*168*3/(1482*2)
        def support_loss(new):
            # Every point is a genuine original donor vertex; no outside expansion.
            hull=V[new][ConvexHull(V[new]).vertices]
            theta=np.linspace(0,2*np.pi,64,endpoint=False)
            dirs=np.stack((np.cos(theta),np.sin(theta)),axis=1)@projections
            orig=np.einsum('ndk,vk->ndv',dirs,orig_hull).max(2)
            new=np.einsum('ndk,vk->ndv',dirs,hull).max(2)
            return float(np.max(orig-new))
        def role_proxy(role,bins):
            inds=np.flatnonzero(ROLES==role)
            used=np.unique(T[inds]); pts=V[used]; lo=pts.min(0); hi=pts.max(0); span=hi-lo
            cells=np.clip(np.floor((pts-lo)/span*bins).astype(int),0,bins-1)
            keys=np.ravel_multi_index(cells.T,tuple(bins))
            preserve=np.zeros(len(used),bool)
            if role==0: preserve|=lock[used]
            preserve[pts.argmin(0)]=True; preserve[pts.argmax(0)]=True
            ids=np.arange(len(used),dtype=np.int64); keys=np.where(preserve,np.prod(bins)+ids,keys)
            centres=(cells+0.5)/bins; deltas=((pts-lo)/span-centres)
            rank=np.lexsort((used,(deltas*deltas).sum(1),keys))
            sk=keys[rank]; keep=np.r_[True,sk[1:]!=sk[:-1]]
            mapped=used[rank[keep]][np.searchsorted(sk[keep],keys)]
            maj=np.searchsorted(used,T[inds]); L=mapped[maj]
            ok=(L[:,0]!=L[:,1])&(L[:,0]!=L[:,2])&(L[:,1]!=L[:,2])
            ok&=(np.linalg.norm(np.cross(V[L[:,1]]-V[L[:,0]],V[L[:,2]]-V[L[:,0]]),axis=1)>0)
            L=L[ok]; inds=inds[ok]
            _,first=np.unique(np.sort(L,axis=1),axis=0,return_index=True)
            # Protect all exact source basal faces before any legal duplicate elimination.
            basal=(lock[T[inds]].all(1) if role==0 else np.zeros(len(inds),bool))
            keep=np.unique(np.r_[first,np.flatnonzero(basal)])
            return L[keep],inds[keep]
        L,S=[],[]
        for role in range(4):
            t,f=role_proxy(role,np.array((3,3,3) if role==0 else (6,4,4)))
            L.append(t);S.append(f)
        edges={tuple(sorted((int(a),int(b)))) for tris in L[0] for a,b in zip(tris,np.roll(tris,-1)) if lock[a] and lock[b] and a!=b}
        basal=np.flatnonzero((ROLES==0)&(lock[T].all(1)))
        assert true_edges.issubset(edges) and set(basal).issubset(set(S[0]))
        counts=list(map(len,L))
        assert counts==([715,8,11,5] if ix==1035 else [700,14,6,4])
        all_points=np.unique(np.concatenate(L))
        measured_loss=support_loss(all_points)
        assert measured_loss<.020
        realidx=[]
        orig_tf=read('triangle_face_i32','<i4',1).ravel()
        for role, (ts,old) in enumerate(zip(L,S)):
            same_role=np.flatnonzero(ROLES==role)
            lookup={int(CV[k]):int(k) for k in TC[same_role].ravel()[::-1]}
            dest=np.array([[lookup[int(v)] for v in t] for t in ts],dtype='<i4')
            unchanged=ts==T[old]
            dest[unchanged]=TC[old][unchanged]
            assert np.array_equal(CV[dest],ts)
            realidx.append(dest)
        dst=np.concatenate(realidx)
        df=orig_tf[np.concatenate(S)].astype('<i4')
        assert sum(counts)==len(df)==len(dst)
        for k, raw in [('triangle_corner_i32',dst.tobytes()),('triangle_face_i32',df.tobytes())]:
            v=info['streams'][k]
            delta[v['path']]=raw
            v.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        info['counts']['triangle']=len(df)
        lod_proof[ix]={'triangles_by_source_material_slot':counts,
            'exact_basal_skin_faces':len(basal),'retained_original_basal_skin_edges':len(true_edges),
            'max_sampled_conservative_hull_support_loss_device_px':measured_loss,
            'footprint_screen_directions':64,'actor_rows_preserved':len(M)}
    tri_total=sum(s['prototype_table'][r['mesh']]['counts']['triangle'] for r in rows)
    assert tri_total<=6500000 and len(rows)==6291
    s['presentation_lod']={'mode':'fixed-camera-distant-geometry-proxy','not_original_geometry':True,
        'source_archive_sha256':'28db0287a3d520e91961e70ceb408c0bb9c11c0f97def452f102c1895e6293ac',
        'camera':camera['name'],'fit_height_max_css_px':168,'device_pixel_ratio_max':3,
        'requires_exact_source_projection_and_rotation':True,'zoom_yaw_prohibited':True,
        'unchanged_actor_bytes':s['rows']['sha256'],'approximation_scope':'only indexed surface triangles of two repeated stipule prototypes; source points, normals, slots and native actor transforms unmodified',
        'not_valid_for':'near inspection, changed camera, high DPR or native appearance claims',
        'draw_triangle_count':tri_total,'prototypes':lod_proof}
    desc=json.dumps(s,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
    delta['stage.json']=desc
    assert len(delta)==5
    from zipfile import ZIP_DEFLATED, ZipInfo
    # This delta intentionally contains no full geometry duplicate.
    with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=6) as w:
        for name,data in sorted(delta.items()):
            # Seal reproduction metadata to the original admitted archive, not wall clock.
            info=ZipInfo(name,(2026,12,22,11,50,36))
            info.create_system=3
            info.external_attr=0o600<<16
            w.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=6)
    print(json.dumps(s['presentation_lod'],sort_keys=True))
    print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
