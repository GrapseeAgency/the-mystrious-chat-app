"""Actual V11 optical gate: original matched f366 camera and all original donor seats, actual stock root profile and twelve rays. No native save."""
import json,hashlib,math,struct
from pathlib import Path
from mathutils import Vector
REF='60d06d9fd0b4fcbf2b50c90e57949fab9c036737a11dc05771a68a0eb33c0f79'
PURE='33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0'
PRIOR='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20'
AUTHOR='2b30c23e417a2071992e873be0720af569b0f9190e6bed851aaefa9717092c8c'
CAM='a0f9b23e54549094ff2e4d37cb007ca6a97d00b4ee182dc907d13a4833aacd09'
DIAG='c0fd5d0f5afa061610e7205b2a632614f4d1d3eab453a15a7a708a7d818520d1'
FAIL='28dfa9a6222905c823279514cb4be88bf197d002881d3568a77916bcdf0664ea'
WORLD='b09e1ca321bee9f2d10668b95b23891799c2e9f69e282b877ee4ceb59b31cb28'
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gate(bpy,V,base,prior):
    b=base/'japanese-maple/native-author-guarded-structural-v11';cache=base/'japanese-maple/v11-native-expectations';p=cache/'source-proof.json'
    assert sha(p)==PURE and sha(b/'reopen-proof.json')==PRIOR and sha(b/'author-proof.json')==AUTHOR
    q=json.loads(p.read_bytes());z=json.loads(bpy.data.texts[V.TEXT].as_string());src=json.loads((b/'author-proof.json').read_bytes())
    assert prior['independent_reopen']and prior['native_sha256']==sha(bpy.data.filepath)and prior['native_bytes']==Path(bpy.data.filepath).stat().st_size
    assert all(prior[k]==v and src[k]==v for k,v in z.items())and z['actual_exact_original_camera_sha256']==CAM and z['source_V10_native_sha256']==V.MASTER and z['source_V11_pure_sha256']==PURE
    s=V.state(bpy,base,q,cache,True);A=s['api'];o=A['unique'](bpy.data.objects,V.NEW);g=A['unique'](bpy.data.objects,V.GRASS)
    actual=V.verify_native(bpy,s,q,o,g)
    assert actual==prior['actual_native_readback']==z['actual_native_readback'] and s['t'].data.materials[0].name==z['new_ground_material']and bpy.data.materials[z['actual_previous_V10_ground_material_retained']].use_fake_user
    assert z['actual_independent_numeric_geometry']==s['numeric']and z['actual_independent_numeric_grass']==s['grass_numeric']and z['actual_independent_metric_bark_chart']==s['chart_numeric']
    assert A['camera_digest'](bpy.context.scene)==CAM
    return s,q,o,g,z,actual,V11Fields(V,bpy,s,q,o,g)
def V11Fields(V,bpy,s,q,o,g):
    A=s['api'];V9=s['V9'];P=s['P3'];old=s['old'];og=s['oldgrass']
    return dict(actual=V.verify_native(bpy,s,q,o,g),old_pose=V.shape_rows(A,old)[1],old_faces=V.H(json.dumps(V9.faces(old.data),separators=(',',':')).encode()),old_grass=V.H(V9.points(og.data).astype('<f4').tobytes()),old_grass_faces=V9.grass.faces_hash(V9.faces(og.data)),original_leaves=A['keydigest'](s['leaf']),original_wood=A['keydigest'](s['w']),original_root=A['keydigest'](s['root']),terrain_material=s['t'].data.materials[0].name,old_hidden=old.hide_render and old.hide_viewport and og.hide_render and og.hide_viewport,new_visible=not o.hide_render and not o.hide_viewport and not g.hide_render and not g.hide_viewport)
def ray_equal(a,b,tol):
    assert a['label']==b['label']and a['pixel']==b['pixel']and a['face_index']==b['face_index']and a['source_indices']==b['source_indices']
    assert abs(a['depth_m']-b['depth_m'])<tol and abs(a['normal_dot_camera']-b['normal_dot_camera'])<tol
def view(bpy,F,V,s,q,o,reference,prior):
    assert sha(reference)==REF
    rows=[json.loads(x)for x in Path(reference).read_text().splitlines()]
    assert len(rows)==4 and rows[1]['kind']=='render_camera_pre'and rows[1]['exact_expected_camera']and rows[-1]['complete']and rows[2]['source_frame']==366
    ref=rows[1]['camera_snapshot'];assert ref==rows[2]['native_proof']['actual_native_camera']==s['cam']and ref['type']=='ORTHO'and abs(ref['ortho_scale']-1.7863975763320923)<1e-8
    S,dg=F.setframe(bpy,366);ev=o.evaluated_get(dg);m=ev.to_mesh();P=s['P3'];t=s['t']
    try:
        assert len(m.vertices)==53505 and len(m.polygons)==49971
        pts=[ev.matrix_world@x.co for x in m.vertices];root=P['root'];base=[pts[i]for i in root['base']];C=F.vmean(base);z=F.ground_z(t,C.x,C.y)
        allroot=[pts[i]for loop in root['loops']for i in loop];reach=max(math.hypot(p.x-C.x,p.y-C.y)for p in allroot)
        # Actual independently proven method difference: the failed
        # 50m ray loses float32 hit precision; original stock used z4m
        # and 12m. Keep exact same measured geometry and strict 2µm
        # gate; do not change scene geometry, camera or threshold.
        diagnostic=V.HERE.parent/'japanese-maple/native-v11-root-profile-diagnostic-v1/profile-proof.json'
        failed=V.HERE.parent/'japanese-maple/native-structural-scout-v11/root-adult-matched-v11/native.log'
        assert sha(diagnostic)==DIAG and sha(failed)==FAIL and t.matrix_world.is_identity
        d0=json.loads(diagnostic.read_bytes());dd=d0['direct_optic_frame'];dc=d0['original_chronological_prefix']
        assert d0['actual_direct_and_chronological_53505_world_points_equal']and d0['actual_source_and_camera_unchanged'] and dd['actual_prior_12_ray_sources_and_geometry_exact']and dc['actual_prior_12_ray_sources_and_geometry_exact']
        assert dd['actual_short_method_vs_stock']['strict_original_2um_gate']and not dd['actual_far_method_vs_stock']['strict_original_2um_gate']and dd['actual_short_method_vs_stock']==dict(above20mm_delta=0,max_ring_crest_abs_m=0.,shoulder_abs_m=0.,strict_original_2um_gate=True,tip_abs_m=0.)
        h=hashlib.sha256()
        for p in pts:h.update(struct.pack('<3f',*p))
        assert h.hexdigest()==dd['actual_53505_world_point_float32_sha256']==dc['actual_53505_world_point_float32_sha256']==WORLD
        def stock_height(p):
            hit,z0,_,_=t.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=12.)
            assert hit;return float(p.z-z0.z)
        heights=[[stock_height(pts[i])for i in loop]for loop in root['loops']]
        tip=max(heights[-1]);profile=[max(x)for x in heights];shoulder=max(profile);above=sum(x>.02 for h in heights for x in h)
        want=next(x for x in prior['actual_native_root_growth_and_season_readback']if x['frame']==366)
        assert tip<.004 and .06<shoulder<.075 and above<260 and all(a>=b-.0008 for a,b in zip(profile,profile[1:]))
        assert abs(tip-want['actual_root_tip_highest_above_grade_m'])<2e-6 and abs(shoulder-want['actual_root_highest_shoulder_m'])<2e-6 and above==want['actual_root_visible_above_20mm_count'] and len(profile)==len(want['actual_root_ring_crest_profile_m']) and max(abs(a-b)for a,b in zip(profile,want['actual_root_ring_crest_profile_m']))<2e-6
        lifted=[p for loop,h in zip(root['loops'],heights)for i,d in zip(loop,h)if d>.006 for p in [pts[i]]];assert lifted;exposed=max(math.hypot(p.x-C.x,p.y-C.y)for p in lifted)
        fork=s['P']['grafts'][6];assert fork['parent']==5 and fork['required_leader_redirect']
        fp=[pts[i]for i in fork['boundary']+fork['child_ring']+sum(fork['loops'],[])+list(range(53395,53505))]
        lower=[p for p in pts if z-.045<=p.z<=z+max(.10,reach*1.1)and math.hypot(p.x-C.x,p.y-C.y)<max(.075,reach*1.45)];assert lower and fp and reach>0
        oldray=V.HERE.parent/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json';assert sha(oldray)==V.RAY
        ray=s['V10'].actual_ray(bpy,ev,m,dict(s,P2=P),json.loads(oldray.read_bytes()));want=prior['actual_native_same_nine_ray_first_surfaces_exact'];assert len(ray)==len(want)==9
        for a,b in zip(ray,want):
            assert a['label']==b['label']and a['pixel']==b['pixel']and len(a['new_actual_native_hits'])==len(b['new_actual_native_hits'])
            for x,y in zip(a['new_actual_native_hits'],b['new_actual_native_hits']):
                assert x['face_index']==y['face_index']and x['source_indices']==y['source_indices']and abs(x['depth_m']-y['depth_m'])<3e-4 and abs(x['normal_dot_camera']-y['normal_dot_camera'])<3e-4
            assert a['new_actual_native_hits'][0]['normal_dot_camera']>.25
        ex=V.extra_ray(bpy,ev,m,s,ref);want=prior['actual_native_new_local_fork_and_real_foreground_rays'];assert len(ex)==len(want)==3
        for a,b in zip(ex,want):ray_equal(a,b,3e-4)
        assert ex[0]['normal_dot_camera']>.30 and any(v>=53395 for v in ex[0]['source_indices'])
    finally:ev.to_mesh_clear()
    cam,old=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale']);d=cam.data
    d.lens=ref['lens'];d.clip_start=ref['clip_start'];d.clip_end=ref['clip_end'];d.sensor_fit=ref['sensor_fit'];d.shift_x=ref['shift_x'];d.shift_y=ref['shift_y'];bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(d.ortho_scale-ref['ortho_scale'])<1e-6
    inv=cam.matrix_world.inverted();scale=d.ortho_scale
    def bounds(v):
        a=[inv@p for p in v];assert all(p.z<0 for p in a)
        x=[.5+p.x/scale for p in a];y=[.5+p.y/scale for p in a];return [min(x),max(x),min(y),max(y)]
    rb=bounds(allroot+lower);fb=bounds(fp);assert rb[1]-rb[0]>=.20 and rb[3]-rb[2]>=.19 and fb[1]>0 and fb[0]<1 and fb[3]>0 and fb[2]<1
    return cam,old,dict(actual_root_extent_m=reach,actual_exposed_root_extent_m=exposed,actual_root_shoulder_above_grade_m=shoulder,actual_root_endpoint_highest_above_grade_m=tip,actual_root_ring_shared_with_bole=True,actual_root_ring_crest_profile_m=profile,actual_root_above20mm_count=above,actual_same_stock_root_profile=True,actual_former_hole_child6_parent5_geometry_bounds=fb,selected_geometry_normalized_bounds=rb,entire_root_upper_skin_in_matched_crop=all(0<=v<=1 for v in rb),exact_old_camera_matrix_max_abs_delta=delta,actual_old_reference_receipt_sha256=REF,actual_old_reference_ortho_scale_m=d.ortho_scale,actual_native_9_same_camera_outward_surface_rays=ray,actual_native_3_new_local_fork_and_real_foreground_rays=ex,actual_stock_ray_faces_and_indices_exact=True,actual_near_ray_measurement_diagnostic_sha256=DIAG,actual_failed_far_ray_log_sha256=FAIL,actual_all_53505_evaluated_world_point_f32_sha256=WORLD,actual_root_profile_stock_z4_distance12_geometry_unchanged=True,art_acceptance_separate=True)
