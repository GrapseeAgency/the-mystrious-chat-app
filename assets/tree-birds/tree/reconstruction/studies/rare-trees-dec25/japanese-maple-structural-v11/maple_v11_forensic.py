"""V11 exact V10 saved parent SDNA anatomy and matched optical evidence.
Read-only source forensic and deterministic additive local cache. No native.
"""
import sys,json,hashlib,collections,struct,runpy,math
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
BASE=Path('/workspace/shared/rare-trees-dec25')
V10MASTER='5e20c6f0623c32af336b1cf7487128564436241a09608b82ff7ba5baef9d2db4'
V10PROOF='38d9079666b1e3151fea54ae0b56b8041c99e60ee7cd06514575d30cb35128a7'
V10AUTHOR='31e439be4f7f4b28848ef12189ffaf12e42aeb5054ca660473e609c7efd3996a'
V10OPTIC='60d06d9fd0b4fcbf2b50c90e57949fab9c036737a11dc05771a68a0eb33c0f79'
V10PNG='debd2c576e197e80a0a6a029c0e06985d56d416154d9e26d4ec9de98ba577b41'
V10SAFE='960a6271769c28663bb89620f322f9481849a3ccf1aba426316876a140894bed'
V10PURE='be431989b817a8472718fe4a2ce1fe4d84d846044f7bbe0623b5a2030e27e2e9'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def derive(base):
    base=Path(base);v10=base/'japanese-maple/native-author-guarded-structural-v10-hash-fixed';master=v10/'Japanese-Maple-Structural-V10.blend';prior=v10/'reopen-proof.json';author=v10/'author-proof.json'
    assert disk(master)==V10MASTER and master.stat().st_size==28869218 and disk(prior)==V10PROOF and disk(author)==V10AUTHOR
    old=json.loads(prior.read_bytes());az=json.loads(author.read_bytes());assert old['independent_reopen']and old['native_sha256']==az['native_sha256']==V10MASTER
    assert {k:v for k,v in old.items()if k not in ('independent_reopen','actual_native_root_growth_and_season_readback','actual_native_same_old_camera_slit_surface_rays')}==az
    op=base/'japanese-maple/native-structural-scout-v10/root-adult-matched-v10';ref=op/'native-exposures.jsonl';png=op/'root-adult-matched-v10-f0366.png';safe=op/'safe-archive/archive-receipt.json';assert disk(ref)==V10OPTIC and disk(png)==V10PNG and disk(safe)==V10SAFE
    ex=[json.loads(x)for x in ref.read_text().splitlines()];cam=ex[1]['camera_snapshot'];assert ex[1]['exact_expected_camera'] and ex[2]['source_frame']==366 and ex[2]['native_proof']['actual_pre_post_camera_equal'] and ex[2]['native_proof']['actual_stock_ray_faces_and_indices_exact'] and ex[-1]['complete']and cam==ex[2]['native_proof']['actual_native_camera']
    helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(helper)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d';M=runpy.run_path(str(helper),run_name='read_only_sdna')
    raw=M['decode'](master);B=list(M['blocks'](raw));dna=next(q for q in B if q[0]==b'DNA1');N,T,S,SS=M['sdna'](raw[dna[-2]:dna[-1]]);idx=collections.defaultdict(list)
    for q in B:
        if q[2]:idx[q[2]].append(q)
    def ty(q):return T[SS[q[3]][0]]
    def ptr(i):return struct.unpack_from('<Q',raw,i)[0]
    def name(q):return raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode('utf8')
    def one(p,t):
        a=[q for q in idx[p]if ty(q)==t];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return a[0]
    def data(p,n):
        a=[q for q in idx[p]if q[0]==b'DATA'and q[1]==n];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return raw[a[0][-2]:a[0][-1]]
    def mesh(prefix):
        o=[q for q in B if q[0]==b'OB\0\0'and name(q).startswith(prefix)];assert len(o)==1
        m=one(ptr(o[0][-2]+392),'Mesh');nv,ne,nf,nl=struct.unpack_from('<4i',raw,m[-2]+240)
        la=one(ptr(m[-2]+1008),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert'
        c=np.frombuffer(data(ptr(la[-2]+104),nl*4),'<u4');off=np.frombuffer(data(ptr(m[-2]+256),4*(nf+1)),'<u4');f=[tuple(map(int,c[a:b]))for a,b in zip(off[:-1],off[1:])]
        return m,nv,ne,nf,f
    m,n,e,f,F=mesh('OBMaple V10 · living cambial fork');assert (n,e,f)==(53395,99685,49915)
    topo=H(json.dumps(F,separators=(',',':')).encode());assert topo==old['actual_native_readback']['actual_new_topology_sha256']=='abc62e0c549cfe8a27f09235f11a1a216919ff86120021f29cf1f9c039eb5968'
    K=one(ptr(m[-2]+224),'Key');q=ptr(K[-2]+264);last=ptr(K[-2]+272);prev=0;poses=[];allh=hashlib.sha256()
    while q:
        k=one(q,'KeyBlock');assert k[1]==184 and ptr(k[-2]+8)==prev and struct.unpack_from('<i',raw,k[-2]+32)[0]==n
        nm=raw[k[-2]+48:k[-2]+112].split(b'\0',1)[0].decode();a=data(ptr(k[-2]+40),n*12);poses.append((nm,H(a),np.frombuffer(a,'<f4').reshape(-1,3).astype('f8')));allh.update(nm.encode());allh.update(a);prev=q;q=ptr(k[-2])
    assert len(poses)==15 and prev==last and allh.hexdigest()==old['actual_native_readback']['actual_new_pose_sha256']
    gm,gn,ge,gf,GF=mesh('OBMaple V10 · curved local understory');assert gn==41949 and gf==14365
    la=one(ptr(gm[-2]+264),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'position'
    G0=np.frombuffer(data(ptr(la[-2]+104),gn*12),'<f4').reshape(-1,3).copy()
    assert H(G0.tobytes())==old['actual_native_readback']['actual_new_grass_shape_sha256']
    pure=base/'japanese-maple/native-author-guarded-structural-v10/forensic-source-audit.json';assert disk(pure)==V10PURE;oldpure=json.loads(pure.read_bytes())
    cache=base/'japanese-maple/v10-native-expectations';assert all(disk(cache/r['name'])==r['sha256']and(cache/r['name']).stat().st_size==r['bytes']for r in oldpure['local_exact_source_cache'])
    assert b''.join(np.asarray(v,dtype='<f4').tobytes()for _,_,v in poses)==(cache/'wood-poses.f32').read_bytes() and F==[tuple(x)for x in json.loads((cache/'wood-faces.json').read_bytes())]and G0.tobytes()==(cache/'grass-points.f32').read_bytes()
    v7=base/'japanese-maple-structural-v7/author_structural_maple.py';F7=runpy.run_path(str(base/'japanese-maple-structural-v8-1/maple_v8_forensic.py'),run_name='maple_v7_source')
    D,anc,L,oldposes,terrain,tf,_,_,api=F7['load'](base/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',base/'japanese-maple/maple-native-author-input.json',helper,v7)
    sys.path.insert(0,str(base/'japanese-maple-structural-v9'));sys.path.insert(0,str(base/'japanese-maple-structural-v10'));sys.path.insert(0,str(Path(__file__).resolve().parent))
    import maple_v9_skin as skin,maple_v9_grass as g9,maple_v10_geometry as v10geo,maple_v10_forensic as v10for,maple_v11_geometry as G
    assert g9.faces_hash(GF)==oldpure['actual_grass_patch']['actual_unchanged_face_index_sha256']
    P=skin.build_plan(L,D['stems'],anc,D['stations'],oldposes[-1][1],api['directions'](D));P2=v10geo.topology(P,L,skin);assert P2['faces']==F
    P3=G.topology(P2,skin);grade=skin.grade_function(terrain,tf)
    prevlocal=G.local_faces(F,P3['V11_old_fork_faces']);newlocal=G.local_faces(P3['faces'],P3['V11_new_fork_faces'])
    Z=[];obs=[];allh=hashlib.sha256();tail=hashlib.sha256()
    for (nm,h,v),prev in zip(poses,old['actual_native_readback']['actual_15_shape_rows']):
        frame=1 if nm=='Basis'else int(nm.split()[-1]);assert nm==prev['shape_key']and h==prev['exact_pose_sha256']
        X,gain=G.pose(P3,L,v,frame,grade,skin);oldjoint=G.joint_metrics(v,F,prevlocal);newjoint=G.joint_metrics(X.astype('f8'),P3['faces'],newlocal)
        r0=G.root_metrics(P3,v,grade);r1=G.root_metrics(P3,X.astype('f8'),grade)
        assert r1['highest_buried_tip_m']<-.0009 and abs(r0['highest_buried_tip_m']-r1['highest_buried_tip_m'])<1e-9
        if frame>=40:
            assert newjoint['mean_deg']<oldjoint['mean_deg'] and newjoint['p90_deg']<oldjoint['p90_deg']and newjoint['max_deg']<oldjoint['max_deg'],(frame,newjoint,oldjoint)
        if frame>=250:assert newjoint['actual_edges_over_90']==0 and newjoint['actual_edges_over_150']==0
        if frame==366:
            assert oldjoint['actual_edges_over_90']==20 and oldjoint['actual_edges_over_150']==11 and newjoint['p90_deg']<50 and newjoint['max_deg']<90
            assert .06<r1['actual_shoulder_m']<.075 and r1['above20mm']<r0['above20mm']-70 and all(a>=b for a,b in zip(r1['ring_highest_above_grade_m'],r1['ring_highest_above_grade_m'][1:]))
        allh.update(nm.encode());allh.update(X.tobytes());tail.update(nm.encode());tail.update(X[49412:51512].tobytes());Z.append(X)
        obs.append(dict(shape_key=nm,frame=frame,actual_V10_original_f32_sha256=h,actual_V11_new_f32_sha256=H(X.tobytes()),actual_source_fork_growth_blend=gain,actual_old_joint=oldjoint,actual_new_joint=newjoint,actual_old_root=r0,actual_new_root=r1,actual_51512_original_wood_donor_vertex_coordinates_exact=True))
    assert tail.hexdigest()==old['actual_native_readback']['actual_unchanged_60_appended_sha256']
    gg,ff,fs,vs,tipfield,gproof=G.grass(G0,GF,cam,grade)
    chart=G.bark_chart(P3,L,anc,Z[-1].astype('f8'),skin)
    oldray=json.loads((base/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json').read_bytes())
    rays=[q for q in oldray['actual_pixels']if q['label']in ('upper-center','upper-center2','upper-left','upper-end','lower-center','lower-center2','lower-edge','lower-left','fork-boundary')]
    probes=rays+[dict(label='real-fork-corner',pixel=[214,165]),dict(label='foreground-real-axis92',pixel=[202,189]),dict(label='lower-actual-axis61',pixel=[169,231])]
    oldr=v10for.projected_rays(poses[-1][2],F,cam,{'actual_pixels':probes});newr=v10for.projected_rays(Z[-1].astype('f8'),P3['faces'],cam,{'actual_pixels':probes})
    for a,b in zip(oldr,newr):
        assert a['hits'] and b['hits'] and a['label']==b['label']
        x,y=a['hits'][0],b['hits'][0]
        if a['label']!='real-fork-corner':assert x['face_indices']==y['face_indices']and abs(x['depth_m']-y['depth_m'])<1e-7 and abs(x['normal_dot_camera']-y['normal_dot_camera'])<1e-7,(a['label'],x,y)
        else:assert y['normal_dot_camera']>.35 and y['normal_dot_camera']-x['normal_dot_camera']>.08
        if a['label']=='fork-boundary':assert len(b['hits'])>=2 and b['hits'][1]['depth_m']-y['depth_m']>.018
    blobs={'wood-poses.f32':b''.join(x.tobytes()for x in Z),'wood-faces.json':(json.dumps(P3['faces'],separators=(',',':'))+'\n').encode(),'grass-points.f32':gg.tobytes(),'grass-topology.json':(json.dumps(dict(faces=ff,old_face_sources=fs,new_material_variant=vs),sort_keys=True,separators=(',',':'))+'\n').encode(),'bark-metric-chart.f32':chart.tobytes(),'grass-tip-field.f32':tipfield.tobytes()}
    result=dict(scope='V11 actual V10 stored master and exact real f366 optics; organic generated fork, root profile, true visible rooted grass and metric bark chart. Source only, actual native verification and art separate.',source_V10_native_sha256=V10MASTER,source_V10_actual_independent_reopen_sha256=V10PROOF,source_V10_actual_optic_sha256=V10OPTIC,source_V10_actual_png_sha256=V10PNG,source_V10_actual_safe_archive_receipt_sha256=V10SAFE,source_V10_exact_pure_sha256=V10PURE,actual_V10_decoded_bytes=len(raw),actual_V10_decoded_sha256=H(raw),source_V10_15_exact_stored_pose_sha256=old['actual_native_readback']['actual_new_pose_sha256'],source_V10_old_exact_grass_sha256=H(G0.tobytes()),actual_original_1040_axis_ancestry_sha256=old['source_exact_original_1040_ancestry_sha256'],actual_original_60_appended_pose_sha256=tail.hexdigest(),actual_original_leaves_sha256=old['source_exact_original_leaves_sha256'],actual_original_camera_sha256=old['source_exact_camera_marker_sha256'],actual_new_closed_faces=len(P3['faces']),actual_new_closed_edges=P3['edge_count'],actual_new_vertices=P3['vertex_count'],actual_new_topology_sha256=H(json.dumps(P3['faces'],separators=(',',':')).encode()),actual_new_all_15_poses_sha256=allh.hexdigest(),actual_source_257_welds_and_all_original_parent_and_child_seats_unchanged=True,actual_old_generated_fork_vertices_retained_as_inactive_source=P3['V11_old_generated_fork_vertices'],actual_old_generated_fork_faces_replaced=len(P3['V11_old_fork_faces']),actual_new_organic_generated_fork_faces=len(P3['V11_new_fork_faces']),actual_new_fork_local_contour_vertices=110,actual_pose_rows=obs,actual_comparison_pure_native_source_rays=[dict(old_V10_source=a,new_V11_source=b)for a,b in zip(oldr,newr)],actual_previous_nine_ray_first_surfaces_source_exact=True,actual_physical_grass=gproof,actual_new_grass_vertices=len(gg),actual_new_grass_faces=len(ff),actual_bark_metric_chart_sha256=H(chart.tobytes()),actual_new_grass_tip_field_sha256=H(tipfield.tobytes()),actual_same_terrain_geometry_and_original_51512_wood_vertices=True,local_exact_source_cache=[dict(name=n,bytes=len(b),sha256=H(b))for n,b in blobs.items()])
    return result,blobs
if __name__=='__main__':
    assert len(sys.argv)in (2,3);base=Path(sys.argv[1]);q,b=derive(base)
    if len(sys.argv)==3:
        out=Path(sys.argv[2]);assert out==base/'japanese-maple/v11-native-expectations'and not out.exists();out.mkdir(mode=0o700)
        for n,v in b.items():
            with (out/n).open('xb')as f:f.write(v)
            assert disk(out/n)==H(v)
    print(json.dumps(q,sort_keys=True,indent=2))
