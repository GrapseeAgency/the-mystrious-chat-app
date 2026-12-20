"""Exact slot seat invariants + matched unlit angular silhouette. No Blender."""
import json,math,sys
from pathlib import Path
from hashlib import file_digest
import numpy as np
from scipy.spatial import cKDTree
from guard import seat_guard
from verify_leaf_lod import geometry,mask,metric,SS,VIEWS

ANGLES=[(1,a,e) for a,e in VIEWS]+[(1,78,0),(-1,0,0),(-1,60,28)]
CHORDS=(6.,12.)
PANEL_PX=168
def sha(p):
    with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()
def edges(t):
    u=np.sort(np.vstack((t[:,[0,1]],t[:,[0,2]],t[:,[1,2]])),axis=1)
    q,n=np.unique(u,axis=0,return_counts=True)
    return q[n==1]
def samples(p,t,res=10):
    v=p[t]
    w=np.array([[i/res,j/res,(res-i-j)/res]for i in range(res+1)for j in range(res+1-i)])
    return np.unique(np.einsum('wc,fcq->fwq',w,v).reshape(-1,3),axis=0)
def area(p,t):
    v=p[t]
    return np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)*.5
def check(src,out):
    assert not (out/'comparison.json').exists()
    source,t,mi=geometry(src)
    protect,guard_detail=seat_guard(source,t,mi)
    f0=np.flatnonzero(protect)
    boundaries=edges(t)
    assert len(boundaries)==876 and np.array_equal(np.bincount(mi,minlength=4),[294,6624,0,88])
    before=np.bincount(mi,weights=area(source,t),minlength=4)
    mid=source.mean(0);zero=source-mid
    _,vecs=np.linalg.eigh(np.cov(zero.T));h,u=vecs[:,2],vecs[:,1];n=np.cross(h,u)
    chord=float(np.ptp(zero@h))
    cams=[]
    for face,a,e in ANGLES:
        w=face*n+h*math.tan(math.radians(a))+u*math.tan(math.radians(e));w/=np.linalg.norm(w)
        r=h-w*np.dot(h,w);r/=np.linalg.norm(r);up=np.cross(w,r)
        cu=np.column_stack((r,up))
        for size in CHORDS:
            scale=size/chord*SS; dim=int((size+10)*SS); off=np.ones(2)*dim/2
            assert np.abs(zero@cu*scale).max()<dim/2-2
            cams.append((face,a,e,size,cu,scale,off,dim,mask(zero@cu,t,scale,off,dim)))
    reference=samples(source,t)
    tree=cKDTree(reference)
    reports={}
    for candidate in sorted(out.glob('*.npz')):
        q,tr,mat=geometry(candidate)
        with np.load(candidate,allow_pickle=False) as zp: ids=zp['source_id'];fid=zp['source_face_id']
        kept=np.isin(fid,f0)
        assert np.array_equal(q,source[ids]) and np.array_equal(mat,mi[fid])
        assert np.array_equal(fid[kept],f0) and np.array_equal(ids[tr[kept]],t[protect])
        assert np.array_equal(edges(ids[tr]),boundaries)
        assert len(np.unique(fid))==len(fid)
        area1=np.bincount(mat,weights=area(q,tr),minlength=4)
        dr=[float(area1[i]/before[i]-1) if before[i]>0 else None for i in range(4)]
        check=[]
        for face,a,e,size,cu,scale,off,dim,ref in cams:
            m=metric(ref,mask((q-mid)@cu,tr,scale,off,dim))
            check.append(dict(front_or_back=face,view_degrees=[a,e],assumed_chord_px=size,**m))
        # Measured sample distance, not a certified continuous bound.
        cand=samples(q,tr)
        fw=cKDTree(cand).query(reference,workers=2)[0]*12/chord
        rv=tree.query(cand,workers=2)[0]*12/chord
        surface=float(max(fw.max(),rv.max()))
        iou=min(x['iou'] for x in check)
        outline=max(x['max_boundary_displacement_assumed_pixels'] for x in check)
        gates=dict(every_mask_iou=iou>=.995, every_outline_max_px=outline<=.10,
              two_way_surface_samples_at_12px=surface<=.10,lamina_area_change=abs(dr[1])<=.012000001,
              useful_face_reduction=len(tr)<=.8*len(t))
        reports[candidate.stem]=dict(triangles=len(tr),vertices=len(q),open_boundary_exact_edges=len(boundaries),
           seat_guard=guard_detail,exact_locked_source_faces=len(f0),exact_stalk_triangles=int((mi==0).sum()),exact_hair_triangles=int((mi==3).sum()),
           exact_protected_lamina_triangles=int(((mi==1)&protect).sum()),relative_area_by_native_material=dr,
           source_endpoint_coordinates_equal=True,material_assignments_and_locked_winding_equal=True,
           worst_iou=iou,max_outline_px=outline,two_way_sampled_surface_max_px_at_12=surface,
           candidate_sha256=sha(candidate),gates=gates,matched_views=check)
        print(candidate.stem,len(tr),round(iou,7),round(outline,7),round(surface,7),all(gates.values()),flush=True)
    accepted=[k for k,v in reports.items() if all(v['gates'].values())]
    k=min(accepted,key=lambda x:reports[x]['triangles']) if accepted else None
    result=dict(schema='maple-r11-seat-locked-leaf-comparison/1',source_npz_sha256=sha(src),selected=k,
        selected_record=reports.get(k),stages=reports,assumed_chords_px=CHORDS,assumed_panel_px=PANEL_PX,mask_supersampling=SS,
        scope='Unlit isolated angular silhouettes, prototype-matched PCA photography and sampled triangulated surface. Not native rendered foliage, field test, or mobile camera performance.')
    (out/'comparison.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print('SEAT_LOCKED_SELECTED',k,flush=True)

if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]))
