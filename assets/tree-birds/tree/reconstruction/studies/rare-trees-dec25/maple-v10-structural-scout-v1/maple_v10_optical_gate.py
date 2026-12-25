"""Exact V10 local-native optical gate for the same rejected f366 camera.
Independently retains all stored vertex/face/key hashes, evaluates real rays
and root geometry. Camera is temporary only; no native save or source edits.
"""
import json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import Vector
REF='498ce1da744e697e37f8d27210f7a64b2d33f816655bfd864d9d505195d40d2e'
CAM='a0f9b23e54549094ff2e4d37cb007ca6a97d00b4ee182dc907d13a4833aacd09'
PURE='be431989b817a8472718fe4a2ce1fe4d84d846044f7bbe0623b5a2030e27e2e9'
PRIOR='38d9079666b1e3151fea54ae0b56b8041c99e60ee7cd06514575d30cb35128a7'
AUTHOR='31e439be4f7f4b28848ef12189ffaf12e42aeb5054ca660473e609c7efd3996a'
def H(x):return hashlib.sha256(x).hexdigest()
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_native_fields(V,s,o,g):
    A=s['api'];V9=s['V9'];old=s['old'];oldgrass=s['oldgrass']
    poses=[]
    for k in o.data.shape_keys.key_blocks:poses.append([k.name,H(A['getpts'](k).astype('<f4').tobytes())])
    oldposes=[]
    for k in old.data.shape_keys.key_blocks:oldposes.append([k.name,H(A['getpts'](k).astype('<f4').tobytes())])
    fields={}
    for name in ('Maple V9 original birth','Maple V9 adult local radius','Maple V9 rest position','Maple V9 rest height above actual grade'):
        a=o.data.attributes[name];v=np.empty(len(a.data)*(3 if a.data_type=='FLOAT_VECTOR'else 1),'f4');a.data.foreach_get('vector'if a.data_type=='FLOAT_VECTOR'else'value',v);assert np.isfinite(v).all();fields[name]=H(v.astype('<f4').tobytes())
    return dict(poses=poses,old_poses=oldposes,fields=fields,faces=H(json.dumps(V9.faces(o.data),separators=(',',':')).encode()),old_faces=H(json.dumps(V9.faces(old.data),separators=(',',':')).encode()),old_grass=H(V9.points(oldgrass.data).astype('<f4').tobytes()),grass=H(V9.points(g.data).astype('<f4').tobytes()),grass_faces=V9.grass.faces_hash(V9.faces(g.data)),original_leaves=A['keydigest'](s['leaf']),original_wood=A['keydigest'](s['w']),original_root=A['keydigest'](s['root']),visible_skin_material=o.data.materials[0].name,ground_material=s['t'].data.materials[0].name,grass_materials=[m.name for m in g.data.materials],old_hidden=old.hide_render and old.hide_viewport and oldgrass.hide_render and oldgrass.hide_viewport,new_visible=not o.hide_render and not o.hide_viewport and not g.hide_render and not g.hide_viewport)
def gate(bpy,V,base,prior):
    b=base/'japanese-maple/native-author-guarded-structural-v10-hash-fixed'
    p=base/'japanese-maple/native-author-guarded-structural-v10/forensic-source-audit.json';cache=base/'japanese-maple/v10-native-expectations'
    assert sha(p)==PURE and sha(b/'reopen-proof.json')==PRIOR and sha(b/'author-proof.json')==AUTHOR
    q=json.loads(p.read_bytes());z=json.loads(bpy.data.texts[V.TEXT].as_string());src=json.loads((b/'author-proof.json').read_bytes())
    assert prior['independent_reopen']and prior['native_sha256']==sha(bpy.data.filepath)and prior['native_bytes']==Path(bpy.data.filepath).stat().st_size
    assert all(prior[k]==v and src[k]==v for k,v in z.items()) and q['source_V91_master_sha256']==V.MASTER and z['source_exact_camera_marker_sha256']==CAM
    s=V.state(bpy,base,q,cache,True);A=s['api'];o=A['unique'](bpy.data.objects,V.NEW);g=A['unique'](bpy.data.objects,V.GRASS)
    actual=V.verify_native(bpy,s,q,o,g);r=prior['actual_native_readback']
    for k in ('actual_new_topology_sha256','actual_new_pose_sha256','actual_unchanged_60_appended_sha256','actual_new_material_fields_sha256','actual_new_grass_shape_sha256','actual_bark_material_name','actual_same_wind_group'):assert actual[k]==r[k]
    assert [(x['shape_key'],x['exact_pose_sha256'])for x in actual['actual_15_shape_rows']]==[(x['shape_key'],x['exact_pose_sha256'])for x in r['actual_15_shape_rows']]
    assert len(actual['actual_exact_former_f88_support_rows'])==len(r['actual_exact_former_f88_support_rows'])and A['camera_digest'](bpy.context.scene)==CAM
    exact=exact_native_fields(V,s,o,g)
    assert exact['old_hidden']and exact['new_visible']and exact['faces']=='abc62e0c549cfe8a27f09235f11a1a216919ff86120021f29cf1f9c039eb5968'and exact['original_leaves']==q['source_exact_leaf_stations_and_poses_sha256']
    return s,q,o,g,z,actual,exact
def view(bpy,F,V,s,q,o,reference,prior):
    assert sha(reference)==REF
    rows=[json.loads(x)for x in Path(reference).read_text().splitlines()]
    assert len(rows)==4 and rows[1]['kind']=='render_camera_pre'and rows[1]['exact_expected_camera']and rows[-1]['complete'] and rows[2]['source_frame']==366
    ref=rows[1]['camera_snapshot'];assert ref==rows[2]['native_proof']['actual_native_camera']and ref['type']=='ORTHO'and abs(ref['ortho_scale']-1.7863975763320923)<1e-8
    S,dg=F.setframe(bpy,366);ev=o.evaluated_get(dg);m=ev.to_mesh();P=s['P2'];t=s['t']
    try:
        assert len(m.vertices)==53395 and len(m.polygons)==49915
        pts=[ev.matrix_world@x.co for x in m.vertices];root=P['root'];base=[pts[i]for i in root['base']];C=F.vmean(base);z=F.ground_z(t,C.x,C.y)
        allroot=[pts[i]for loop in root['loops']for i in loop];reach=max(math.hypot(p.x-C.x,p.y-C.y)for p in allroot)
        tip=max(pts[i].z-F.ground_z(t,pts[i].x,pts[i].y)for i in root['loops'][-1]);assert tip<.004
        lifted=[p for p in allroot if p.z-F.ground_z(t,p.x,p.y)>.006];assert lifted
        exposed=max(math.hypot(p.x-C.x,p.y-C.y)for p in lifted);shoulder=max(p.z-F.ground_z(t,p.x,p.y)for p in allroot);assert .06<shoulder<.12
        fork=s['P']['grafts'][6];assert fork['parent']==5 and fork['required_leader_redirect']
        fp=[pts[i]for i in fork['boundary']+fork['child_ring']+sum(fork['loops'],[])+q['actual_new_fork_contour_vertex_indices']]
        lower=[p for p in pts if z-.045<=p.z<=z+max(.10,reach*1.1)and math.hypot(p.x-C.x,p.y-C.y)<max(.075,reach*1.45)];assert lower and fp and reach>0
        oldray=Path(V.HERE.parent/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json');assert sha(oldray)==V.RAY
        ray=V.actual_ray(bpy,ev,m,s,json.loads(oldray.read_bytes()));want=prior['actual_native_same_old_camera_slit_surface_rays'];assert len(ray)==len(want)==9
        for a,b in zip(ray,want):
            assert a['label']==b['label'] and a['pixel']==b['pixel'] and len(a['new_actual_native_hits'])==len(b['new_actual_native_hits'])
            for x,y in zip(a['new_actual_native_hits'],b['new_actual_native_hits']):
                assert x['face_index']==y['face_index']and x['source_indices']==y['source_indices'] and abs(x['depth_m']-y['depth_m'])<3e-4 and abs(x['normal_dot_camera']-y['normal_dot_camera'])<3e-4
            assert a['new_actual_native_hits'][0]['normal_dot_camera']>.25
    finally:ev.to_mesh_clear()
    cam,old=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale']);d=cam.data
    d.lens=ref['lens'];d.clip_start=ref['clip_start'];d.clip_end=ref['clip_end'];d.sensor_fit=ref['sensor_fit'];d.shift_x=ref['shift_x'];d.shift_y=ref['shift_y'];bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(d.ortho_scale-ref['ortho_scale'])<1e-6
    inv=cam.matrix_world.inverted();scale=d.ortho_scale
    def bounds(v):
        a=[inv@p for p in v];assert all(p.z<0 for p in a)
        x=[.5+p.x/scale for p in a];y=[.5+p.y/scale for p in a];return [min(x),max(x),min(y),max(y)]
    rb=bounds(allroot+lower);fb=bounds(fp);assert rb[1]-rb[0]>=.20 and rb[3]-rb[2]>=.19 and fb[1]>0 and fb[0]<1 and fb[3]>0 and fb[2]<1
    return cam,old,dict(actual_root_extent_m=reach,actual_exposed_root_extent_m=exposed,actual_root_shoulder_above_grade_m=shoulder,actual_root_endpoint_highest_above_grade_m=tip,actual_root_ring_shared_with_bole=True,actual_former_hole_child6_parent5_geometry_bounds=fb,selected_geometry_normalized_bounds=rb,entire_root_upper_skin_in_matched_crop=all(0<=v<=1 for v in rb),exact_old_camera_matrix_max_abs_delta=delta,actual_old_reference_receipt_sha256=REF,actual_old_reference_ortho_scale_m=d.ortho_scale,actual_native_9_same_camera_outward_surface_rays=ray,actual_stock_ray_faces_and_indices_exact=True,art_acceptance_separate=True)
