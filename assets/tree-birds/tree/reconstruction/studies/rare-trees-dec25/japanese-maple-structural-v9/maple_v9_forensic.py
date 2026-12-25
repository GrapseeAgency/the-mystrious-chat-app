"""Maple V9 read-only audit of exact V8.1 persisted mesh and donor anatomy.
No Blender, launch, source save, transfer or network. Prints one pure evidence
JSON after independent actual old native read, all fifteen growth keys and
true existing near understory geometry are accounted for.
"""
import math,json,hashlib,collections,sys,struct,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
MASTER='022dd04b84542f162e585c230ed701800a3e3f1e890415ec563d4f8a83e35dce'
RAW='4313ae9ddf6551941422675fe5076683166284c550096957e8bed60ed6204d52'
TOPO='24349e9fe9ffc3b32c4c2fb39937f05589440741712edf01aa1f56be345b4cc1'
OLD_PROOF='6b8f986466aab46a4e96822bd1899c154dcd3cafafa9c8b5b6176f893cc8d764'
OLD_POSES='7a4db6c15b4218e1232e31fdf63f75c6569036c57511a43ced13763a1be5740c'
def native_old(base,oldproof):
    p=base/'japanese-maple/native-author-guarded-structural-v8-1/Japanese-Maple-Structural-V8-1.blend';helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py'
    assert disk(p)==MASTER and disk(helper)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
    M=runpy.run_path(str(helper),run_name='maple_sdna');raw=M['decode'](p);assert len(raw)==33183246 and H(raw)==RAW
    B=list(M['blocks'](raw));dna=next(q for q in B if q[0]==b'DNA1');N,T,S,SS=M['sdna'](raw[dna[-2]:dna[-1]])
    idx=collections.defaultdict(list)
    for q in B:
        if q[2]:idx[q[2]].append(q)
    def ty(q):return T[SS[q[3]][0]]
    def ptr(i):return struct.unpack_from('<Q',raw,i)[0]
    def name(q):return raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode('utf8')
    def one(p,t):
        a=[q for q in idx[p]if ty(q)==t];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return a[0]
    def data(p,n):
        a=[q for q in idx[p]if q[0]==b'DATA'and q[1]==n];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return raw[a[0][-2]:a[0][-1]]
    def obj(prefix):
        a=[q for q in B if q[0]==b'OB\0\0'and name(q).startswith(prefix)];assert len(a)==1
        return one(ptr(a[0][-2]+392),'Mesh')
    w=obj('OBMaple V8.1');n,e,f,l=struct.unpack_from('<4i',raw,w[-2]+240);assert (n,e,f,l)==(52893,98893,49510,197786)
    K=one(ptr(w[-2]+224),'Key');q=ptr(K[-2]+264);last=ptr(K[-2]+272);prev=0;h=hashlib.sha256();poses=[];rows=[]
    while q:
        k=one(q,'KeyBlock');assert k[1]==184 and ptr(k[-2]+8)==prev and struct.unpack_from('<i',raw,k[-2]+32)[0]==n
        nm=raw[k[-2]+48:k[-2]+112].split(b'\0',1)[0].decode();a=data(ptr(k[-2]+40),n*12)
        h.update(nm.encode());h.update(a);poses.append(np.frombuffer(a,'<f4').reshape(-1,3).astype('f8'));rows.append(dict(name=nm,sha256=H(a)));prev=q;q=ptr(k[-2])
    assert prev==last and h.hexdigest()==oldproof['new_skin_pose_sha256']==OLD_POSES and rows==oldproof['new_skin_pose_rows']
    g=obj('OBLow restrained verge');n,e,f,l=struct.unpack_from('<4i',raw,g[-2]+240);assert (n,e,f,l)==(34500,34500,11500,34500)
    la=one(ptr(g[-2]+1008),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert'
    fb=data(ptr(la[-2]+104),l*4);offs=data(ptr(g[-2]+256),4*(f+1));assert np.all(np.diff(np.frombuffer(offs,'<u4'))==3)
    la=one(ptr(g[-2]+264),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'position'
    a=data(ptr(la[-2]+104),n*12);assert H(a)=='45093fc740e005d846361effd20f6e63e9ea2b53c7673e017de339e3bfa2522e'and H(fb)=='3639478807d0242e96119f493c6d9acba4e214c2ebad41f146a2412ac9a357c5'and H(offs)=='21906e3ee002ace3259f96177fcc09eaa41071f7f97b5cd656c185f079893943'
    return poses,np.frombuffer(a,'<f4').reshape(-1,3).copy(),np.frombuffer(fb,'<u4').reshape(-1,3).tolist()
def loft(pts,q,S):
    rings=q['loops']+[q['child_ring']];dots=[];edges=[]
    for a,b in zip(rings,rings[1:]):
        A,B=pts[a],pts[b];C=(A.mean(0)+B.mean(0))*.5
        for j in range(len(a)):
            k=(j+1)%len(a);v=np.asarray([A[j],A[k],B[k],B[j]]);n=S.unit(np.cross(v[1]-v[0],v[2]-v[0])+np.cross(v[2]-v[0],v[3]-v[0]));dots.append(float(n@S.unit(v.mean(0)-C)))
    for R in rings:edges.extend(float(np.linalg.norm(a-b))for a,b in zip(pts[R],np.roll(pts[R],-1,axis=0)))
    return dict(actual_min_radial_normal_alignment=min(dots),actual_interior_loft_inward_faces=sum(v<0 for v in dots),actual_interior_face_count=len(dots),circumferential_edge_ratio=max(edges)/max(1e-12,min(edges)))
def audit(base):
    import maple_v9_skin as S,maple_v9_grass as G
    from importlib.util import spec_from_file_location,module_from_spec
    base=Path(base);oldbase=base/'japanese-maple-structural-v8-1';oldproof=base/'japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json'
    assert disk(oldproof)==OLD_PROOF and disk(oldbase/'maple_v8_forensic.py')=='878573ae6e91d39cb2587b438bb6d4c654ae6583edb1e9dcd47264644385d43b'and disk(oldbase/'maple_v8_skin.py')=='d64c801f3cb741f2b35e1a07bfed7876fcb2f81f4824f303f5fac0656c3c45ba'
    old=json.loads(oldproof.read_bytes());assert old['independent_reopen']and old['native_sha256']==MASTER
    actual_old,grass,grassfaces=native_old(base,old);G2,Gf,gs,gt,gproof=G.plant(grass,grassfaces)
    paths=[base/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',base/'japanese-maple/maple-native-author-input.json',base/'maple-metadata-proof/clean_native_fileselect_metadata.py',base/'japanese-maple-structural-v7/author_structural_maple.py']
    F=runpy.run_path(str(oldbase/'maple_v8_forensic.py'),run_name='maple_verified_old_forensic')
    donor,anc,L,poses,terrain,faces,th,fh,api=F['load'](*paths)
    spec=spec_from_file_location('maple_v8_original_skin',oldbase/'maple_v8_skin.py');O=module_from_spec(spec);spec.loader.exec_module(O)
    A=donor['stems'];V=poses[-1][1];dirs=api['directions'](donor);grade=S.grade_function(terrain,faces);P=S.build_plan(L,A,anc,donor['stations'],V,dirs);Q=O.build_plan(L,A,anc,donor['stations'],V,dirs)
    assert set(P['welds'])==set(Q['welds']) and set(P['grafts'])==set(Q['grafts']) and P['root']['shared_ring']==4
    assert P['vertex_count']==53373 and len(P['faces'])==49881 and P['edge_count']==99606 and H(json.dumps(P['faces'],separators=(',',':')).encode())==TOPO
    assert P['original_appended_face_rows_sha256']==Q['original_appended_face_rows_sha256'] and P['no_surface_boundary_edges']
    assert len(P['welds'])==257 and len(P['grafts'])==30
    total=hashlib.sha256();tail=hashlib.sha256();obs=[];required=[6,14,15,23,26,171]
    for (nm,v),actual in zip(poses,actual_old):
        f=1 if nm=='Basis'else int(nm.split()[-1]);orig,prev=O.pose(Q,L,A,v,V,f,grade);assert orig.astype('<f4').tobytes()==actual.astype('<f4').tobytes()
        z,p=S.pose(P,L,A,v,V,f,grade);cast=z.astype('<f4');n=cast.astype('f8')
        total.update(nm.encode());total.update(cast.tobytes());tail.update(nm.encode());tail.update(cast[49412:51512].tobytes())
        best=0.;w=[]
        for i,g in P['grafts'].items():
            j=g['first_original_child_attachment']*(L[i][1]-1);k=min(L[i][1]-1,int(j));l=min(L[i][1]-1,k+1);u=j-k
            a,b=S.centers(L,v,i),S.centers(L,n,i);gap=float(np.linalg.norm((b[k]-a[k])*(1-u)+(b[l]-a[l])*u));best=max(best,gap)
            if f==88 and i in (88,195):
                off,_,s=L[i];assert g['parent']==18 and abs(j-2.58)<1e-9 and v[off+2*s:off+4*s].astype('<f4').tobytes()==cast[off+2*s:off+4*s].tobytes() and gap==0.
                w.append(i)
        assert best<1e-7 and (f!=88 or sorted(w)==[88,195])
        seam=p['leader_seam_metrics'];edges=p['all_leader_ring_edge_metrics'];assert all(x['new_negative']==0 for x in seam) and all(x[-1]==0 for x in edges)
        cols=[]
        for i in required:
            al=next(q['attachment_skin_alpha']for q in p['collars']if q['child']==i)
            if al<.999:continue
            q=loft(n,P['grafts'][i],S);assert q['actual_interior_loft_inward_faces']==0 and q['actual_min_radial_normal_alignment']>.50
            q.update(child=i,original_parent=P['grafts'][i]['parent']);cols.append(q)
        row=dict(frame=f,shape_key=nm,exact_new_float32_sha256=H(cast.tobytes()),actual_max_old_support_seat_delta_m=best,actual_transported_leader_joins=len(seam),actual_old_seam_backfolded_edges=sum(x['old_negative']for x in seam),actual_new_seam_backfolded_edges=sum(x['new_negative']for x in seam),actual_all_leader_ring_spans=len(edges),actual_old_leader_ring_backfolded_edges=sum(x[-2]for x in edges),actual_new_leader_ring_backfolded_edges=sum(x[-1]for x in edges),actual_active_redirect_lofts=cols,root_tip_highest_above_grade_m=p['actual_root_plate_tip_highest_above_grade_m'],root_highest_shoulder_m=p['actual_root_plate_highest_visible_shoulder_m'],root_max_visible_radius_m=p['root_max_visible_radius_m'],specific_f88_supports_exact=w)
        if f==366:
            row['actual_old_vs_new_redirect_loft']=[dict(child=i,old=loft(actual,Q['grafts'][i],O),new=loft(n,P['grafts'][i],S))for i in required];row['actual_new_root_profiles']=p['root_height_profiles'];row['actual_former_slit_junctions']=[q for q in seam if q['child']in (1,2,3,9,10)]
            assert len(seam)==65 and row['actual_old_seam_backfolded_edges']==10 and row['actual_old_leader_ring_backfolded_edges']==15
            assert .055<row['root_highest_shoulder_m']<.11 and .30<row['root_max_visible_radius_m']<.44 and all(q['above_fraction']==0 for q in p['root_height_profiles'][-7:])
        obs.append(row)
    assert tail.hexdigest()==api['V4_APPEND_POSE_SHA'] and len(obs)==15 and max(p['root_tip_highest_above_grade_m']for p in obs)<-.0009
    return dict(scope='Exact stored V8.1 native source checked; additive V9 pure cambial, root plate and real grass geometry candidate; no native or optical acceptance claim.',actual_V81_master_sha256=MASTER,actual_V81_native_all_pose_sha256=OLD_POSES,actual_V81_native_reopen_sha256=OLD_PROOF,source_V7_original_pose_sha256=old['old_wood_pose_sha256'],source_original_1040_axis_ancestry_sha256=old['original_1040_axis_ancestry_sha256'],source_unchanged_leaf_digest=old['original_leaf_stations_and_pose_sha256'],source_unchanged_camera_digest=old['original_camera_marker_sha256'],source_original_60_appended_exact_pose_sha256=tail.hexdigest(),source_original_60_appended_faces_sha256=P['original_appended_face_rows_sha256'],source_original_terrain_sha256=th,source_original_terrain_faces_sha256=fh,new_skin_topology_sha256=TOPO,new_skin_vertices=P['vertex_count'],new_skin_faces=len(P['faces']),new_skin_edges=P['edge_count'],all_same_257_weld_ids=True,all_same_30_graft_ids=True,all_65_original_leader_welds=True,all_6_original_redirect_grafts=required,root_actual_shared_bole_ring=4,root_actual_shared_indices=P['root']['base'],root_outer_ring=P['root']['loops'][-1],new_skin_all_15_pose_sha256=total.hexdigest(),native_expected_grass=gproof,pose_observations=obs)
if __name__=='__main__':
    assert len(sys.argv)==2;print(json.dumps(audit(Path(sys.argv[1])),sort_keys=True,indent=2))
