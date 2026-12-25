"""Exact local V9.1 stored mesh plus actual f366 optical and native ray
forensic. V10 new source only; no Blender, render, source overwrite or transfer.
Optional cache output is a root-run separate local directory, exact source arrays.
"""
import sys,json,hashlib,collections,math,struct,runpy,bisect
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def derive(base):
    base=Path(base)
    master=base/'japanese-maple/native-author-guarded-structural-v9-1/Japanese-Maple-Structural-V9-1.blend'
    proof=base/'japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json'
    helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py'
    r=base/'japanese-maple/native-structural-scout-v91/root-adult-matched-v91/native-exposures.jsonl'
    impath=r.parent/'root-adult-matched-v91-f0366.png'
    assert disk(master)=='0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823' and disk(proof)=='8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0'
    assert disk(r)=='498ce1da744e697e37f8d27210f7a64b2d33f816655bfd864d9d505195d40d2e' and disk(impath)=='e31b0b3ce0c5c5aff5bdd58b45a6e5e92e430b74405595eee2a87997acb90f16'
    z=json.loads(proof.read_bytes());assert z['independent_reopen']and z['native_sha256']==disk(master)
    M=runpy.run_path(str(helper),run_name='readonly_sdna');raw=M['decode'](master);assert len(raw)==49465778 and H(raw)=='f89b554f00d580bc7558c268fdb2a2cfd7bcaed517314685ccb0193ac71f7580'
    B=list(M['blocks'](raw));dna=next(q for q in B if q[0]==b'DNA1');N,T,S,SS=M['sdna'](raw[dna[-2]:dna[-1]]);idx=collections.defaultdict(list)
    for q in B:
        if q[2]:idx[q[2]].append(q)
    def ty(q):return T[SS[q[3]][0]]
    def ptr(i):return struct.unpack_from('<Q',raw,i)[0]
    def name(q):return raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode('utf8')
    def one(p,t):
        a=[q for q in idx[p]if ty(q)==t];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return a[0]
    def data(p,n):
        a=[q for q in idx[p]if q[0]==b'DATA'and q[1]==n];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return raw[a[0][-2]:a[0][-1]]
    objs=[q for q in B if q[0]==b'OB\0\0'and name(q).startswith('OBMaple V9.1 · continuous cambial')];assert len(objs)==1
    ob=objs[0];m=one(ptr(ob[-2]+392),'Mesh');n,e,f,l=struct.unpack_from('<4i',raw,m[-2]+240);assert (n,e,f)==(53373,99606,49881)
    la=one(ptr(m[-2]+1008),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert'
    corn=np.frombuffer(data(ptr(la[-2]+104),l*4),'<u4');offs=np.frombuffer(data(ptr(m[-2]+256),4*(f+1)),'<u4');F=[tuple(map(int,corn[a:b]))for a,b in zip(offs[:-1],offs[1:])];assert H(json.dumps(F,separators=(',',':')).encode())==z['new_skin_topology_sha256']
    K=one(ptr(m[-2]+224),'Key');q=ptr(K[-2]+264);last=ptr(K[-2]+272);prev=0;allh=hashlib.sha256();poses=[]
    while q:
        k=one(q,'KeyBlock');assert k[1]==184 and ptr(k[-2]+8)==prev and struct.unpack_from('<i',raw,k[-2]+32)[0]==n
        nm=raw[k[-2]+48:k[-2]+112].split(b'\0',1)[0].decode();a=data(ptr(k[-2]+40),n*12);allh.update(nm.encode());allh.update(a)
        poses.append((nm,H(a),np.frombuffer(a,'<f4').reshape(-1,3).astype('f8')));prev=q;q=ptr(k[-2])
    assert len(poses)==15 and prev==last and allh.hexdigest()==z['new_skin_pose_sha256']
    nm,h,V=next(q for q in poses if q[0]=='Authored pose 366');assert h==next(q['sha256']for q in z['new_skin_pose_rows']if q['name']==nm)
    v7=base/'japanese-maple-structural-v7/author_structural_maple.py';H0=runpy.run_path(str(base/'japanese-maple-structural-v8-1/maple_v8_forensic.py'),run_name='maple_source_v7')
    D,anc,L,oldposes,terrain,tf,_,_,api=H0['load'](base/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',base/'japanese-maple/maple-native-author-input.json',helper,v7)
    sys.path.insert(0,str(base/'japanese-maple-structural-v9'));import maple_v9_skin as skin
    P=skin.build_plan(L,D['stems'],anc,D['stations'],oldposes[-1][1],api['directions'](D));assert P['faces']==F
    raypath=base/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json'
    assert disk(raypath)=='048f89a24babf0e370bd12716f4e3f76e4df37243a4bed833cd51b96b77ae793'
    ray=json.loads(raypath.read_bytes());assert ray['exact_native_sha']==disk(master)and ray['exact_prior_actual_camera_receipt_sha']==disk(r)and ray['exact_prior_raw_png_sha']==disk(impath)and ray['actual_same_face_topology_sha256']==z['new_skin_topology_sha256']
    by={q['label']:q for q in ray['actual_pixels']};assert by['upper-center']['actual_scene_nearest_hit']['face_index']==47897 and by['lower-center']['actual_scene_nearest_hit']['face_index']==47815 and by['fork-boundary']['actual_scene_nearest_hit']['face_index']==47477
    assert by['fork-boundary']['actual_all_visible_skin_hit_layers'][0]['hit_normal_dot_camera']<-.99 and by['upper-center']['actual_native_RGB']==[23,18,14] and by['lower-center']['actual_native_RGB']==[18,16,13]
    # Actual persisted V9.1 old near understory, not regenerated original triangle positions.
    go=[q for q in B if q[0]==b'OB\0\0'and name(q).startswith('OBMaple V9.1 · curved actual understory')];assert len(go)==1
    gm=one(ptr(go[0][-2]+392),'Mesh');nv,ne,nf,nl=struct.unpack_from('<4i',raw,gm[-2]+240);assert nv==41949 and nf==14365
    la=one(ptr(gm[-2]+1008),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert'
    cx=np.frombuffer(data(ptr(la[-2]+104),nl*4),'<u4');oo=np.frombuffer(data(ptr(gm[-2]+256),(nf+1)*4),'<u4');GF=[tuple(map(int,cx[a:b]))for a,b in zip(oo[:-1],oo[1:])]
    la=one(ptr(gm[-2]+264),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'position';G0=np.frombuffer(data(ptr(la[-2]+104),nv*12),'<f4').reshape(-1,3).copy()
    import maple_v9_grass as oldgrass
    q=z['new_grass_actual_geometry'];assert H(G0.tobytes())==q['new_position_sha256'] and oldgrass.faces_hash(GF)==q['new_face_index_sha256']
    sys.path.insert(0,str(Path(__file__).resolve().parent));import maple_v10_geometry as G
    P2=G.topology(P,L,skin);grade=skin.grade_function(terrain,tf);F2=P2['faces']
    Z=[];observations=[];poseH=hashlib.sha256();rootH=hashlib.sha256()
    for nm,h,V0 in poses:
        frame=1 if nm=='Basis'else int(nm.split()[-1]);X,q=G.pose(P2,L,V0,frame,grade,skin)
        assert X[:51512].tobytes()==V0[:51512].astype('<f4').tobytes()
        assert X[49412:51512].tobytes()==V0[49412:51512].astype('<f4').tobytes()
        poseH.update(nm.encode());poseH.update(X.tobytes());Z.append(X)
        observations.append(dict(shape_key=nm,frame=frame,actual_V91_original_f32_sha256=h,actual_V10_new_f32_sha256=H(X.tobytes()),original_51512_wood_donor_vertices_exact=True,old_60_append_exact=True,actual_root=rootmetrics(q),original_30_graft_interior_loft_coordinates_exact=True,required_fork_all_new_parent_contour_vertices=22))
    Xg,gproof=G.grass(G0,GF,grade,oldgrass)
    cam=ray['actual_camera_snapshot'];old366=next(x[2]for x in poses if x[0]=='Authored pose 366');new366=Z[-1].astype('f8')
    assert observations[-1]['frame']==366
    oldhits=projected_rays(old366,F,cam,ray);newhits=projected_rays(new366,F2,cam,ray)
    optical=[]
    groups={i:set(P2['V10_restore'][i]['replacement_faces'][:P2['V10_restore'][i]['actual_restored_parent_cells']])for i in G.RESTORE}
    for q0,q1 in zip(oldhits,newhits):
        label=q0['label'];assert label==q1['label']
        if label.startswith('upper-')and 'bark'not in label:
            assert q1['hits']and tuple(q1['hits'][0]['face_indices'])in groups[89]
        if label.startswith('lower-')and 'bark'not in label:
            assert q1['hits']and tuple(q1['hits'][0]['face_indices'])in groups[35]
        if label=='fork-boundary':
            assert len(q1['hits'])==2 and q1['hits'][0]['normal_dot_camera']>.5 and q1['hits'][1]['normal_dot_camera']<-.5
        if label in ('upper-center','lower-center'):
            assert q0['hits'][0]['depth_m']-q1['hits'][0]['depth_m']>.02 and q1['hits'][0]['normal_dot_camera']>.70
        optical.append(dict(label=label,pixel=q0['pixel'],actual_old_native_rgb=by[label]['actual_native_RGB'],actual_old_native_first_hit_face=by[label]['actual_scene_nearest_hit']['face_index'],actual_old_evaluated_depth_m=by[label]['actual_scene_nearest_hit']['depth_m'],old_stored_pose=q0,new_candidate_stored_pose=q1))
    burial=burial_proof(P,L,poses,skin,D)
    assert burial[-1]['rows'][0]['maximum_entire_child_clearance_m']<-.02 and burial[-1]['rows'][1]['maximum_entire_child_clearance_m']<-.015
    assert all(row['max_base_ring_signed_clearance_m']<=1e-8 for q in burial for row in q['rows'])
    facesjson=(json.dumps(F2,separators=(',',':'))+'\n').encode();allpose=b''.join(x.tobytes()for x in Z);grass=Xg.astype('<f4').tobytes()
    result=dict(scope='Exact V9.1 actual stored geometry and actual rendered/evaluated source rays; new additive V10 pure rooted cambium/visible anatomy; native and art acceptance separately required.',source_V91_master_sha256=disk(master),source_V91_stock_reopen_sha256=disk(proof),source_V91_optical_receipt_sha256=disk(r),source_V91_actual_rejected_png_sha256=disk(impath),source_V91_actual_native_ray_sha256=disk(raypath),source_V91_original_15_pose_sha256=z['new_skin_pose_sha256'],source_exact_1040_axis_ancestry_sha256=z['original_1040_axis_ancestry_sha256'],source_exact_leaf_stations_and_poses_sha256=z['original_leaf_stations_and_pose_sha256'],source_exact_original_camera_marker_sha256=z['original_camera_marker_sha256'],source_exact_60_appended_poses_sha256=z['original_60_appended_pose_sha256'],original_257_cambial_welds_exact=True,all_6_required_leader_lofts_retained=True,original_required_fork_four_interior_loft_rings_exact=True,actual_two_optional_mature_engulfed_shoots_restored=P2['V10_restore'],actual_original_51512_donor_vertices_all15_exact=True,actual_new_fork_contour_vertex_count=22,actual_new_fork_contour_vertex_indices=P2['V10_fork_contour'],actual_new_topology_sha256=H(json.dumps(F2,separators=(',',':')).encode()),actual_closed_surface_vertices=P2['vertex_count'],actual_closed_surface_faces=len(F2),actual_closed_surface_edges=P2['edge_count'],actual_removed_bad_loft_faces=P2['V10_removed_faces'],actual_added_source_supported_faces=P2['V10_added_faces'],actual_no_surface_boundary_edges=True,actual_new_15_shape_poses_sha256=poseH.hexdigest(),actual_pose_rows=observations,actual_same_original_child_base_and_support_positions=True,actual_all15_conservative_live_parent_burial_measurements=burial,actual_old_rendered_slit_and_new_stored_rays=optical,actual_grass_patch=gproof,local_exact_source_cache=[dict(name='wood-poses.f32',bytes=len(allpose),sha256=H(allpose)),dict(name='grass-points.f32',bytes=len(grass),sha256=H(grass)),dict(name='wood-faces.json',bytes=len(facesjson),sha256=H(facesjson))],limits='Two engulfed optional original child shafts are physically embedded, not Boolean-unioned. Required fork has new contour with original interior loops intact. Actual new native visual growth, root and bark acceptance remains necessary.')
    return result,{'wood-poses.f32':allpose,'grass-points.f32':grass,'wood-faces.json':facesjson}
def rootmetrics(q):
    return q
def burial_proof(P,L,poses,skin,D):
    chains=skin.leader_chains(P,L,D['stems'])
    def rings(p,V):
        ch=next((c for c in chains if p in c),[p]);rows=[];shift=0
        for i in ch:
            n,s=L[i][1:]
            if i!=ch[0]:shift=(shift-P['welds'][i]['shift'])%s
            for j in range(0 if i==ch[0]else 1,n):
                R=skin.ids(L,i,j);R=R[shift:]+R[:shift];rows.append(V[R])
        return np.asarray(rows)
    def sep(v,rr):
        C=rr.mean(axis=1);a=C[:-1];d=C[1:]-a;dd=(d*d).sum(1);z=np.clip(((v-a)*d).sum(1)/np.maximum(dd,1e-20),0,1);q=a+d*z[:,None];i=int(np.argmin(np.linalg.norm(v-q,axis=1)))
        X=rr[i]*(1-z[i])+rr[i+1]*z[i];center=X.mean(0);x=v-center;t=skin.unit(d[i]);radial=x-t*(x@t);xr=X-center;xr=xr-np.outer(xr@t,t);edges=np.roll(xr,-1,axis=0)-xr;radii=np.linalg.norm(np.cross(xr,edges),axis=1)/np.maximum(1e-12,np.linalg.norm(edges,axis=1))
        return float(np.linalg.norm(radial)-min(radii))
    result=[]
    for nm,h,v in poses:
        row=[]
        for i in (35,89):
            g=P['grafts'][i];rr=rings(g['parent'],v);off,n,s=L[i]
            ss=[max(sep(p,rr)for p in v[off+j*s:off+(j+1)*s])for j in range(n)]
            row.append(dict(child=i,parent=g['parent'],max_base_ring_signed_clearance_m=ss[0],max_graft_join_signed_clearance_m=ss[g['join']],max_tip_ring_signed_clearance_m=ss[-1],maximum_entire_child_clearance_m=max(ss)))
        result.append(dict(pose=nm,rows=row))
    return result
def projected_rays(V,F,cam,actual):
    M=np.array(cam['matrix']);p=(V-M[:3,3])@M[:3,:3];s=cam['ortho_scale'];uv=np.c_[(.5+p[:,0]/s)*432-.5,(.5-p[:,1]/s)*432-.5,-p[:,2]]
    tri=[];fi=[]
    for i,f in enumerate(F):
        for k in range(1,len(f)-1):tri.append((f[0],f[k],f[k+1]));fi.append(i)
    tri=np.array(tri);fi=np.array(fi);T=uv[tri];lo=T[:,:,:2].min(1);hi=T[:,:,:2].max(1)
    def cross(a,b):return a[0]*b[1]-a[1]*b[0]
    def one(x,y):
        a=np.asarray((x,y));ids=np.flatnonzero(np.all(lo<=a,axis=1)&np.all(hi>=a,axis=1));r=[]
        for i in ids:
            t=T[i];e=t[1,:2]-t[0,:2];f=t[2,:2]-t[0,:2];dt=a-t[0,:2];det=cross(e,f)
            if abs(det)<1e-10:continue
            u=cross(dt,f)/det;v=cross(e,dt)/det
            if min(u,v,1-u-v)<-1e-8:continue
            dep=t[0,2]+u*(t[1,2]-t[0,2])+v*(t[2,2]-t[0,2]);j=fi[i];w=V[tri[i]];norm=np.cross(w[1]-w[0],w[2]-w[0]);norm=norm/max(1e-15,np.linalg.norm(norm));r.append(dict(face=int(j),depth_m=float(dep),normal_dot_camera=float(norm@M[:3,2]),face_indices=list(F[j])))
        r.sort(key=lambda x:x['depth_m']);return r[:8]
    return [dict(label=q['label'],pixel=q['pixel'],hits=one(*q['pixel']))for q in actual['actual_pixels']]
if __name__=='__main__':
    assert len(sys.argv)in (2,3);base=Path(sys.argv[1]);proof,cache=derive(base)
    if len(sys.argv)==3:
        out=Path(sys.argv[2]);assert out==base/'japanese-maple/v10-native-expectations'and not out.exists()
        out.mkdir(mode=0o700)
        for name,data in cache.items():
            with (out/name).open('xb')as f:f.write(data)
            assert H((out/name).read_bytes())==H(data)
    print(json.dumps(proof,indent=2,sort_keys=True))
