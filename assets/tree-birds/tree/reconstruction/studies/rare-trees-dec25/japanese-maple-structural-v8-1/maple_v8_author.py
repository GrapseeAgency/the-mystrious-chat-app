"""Japanese Maple V8.1 structural author and strict independent native checker.
Corrects real f88 supporting-seat displacement by moving only new collar loops.
Only runs under separately granted stock native guard. No render or networking.
Inputs exact V7 clean, original 980-donor geometry and 60 authentic appended
fan axes; no rebuilt tree/camera/leaves/timing.
"""
import sys,hashlib,math,json,collections,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import maple_v8_skin as skin
MASTER='89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96'
V7_SOURCE='275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2'
V7_PROOF='34f240e0c6cbb13aeddb3949a17482ceeb707ad4d23000d947de58805c6a7d90'
POSE='cb6539c03d97f8a356736beba40f7e6ad01e7cdfd8931ed1e15a21847355623f'
TOPO='61ac4c7f6aaba59f3da9622e9b148b215b07f56d4b08b4661843d33538248126'
TERRAIN='49c43a3c17a0a20581534e1e06aceaba36c7ceaf13e23d56494e8e60970e9f33'
TERRAIN_F='cdc70619238d809ccaaeeb159b17eb0a00a19ec033cf1e1cf02882597cdeabb3'
APPEND_F='986f115613730a71f314146966bb6a064e31216266115162320db02be7f76489'
NEW_NAME='Maple V8.1 · integrated living wood and root plate'
TEXT='MAPLE · Structural V8.1 proof'
def H(x):return hashlib.sha256(x).hexdigest()
def filehash(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def api(p,receipt):
    assert filehash(p)==V7_SOURCE and filehash(receipt)==V7_PROOF
    return runpy.run_path(str(p),run_name='maple_v7_verified_api'),json.loads(Path(receipt).read_bytes())
def plan(bpy,d,api,authority):
    w,leaf,L=api['authority'](bpy,d);t=api['unique'](bpy.data.objects,'Rolling shaded loam')
    root=api['unique'](bpy.data.objects,'Revised planted radial roots')
    old=api['unique'](bpy.data.objects,'Root collar · source compass')
    assert old.hide_render and old.hide_viewport and t.matrix_world.is_identity
    pp,tail=api['native_pose_hashes'](w);assert pp==POSE and tail==api['V4_APPEND_POSE_SHA']
    assert api['keydigest'](w)==authority['revised_wood_sha256'] and api['keydigest'](leaf)==authority['leaves_sha256'] and api['keydigest'](root)==authority['new_root_sha256']
    assert api['camera_digest'](bpy.context.scene)==authority['cameras_sha256']
    T=np.empty(len(t.data.vertices)*3,dtype='f4');t.data.vertices.foreach_get('co',T);T=T.reshape(-1,3)
    F=[tuple(f.vertices)for f in t.data.polygons]
    assert H(T.astype('<f4').tobytes())==TERRAIN and H(np.asarray(F,dtype='<u4').tobytes())==TERRAIN_F
    G=skin.grade_function(T.astype('f8'),F);K=list(w.data.shape_keys.key_blocks);V=[api['getpts'](k)for k in K]
    provenance=json.loads(api['unique'](bpy.data.texts,'MAPLE • exact provenance').as_string());A=d['stems'];D=api['directions'](d)
    P=skin.build_plan(L,A,provenance['original_authored_organ_order'],d['stations'],V[-1],D)
    assert H(json.dumps(P['faces'],separators=(',',':')).encode())==TOPO and P['vertex_count']==52893 and len(P['faces'])==49510 and P['edge_count']==98893
    assert P['no_surface_boundary_edges'] and P['original_appended_face_rows_sha256']==APPEND_F
    assert sum(q['required_leader']for q in P['welds'].values())==65 and [i for i,q in P['grafts'].items()if q['required_leader_redirect']]==[6,14,15,23,26,171]
    assert len(P['welds'])==257 and len(P['grafts'])==30
    return w,leaf,t,root,L,K,V,P,G
def attrs(m):
    h=hashlib.sha256()
    for n,k in [('Maple V8 rest position','FLOAT_VECTOR'),('Maple V8 original birth','FLOAT'),('Maple V8 adult local radius','FLOAT')]:
        a=m.attributes[n];assert a.domain=='POINT'and a.data_type==k and len(a.data)==len(m.vertices)
        q=np.empty(len(a.data)*(3 if k=='FLOAT_VECTOR'else 1),dtype='f4');a.data.foreach_get('vector'if k=='FLOAT_VECTOR'else 'value',q)
        assert np.isfinite(q).all();h.update(n.encode());h.update(q.astype('<f4').tobytes())
    return h.hexdigest()
def coords(api,o):
    h=hashlib.sha256();tail=hashlib.sha256();rows=[]
    for k in o.data.shape_keys.key_blocks:
        a=api['getpts'](k).astype('<f4');z=a.tobytes();h.update(k.name.encode());h.update(z);tail.update(k.name.encode());tail.update(a[49412:51512].tobytes());rows.append(dict(name=k.name,sha256=H(z)))
    return h.hexdigest(),tail.hexdigest(),rows
def topology(o,P):
    f=[tuple(p.vertices)for p in o.data.polygons];assert len(o.data.vertices)==P['vertex_count'] and f==P['faces']
    h=H(json.dumps(f,separators=(',',':')).encode());assert h==TOPO
    e=collections.Counter(tuple(sorted((a,b)))for p in f for a,b in zip(p,p[1:]+p[:1]));di=collections.Counter((a,b)for p in f for a,b in zip(p,p[1:]+p[:1]))
    assert len(e)==98893 and all(k==2 for k in e.values())and all(di[(a,b)]==di[(b,a)]==1 for a,b in e)
    return h
def seat_check(P,L,old,new,frame):
    # Native float32 stored seat witnesses, all prior graft first support
    # stations; do not hide a real translation behind a looser tolerance.
    mx=0.;specific=[]
    for i,gg in P['grafts'].items():
        n=L[i][1];j=gg['first_original_child_attachment']*(n-1);u=min(n-1,int(j));v=min(n-1,u+1);r=j-u
        c=skin.centers(L,old,i);e=skin.centers(L,new,i)
        delta=float(np.linalg.norm((e[u]-c[u])*(1-r)+(e[v]-c[v])*r));mx=max(mx,delta)
        if frame==88 and i in (88,195):
            off,n,s=L[i];assert gg['parent']==18 and abs(j-2.58)<1e-9
            start=off+2*s;end=off+4*s
            assert old[start:end].astype('<f4').tobytes()==new[start:end].astype('<f4').tobytes(),i
            assert delta==0.;specific.append(dict(frame=88,child=i,existing_parent=18,source_interpolated_ring=j,exact_original_two_support_rings=True,actual_seat_delta_m=delta))
    assert mx<1e-7,(frame,mx)
    if frame==88:assert {q['child']for q in specific}=={88,195}
    return mx,specific
def author(bpy,d,api,authority,out,receipt):
    import maple_v8_material as material
    assert filehash(bpy.data.filepath)==MASTER and not out.exists() and not receipt.exists()
    w,leaf,t,root,L,K,V,P,G=plan(bpy,d,api,authority);A=d['stems'];S=bpy.context.scene
    assert not w.hide_render and not root.hide_render
    Q=[];obs=[];f88=[]
    for k,a in zip(K,V):
        f=1 if k.name=='Basis'else int(k.name.split()[-1]);z,q=skin.pose(P,L,A,a,V[-1],f,G)
        # Existing active first support station must not move even where the
        # lower collar geometry fills during its emergence.
        seat=0.
        for i,gg in P['grafts'].items():
            j=gg['first_original_child_attachment']*(L[i][1]-1);n=L[i][1];u=min(n-1,int(j));v=min(n-1,u+1);r=j-u
            c=skin.centers(L,a,i);e=skin.centers(L,z,i);active=skin.chord(c)/max(1e-12,gg['adult_child_chord'])
            if active>.01:seat=max(seat,float(np.linalg.norm((e[u]-c[u])*(1-r)+(e[v]-c[v])*r)))
        assert seat<1e-5,(f,seat)
        cast=z.astype('f4').astype('f8');actual,special=seat_check(P,L,a,cast,f);f88+=special
        obs.append(dict(actual_all_stored_support_delta_m=actual,source_frame=f,stored_pose_name=k.name,actual_root_tip_above_grade_bound_m=q['actual_root_plate_tip_highest_above_grade_m'],actual_root_shoulder_above_grade_m=q['actual_root_plate_highest_visible_shoulder_m'],max_active_first_support_delta_m=seat,smoothed_neighborhoods=q['smoothed_ring_weld_neighbourhoods']))
        Q.append(z.astype('f4'))
    m=bpy.data.meshes.new(NEW_NAME);m.from_pydata(Q[0].tolist(),[],P['faces']);m.update()
    o=bpy.data.objects.new(NEW_NAME,m);w.users_collection[0].objects.link(o)
    assert o.matrix_world.is_identity and len(m.vertices)==52893
    # Preserve exact native key names, ordered life poses, settings, and action.
    for i,(k,a)in enumerate(zip(K,Q)):
        new=o.shape_key_add(name=k.name,from_mix=False);new.data.foreach_set('co',a.reshape(-1))
        new.interpolation=k.interpolation;new.slider_min=k.slider_min;new.slider_max=k.slider_max;new.mute=k.mute;new.vertex_group=k.vertex_group
    keys=o.data.shape_keys;old=w.data.shape_keys;keys.use_relative=old.use_relative
    for k in K[1:]:keys.key_blocks[k.name].relative_key=keys.key_blocks[k.relative_key.name]
    keys.animation_data_create();keys.animation_data.action=old.animation_data.action
    wm=w.modifiers[0];nm=o.modifiers.new(wm.name,'NODES');nm.node_group=wm.node_group
    for k in wm.keys():nm[k]=wm[k]
    assert nm.node_group==wm.node_group and o.data.shape_keys.animation_data.action==old.animation_data.action
    material.attach_fields(m,P,L,A,V[-1],Q[-1].astype('f8'),skin,V,[k.name for k in K]);m.materials.append(material.bark())
    for f in m.polygons:f.use_smooth=len(f.vertices)<=4
    previous_ground=t.data.materials[0];assert len(t.data.materials)==1;previous_ground.use_fake_user=True
    t.data.materials[0]=material.loam()
    # Retain both exact former authoring objects, hidden only in this separate
    # V8 scene; original V7 and all its native proof remain external and exact.
    w.hide_render=True;w.hide_viewport=True;root.hide_render=True;root.hide_viewport=True
    assert api['keydigest'](w)==authority['revised_wood_sha256'] and api['keydigest'](root)==authority['new_root_sha256'] and api['keydigest'](leaf)==authority['leaves_sha256'] and api['camera_digest'](S)==authority['cameras_sha256']
    whole,tail,rows=coords(api,o);assert tail==api['V4_APPEND_POSE_SHA']
    z=dict(scope='V8.1 true shared cambial skin; actual f88 supporting rings preserved, native candidate only.',original_f88_failed_support_rings_corrected=f88,source_V7_sha256=MASTER,source_V7_native_proof_sha256=V7_PROOF,original_1040_axis_ancestry_sha256=api['FULL_ORDER_SHA'],old_wood_pose_sha256=POSE,old_wood_action_sha256=authority['revised_wood_sha256'],old_root_action_sha256=authority['new_root_sha256'],original_leaf_stations_and_pose_sha256=authority['leaves_sha256'],original_camera_marker_sha256=authority['cameras_sha256'],original_60_appended_pose_sha256=tail,original_60_appended_face_rows_sha256=APPEND_F,unchanged_original_terrain_positions_sha256=TERRAIN,unchanged_original_terrain_faces_sha256=TERRAIN_F,new_skin_topology_sha256=topology(o,P),new_skin_pose_sha256=whole,new_skin_pose_rows=rows,new_stored_material_field_sha256=attrs(m),new_vertices=len(m.vertices),new_faces=len(m.polygons),all_65_original_leader_welds=True,all_6_original_redirect_grafts=True,actual_welds=len(P['welds']),actual_side_grafts=len(P['grafts']),same_native_wind_node=nm.node_group.name,original_root_plate_old_hidden=root.name,new_root_shared_bottom_rim=P['root']['base'],new_root_final_ring=P['root']['loops'][-1],root_source_directions=P['root']['directions'],root_age_pose_observations=obs,old_ground_material_retained=previous_ground.name,new_ground_material=t.data.materials[0].name)
    assert bpy.data.texts.get(TEXT)is None;bpy.data.texts.new(TEXT).write(json.dumps(z,sort_keys=True))
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'}
    z.update(native_sha256=filehash(out),native_bytes=out.stat().st_size)
    with receipt.open('x')as q:json.dump(z,q,sort_keys=True,indent=2);q.write('\n')
def verify(bpy,d,api,authority,receipt):
    from mathutils import Vector
    w,leaf,t,root,L,K,V,P,G=plan(bpy,d,api,authority);S=bpy.context.scene;o=api['unique'](bpy.data.objects,NEW_NAME)
    q=json.loads(bpy.data.texts[TEXT].as_string());assert q['source_V7_sha256']==MASTER and q['original_1040_axis_ancestry_sha256']==api['FULL_ORDER_SHA'] and q['source_V7_native_proof_sha256']==V7_PROOF
    assert w.hide_render and w.hide_viewport and root.hide_render and root.hide_viewport and not o.hide_render and not o.hide_viewport
    assert o.matrix_world.is_identity and o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and o.modifiers[0].node_group==w.modifiers[0].node_group
    assert len(o.modifiers)==1 and sorted(o.modifiers[0].keys())==sorted(w.modifiers[0].keys())
    for k in w.modifiers[0].keys():
        a0,b0=w.modifiers[0][k],o.modifiers[0][k]
        if hasattr(a0,'to_list'):assert a0.to_list()==b0.to_list()
        else:assert a0==b0
    assert topology(o,P)==q['new_skin_topology_sha256'] and attrs(o.data)==q['new_stored_material_field_sha256']
    whole,tail,rows=coords(api,o);assert whole==q['new_skin_pose_sha256']and tail==q['original_60_appended_pose_sha256']==api['V4_APPEND_POSE_SHA'] and rows==q['new_skin_pose_rows']
    assert q['original_60_appended_face_rows_sha256']==APPEND_F and q['new_root_shared_bottom_rim']==P['root']['base'] and q['new_root_final_ring']==P['root']['loops'][-1]
    assert t.data.materials[0].name==q['new_ground_material'] and bpy.data.materials[q['old_ground_material_retained']].use_fake_user
    assert len(o.data.materials)==1 and o.data.materials[0].name.startswith('Acer palmatum V8')
    mt=o.data.materials[0];assert len(mt.node_tree.animation_data.drivers)==1
    driver=mt.node_tree.animation_data.drivers[0].driver;assert driver.expression=='min(1,max(0,(frame-1)/347))'and driver.is_simple_expression
    # Independently reconstruct four true stored growth poses directly from
    # immutable old native source, never trust only embedded output receipt.
    matched=[]
    for f in (40,88,112,280,366):
        i=next(i for i,k in enumerate(K)if k.name.endswith('%03d'%f));want,obs=skin.pose(P,L,d['stems'],V[i],V[-1],f,G)
        live=api['getpts'](o.data.shape_keys.key_blocks[K[i].name]);err=float(np.max(np.abs(live-want)))
        assert err<2e-7,(f,err);matched.append(dict(frame=f,max_actual_skin_reconstruction_error_m=err))
    all_seats=[];all_special=[]
    for i,k in enumerate(K):
        f=1 if k.name=='Basis'else int(k.name.split()[-1]);actual,special=seat_check(P,L,V[i],api['getpts'](o.data.shape_keys.key_blocks[k.name]),f);all_special+=special
        all_seats.append(dict(frame=f,actual_all_stored_support_delta_m=actual))
    assert all_special==q['original_f88_failed_support_rings_corrected'] and len(all_seats)==15
    original=S.frame_current;observ=[]
    for f in (40,112,280,366,484,624,720):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();ow=o.evaluated_get(dg);mesh=ow.to_mesh()
        try:
            assert len(mesh.vertices)==len(o.data.vertices) and len(mesh.polygons)==len(o.data.polygons)
            assert all(math.isfinite(float(x))for v in mesh.vertices for x in v.co)
            tips=[]
            for i in q['new_root_final_ring']:
                z=mesh.vertices[i].co;hit,p,n,face=t.ray_cast(Vector((z.x,z.y,4.)),Vector((0.,0.,-1.)),distance=12.)
                assert hit;tips.append(float(z.z-p.z))
            assert max(tips)<.004 and driver.is_valid,(f,max(tips))
            observ.append(dict(frame=f,actual_max_outer_plate_tip_above_soil_m=max(tips),valid_simple_bark_age_driver=True))
        finally:ow.to_mesh_clear()
    S.frame_set(original)
    assert api['camera_digest'](S)==authority['cameras_sha256'] and api['keydigest'](leaf)==authority['leaves_sha256']
    result=dict(q,independent_reopen=True,actual_independently_reconstructed_pose_witnesses=matched,actual_root_growth_and_season_readback=observ,actual_all_15_stored_support_station_witnesses=all_seats,native_sha256=filehash(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    assert not receipt.exists()
    with receipt.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,donor,v7,v7proof,*paths=sys.argv[sys.argv.index('--')+1:];api0,authority=api(Path(v7),Path(v7proof));d=api0['donor'](donor)
    if mode=='author':
        assert len(paths)==2;author(bpy,d,api0,authority,*map(Path,paths))
    elif mode=='verify':
        assert len(paths)==1;verify(bpy,d,api0,authority,Path(paths[0]))
    else:raise ValueError(mode)
