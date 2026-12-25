"""Japanese Maple V10 additive native anatomy from exact saved V9.1.
Root assigned Blender only. Same original 1040 axes, authored poses, leaf keys,
support seats, camera/timeline and wind node. No render. Source cache exact;
independent native stock reconstructs and checks actual geometry/visible rays.
"""
import sys,json,hashlib,math,collections,importlib.util
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import maple_v10_geometry as G,maple_v10_material as Material
NEW='Maple V10 · living cambial fork and rooted contours'
GRASS='Maple V10 · curved local understory and true soil seats'
TEXT='MAPLE · Structural V10 native proof'
MASTER='0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823'
PRIOR='8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0'
PURE='be431989b817a8472718fe4a2ce1fe4d84d846044f7bbe0623b5a2030e27e2e9'
RAY='048f89a24babf0e370bd12716f4e3f76e4df37243a4bed833cd51b96b77ae793'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def state(bpy,base,expected,cache,new):
    V8=load('maple_v81_author',base/'japanese-maple-structural-v8-1/maple_v8_author.py')
    api,V7proof=V8.api(base/'japanese-maple-structural-v7/author_structural_maple.py',base/'japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json')
    d=api['donor'](base/'japanese-maple/maple-native-author-input.json')
    V9=load('maple_v91_author',base/'japanese-maple-structural-v9/maple_v9_author_cached.py')
    p81=base/'japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json';assert disk(p81)==V9.audit.OLD_PROOF;prior81=json.loads(p81.read_bytes())
    v9pure=base/'japanese-maple-structural-v9/forensic-source-expected.json';priorold=base/'japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json'
    assert disk(priorold)==PRIOR
    prior=json.loads(priorold.read_bytes());assert prior['native_sha256']==MASTER and prior['independent_reopen']
    w,leaf,t,root,L,K,V,P,grade,old81,oldgrass,Vg,Fg,source,tone,gproof=V9.authority(bpy,d,V8,api,V7proof,prior81,json.loads(v9pure.read_bytes()))
    o=api['unique'](bpy.data.objects,V9.NEW);gg=api['unique'](bpy.data.objects,V9.GRASS)
    oldtext=json.loads(bpy.data.texts[V9.TEXT].as_string());assert all(prior[k]==v for k,v in oldtext.items())
    assert o.hide_render==o.hide_viewport==new and gg.hide_render==gg.hide_viewport==new and old81.hide_render and old81.hide_viewport and oldgrass.hide_render and oldgrass.hide_viewport
    assert o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and o.modifiers[0].node_group==w.modifiers[0].node_group
    assert V9.topology(o,P)==prior['new_skin_topology_sha256'] and V9.attrs(o.data)==prior['new_skin_material_field_sha256']
    oldkeys=list(o.data.shape_keys.key_blocks);oldposes=[];h=hashlib.sha256()
    assert len(oldkeys)==15
    for k,row in zip(oldkeys,prior['new_skin_pose_rows']):
        a=api['getpts'](k).astype('<f4');assert k.name==row['name'] and H(a.tobytes())==row['sha256'];h.update(k.name.encode());h.update(a.tobytes());oldposes.append(a)
    assert h.hexdigest()==prior['new_skin_pose_sha256']==expected['source_V91_original_15_pose_sha256']
    og=V9.points(gg.data).astype('<f4');gf=V9.faces(gg.data)
    assert H(og.tobytes())==prior['new_grass_actual_geometry']['new_position_sha256'] and V9.grass.faces_hash(gf)==prior['new_grass_actual_geometry']['new_face_index_sha256']
    assert og.tobytes()==Vg.tobytes() and gf==Fg and len(gg.data.materials)==len(oldgrass.data.materials)+3
    for a,i,j in zip(gg.data.polygons,source,tone):assert a.material_index==(oldgrass.data.polygons[i].material_index if j<0 else len(oldgrass.data.materials)+j)
    P2=G.topology(P,L,V9.skin);assert H(json.dumps(P2['faces'],separators=(',',':')).encode())==expected['actual_new_topology_sha256']=='abc62e0c549cfe8a27f09235f11a1a216919ff86120021f29cf1f9c039eb5968'
    assert P2['vertex_count']==53395 and P2['edge_count']==99685 and len(P2['faces'])==49915 and P2['no_surface_boundary_edges']
    blobs={}
    for row in expected['local_exact_source_cache']:
        path=cache/row['name'];assert path.is_file()and not path.is_symlink()and path.stat().st_size==row['bytes']and disk(path)==row['sha256'];blobs[row['name']]=path.read_bytes()
    assert set(blobs)=={'wood-poses.f32','grass-points.f32','wood-faces.json'}and json.loads(blobs['wood-faces.json'])==[list(f)for f in P2['faces']]
    Q=np.frombuffer(blobs['wood-poses.f32'],'<f4').reshape(15,53395,3);Qg=np.frombuffer(blobs['grass-points.f32'],'<f4').reshape(41949,3)
    assert len(expected['actual_pose_rows'])==15
    # Independently recompute the pure design from actual saved predecessor
    # keys. Installed bytes must match exact source cache, not native numerics.
    numerics=[]
    for k,old,want,row in zip(oldkeys,oldposes,Q,expected['actual_pose_rows']):
        assert k.name==row['shape_key']and H(old.tobytes())==row['actual_V91_original_f32_sha256']and H(want.tobytes())==row['actual_V10_new_f32_sha256']
        calc,_=G.pose(P2,L,old.astype('f8'),row['frame'],grade,V9.skin)
        err=float(np.max(np.abs(calc.astype('f8')-want.astype('f8'))));m=int(np.sum(calc.view('<u4')!=want.view('<u4')));assert err<2e-7
        assert want[:51512].tobytes()==old[:51512].tobytes() and want[49412:51512].tobytes()==old[49412:51512].tobytes()
        for g in P['grafts'].values():
            for loop in g['loops']:assert want[loop].tobytes()==old[loop].tobytes()
        numerics.append(dict(shape_key=k.name,actual_native_reconstructed_sha256=H(calc.tobytes()),exact_cache_sha256=H(want.tobytes()),actual_mismatched_components=m,actual_max_abs_difference_m=err))
    cg,_=G.grass(og,gf,grade,V9.grass);err=float(np.max(np.abs(cg.astype('f8')-Qg.astype('f8'))));assert err<2e-7 and Qg[:34500].tobytes()==og[:34500].tobytes()
    gd=dict(actual_native_reconstructed_sha256=H(cg.tobytes()),exact_cache_sha256=H(Qg.tobytes()),actual_mismatched_components=int(np.sum(cg.view('<u4')!=Qg.view('<u4'))),actual_max_abs_difference_m=err)
    assert api['keydigest'](leaf)==expected['source_exact_leaf_stations_and_poses_sha256']and api['camera_digest'](bpy.context.scene)==expected['source_exact_original_camera_marker_sha256']
    return dict(api=api,V8=V8,V9=V9,d=d,V=V,w=w,leaf=leaf,t=t,root=root,L=L,K=K,P=P,P2=P2,grade=grade,prior=prior,prior81=prior81,old=o,oldkeys=oldkeys,oldposes=oldposes,oldgrass=gg,gf=gf,Q=Q,Qg=Qg,numerics=numerics,grassnumeric=gd)
def verify_native(bpy,s,expected,o,gg):
    A=s['api'];V8=s['V8'];V9=s['V9'];P=s['P'];P2=s['P2'];L=s['L'];old=s['old'];og=s['oldgrass']
    assert o.matrix_world.is_identity and gg.matrix_world.is_identity and not o.hide_render and not o.hide_viewport and not gg.hide_render and not gg.hide_viewport
    assert old.hide_render and old.hide_viewport and og.hide_render and og.hide_viewport
    f=V9.faces(o.data);assert f==P2['faces'] and len(o.data.vertices)==53395
    e=collections.Counter(tuple(sorted((a,b)))for p in f for a,b in zip(p,p[1:]+p[:1]));d=collections.Counter((a,b)for p in f for a,b in zip(p,p[1:]+p[:1]))
    assert len(e)==99685 and len(o.data.edges)==99685 and all(k==2 for k in e.values())and all(d[(a,b)]==d[(b,a)]==1 for a,b in e)
    th=H(json.dumps(f,separators=(',',':')).encode());assert th==expected['actual_new_topology_sha256']
    assert o.data.shape_keys.animation_data.action==old.data.shape_keys.animation_data.action and o.data.shape_keys.use_relative==old.data.shape_keys.use_relative
    assert o.modifiers[0].node_group==old.modifiers[0].node_group and len(o.modifiers)==len(old.modifiers)==1
    for k in old.modifiers[0].keys():
        a,b=old.modifiers[0][k],o.modifiers[0][k]
        if hasattr(a,'to_list'):assert a.to_list()==b.to_list()
        else:assert a==b
    assert len(o.data.shape_keys.key_blocks)==15
    combined=hashlib.sha256();tail=hashlib.sha256();rows=[];f88=[]
    for k,j,cache,source,row in zip(o.data.shape_keys.key_blocks,s['oldkeys'],s['Q'],s['V'],expected['actual_pose_rows']):
        assert k.name==j.name and k.interpolation==j.interpolation and k.slider_min==j.slider_min and k.slider_max==j.slider_max and k.mute==j.mute and k.vertex_group==j.vertex_group and k.relative_key.name==j.relative_key.name
        a=A['getpts'](k).astype('<f4');b=a.tobytes();assert b==cache.tobytes() and H(b)==row['actual_V10_new_f32_sha256']
        combined.update(k.name.encode());combined.update(b);tail.update(k.name.encode());tail.update(a[49412:51512].tobytes())
        gap,special=V8.seat_check(P,L,source,a.astype('f8'),row['frame']);assert gap<1e-7;f88+=special
        measures=V9.native_leader_measure(P,L,a.astype('f8'),source);assert measures['actual_backfolded_longitudinal_edges']==0
        if row['frame']==366:assert measures['actual_leader_join_count']==65 and measures['actual_all_leader_ring_spans']==685
        rows.append(dict(shape_key=k.name,exact_pose_sha256=H(b),actual_existing_source_seat_error_m=gap,actual_leader_ring_geometry=measures))
    assert combined.hexdigest()==expected['actual_new_15_shape_poses_sha256']and tail.hexdigest()==expected['source_exact_60_appended_poses_sha256']and {x['child']for x in f88}=={88,195}
    field={}
    for n,typ in [('Maple V9 original birth','FLOAT'),('Maple V9 adult local radius','FLOAT'),('Maple V9 rest position','FLOAT_VECTOR'),('Maple V9 rest height above actual grade','FLOAT')]:
        x=o.data.attributes[n];q=old.data.attributes[n];a=np.empty(len(x.data)*(3 if typ=='FLOAT_VECTOR'else 1),dtype='f4');b=np.empty(len(q.data)*(3 if typ=='FLOAT_VECTOR'else 1),dtype='f4')
        x.data.foreach_get('vector'if typ=='FLOAT_VECTOR'else'value',a);q.data.foreach_get('vector'if typ=='FLOAT_VECTOR'else'value',b);assert np.isfinite(a).all()
        if n in ('Maple V9 original birth','Maple V9 adult local radius'):assert a[:53373].tobytes()==b.tobytes()
        if n=='Maple V9 rest position':assert a.tobytes()==s['Q'][-1].astype('<f4').tobytes()
        field[n]=H(a.astype('<f4').tobytes())
    assert V9.points(gg.data).astype('<f4').tobytes()==s['Qg'].tobytes()and V9.faces(gg.data)==s['gf']
    assert V9.grass.faces_hash(V9.faces(gg.data))==expected['actual_grass_patch']['actual_unchanged_face_index_sha256']
    assert [q.material_index for q in gg.data.polygons]==[q.material_index for q in og.data.polygons]
    assert len(gg.data.materials)==len(og.data.materials) and all(gg.data.materials[i]==m for i,m in enumerate(og.data.materials)if i<len(og.data.materials)-3)
    assert all(x.name.startswith('Acer palmatum V10')for x in list(gg.data.materials)[-3:])
    mt=o.data.materials[0];assert mt.name.startswith('Acer palmatum V10')and len(mt.node_tree.animation_data.drivers)==1
    dr=mt.node_tree.animation_data.drivers[0].driver;assert dr.is_simple_expression and dr.is_valid and dr.expression=='min(1,max(0,(frame-1)/347))'
    assert any(q.type=='BUMP'for q in mt.node_tree.nodes)and any(q.type=='TEX_VORONOI'for q in mt.node_tree.nodes)
    return dict(actual_new_topology_sha256=th,actual_new_pose_sha256=combined.hexdigest(),actual_15_shape_rows=rows,actual_unchanged_60_appended_sha256=tail.hexdigest(),actual_exact_former_f88_support_rows=f88,actual_new_material_fields_sha256=field,actual_new_grass_shape_sha256=H(V9.points(gg.data).astype('<f4').tobytes()),actual_bark_material_name=mt.name,actual_same_wind_group=o.modifiers[0].node_group.name)
def actual_ray(bpy,e,m,s,ray):
    from mathutils import Matrix,Vector
    from mathutils.bvhtree import BVHTree
    F=[tuple(q.vertices)for q in m.polygons];assert F==s['P2']['faces'] and e.matrix_world.is_identity
    m.calc_loop_triangles();tri=[tuple(q.vertices)for q in m.loop_triangles];ids=[int(q.polygon_index)for q in m.loop_triangles]
    T=BVHTree.FromPolygons([v.co.copy()for v in m.vertices],tri,all_triangles=True,epsilon=0)
    c=ray['actual_camera_snapshot'];M=Matrix(c['matrix']);dir=-M.to_3x3().col[2];dir.normalize();scale=c['ortho_scale']
    by={q['label']:q for q in ray['actual_pixels']};groups={i:set(s['P2']['V10_restore'][i]['replacement_faces'][:s['P2']['V10_restore'][i]['actual_restored_parent_cells']])for i in G.RESTORE};obs=[]
    for label in ('upper-center','upper-center2','upper-left','upper-end','lower-center','lower-center2','lower-edge','lower-left','fork-boundary'):
        q=by[label];x,y=q['pixel'];origin=M@Vector((((x+.5)/432-.5)*scale,(.5-(y+.5)/432)*scale,-c['clip_start']));hits=[];p=origin.copy()
        for _ in range(12):
            hit,n,ix,_=T.ray_cast(p,dir,20.)
            if hit is None:break
            hits.append(dict(face_index=ids[ix],source_indices=list(F[ids[ix]]),depth_m=float((hit-origin).dot(dir)+c['clip_start']),normal_dot_camera=float(n.dot(-dir))));p=hit+dir*.000015
        assert hits and hits[0]['normal_dot_camera']>.25,(label,hits)
        if label.startswith('upper'):assert tuple(hits[0]['source_indices'])in groups[89],(label,hits)
        elif label.startswith('lower'):assert tuple(hits[0]['source_indices'])in groups[35],(label,hits)
        else:assert len(hits)>=2 and hits[1]['depth_m']-hits[0]['depth_m']>.018,(label,hits)
        old=q['actual_scene_nearest_hit']['depth_m'];assert label=='fork-boundary'or old-hits[0]['depth_m']>.012,(label,old,hits)
        obs.append(dict(label=label,pixel=q['pixel'],old_actual_native_depth_m=old,new_actual_native_hits=hits))
    return obs
def author(bpy,base,s,expected,out,receipt):
    assert disk(bpy.data.filepath)==MASTER and not out.exists()and not receipt.exists()
    A=s['api'];old=s['old'];og=s['oldgrass'];V9=s['V9'];P=s['P2'];K=s['oldkeys'];Q=s['Q'];S=bpy.context.scene
    assert not old.hide_render and not og.hide_render
    m=bpy.data.meshes.new(NEW);m.from_pydata(Q[0].tolist(),[],P['faces']);m.update();o=bpy.data.objects.new(NEW,m);old.users_collection[0].objects.link(o)
    for k,a in zip(K,Q):
        n=o.shape_key_add(name=k.name,from_mix=False);n.data.foreach_set('co',a.reshape(-1));n.interpolation=k.interpolation;n.slider_min=k.slider_min;n.slider_max=k.slider_max;n.mute=k.mute;n.vertex_group=k.vertex_group
    keys=o.data.shape_keys;oldkey=old.data.shape_keys;keys.use_relative=oldkey.use_relative
    for k in K[1:]:keys.key_blocks[k.name].relative_key=keys.key_blocks[k.relative_key.name]
    keys.animation_data_create();keys.animation_data.action=oldkey.animation_data.action
    wm=old.modifiers[0];nm=o.modifiers.new(wm.name,'NODES');nm.node_group=wm.node_group
    for k in wm.keys():nm[k]=wm[k]
    Material.attach_fields(m,P,s['L'],s['d']['stems'],s['V'][-1],Q[-1].astype('f8'),V9.skin,s['V'],[k.name for k in K],s['grade']);m.materials.append(Material.bark())
    for f in m.polygons:f.use_smooth=len(f.vertices)<=4
    ground=s['t'].data.materials[0];ground.use_fake_user=True;s['t'].data.materials[0]=Material.loam()
    gm=bpy.data.meshes.new(GRASS);gm.from_pydata(s['Qg'].tolist(),[],s['gf']);gm.update();gg=bpy.data.objects.new(GRASS,gm);og.users_collection[0].objects.link(gg)
    for mat in list(og.data.materials)[:-3]:gm.materials.append(mat)
    for mat in Material.grass_materials():gm.materials.append(mat)
    for p,q in zip(gm.polygons,og.data.polygons):p.material_index=q.material_index;p.use_smooth=q.use_smooth
    old.hide_render=old.hide_viewport=True;og.hide_render=og.hide_viewport=True
    S.frame_set(S.frame_current);bpy.context.view_layer.update()
    actual=verify_native(bpy,s,expected,o,gg)
    z=dict(scope='V10 exact source-side real engulfed lateral bark restoration, genuine required fork contour and smaller curved grass/ribbed root and bark, native source candidate only.',source_V91_native_sha256=MASTER,source_V91_reopen_sha256=PRIOR,source_V91_actual_ray_sha256=RAY,source_V10_pure_sha256=PURE,actual_native_readback=actual,source_exact_original_1040_ancestry_sha256=expected['source_exact_1040_axis_ancestry_sha256'],source_exact_original_leaves_sha256=expected['source_exact_leaf_stations_and_poses_sha256'],source_exact_camera_marker_sha256=expected['source_exact_original_camera_marker_sha256'],actual_new_cache_install_and_native_independent_numeric=s['numerics'],actual_grass_cache_install_and_native_independent_numeric=s['grassnumeric'],old_V91_exact_source_objects_hidden=[old.name,og.name],old_V91_ground_material_retained=ground.name,new_ground_material=s['t'].data.materials[0].name)
    assert bpy.data.texts.get(TEXT)is None;bpy.data.texts.new(TEXT).write(json.dumps(z,sort_keys=True))
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'}
    z.update(native_sha256=disk(out),native_bytes=out.stat().st_size)
    with receipt.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
def reopen(bpy,base,s,expected,out):
    from mathutils import Vector
    z=json.loads(bpy.data.texts[TEXT].as_string());A=s['api'];o=A['unique'](bpy.data.objects,NEW);gg=A['unique'](bpy.data.objects,GRASS)
    assert z['source_V91_native_sha256']==MASTER and z['source_V10_pure_sha256']==PURE and z['actual_native_readback']==verify_native(bpy,s,expected,o,gg)
    assert z['actual_new_cache_install_and_native_independent_numeric']==s['numerics']and z['actual_grass_cache_install_and_native_independent_numeric']==s['grassnumeric']
    assert z['new_ground_material']==s['t'].data.materials[0].name and bpy.data.materials[z['old_V91_ground_material_retained']].use_fake_user
    raypath=base/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json';assert disk(raypath)==RAY;ray=json.loads(raypath.read_bytes())
    S=bpy.context.scene;initial=S.frame_current;obs=[];rays=None;P=s['P2'];ground=s['t']
    for f in (40,88,112,280,366,484,624,720):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
        try:
            assert len(m.vertices)==53395 and len(m.polygons)==49915 and all(math.isfinite(v)for q in m.vertices for v in q.co)
            tips=[];above=[]
            for i in sum(P['root']['loops'],[]):
                p=ev.matrix_world@m.vertices[i].co;hit,z0,_,_=ground.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=12.);assert hit;above.append(float(p.z-z0.z))
                if i in P['root']['loops'][-1]:tips.append(above[-1])
            assert len(tips)==64 and max(tips)<.004
            if f==366:
                assert .06<max(above)<.12 and sum(x>.005 for x in above)<550
                rays=actual_ray(bpy,ev,m,s,ray)
            obs.append(dict(frame=f,actual_root_tip_highest_above_grade_m=max(tips),actual_root_visible_above_5mm_count=sum(x>.005 for x in above),actual_root_highest_shoulder_m=max(above),actual_finite_source_geometry=True))
        finally:ev.to_mesh_clear()
    S.frame_set(initial);assert rays and len(rays)==9
    assert A['keydigest'](s['leaf'])==expected['source_exact_leaf_stations_and_poses_sha256']and A['camera_digest'](S)==expected['source_exact_original_camera_marker_sha256']and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q=dict(z,independent_reopen=True,actual_native_root_growth_and_season_readback=obs,actual_native_same_old_camera_slit_surface_rays=rays,native_sha256=disk(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,base,expected,cache,*out=sys.argv[sys.argv.index('--')+1:]
    base,expected,cache=map(Path,(base,expected,cache));assert disk(expected)==PURE
    q=json.loads(expected.read_bytes());assert q['source_V91_master_sha256']==MASTER and q['source_V91_stock_reopen_sha256']==PRIOR and q['source_V91_actual_native_ray_sha256']==RAY
    s=state(bpy,base,q,cache,mode=='verify')
    if mode=='author':assert len(out)==2;author(bpy,base,s,q,*map(Path,out))
    elif mode=='verify':assert len(out)==1;reopen(bpy,base,s,q,Path(out[0]))
    else:raise ValueError(mode)
