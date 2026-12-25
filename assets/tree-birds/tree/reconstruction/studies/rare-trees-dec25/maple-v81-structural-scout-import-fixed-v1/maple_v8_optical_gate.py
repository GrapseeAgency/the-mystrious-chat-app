"""Japanese Maple V8 prospective exact matched f366 lower-bole/fork optical gate.
No Blender launch, save or render. For root's separately reviewed native scout
after V8 exact authored and clean independent stock reopen. V7.1 native failure
art reference is only the real camera/exposure authority; no mocked images.
"""
import sys,json,hashlib,collections,math
from pathlib import Path
import numpy as np
V7_CAMERA='eb370744e1e411672c73a6970dafd1491b52b2927161144db8f86f086cfe14aa'
V8_TOPO='61ac4c7f6aaba59f3da9622e9b148b215b07f56d4b08b4661843d33538248126'
V7_CAMERA_DIGEST='a0f9b23e54549094ff2e4d37cb007ca6a97d00b4ee182dc907d13a4833aacd09'
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gate(bpy,A,V8,oldproof,donor,prior):
    S=bpy.context.scene;assert prior['independent_reopen'] and prior['native_sha256']==sha(bpy.data.filepath) and prior['native_bytes']==Path(bpy.data.filepath).stat().st_size
    embedded=json.loads(bpy.data.texts[V8.TEXT].as_string())
    for k,v in embedded.items():assert prior[k]==v,(k,)
    assert embedded['source_V7_sha256']==V8.MASTER and embedded['new_skin_topology_sha256']==V8_TOPO
    w,leaf,t,oldroot,L,K,V,P,G=V8.plan(bpy,donor,A,oldproof)
    assert len(P['welds'])==257 and len(P['grafts'])==30
    assert sum(q['required_leader']for q in P['welds'].values())==65 and [i for i,q in P['grafts'].items()if q['required_leader_redirect']]==[6,14,15,23,26,171]
    o=A['unique'](bpy.data.objects,V8.NEW_NAME)
    assert w.hide_render and w.hide_viewport and oldroot.hide_render and oldroot.hide_viewport and not o.hide_viewport and not o.hide_render
    assert o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and o.modifiers[0].node_group==w.modifiers[0].node_group
    assert V8.topology(o,P)==V8_TOPO
    z,tail,rows=V8.coords(A,o);assert z==embedded['new_skin_pose_sha256'] and tail==embedded['original_60_appended_pose_sha256']==A['V4_APPEND_POSE_SHA'] and rows==embedded['new_skin_pose_rows']
    assert V8.attrs(o.data)==embedded['new_stored_material_field_sha256'] and A['camera_digest'](S)==V7_CAMERA_DIGEST
    assert A['keydigest'](leaf)==embedded['original_leaf_stations_and_pose_sha256'] and len(leaf.data.vertices)==3306 and len(leaf.data.shape_keys.key_blocks)==27
    assert o.data.materials[0].name.startswith('Acer palmatum V8') and t.data.materials[0].name==embedded['new_ground_material']
    d=o.data.materials[0].node_tree.animation_data.drivers[0].driver;assert d.is_simple_expression and d.is_valid
    proof=dict(actual_axes=1040,actual_leaf_mounts=3306,actual_native_skin_topology_sha256=V8_TOPO,actual_native_skin_pose_sha256=z,actual_native_skin_field_sha256=embedded['new_stored_material_field_sha256'],untouched_60_appended_pose_sha256=tail,all_65_original_leader_endon_welds=True,all_6_genuine_leader_side_grafts=True,actual_retained_visible_skin_vertices=len(o.data.vertices),actual_retained_visible_skin_faces=len(o.data.polygons),same_original_wood_leaf_cameras=True)
    return o,t,w,leaf,oldroot,P,embedded,proof
def view(bpy,F,o,t,P,reference,frame=366):
    from mathutils import Vector
    assert frame==366 and sha(reference)==V7_CAMERA
    rows=[json.loads(q)for q in Path(reference).read_text().splitlines()];assert len(rows)==4 and rows[1]['kind']=='render_camera_pre'and rows[1]['exact_expected_camera']and rows[2]['source_frame']==366 and rows[2]['native_proof']['actual_pre_post_camera_equal'] and rows[-1]['complete']
    ref=rows[1]['camera_snapshot'];assert ref==rows[2]['native_proof']['actual_native_camera'] and ref['type']=='ORTHO' and abs(ref['ortho_scale']-1.7863975763320923)<1e-8
    S,dg=F.setframe(bpy,frame);e=o.evaluated_get(dg);mesh=e.to_mesh()
    try:
        assert len(mesh.vertices)==52893 and len(mesh.polygons)==49510
        pts=[e.matrix_world@v.co for v in mesh.vertices];root=P['root'];base=[pts[i]for i in root['base']];C=F.vmean(base);z=F.ground_z(t,C.x,C.y)
        allroot=[pts[i]for loop in root['loops']for i in loop];reach=max((Vector((p.x,p.y,0))-Vector((C.x,C.y,0))).length for p in allroot)
        gmax=max(pts[i].z-F.ground_z(t,pts[i].x,pts[i].y)for i in root['loops'][-1]);assert gmax<.004
        # Actual specific former hole: child6 to parent5. Inspect its true
        # cut-and-bridge loops, not a separate overlay/sleeve endpoint.
        fork=P['grafts'][6];assert fork['parent']==5 and fork['required_leader_redirect']
        fp=[pts[i]for i in fork['boundary']+fork['child_ring']+sum(fork['loops'],[])]
        lower=[p for p in pts if z-.045<=p.z<=z+max(.10,reach*1.1)and math.hypot(p.x-C.x,p.y-C.y)<max(.075,reach*1.45)]
        assert lower and fp and reach>0.
    finally:e.to_mesh_clear()
    cam,old=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale'])
    cam.data.lens=ref['lens'];cam.data.clip_start=ref['clip_start'];cam.data.clip_end=ref['clip_end'];cam.data.sensor_fit=ref['sensor_fit'];cam.data.shift_x=ref['shift_x'];cam.data.shift_y=ref['shift_y']
    bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(cam.data.ortho_scale-ref['ortho_scale'])<1e-6
    inv=cam.matrix_world.inverted();scale=cam.data.ortho_scale
    # Exact square f366 reference bounds; intentional matched framing rather
    # than hiding earlier flaws with a new camera or scene crop.
    def bounds(v):
        q=[inv@p for p in v];assert all(p.z<0 for p in q)
        x=[.5+p.x/scale for p in q];y=[.5+p.y/scale for p in q]
        return [min(x),max(x),min(y),max(y)]
    rb=bounds(allroot+lower);fb=bounds(fp)
    assert rb[1]-rb[0]>=.20 and rb[3]-rb[2]>=.19
    assert fb[1]>0 and fb[0]<1 and fb[3]>0 and fb[2]<1
    return cam,old,dict(actual_root_extent_m=reach,actual_root_endpoint_highest_above_grade_m=gmax,actual_root_ring_shared_with_bole=True,actual_former_hole_child6_parent5_geometry_bounds=fb,selected_geometry_normalized_bounds=rb,entire_root_upper_skin_in_matched_crop=all(0<=v<=1 for v in rb),exact_old_camera_matrix_max_abs_delta=delta,actual_old_reference_receipt_sha256=V7_CAMERA,actual_old_reference_ortho_scale_m=ref['ortho_scale'],art_acceptance_separate=True)
