"""Maple V9.1 exact native f366 root/cambium optical authority.
Same actual rejected V8.1 camera, original native tree/markers preserved.
Source gate only; actual renderer separately granted. No save or native launch.
"""
import sys,json,hashlib,collections,math
from pathlib import Path
import numpy as np
REF='f6fd11d203dda76a69f0cb9f8077076b5702bd66f30e76c325c67240dd957671'
TOPO='24349e9fe9ffc3b32c4c2fb39937f05589440741712edf01aa1f56be345b4cc1'
CAMERA_DIGEST='a0f9b23e54549094ff2e4d37cb007ca6a97d00b4ee182dc907d13a4833aacd09'
def H(x):return hashlib.sha256(x).hexdigest()
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pose_digest(A,o,prior):
    h=hashlib.sha256();tail=hashlib.sha256();k=list(o.data.shape_keys.key_blocks);assert len(k)==15
    for a,p in zip(k,prior['new_skin_pose_rows']):
        v=A['getpts'](a).astype('<f4');b=v.tobytes();assert a.name==p['name']and H(b)==p['sha256'];h.update(a.name.encode());h.update(b);tail.update(a.name.encode());tail.update(v[49412:51512].tobytes())
    assert h.hexdigest()==prior['new_skin_pose_sha256']=='8db609e424622cbc47dce1776b04515aac29522227f2640302ff66ef80535b68'
    assert tail.hexdigest()==prior['original_60_appended_pose_sha256']==A['V4_APPEND_POSE_SHA']
    return h.hexdigest(),tail.hexdigest()
def gate(bpy,A,V8,V9,oldproof,prior81,donor,prior):
    S=bpy.context.scene;assert prior['independent_reopen'] and prior['native_sha256']==sha(bpy.data.filepath)and prior['native_bytes']==Path(bpy.data.filepath).stat().st_size
    embedded=json.loads(bpy.data.texts[V9.TEXT].as_string());assert all(prior[k]==v for k,v in embedded.items())
    assert embedded['source_V81_sha256']=='022dd04b84542f162e585c230ed701800a3e3f1e890415ec563d4f8a83e35dce'
    w,leaf,t,root,L,K,V,P0,G=V8.plan(bpy,donor,A,oldproof);prev=A['unique'](bpy.data.objects,V8.NEW_NAME)
    assert prev.hide_render and prev.hide_viewport and w.hide_render and root.hide_render
    assert V8.topology(prev,P0)==prior81['new_skin_topology_sha256'] and V8.coords(A,prev)[0]==prior81['new_skin_pose_sha256'] and V8.attrs(prev.data)==prior81['new_stored_material_field_sha256']
    anc=json.loads(A['unique'](bpy.data.texts,'MAPLE • exact provenance').as_string())['original_authored_organ_order']
    P=V9.skin.build_plan(L,donor['stems'],anc,donor['stations'],V[-1],A['directions'](donor))
    assert set(P['welds'])==set(P0['welds']) and set(P['grafts'])==set(P0['grafts'])and len(P['welds'])==257 and len(P['grafts'])==30
    o=A['unique'](bpy.data.objects,V9.NEW);assert not o.hide_render and not o.hide_viewport
    assert o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and o.modifiers[0].node_group==w.modifiers[0].node_group
    assert V9.topology(o,P)==embedded['new_skin_topology_sha256']==TOPO
    z,tail=pose_digest(A,o,prior);assert V9.attrs(o.data)==embedded['new_skin_material_field_sha256']=='baa5db0c43049458ba2439dcd2af5e95afa66bb807e8ffdedc762c902cb64ccb'
    assert A['camera_digest'](S)==embedded['original_camera_marker_sha256']==CAMERA_DIGEST and A['keydigest'](leaf)==embedded['original_leaf_stations_and_pose_sha256'] and len(leaf.data.vertices)==3306 and len(leaf.data.shape_keys.key_blocks)==27
    gg=A['unique'](bpy.data.objects,V9.GRASS);og=A['unique'](bpy.data.objects,'Low restrained verge, no foreground grass occlusion')
    assert og.hide_render and og.hide_viewport and not gg.hide_render and not gg.hide_viewport
    gp=embedded['new_grass_actual_geometry']
    assert H(V9.points(og.data).astype('<f4').tobytes())==gp['exact_original_vertices_sha256'] and H(V9.points(gg.data).astype('<f4').tobytes())==gp['new_position_sha256'] and V9.grass.faces_hash(V9.faces(gg.data))==gp['new_face_index_sha256']
    assert gp['near_blades_reshaped']==573 and gp['far_original_triangles_unchanged']==10927
    assert P['root']['base']==embedded['new_root_shared_indices'] and P['root']['loops'][-1]==embedded['new_root_outer_ring'] and embedded['new_root_shared_ring']==4
    mat=o.data.materials[0];assert mat.name.startswith('Acer palmatum V9')and any(q.type=='TEX_VORONOI'for q in mat.node_tree.nodes)and any(q.type=='BUMP'for q in mat.node_tree.nodes) and t.data.materials[0].name==embedded['new_ground_material']
    driver=mat.node_tree.animation_data.drivers[0].driver;assert driver.is_simple_expression and driver.is_valid
    i=next(i for i,k in enumerate(K)if k.name=='Authored pose 366');z366=A['getpts'](o.data.shape_keys.key_blocks['Authored pose 366'])
    rings=V9.native_leader_measure(P,L,z366,V[i]);assert rings['actual_backfolded_longitudinal_edges']==0 and rings['actual_leader_join_count']==65 and rings['actual_all_leader_ring_spans']==685
    loft=[dict(child=j,**V9.audit.loft(z366,P['grafts'][j],V9.skin))for j in (6,14,15,23,26,171)];assert all(x['actual_interior_loft_inward_faces']==0 and x['actual_min_radial_normal_alignment']>.5 for x in loft)
    proof=dict(actual_axes=1040,actual_leaf_mounts=3306,actual_native_skin_topology_sha256=TOPO,actual_native_skin_pose_sha256=z,actual_native_skin_field_sha256=embedded['new_skin_material_field_sha256'],untouched_60_appended_pose_sha256=tail,all_65_original_leader_endon_welds=True,all_6_genuine_leader_side_grafts=True,actual_retained_visible_skin_vertices=len(o.data.vertices),actual_retained_visible_skin_faces=len(o.data.polygons),same_original_wood_leaf_cameras=True,actual_previous_V81_mesh_hidden_and_exact=True,actual_original_grass_hidden_and_exact=True,actual_reshaped_near_grass_blades=573,actual_preserved_far_grass_faces=10927,actual_stored_mature_leader_ring_measurement=rings,actual_stored_mature_redirect_loft_measurement=loft)
    return o,t,w,leaf,root,prev,gg,og,P,L,V[i],embedded,proof
def view(bpy,F,o,t,P,L,source366,V9,reference,frame=366):
    from mathutils import Vector
    assert frame==366 and sha(reference)==REF
    rows=[json.loads(q)for q in Path(reference).read_text().splitlines()];assert len(rows)==4 and rows[1]['kind']=='render_camera_pre'and rows[1]['exact_expected_camera']and rows[2]['source_frame']==366 and rows[2]['native_proof']['actual_pre_post_camera_equal'] and rows[-1]['complete']
    ref=rows[1]['camera_snapshot'];assert ref==rows[2]['native_proof']['actual_native_camera'] and ref['type']=='ORTHO' and abs(ref['ortho_scale']-1.7863975763320923)<1e-8
    S,dg=F.setframe(bpy,frame);e=o.evaluated_get(dg);mesh=e.to_mesh()
    try:
        assert len(mesh.vertices)==53373 and len(mesh.polygons)==49881
        pts=[e.matrix_world@q.co for q in mesh.vertices];root=P['root'];base=[pts[i]for i in root['base']];C=F.vmean(base);z=F.ground_z(t,C.x,C.y)
        allroot=[pts[i]for loop in root['loops']for i in loop];reach=max(math.hypot(p.x-C.x,p.y-C.y)for p in allroot)
        gmax=max(pts[i].z-F.ground_z(t,pts[i].x,pts[i].y)for i in root['loops'][-1]);assert gmax<.004
        lifted=[p for p in allroot if p.z-F.ground_z(t,p.x,p.y)>.006];assert lifted
        exposed=max(math.hypot(p.x-C.x,p.y-C.y)for p in lifted);shoulder=max(p.z-F.ground_z(t,p.x,p.y)for p in allroot)
        fork=P['grafts'][6];assert fork['parent']==5 and fork['required_leader_redirect']
        fp=[pts[i]for i in fork['boundary']+fork['child_ring']+sum(fork['loops'],[])]
        lower=[p for p in pts if z-.045<=p.z<=z+max(.10,reach*1.1)and math.hypot(p.x-C.x,p.y-C.y)<max(.075,reach*1.45)]
        assert lower and fp and reach>0.
        vv=np.asarray([tuple(q)for q in pts],dtype='f8')
        evaluated=V9.native_leader_measure(P,L,vv,source366)
        evaluated_fork=V9.audit.loft(vv,fork,V9.skin)
        # Record actual evaluated shape characteristics separately; no hiding
        # a real visual defect with a different crop or forced synthetic pose.
    finally:e.to_mesh_clear()
    cam,old=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale'])
    cam.data.lens=ref['lens'];cam.data.clip_start=ref['clip_start'];cam.data.clip_end=ref['clip_end'];cam.data.sensor_fit=ref['sensor_fit'];cam.data.shift_x=ref['shift_x'];cam.data.shift_y=ref['shift_y']
    bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(cam.data.ortho_scale-ref['ortho_scale'])<1e-6
    inv=cam.matrix_world.inverted();scale=cam.data.ortho_scale
    def bounds(v):
        q=[inv@p for p in v];assert all(p.z<0 for p in q)
        x=[.5+p.x/scale for p in q];y=[.5+p.y/scale for p in q]
        return [min(x),max(x),min(y),max(y)]
    rb=bounds(allroot+lower);fb=bounds(fp)
    assert rb[1]-rb[0]>=.20 and rb[3]-rb[2]>=.19
    assert fb[1]>0 and fb[0]<1 and fb[3]>0 and fb[2]<1
    return cam,old,dict(actual_root_extent_m=reach,actual_exposed_root_extent_m=exposed,actual_root_shoulder_above_grade_m=shoulder,actual_root_endpoint_highest_above_grade_m=gmax,actual_root_ring_shared_with_bole=True,actual_former_hole_child6_parent5_geometry_bounds=fb,selected_geometry_normalized_bounds=rb,entire_root_upper_skin_in_matched_crop=all(0<=v<=1 for v in rb),exact_old_camera_matrix_max_abs_delta=delta,actual_old_reference_receipt_sha256=REF,actual_old_reference_ortho_scale_m=ref['ortho_scale'],actual_evaluated_mature_leader_ring_geometry=evaluated,actual_evaluated_main_fork_loft_geometry=evaluated_fork,art_acceptance_separate=True)
def verify_unchanged(A,V8,V9,w,leaf,root,previous,gg,og,o,embedded,prior,prior81):
    return A['keydigest'](w)==prior81['old_wood_action_sha256'] and A['keydigest'](leaf)==embedded['original_leaf_stations_and_pose_sha256'] and A['keydigest'](root)==prior81['old_root_action_sha256'] and V8.coords(A,previous)[0]==prior81['new_skin_pose_sha256'] and pose_digest(A,o,prior)[0]==embedded['new_skin_pose_sha256'] and V9.attrs(o.data)==embedded['new_skin_material_field_sha256']and H(V9.points(gg.data).astype('<f4').tobytes())==embedded['new_grass_actual_geometry']['new_position_sha256']and H(V9.points(og.data).astype('<f4').tobytes())==embedded['new_grass_actual_geometry']['exact_original_vertices_sha256']
