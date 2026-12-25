"""Japanese Maple V9.1 exact-source-cache additive native author and independent stock readback.
Begins from exact preserved V8.1 native scene; keeps it as intact hidden
editable lineage. No render, save overwrite, clock/camera/leaf change.
"""
import sys,json,hashlib,math,collections,importlib.util
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import maple_v9_skin as skin,maple_v9_material as material,maple_v9_grass as grass,maple_v9_forensic as audit
MASTER=audit.MASTER;TOPO=audit.TOPO
NEW='Maple V9.1 · continuous cambial wood and rooted shoulders'
TEXT='MAPLE · Structural V9.1 native proof'
GRASS='Maple V9.1 · curved actual understory at original stations'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):return audit.disk(p)
def load(n,p):
    sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def points(m):
    p=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',p);return p.reshape(-1,3)
def faces(m):return [tuple(q.vertices)for q in m.polygons]
def attrs(m):
    h=hashlib.sha256()
    for name,k in [('Maple V9 rest position','FLOAT_VECTOR'),('Maple V9 original birth','FLOAT'),('Maple V9 adult local radius','FLOAT'),('Maple V9 rest height above actual grade','FLOAT')]:
        a=m.attributes[name];assert a.domain=='POINT'and a.data_type==k and len(a.data)==len(m.vertices)
        q=np.empty(len(a.data)*(3 if k=='FLOAT_VECTOR'else 1),dtype='f4');a.data.foreach_get('vector'if k=='FLOAT_VECTOR'else 'value',q);assert np.isfinite(q).all()
        h.update(name.encode());h.update(q.astype('<f4').tobytes())
    return h.hexdigest()
def topology(o,P):
    f=faces(o.data);assert len(o.data.vertices)==53373 and f==P['faces'] and len(f)==49881
    h=H(json.dumps(f,separators=(',',':')).encode());assert h==TOPO
    e=collections.Counter(tuple(sorted((a,b)))for p in f for a,b in zip(p,p[1:]+p[:1]));d=collections.Counter((a,b)for p in f for a,b in zip(p,p[1:]+p[:1]))
    assert len(e)==99606 and all(n==2 for n in e.values())and all(d[(a,b)]==d[(b,a)]==1 for a,b in e)
    return h
def authority(bpy,d,V8,api,V7proof,prior,expect):
    w,leaf,t,root,L,K,V,P0,G=V8.plan(bpy,d,api,V7proof)
    o=api['unique'](bpy.data.objects,V8.NEW_NAME);p=json.loads(bpy.data.texts[V8.TEXT].as_string())
    assert prior['independent_reopen']and prior['native_sha256']==MASTER and prior['native_bytes']==14115612
    assert all(p[k]==prior[k]for k in p)and p['new_skin_pose_sha256']==audit.OLD_POSES
    assert V8.topology(o,P0)==p['new_skin_topology_sha256'] and V8.coords(api,o)[0]==p['new_skin_pose_sha256'] and V8.attrs(o.data)==p['new_stored_material_field_sha256']
    assert o.modifiers[0].node_group==w.modifiers[0].node_group and o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action
    assert w.hide_render and w.hide_viewport and root.hide_render and root.hide_viewport
    A=d['stems'];provenance=json.loads(api['unique'](bpy.data.texts,'MAPLE • exact provenance').as_string());D=api['directions'](d)
    P=skin.build_plan(L,A,provenance['original_authored_organ_order'],d['stations'],V[-1],D)
    assert set(P['welds'])==set(P0['welds']) and set(P['grafts'])==set(P0['grafts']) and P['root']['base']==expect['root_actual_shared_indices']
    assert H(json.dumps(P['faces'],separators=(',',':')).encode())==TOPO and P['vertex_count']==53373 and len(P['faces'])==49881 and P['edge_count']==99606
    assert P['root']['shared_ring']==4 and P['root']['loops'][-1]==expect['root_outer_ring']
    oldgrass=api['unique'](bpy.data.objects,'Low restrained verge, no foreground grass occlusion')
    assert oldgrass.matrix_world.is_identity and oldgrass.data.shape_keys is None and oldgrass.animation_data is None and not oldgrass.modifiers
    Vg,Fg,source,tone,Gproof=grass.plant(points(oldgrass.data),faces(oldgrass.data));assert Gproof==expect['native_expected_grass']
    return w,leaf,t,root,L,K,V,P,G,o,oldgrass,Vg,Fg,source,tone,Gproof
def native_leader_measure(P,L,Z,source):
    negative=0;nj=0;ne=0;worst=1e6
    for chain in skin.leader_chains(P,L,None):
        rows=[];shift=0
        for i in chain:
            n,s=L[i][1:];assert s==8
            if i!=chain[0]:shift=(shift-P['welds'][i]['shift'])%s
            for j in range(0 if i==chain[0]else 1,n):
                v=skin.ids(L,i,j);rows.append((i,j,v[shift:]+v[:shift]))
        for (i,j,a),(k,l,b)in zip(rows,rows[1:]):
            A,B=Z[a],Z[b];delta=source[b].mean(0)-source[a].mean(0);d=float(np.linalg.norm(delta))
            # The immutable source already collapses dormant or duplicate
            # axial stations. Eligibility uses that exact source distance,
            # not a float32 rounding artifact after a new geometry cast.
            if d<1e-7:
                assert float(np.linalg.norm(B.mean(0)-A.mean(0)))<2e-7
                continue
            g=(B-A)@skin.unit(delta);negative+=int(sum(g<0));ne+=1;nj+=int(i!=k);worst=min(worst,float(g.min()))
    return dict(actual_all_leader_ring_spans=ne,actual_leader_join_count=nj,actual_backfolded_longitudinal_edges=negative,minimum_forward_edge_projection_m=0. if ne==0 else worst)
def read_pose_rows(api,n,expect,P,L,V,V8):
    h=hashlib.sha256();tail=hashlib.sha256();rows=[];old_seats=[];key=list(n.data.shape_keys.key_blocks)
    assert len(key)==len(V)==15
    for k,source,q in zip(key,V,expect['pose_observations']):
        f=q['frame'];a=api['getpts'](k).astype('<f4');z=a.astype('f8');b=a.tobytes()
        assert k.name==q['shape_key'] and H(b)==q['exact_new_float32_sha256']
        h.update(k.name.encode());h.update(b);tail.update(k.name.encode());tail.update(a[49412:51512].tobytes())
        seat,special=V8.seat_check(P,L,source,z,f);assert seat<1e-7
        m=native_leader_measure(P,L,z,source);assert m['actual_backfolded_longitudinal_edges']==0
        assert m['actual_all_leader_ring_spans']==q['actual_all_leader_ring_spans'] and m['actual_leader_join_count']==q['actual_transported_leader_joins']
        for a in q['actual_active_redirect_lofts']:
            w=audit.loft(z,P['grafts'][a['child']],skin);assert w['actual_interior_loft_inward_faces']==0 and w['actual_min_radial_normal_alignment']>.50
        rows.append(dict(name=k.name,sha256=H(b),actual_max_old_support_seat_delta_m=seat,actual_stored_ring_geometry=m,actual_verified_active_redirect_lofts=len(q['actual_active_redirect_lofts'])))
        old_seats.extend(special)
    assert h.hexdigest()==expect['new_skin_all_15_pose_sha256']and tail.hexdigest()==expect['source_original_60_appended_exact_pose_sha256']
    assert {q['child']for q in old_seats}=={88,195}and all(q['exact_original_two_support_rings']for q in old_seats)
    return h.hexdigest(),tail.hexdigest(),rows,old_seats
def check_grass(o,old,Vg,Fg,source,tone,Gproof):
    assert o.matrix_world.is_identity and not o.hide_render and not o.hide_viewport and old.hide_render and old.hide_viewport
    assert points(o.data).astype('<f4').tobytes()==Vg.tobytes() and faces(o.data)==Fg and grass.faces_hash(Fg)==Gproof['new_face_index_sha256']
    n=len(old.data.materials);assert len(o.data.materials)==n+3
    for i,m in enumerate(old.data.materials):assert o.data.materials[i]==m
    for q,i,v in zip(o.data.polygons,source,tone):assert q.material_index==(old.data.polygons[i].material_index if v<0 else n+v)
    return Gproof
def author(bpy,d,V8,api,V7proof,prior,expect,cache,diag,out,receipt):
    assert disk(bpy.data.filepath)==MASTER and not out.exists() and not receipt.exists()
    w,leaf,t,root,L,K,V,P,G,previous,oldgrass,Vg,Fg,source,tone,Gproof=authority(bpy,d,V8,api,V7proof,prior,expect)
    assert not previous.hide_render and not previous.hide_viewport and not oldgrass.hide_render and not oldgrass.hide_viewport
    A=d['stems'];Q=[]
    native_checks=[]
    for k,v,obs,want,seen in zip(K,V,expect['pose_observations'],cache,diag['actual_full_pose_comparisons']):
        assert seen['frame']==obs['frame'] and seen['expected_f32_sha256']==obs['exact_new_float32_sha256']
        z,q=skin.pose(P,L,A,v,V[-1],obs['frame'],G);a=z.astype('<f4')
        assert H(a.tobytes())==seen['actual_native_generated_f32_sha256']
        assert H(want.tobytes())==obs['exact_new_float32_sha256']
        err=float(np.max(np.abs(a.astype('f8')-want.astype('f8'))));n=int(np.sum(a.view('<u4')!=want.view('<u4')))
        assert err==seen['actual_max_absolute_difference_m'] and n==seen['actual_mismatched_float32_components'] and err<2e-7
        # This is the independently exact reviewed source cache, not relaxed
        # native generation bytes. Every installed key must still match the
        # exact original prospective f32 digest and all live/source checks.
        Q.append(want.copy());native_checks.append(dict(frame=obs['frame'],actual_generated_sha256=H(a.tobytes()),actual_installed_source_sha256=H(want.tobytes()),actual_reproduced_float32_component_differences=n,actual_max_coordinate_deviation_m=err))
    m=bpy.data.meshes.new(NEW);m.from_pydata(Q[0].tolist(),[],P['faces']);m.update();o=bpy.data.objects.new(NEW,m);w.users_collection[0].objects.link(o)
    for k,a in zip(K,Q):
        n=o.shape_key_add(name=k.name,from_mix=False);n.data.foreach_set('co',a.reshape(-1));n.interpolation=k.interpolation;n.slider_min=k.slider_min;n.slider_max=k.slider_max;n.mute=k.mute;n.vertex_group=k.vertex_group
    keys=o.data.shape_keys;old=w.data.shape_keys;keys.use_relative=old.use_relative
    for k in K[1:]:keys.key_blocks[k.name].relative_key=keys.key_blocks[k.relative_key.name]
    keys.animation_data_create();keys.animation_data.action=old.animation_data.action
    wm=w.modifiers[0];nm=o.modifiers.new(wm.name,'NODES');nm.node_group=wm.node_group
    for k in wm.keys():nm[k]=wm[k]
    material.attach_fields(m,P,L,A,V[-1],Q[-1].astype('f8'),skin,V,[k.name for k in K],G);m.materials.append(material.bark())
    for f in m.polygons:f.use_smooth=len(f.vertices)<=4
    previousmat=t.data.materials[0];previousmat.use_fake_user=True;t.data.materials[0]=material.loam()
    gm=bpy.data.meshes.new(GRASS);gm.from_pydata(Vg.tolist(),[],Fg);gm.update()
    gg=bpy.data.objects.new(GRASS,gm);oldgrass.users_collection[0].objects.link(gg)
    for x in oldgrass.data.materials:gm.materials.append(x)
    for x in material.grass_materials():gm.materials.append(x)
    for f,i,v in zip(gm.polygons,source,tone):
        f.material_index=oldgrass.data.polygons[i].material_index if v<0 else len(oldgrass.data.materials)+v
        f.use_smooth=(v>=0) or oldgrass.data.polygons[i].use_smooth
    previous.hide_render=True;previous.hide_viewport=True;oldgrass.hide_render=True;oldgrass.hide_viewport=True
    assert api['keydigest'](leaf)==prior['original_leaf_stations_and_pose_sha256'] and api['camera_digest'](bpy.context.scene)==prior['original_camera_marker_sha256'] and V8.coords(api,previous)[0]==audit.OLD_POSES
    combined,tail,rows,seats=read_pose_rows(api,o,expect,P,L,V,V8)
    z=dict(scope='Additive Maple V9.1 exact pure f32 cache native candidate; old V8.1 exact retained, optics separately needed.',source_V81_sha256=MASTER,source_V81_pose_sha256=audit.OLD_POSES,source_V81_native_reopen_sha256=audit.OLD_PROOF,source_expected_cache_sha256='e0d3968b3ec330d69f193c4fca59f2841d8a7a28c06b32cfc79aad8f4103bcb8',source_numeric_diagnostic_sha256='9ce23ec66b5e5f0f97c88bdcb8452219deb3da3d626ad9d2339170d85202ee19',actual_independently_reproduced_numeric_comparison=native_checks,original_1040_axis_ancestry_sha256=expect['source_original_1040_axis_ancestry_sha256'],original_leaf_stations_and_pose_sha256=prior['original_leaf_stations_and_pose_sha256'],original_camera_marker_sha256=prior['original_camera_marker_sha256'],original_60_appended_pose_sha256=tail,unchanged_original_terrain_positions_sha256=expect['source_original_terrain_sha256'],unchanged_original_terrain_faces_sha256=expect['source_original_terrain_faces_sha256'],new_skin_topology_sha256=topology(o,P),new_skin_pose_sha256=combined,new_skin_pose_rows=rows,former_f88_supports_exact=seats,new_skin_material_field_sha256=attrs(m),new_root_shared_indices=P['root']['base'],new_root_outer_ring=P['root']['loops'][-1],new_root_shared_ring=4,new_grass_actual_geometry=check_grass(gg,oldgrass,Vg,Fg,source,tone,Gproof),same_native_wind_group=nm.node_group.name,original_previous_V81_hidden=previous.name,original_previous_grass_hidden=oldgrass.name,original_previous_ground_material=previousmat.name,new_ground_material=t.data.materials[0].name)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    assert bpy.data.texts.get(TEXT)is None;bpy.data.texts.new(TEXT).write(json.dumps(z,sort_keys=True))
    bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'}
    z.update(native_bytes=out.stat().st_size,native_sha256=disk(out))
    with receipt.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
def verify(bpy,d,V8,api,V7proof,prior,expect,cache,diag,out):
    from mathutils import Vector
    w,leaf,t,root,L,K,V,P,G,previous,oldgrass,Vg,Fg,source,tone,Gproof=authority(bpy,d,V8,api,V7proof,prior,expect)
    o=api['unique'](bpy.data.objects,NEW);gg=api['unique'](bpy.data.objects,GRASS);z=json.loads(bpy.data.texts[TEXT].as_string())
    assert previous.hide_render and previous.hide_viewport and not o.hide_render and not o.hide_viewport
    assert o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and o.modifiers[0].node_group==w.modifiers[0].node_group
    for k in w.modifiers[0].keys():
        a,b=w.modifiers[0][k],o.modifiers[0][k]
        if hasattr(a,'to_list'):assert a.to_list()==b.to_list()
        else:assert a==b
    assert topology(o,P)==z['new_skin_topology_sha256'] and attrs(o.data)==z['new_skin_material_field_sha256']
    combined,tail,rows,seats=read_pose_rows(api,o,expect,P,L,V,V8)
    assert combined==z['new_skin_pose_sha256'] and tail==z['original_60_appended_pose_sha256'] and rows==z['new_skin_pose_rows'] and seats==z['former_f88_supports_exact']
    assert z['source_expected_cache_sha256']=='e0d3968b3ec330d69f193c4fca59f2841d8a7a28c06b32cfc79aad8f4103bcb8'
    for k,want,obs,seen,row in zip(o.data.shape_keys.key_blocks,cache,expect['pose_observations'],diag['actual_full_pose_comparisons'],z['actual_independently_reproduced_numeric_comparison']):
        actual=api['getpts'](k).astype('<f4')
        assert actual.tobytes()==want.tobytes() and H(actual.tobytes())==obs['exact_new_float32_sha256']
        assert row['actual_generated_sha256']==seen['actual_native_generated_f32_sha256']and row['actual_installed_source_sha256']==obs['exact_new_float32_sha256']and row['actual_max_coordinate_deviation_m']==seen['actual_max_absolute_difference_m'] and row['actual_reproduced_float32_component_differences']==seen['actual_mismatched_float32_components']
    assert check_grass(gg,oldgrass,Vg,Fg,source,tone,Gproof)==z['new_grass_actual_geometry']
    assert t.data.materials[0].name==z['new_ground_material'] and bpy.data.materials[z['original_previous_ground_material']].use_fake_user
    assert api['keydigest'](leaf)==prior['original_leaf_stations_and_pose_sha256'] and api['camera_digest'](bpy.context.scene)==prior['original_camera_marker_sha256']
    mt=o.data.materials[0];assert mt.name.startswith('Acer palmatum V9')and len(mt.node_tree.animation_data.drivers)==1
    driver=mt.node_tree.animation_data.drivers[0].driver;assert driver.expression=='min(1,max(0,(frame-1)/347))'and driver.is_simple_expression
    assert any(q.type=='TEX_VORONOI'for q in mt.node_tree.nodes)and any(q.type=='BUMP'for q in mt.node_tree.nodes)
    # Independent reconstruction of actual representative early/growing/adult states from immutable original V7 source.
    matched=[]
    for f in (40,88,112,280,366):
        i=next(i for i,q in enumerate(K)if q.name.endswith('%03d'%f));want,p=skin.pose(P,L,d['stems'],V[i],V[-1],f,G);live=api['getpts'](o.data.shape_keys.key_blocks[K[i].name])
        err=float(np.max(np.abs(live-want)));assert err<2e-7;matched.append(dict(frame=f,actual_max_reconstructed_skin_error_m=err))
    S=bpy.context.scene;original=S.frame_current;obs=[]
    for f in (40,112,280,366,484,624,720):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
        try:
            assert len(m.vertices)==53373 and len(m.polygons)==49881 and all(math.isfinite(float(v))for p in m.vertices for v in p.co)
            tips=[]
            for i in P['root']['loops'][-1]:
                q=m.vertices[i].co;hit,p,_,_=t.ray_cast(Vector((q.x,q.y,4.)),Vector((0,0,-1)),distance=12.);assert hit;tips.append(float(q.z-p.z))
            assert max(tips)<.004 and driver.is_valid
            obs.append(dict(frame=f,actual_root_tip_highest_above_grade_m=max(tips),native_bark_age_driver_simple_valid=True))
        finally:e.to_mesh_clear()
    S.frame_set(original);assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    result=dict(z,independent_reopen=True,actual_independently_reconstructed_pose_witnesses=matched,actual_root_growth_and_season_readback=obs,native_sha256=disk(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,donor,v7,v7proof,v8,v8proof,pure,pure_sha,cache,diag,*args=sys.argv[sys.argv.index('--')+1:]
    assert disk(v8)=='e02561c2925dce0cd32c938b65491fca18ec2c02029a77b88643d3f98d271171'and disk(v8proof)==audit.OLD_PROOF and disk(pure)==pure_sha
    V8=load('maple_previous_v81_author',Path(v8));api,V7proof=V8.api(Path(v7),Path(v7proof));d=api['donor'](donor)
    prior=json.loads(Path(v8proof).read_bytes());exp=json.loads(Path(pure).read_bytes())
    assert disk(cache)=='e0d3968b3ec330d69f193c4fca59f2841d8a7a28c06b32cfc79aad8f4103bcb8'and disk(diag)=='9ce23ec66b5e5f0f97c88bdcb8452219deb3da3d626ad9d2339170d85202ee19'
    cache=np.frombuffer(Path(cache).read_bytes(),'<f4').reshape(15,53373,3);diag=json.loads(Path(diag).read_bytes());assert diag['old_assertion_mismatch_reproduced']and diag['actual_max_coordinate_error_m']==7.275957614183426e-12 and sum(x['actual_mismatched_float32_components']for x in diag['actual_full_pose_comparisons'])==9
    assert exp['actual_V81_master_sha256']==MASTER and exp['new_skin_topology_sha256']==TOPO and exp['all_same_257_weld_ids']and exp['all_same_30_graft_ids']
    if mode=='author':assert len(args)==2;author(bpy,d,V8,api,V7proof,prior,exp,cache,diag,*map(Path,args))
    elif mode=='verify':assert len(args)==1;verify(bpy,d,V8,api,V7proof,prior,exp,cache,diag,Path(args[0]))
    else:raise ValueError(mode)
