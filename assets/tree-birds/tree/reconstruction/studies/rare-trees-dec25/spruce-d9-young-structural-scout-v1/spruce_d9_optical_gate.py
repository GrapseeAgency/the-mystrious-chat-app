"""D9 exact f43 young whole-tree optic; original D8 camera and genuine current
root/needle/cambium source. All real actual four independent stock scopes
are bound. No source save, synthetic view or artistic acceptance.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from mathutils import Vector,Euler,Matrix
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/'spruce-d9-juvenile-continuity-v1'))
import spruce_d9_native_continuity_import_anchored as D9
N=D9.N;V=D9.V
REF='29f6457f3fc6b017af58c9d0db550722ee5b44a68db4999491df0aab4d0d4242'
MASTER='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60'
AUTHOR='cd91ef1825559b112007bff3e72838a53c4eb4fb206424aad7be59195aaeea8f'
BASEPROOF='9fc22ddb5bdd86d11e3eab50f4139be988d41b092f0fa7cc12642de61bd76e7b'
ROOTPROOF='34914168fa1119d2585ec5de6dabb1d1116f53aaf941c8764c7f38b4eee4ef59'
LIFEPROOF='e7836116e3f7c1940ecda29b8d167ccc3e52943c724f6e22f5bc17a718336690'
NEEDLE='e85837e1b86ba53dd0b880f6827e786a2d2a0edeab9a2ed7736a3707af06f868'
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def authority(bpy,base):
    d=base/'colorado-blue-spruce/native-author-guarded-d9-import-anchored';author=d/'author-proof.json'
    assert sha(author)==AUTHOR and sha(bpy.data.filepath)==MASTER and Path(bpy.data.filepath).stat().st_size==28245063
    q=json.loads(author.read_bytes());assert q['native_sha256']==MASTER
    assert all(q[k]==v for k,v in json.loads(bpy.data.texts[D9.TEXT].as_string()).items())
    proofs={}
    for n,h in (('verify-source',BASEPROOF),('verify-root',ROOTPROOF),('verify-root-lifecycle',LIFEPROOF),('verify-needle',NEEDLE)):
        r=d/n/'proof.json';assert sha(r)==h;x=json.loads(r.read_bytes());assert x['complete']and x['mode']==n and x['native_sha256']==MASTER and x['author_sha256']==AUTHOR and x['previous_source_receipt_sha256']==('-'if n=='verify-source'else BASEPROOF);proofs[n]=x
    a=D9.input_authority();c=N.carrier_context(bpy,D9.NEEDLEPROOF,False)
    root=q['actual_new_root_native_shape_records'];need=q['actual_new_needle_native_records']
    assert D9.verify_root_record(bpy,c,a,root)==proofs['verify-source']['actual_exact_all_original_D8_shape_sources']==q['actual_all_D8_original_shape_sources']
    N.compare_carriers(bpy,c,need['actual_60_original_native_carrier_meshes_retained']);assert N.linked_source(bpy,c)==need['actual_exact_original_5488_linked_native_source_sha256'] and proofs['verify-source']['actual_inherited_source']==q['actual_exact_normalized_original_scene_source']
    r=proofs['verify-root']['actual_f43_native_continuous_root'];p=r['actual_new_continuous_triangle_samples'];assert p['points']==444847 and p['actual_exposed_radius_by_height_m']['0.0']<.014 and p['actual_exposed_radius_by_height_m']['0.003']<.012 and r['actual_old_visible_root_rod_rays_no_longer_hit_exposed_root']==7
    assert proofs['verify-root-lifecycle']['actual_old_mature_root_geometry_preserved'] and proofs['verify-needle']['actual_all_2379_source_sites_retained']
    auth=dict(actual_3110_original_axes=3110,actual_old_5488_linked_sprays=5488,actual_old_744_genuine_single_needle_sites=744,actual_new_1635_genuine_single_needle_sites=1635,actual_original_D8_shape_objects=157,actual_new_root_keys=112,actual_all_original_parent_clock_and_camera_exact=True,actual_same_original_60_station_mesh_source_except_rotation=True,actual_same_needle_prototype_material_and_length=True,actual_native_source_proof_sha256=BASEPROOF,actual_native_root_proof_sha256=ROOTPROOF,actual_native_lifecycle_proof_sha256=LIFEPROOF,actual_native_needle_proof_sha256=NEEDLE,actual_prior_real_continuous_root_surface_radius_m=p['actual_exposed_radius_by_height_m']['0.0'],actual_prior_real_continuous_root_above3mm_radius_m=p['actual_exposed_radius_by_height_m']['0.003'],actual_prior_real_distal_rod_rays_cleared=7)
    return c,a,q,proofs,auth
def direct(bpy,F,c,proofs):
    S=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();assert S.frame_current==43
    clock=c['C'].evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);assert abs(age-2.8)<1e-5 and day==100.
    want=next(q for q in proofs['verify-needle']['actual_all_six_growth_and_mature_season_lifecycle']if q['frame']==43)
    active=[0,0];opened=[0,0];gap=0.;long=0.;err=0.;points=[];cache={};proto=c['proto']
    try:
        for k,x in sorted(c['carriers'].items()):
            o=x['obj'];wood=x['wood'];rr=x['new'];g=x['group'];e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
            try:
                ids=[j for j,z in enumerate(rr)if float(np.float32(z['birth']))<age<float(np.float32(z['retire']))];active[g]+=len(ids)
                assert len(m.vertices)==24*len(ids)
                if not ids:continue
                if wood.name not in cache:
                    w=wood.evaluated_get(dg);cache[wood.name]=(w,w.to_mesh())
                w,wm=cache[wood.name];a=m.attributes[V.JR.IDX];b=m.attributes[V.JR.PROIDX];assert a.domain==b.domain=='POINT'and len(a.data)==len(b.data)==len(m.vertices)
                G=collections.defaultdict(dict)
                for i,j,t in zip(m.vertices,a.data,b.data):assert t.value not in G[j.value];G[j.value][t.value]=e.matrix_world@i.co
                assert set(G)==set(ids);rot=o.data.attributes['organ_rotation'].data
                for j,p in G.items():
                    assert set(p)==set(range(24));r=rr[j]
                    seat=w.matrix_world@wm.vertices[r['wood_index0']].co.lerp(wm.vertices[r['wood_index1']].co,r['edge_fraction'])
                    b0=sum((p[i]for i in range(4)),Vector((0,0,0)))/4;g0=(b0-seat).length;assert g0<3e-5;gap=max(gap,g0)
                    tip=sum((p[i]for i in range(20,24)),Vector((0,0,0)))/4;ln=(tip-b0).length;assert ln<.035;long=max(long,ln)
                    q0=dict(r,birth=float(np.float32(r['birth'])),length=float(np.float32(r['length'])));length=V.JR.state(q0,age)[1];T=e.matrix_world.to_3x3()@Euler(rot[j].vector).to_matrix()
                    actual=max((p[i]-(seat+T@(proto.data.vertices[i].co*length))).length for i in range(24));assert actual<3e-5;err=max(err,actual)
                    if ln>.006:opened[g]+=1;points.extend(p.values())
            finally:e.to_mesh_clear()
    finally:
        for w,m in cache.values():w.to_mesh_clear()
    assert active==opened==want['actual_direct_active']==want['actual_direct_opened']==[166,367]and len(points)==12792
    bounds=[[min(p[k]for p in points)for k in range(3)],[max(p[k]for p in points)for k in range(3)]]
    assert max(abs(a-b)for A,B in zip(bounds,want['actual_visible_needle_bounds_m'])for a,b in zip(A,B))<3e-5 and abs(long-want['actual_largest_world_needle_length_m'])<3e-5
    assert gap<3e-5 and err<3e-5
    linked=[o for o in S.objects if 'shared_distal_site_owner'in o and not o.evaluated_get(dg).hide_render];assert len(linked)==want['actual_linked_sprays']==2
    buds=[o for o in S.objects if 'd6_early_vegetative_bud_axis'in o and not o.evaluated_get(dg).hide_render];bid=sorted(int(o['d6_early_vegetative_bud_axis'])for o in buds);assert bid==want['actual_terminal_buds']==[2]
    lp=[v for o in linked for v in F.worldpts(o,dg)];bp=[v for o in buds for v in F.worldpts(o,dg)];assert lp and bp
    return points,lp,bp,dict(age_years=age,local_day=day,actual_old_direct_visible_needle_count=166,actual_new_direct_visible_needle_count=367,actual_direct_visible_needle_count=533,actual_visible_direct_needle_vertices=len(points),actual_direct_needle_bounds_m=bounds,actual_max_seat_error_m=gap,actual_longest_needle_m=long,actual_24_vertex_source_template_reconstruction_error_m=err,actual_existing_linked_sprays=2,actual_visible_linked_geometry_vertices=len(lp),actual_terminal_vegetative_bud_axes=bid,actual_visible_bud_geometry_vertices=len(bp),actual_original_needle_prototype_unchanged=True)
def physical(bpy,c,a,q,proofs):
    S=c['S'];r=D9.root_native_pose(bpy,c,a,q['actual_new_root_native_shape_records'],43,False);want=proofs['verify-root']['actual_f43_native_continuous_root']
    assert r['actual_original_root_count']==7 and r['actual_persistent_socket_error_m']<1e-4 and r['actual_max_local_shape_reconstruction_error_m']<3e-5 and r['actual_distal_root_tip_highest_m']<-.08
    for k in ('actual_distal_root_tip_highest_m','actual_persistent_socket_error_m','actual_max_local_shape_reconstruction_error_m'):assert abs(r[k]-want[k])<3e-5
    rootnames=set(a['records']);cam=a['ray']['camera'];M=Matrix(cam['matrix']);di=-M.to_3x3().col[2];di.normalize();scale=cam['ortho_scale'];dg=bpy.context.evaluated_depsgraph_get();n=0;rows=[]
    for row in want['actual_original_matched_camera_rays']:
        x,y=row['pixel'];ori=M@Vector((((x+.5)/432-.5)*scale*432/832,(.5-(y+.5)/832)*scale,-cam['clip_start']))
        ok,p,_,i,obj,_=S.ray_cast(dg,ori,di,distance=20.);assert ok;ob=getattr(obj,'original',obj);old=row['new_actual_scene_hit']
        assert ob.name==old['object']and int(i)==old['face_index']and (p-Vector(old['world_m'])).length<3e-4
        if row['actual_old_distal_exposed_root_hit']:n+=1;assert ob.name not in rootnames
        rows.append(dict(pixel=row['pixel'],actual_scene_hit=ob.name,actual_face_index=int(i),actual_world_position_m=list(p)))
    assert n==want['actual_old_visible_root_rod_rays_no_longer_hit_exposed_root']==7
    # D8 true cambium on the genuine original trunk and all non-root
    # lateral supports is unchanged. D9 roots have separate full proof.
    expected=json.loads((BASE/'colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/source-expectations.json').read_bytes())
    age=float(c['C'].evaluated_get(dg)['Years']);support={i:o for i,o in c['supports'].items()if i not in range(32,39)}
    v=V.pose_anatomy(bpy,c['P'],expected['blueprint'],support,c['rig'],dg,age,a['oldexpected'],a['old'])
    old=next(x['D8_actual_corrected_cambial_pose']for x in a['oldbase']['structural_realism']['native_time_observations']if x['frame']==43)
    for k in ('actual_new_bole_base_radius_m','actual_new_live_tip_radius_m'):assert abs(v[k]-old[k])<3e-5
    assert .003<v['actual_new_bole_base_radius_m']<.008 and .0004<v['actual_new_live_tip_radius_m']<.002 and len(v['actual_active_juvenile_support_radii'])==10
    for p,q in zip(v['actual_active_juvenile_support_radii'],old['actual_active_juvenile_support_radii']):assert p[0]==q[0]and max(abs(x-y)for x,y in zip(p[1:],q[1:]))<3e-5
    return dict(actual_root_grade=r,actual_native_cambial_pose=v,actual_all_19_original_camera_rays=rows,actual_seven_old_root_rod_rays_still_cleared=n,actual_prior_native_continuous_root_sample_radius_m=want['actual_new_continuous_triangle_samples']['actual_exposed_radius_by_height_m']['0.0'])
def matched_view(bpy,F,c,proofs,reference):
    assert sha(reference)==REF
    rows=[json.loads(x)for x in Path(reference).read_text().splitlines()];assert len(rows)==4 and rows[1]['kind']=='render_camera_pre'and rows[1]['exact_expected_camera']and rows[-1]['complete']
    ref=rows[1]['camera_snapshot'];assert ref==rows[2]['native_proof']['actual_native_camera']and rows[2]['source_frame']==43 and ref['type']=='ORTHO'
    S,dg=F.setframe(bpy,43);dp,lp,bp,proof=direct(bpy,F,c,proofs)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];rig=c['rig'];base=rig[0].evaluated_get(dg).matrix_world.translation;soil=F.ground_z(ground,base.x,base.y)
    wood=c['trunk'];age=proof['age_years'];branch=[]
    for o in S.objects:
        if o==wood or not o.name.startswith('Wood ')or o.hide_render or o.parent is None or 'native_axis_id'not in o.parent:continue
        i=int(o.parent['native_axis_id']);b=c['P'].axes[i]
        if b.birth>=age or o.evaluated_get(dg).hide_render:continue
        branch.extend(F.worldpts(o,dg))
    wp=F.worldpts(wood,dg)+branch;visible=[p for p in wp if p.z>soil-.08 and p.z>=F.ground_z(ground,p.x,p.y)-.0015];assert visible
    old=next(q for q in c['oldjuvenile']['actual_growth_and_season_observations']if q['frame']==43);tip=old['actual_live_leader_tip_height_m']
    plant=visible+dp+lp+bp;top=max(p.z for p in plant);assert top>tip-.025 and top<tip+.18
    gp=[Vector((base.x+x,base.y+y,F.ground_z(ground,base.x+x,base.y+y)))for x,y in ((-.08,-.08),(-.08,.08),(.08,-.08),(.08,.08))]
    cam,oldcam=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale']);d=cam.data;d.lens=ref['lens'];d.clip_start=ref['clip_start'];d.clip_end=ref['clip_end'];d.sensor_fit=ref['sensor_fit'];d.shift_x=ref['shift_x'];d.shift_y=ref['shift_y'];bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(d.ortho_scale-ref['ortho_scale'])<1e-6
    aspect=432/832;scale=d.ortho_scale;inv=cam.matrix_world.inverted();pr=[inv@p for p in plant+gp];assert all(p.z<0 for p in pr)
    px=[.5+p.x/(scale*aspect)for p in pr];py=[.5+p.y/scale for p in pr];assert min(px)>.02 and max(px)<.98 and min(py)>.02 and max(py)<.98
    py0=[.5+p.y/scale for p in (inv@p for p in plant)];assert max(py0)-min(py0)>.45 and scale<1.45
    eye=cam.matrix_world.translation;right=cam.matrix_world.to_3x3().col[0];up=cam.matrix_world.to_3x3().col[1];low=[eye+right*x*scale*aspect*.5-up*scale*.5 for x in (-1.,0.,1.)];clear=min(p.z-F.ground_z(ground,p.x,p.y)for p in low);assert clear>.02
    proof.update(actual_whole_young_tree_framed=True,actual_visible_wood_vertices=len(visible),actual_visible_native_plant_height_m=float(top-soil),actual_native_leader_tip_height_m=tip,actual_temporary_camera_matrix=[list(q)for q in cam.matrix_world],ortho_scale_m=float(scale),portrait_width=432,portrait_height=832,actual_full_plant_normalized_bounds=[min(px),max(px),min(py),max(py)],actual_visible_plant_height_fraction=max(py0)-min(py0),actual_lowest_orthographic_ray_clearance_m=clear,buried_roots_not_hidden_or_camera_altered=True,original_scene_camera_not_overwritten=True,actual_same_D8_camera_reference_sha256=REF,actual_matched_camera_matrix_max_abs_delta=delta)
    return cam,oldcam,proof
