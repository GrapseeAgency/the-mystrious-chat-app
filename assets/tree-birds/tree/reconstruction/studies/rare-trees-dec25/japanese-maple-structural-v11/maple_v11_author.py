"""V11 exact actual V10 source continuity, organic generated fork and root.
New native editable only under root's reviewed stock guard. All original donor
wood, 1040 ancestry, old 3306 leaf seats and authored camera/season action
preserved. No render. Source cache verified independently in both native legs.
"""
import sys,json,hashlib,math,collections,importlib.util
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(1,str(HERE.parent/'japanese-maple-structural-v10'))
import maple_v11_geometry as G,maple_v11_material as M
NEW='Maple V11 · organic living fork and roots'
GRASS='Maple V11 · rooted curved meadow blades'
TEXT='MAPLE · V11 exact native continuity'
MASTER='5e20c6f0623c32af336b1cf7487128564436241a09608b82ff7ba5baef9d2db4'
PRIOR='38d9079666b1e3151fea54ae0b56b8041c99e60ee7cd06514575d30cb35128a7'
PURE='33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0'
P10='be431989b817a8472718fe4a2ce1fe4d84d846044f7bbe0623b5a2030e27e2e9'
OPTIC='60d06d9fd0b4fcbf2b50c90e57949fab9c036737a11dc05771a68a0eb33c0f79'
RAY='048f89a24babf0e370bd12716f4e3f76e4df37243a4bed833cd51b96b77ae793'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def files(expected,cache):
    d={}
    for row in expected['local_exact_source_cache']:
        p=cache/row['name'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==row['bytes']and disk(p)==row['sha256'];d[row['name']]=p.read_bytes()
    return d
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def native_field(m,name):
    a=m.attributes[name];assert a.domain=='POINT';q=np.empty(len(a.data)*(3 if a.data_type=='FLOAT_VECTOR'else 1),dtype='f4');a.data.foreach_get('vector'if a.data_type=='FLOAT_VECTOR'else'value',q);assert np.isfinite(q).all();return q
def shape_rows(A,o):
    out=[];h=hashlib.sha256()
    for k in o.data.shape_keys.key_blocks:
        a=A['getpts'](k).astype('<f4');h.update(k.name.encode());h.update(a.tobytes());out.append((k.name,a))
    return out,h.hexdigest()
def identical_modifier(a,b):
    assert len(a.modifiers)==len(b.modifiers)==1 and a.modifiers[0].node_group==b.modifiers[0].node_group and set(a.modifiers[0].keys())==set(b.modifiers[0].keys())
    for k in a.modifiers[0].keys():
        x,y=a.modifiers[0][k],b.modifiers[0][k]
        if hasattr(x,'to_list'):assert x.to_list()==y.to_list()
        else:assert x==y
def state(bpy,base,expected,cache,reopen):
    V10=load('maple_v10_author',base/'japanese-maple-structural-v10/maple_v10_author_hash_fixed.py')
    V8=load('maple_v81_author',base/'japanese-maple-structural-v8-1/maple_v8_author.py')
    A,V7proof=V8.api(base/'japanese-maple-structural-v7/author_structural_maple.py',base/'japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json')
    d=A['donor'](base/'japanese-maple/maple-native-author-input.json');V9=load('maple_v91_author',base/'japanese-maple-structural-v9/maple_v9_author_cached.py')
    p81=base/'japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json';assert disk(p81)==V9.audit.OLD_PROOF;prior81=json.loads(p81.read_bytes())
    p91=base/'japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json';assert disk(p91)==V10.PRIOR;prior91=json.loads(p91.read_bytes())
    v9pure=base/'japanese-maple-structural-v9/forensic-source-expected.json'
    w,leaf,t,root,L,K,V,P,grade,old81,oldgrass,Vg,Fg,source,tone,gproof=V9.authority(bpy,d,V8,A,V7proof,prior81,json.loads(v9pure.read_bytes()))
    # The predecessor V9.1 native skin and old grass are retained under V10.
    # Verify all exact old source topology, vertices, fields and pose ancestry
    # directly without re-running the already independently verified V10 author.
    o9=A['unique'](bpy.data.objects,V9.NEW);g9=A['unique'](bpy.data.objects,V9.GRASS);assert o9.hide_render and o9.hide_viewport and g9.hide_render and g9.hide_viewport
    assert V9.topology(o9,P)==prior91['new_skin_topology_sha256']and V9.attrs(o9.data)==prior91['new_skin_material_field_sha256']
    r9,h9=shape_rows(A,o9);assert h9==prior91['new_skin_pose_sha256']and [H(x.tobytes())for n,x in r9]==[r['sha256']for r in prior91['new_skin_pose_rows']]
    assert V9.points(g9.data).astype('<f4').tobytes()==Vg.tobytes()and V9.faces(g9.data)==Fg
    p10=base/'japanese-maple/native-author-guarded-structural-v10-hash-fixed/reopen-proof.json';assert disk(p10)==PRIOR;prior=json.loads(p10.read_bytes());assert prior['native_sha256']==MASTER and prior['independent_reopen']
    pure10=base/'japanese-maple/native-author-guarded-structural-v10/forensic-source-audit.json';assert disk(pure10)==P10;q10=json.loads(pure10.read_bytes());cache10=base/'japanese-maple/v10-native-expectations';D10=files(q10,cache10)
    o=A['unique'](bpy.data.objects,V10.NEW);gg=A['unique'](bpy.data.objects,V10.GRASS);assert o.hide_render==o.hide_viewport==reopen and gg.hide_render==gg.hide_viewport==reopen
    assert o.matrix_world.is_identity and gg.matrix_world.is_identity and o.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and o.data.shape_keys.use_relative==o9.data.shape_keys.use_relative
    identical_modifier(o,o9)
    embedded=json.loads(bpy.data.texts[V10.TEXT].as_string());assert all(prior[k]==v for k,v in embedded.items())
    P2=V10.G.topology(P,L,V9.skin);assert V9.faces(o.data)==P2['faces']==[tuple(f)for f in json.loads(D10['wood-faces.json'])]
    assert len(o.data.vertices)==53395 and len(o.data.edges)==99685 and len(o.data.polygons)==49915
    krows,hh=shape_rows(A,o);assert len(krows)==15 and hh==prior['actual_native_readback']['actual_new_pose_sha256']==expected['source_V10_15_exact_stored_pose_sha256']
    assert b''.join(v.tobytes()for n,v in krows)==D10['wood-poses.f32'] and [H(v.tobytes())for n,v in krows]==[r['exact_pose_sha256']for r in prior['actual_native_readback']['actual_15_shape_rows']]
    for n,h in prior['actual_native_readback']['actual_new_material_fields_sha256'].items():assert H(f32(native_field(o.data,n)))==h
    assert o.data.materials[0].name==prior['actual_native_readback']['actual_bark_material_name']
    oldgrass=V9.points(gg.data).astype('<f4');oldfaces=V9.faces(gg.data);assert oldgrass.tobytes()==D10['grass-points.f32']and H(oldgrass.tobytes())==expected['source_V10_old_exact_grass_sha256']and V9.grass.faces_hash(oldfaces)==q10['actual_grass_patch']['actual_unchanged_face_index_sha256']
    assert [p.material_index for p in gg.data.polygons]==[p.material_index for p in g9.data.polygons]
    assert A['keydigest'](leaf)==expected['actual_original_leaves_sha256']and len(leaf.data.vertices)==3306 and A['camera_digest'](bpy.context.scene)==expected['actual_original_camera_sha256']
    anc=json.loads(A['unique'](bpy.data.texts,'MAPLE • exact provenance').as_string())['original_authored_organ_order'];assert len(anc)==1040 and H(json.dumps(anc,separators=(',',':')).encode())==expected['actual_original_1040_axis_ancestry_sha256']
    P3=G.topology(P2,V9.skin);assert P3['vertex_count']==53505 and P3['edge_count']==99797 and len(P3['faces'])==49971 and H(json.dumps(P3['faces'],separators=(',',':')).encode())==expected['actual_new_topology_sha256']
    D=files(expected,cache);assert set(D)=={'wood-poses.f32','wood-faces.json','grass-points.f32','grass-topology.json','bark-metric-chart.f32','grass-tip-field.f32'}
    assert P3['faces']==[tuple(f)for f in json.loads(D['wood-faces.json'])]
    Q=np.frombuffer(D['wood-poses.f32'],'<f4').reshape(15,53505,3);Qg=np.frombuffer(D['grass-points.f32'],'<f4').reshape(49236,3);chart=np.frombuffer(D['bark-metric-chart.f32'],'<f4').reshape(53505,3);tips=np.frombuffer(D['grass-tip-field.f32'],'<f4')
    GF=json.loads(D['grass-topology.json']);gf=[tuple(f)for f in GF['faces']];gs,gc=GF['old_face_sources'],GF['new_material_variant'];assert len(gf)==len(gs)==len(gc)==17687 and len(tips)==49236
    numerical=[]
    for (n,v),want,row in zip(krows,Q,expected['actual_pose_rows']):
        assert n==row['shape_key']and H(v.tobytes())==row['actual_V10_original_f32_sha256']and H(want.tobytes())==row['actual_V11_new_f32_sha256']
        calc,blend=G.pose(P3,L,v.astype('f8'),row['frame'],grade,V9.skin);err=float(np.max(np.abs(calc.astype('f8')-want.astype('f8'))));assert err<2e-7 and want[:51512].tobytes()==v[:51512].tobytes()
        assert abs(blend-row['actual_source_fork_growth_blend'])<1e-12
        numerical.append(dict(shape_key=n,actual_numeric_max_abs_difference_m=err,actual_source_exact_sha256=H(want.tobytes()),actual_recomputed_sha256=H(calc.tobytes()),actual_float32_bit_differences=int(np.sum(calc.view('<u4')!=want.view('<u4')))))
    opt=base/'japanese-maple/native-structural-scout-v10/root-adult-matched-v10/native-exposures.jsonl';assert disk(opt)==OPTIC;ref=[json.loads(x)for x in opt.read_text().splitlines()];assert ref[1]['exact_expected_camera']and ref[-1]['complete'];cam=ref[1]['camera_snapshot']
    cg,cF,cs,cv,ct,report=G.grass(oldgrass,oldfaces,cam,grade);assert cF==gf and cs==gs and cv==gc and f32(ct)==f32(tips) and Qg[:41949].tobytes()==oldgrass.tobytes()
    ge=float(np.max(np.abs(cg.astype('f8')-Qg.astype('f8'))));assert ge<2e-7
    cc=G.bark_chart(P3,L,anc,Q[-1].astype('f8'),V9.skin);ce=float(np.max(np.abs(cc.astype('f8')-chart.astype('f8'))));assert ce<2e-7
    return dict(V10=V10,V8=V8,V9=V9,api=A,source=d,ancestry=anc,V=V,w=w,leaf=leaf,t=t,root=root,L=L,P=P,P2=P2,P3=P3,grade=grade,prior=prior,old=o,oldgrass=gg,krows=krows,oldfaces=oldfaces,Q=Q,Qg=Qg,gf=gf,gs=gs,gc=gc,chart=chart,tips=tips,numeric=numerical,grass_numeric=dict(actual_max_abs_m=ge,actual_expected_sha256=H(Qg.tobytes()),actual_recomputed_sha256=H(cg.tobytes())),chart_numeric=dict(actual_max_abs_m=ce,actual_expected_sha256=H(chart.tobytes()),actual_recomputed_sha256=H(cc.tobytes())),cam=cam)
def verify_native(bpy,s,expected,o,gg):
    A=s['api'];V8=s['V8'];V9=s['V9'];old=s['old'];og=s['oldgrass'];P=s['P'];P3=s['P3'];L=s['L']
    assert o.matrix_world.is_identity and gg.matrix_world.is_identity and not o.hide_render and not o.hide_viewport and not gg.hide_render and not gg.hide_viewport and old.hide_render and old.hide_viewport and og.hide_render and og.hide_viewport
    F=V9.faces(o.data);assert F==P3['faces'] and len(o.data.vertices)==53505 and len(o.data.edges)==99797 and len(o.data.polygons)==49971
    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));direct=collections.Counter((a,b)for f in F for a,b in zip(f,f[1:]+f[:1]));assert len(edge)==99797 and all(v==2 for v in edge.values())and all(direct[(a,b)]==direct[(b,a)]==1 for a,b in edge)
    assert H(json.dumps(F,separators=(',',':')).encode())==expected['actual_new_topology_sha256']
    assert o.data.shape_keys.use_relative==old.data.shape_keys.use_relative and o.data.shape_keys.animation_data.action==old.data.shape_keys.animation_data.action and len(o.data.shape_keys.key_blocks)==15
    identical_modifier(o,old);tail=hashlib.sha256();whole=hashlib.sha256();obs=[];special=[]
    for k,j,cache,source,row in zip(o.data.shape_keys.key_blocks,old.data.shape_keys.key_blocks,s['Q'],s['V'],expected['actual_pose_rows']):
        assert k.name==j.name==row['shape_key'] and k.interpolation==j.interpolation and k.slider_min==j.slider_min and k.slider_max==j.slider_max and k.mute==j.mute and k.vertex_group==j.vertex_group and k.relative_key.name==j.relative_key.name
        a=A['getpts'](k).astype('<f4');b=a.tobytes();assert b==cache.tobytes()and H(b)==row['actual_V11_new_f32_sha256']
        tail.update(k.name.encode());tail.update(a[49412:51512].tobytes());whole.update(k.name.encode());whole.update(b)
        gap,sp=V8.seat_check(P,L,source,a.astype('f8'),row['frame']);assert gap<1e-7;special+=sp
        measure=V9.native_leader_measure(P,L,a.astype('f8'),source);assert measure['actual_backfolded_longitudinal_edges']==0
        if row['frame']==366:assert measure['actual_leader_join_count']==65 and measure['actual_all_leader_ring_spans']==685
        obs.append(dict(shape_key=k.name,actual_exact_pose_sha256=H(b),actual_existing_source_seat_error_m=gap,actual_leader_ring_geometry=measure))
    assert whole.hexdigest()==expected['actual_new_all_15_poses_sha256'] and tail.hexdigest()==expected['actual_original_60_appended_pose_sha256']and {x['child']for x in special}=={88,195}
    fields={}
    for n in ('Maple V9 original birth','Maple V9 adult local radius','Maple V9 rest position','Maple V9 rest height above actual grade',M.CHART):
        a=native_field(o.data,n);fields[n]=H(f32(a))
        if n in ('Maple V9 original birth','Maple V9 adult local radius'):assert f32(a[:53395])==f32(native_field(old.data,n))
        if n=='Maple V9 rest position':assert f32(a)==f32(s['Q'][-1])
        if n==M.CHART:assert f32(a)==f32(s['chart'])
        if n=='Maple V9 rest height above actual grade':assert f32(a)==f32([float(z)-s['grade'](float(x),float(y))for x,y,z in s['Q'][-1].astype('f8')])
    assert V9.points(gg.data).astype('<f4').tobytes()==s['Qg'].tobytes()and V9.faces(gg.data)==s['gf'] and f32(native_field(gg.data,M.TIPS))==f32(s['tips'])
    assert len(gg.data.materials)==len(og.data.materials)+3 and all(gg.data.materials[i]==m for i,m in enumerate(og.data.materials))
    assert all(x.name.startswith('Acer palmatum V11')for x in list(gg.data.materials)[-3:])
    for p,i,j in zip(gg.data.polygons,s['gs'],s['gc']):assert p.material_index==(og.data.polygons[i].material_index if j<0 else len(og.data.materials)+j)
    mt=o.data.materials[0];assert mt.name.startswith('Acer palmatum V11')and len(mt.node_tree.animation_data.drivers)==1
    dr=mt.node_tree.animation_data.drivers[0].driver;assert dr.is_simple_expression and dr.is_valid and dr.expression=='min(1,max(0,(frame-1)/347))'
    assert any(n.type=='ATTRIBUTE'and n.attribute_name==M.CHART for n in mt.node_tree.nodes) and any(n.type=='BUMP'for n in mt.node_tree.nodes)and any(n.type=='TEX_VORONOI'and n.feature=='DISTANCE_TO_EDGE'for n in mt.node_tree.nodes)
    assert s['t'].data.materials[0].name.startswith('Acer palmatum V11') and all(any(n.type=='ATTRIBUTE'and n.attribute_name==M.TIPS for n in m.node_tree.nodes)for m in list(gg.data.materials)[-3:])
    return dict(actual_new_topology_sha256=H(json.dumps(F,separators=(',',':')).encode()),actual_new_pose_sha256=whole.hexdigest(),actual_15_shape_rows=obs,actual_unchanged_60_appended_sha256=tail.hexdigest(),actual_exact_former_f88_support_rows=special,actual_new_wood_field_hashes=fields,actual_new_grass_shape_sha256=H(f32(s['Qg'])),actual_new_grass_tip_field_sha256=H(f32(s['tips'])),actual_exact_preserved_old_grass_material_indices_for_kept_faces=True,actual_bark_material_name=mt.name,actual_same_wind_group=o.modifiers[0].node_group.name)
def author(bpy,base,s,expected,out,receipt):
    assert disk(bpy.data.filepath)==MASTER and not out.exists()and not receipt.exists()
    A=s['api'];old=s['old'];og=s['oldgrass'];P=s['P3'];Q=s['Q'];K=old.data.shape_keys.key_blocks;S=bpy.context.scene
    assert not old.hide_render and not og.hide_render
    m=bpy.data.meshes.new(NEW);m.from_pydata(Q[0].tolist(),[],P['faces']);m.update();o=bpy.data.objects.new(NEW,m);old.users_collection[0].objects.link(o)
    for k,a in zip(K,Q):
        n=o.shape_key_add(name=k.name,from_mix=False);n.data.foreach_set('co',a.reshape(-1));n.interpolation=k.interpolation;n.slider_min=k.slider_min;n.slider_max=k.slider_max;n.mute=k.mute;n.vertex_group=k.vertex_group
    ks=o.data.shape_keys;ks.use_relative=old.data.shape_keys.use_relative
    for k in list(K)[1:]:ks.key_blocks[k.name].relative_key=ks.key_blocks[k.relative_key.name]
    ks.animation_data_create();ks.animation_data.action=old.data.shape_keys.animation_data.action;oldm=old.modifiers[0];nm=o.modifiers.new(oldm.name,'NODES');nm.node_group=oldm.node_group
    for k in oldm.keys():nm[k]=oldm[k]
    M.attach_fields(m,P,s['L'],s['source']['stems'],s['V'][-1],Q[-1].astype('f8'),s['V9'].skin,s['V'],[k.name for k in K],s['grade']);M.attach_chart(m,s['chart']);m.materials.append(M.bark())
    for f in m.polygons:f.use_smooth=len(f.vertices)<=4
    ground=s['t'].data.materials[0];ground.use_fake_user=True;s['t'].data.materials[0]=M.loam()
    gm=bpy.data.meshes.new(GRASS);gm.from_pydata(s['Qg'].tolist(),[],s['gf']);gm.update();gg=bpy.data.objects.new(GRASS,gm);og.users_collection[0].objects.link(gg)
    for mat in og.data.materials:gm.materials.append(mat)
    for mat in M.grass_materials():gm.materials.append(mat)
    M.attach_tips(gm,s['tips'])
    for p,i,j in zip(gm.polygons,s['gs'],s['gc']):
        p.material_index=og.data.polygons[i].material_index if j<0 else len(og.data.materials)+j;p.use_smooth=og.data.polygons[i].use_smooth if j<0 else True
    old.hide_render=old.hide_viewport=True;og.hide_render=og.hide_viewport=True
    S.frame_set(S.frame_current);bpy.context.view_layer.update();actual=verify_native(bpy,s,expected,o,gg)
    z=dict(scope='V11 exact source-preserved fork/cortex/root/understory structural candidate; native source, visual separate.',source_V10_native_sha256=MASTER,source_V10_actual_stock_sha256=PRIOR,source_V10_actual_optic_sha256=OPTIC,source_V11_pure_sha256=PURE,actual_native_readback=actual,actual_independent_numeric_geometry=s['numeric'],actual_independent_numeric_grass=s['grass_numeric'],actual_independent_metric_bark_chart=s['chart_numeric'],actual_exact_original_1040_ancestry_sha256=expected['actual_original_1040_axis_ancestry_sha256'],actual_exact_original_leaves_sha256=expected['actual_original_leaves_sha256'],actual_exact_original_camera_sha256=expected['actual_original_camera_sha256'],actual_previous_V10_source_objects_hidden=[old.name,og.name],actual_previous_V10_ground_material_retained=ground.name,new_ground_material=s['t'].data.materials[0].name)
    assert bpy.data.texts.get(TEXT)is None and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False);bpy.data.texts.new(TEXT).write(json.dumps(z,sort_keys=True));bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=disk(out),native_bytes=out.stat().st_size)
    with receipt.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
def extra_ray(bpy,e,m,s,cam):
    from mathutils import Vector,Matrix
    from mathutils.bvhtree import BVHTree
    assert e.matrix_world.is_identity;m.calc_loop_triangles();tri=[tuple(x.vertices)for x in m.loop_triangles];ids=[int(q.polygon_index)for q in m.loop_triangles]
    T=BVHTree.FromPolygons([v.co.copy()for v in m.vertices],tri,all_triangles=True,epsilon=0);M=Matrix(cam['matrix']);di=-M.to_3x3().col[2];di.normalize();scale=cam['ortho_scale'];F=s['P3']['faces'];out=[]
    for label,(x,y)in [('real-fork-corner',(214,165)),('foreground-real-axis92',(202,189)),('lower-actual-axis61',(169,231))]:
        origin=M@Vector((((x+.5)/432-.5)*scale,(.5-(y+.5)/432)*scale,-cam['clip_start']));hit,n,i,_=T.ray_cast(origin,di,20.);assert hit is not None
        z=dict(label=label,pixel=[x,y],face_index=ids[i],source_indices=list(F[ids[i]]),depth_m=float((hit-origin).dot(di)+cam['clip_start']),normal_dot_camera=float(n.dot(-di)));assert z['normal_dot_camera']>.25
        if label=='real-fork-corner':assert any(v>=53395 for v in z['source_indices']) and z['normal_dot_camera']>.30
        out.append(z)
    return out
def reopen(bpy,base,s,expected,out):
    from mathutils import Vector
    z=json.loads(bpy.data.texts[TEXT].as_string());A=s['api'];o=A['unique'](bpy.data.objects,NEW);gg=A['unique'](bpy.data.objects,GRASS)
    assert z['source_V10_native_sha256']==MASTER and z['source_V11_pure_sha256']==PURE and z['actual_native_readback']==verify_native(bpy,s,expected,o,gg)
    assert z['actual_independent_numeric_geometry']==s['numeric']and z['actual_independent_numeric_grass']==s['grass_numeric']and z['actual_independent_metric_bark_chart']==s['chart_numeric']
    assert z['new_ground_material']==s['t'].data.materials[0].name and bpy.data.materials[z['actual_previous_V10_ground_material_retained']].use_fake_user
    raypath=base/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json';assert disk(raypath)==RAY;oldray=json.loads(raypath.read_bytes())
    S=bpy.context.scene;initial=S.frame_current;obs=[];rays=ex=None;P=s['P3'];ground=s['t']
    for frame in (40,88,112,280,366,484,624,720):
        S.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
        try:
            assert len(m.vertices)==53505 and len(m.polygons)==49971 and all(math.isfinite(v)for q in m.vertices for v in q.co)
            tips=[];above=[];profile=[]
            for loop in P['root']['loops']:
                line=[]
                for i in loop:
                    p=ev.matrix_world@m.vertices[i].co;hit,z0,_,_=ground.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=12.);assert hit;h=float(p.z-z0.z);above.append(h);line.append(h)
                    if i in P['root']['loops'][-1]:tips.append(h)
                profile.append(max(line))
            assert len(tips)==64 and max(tips)<.004
            if frame==366:
                assert .06<max(above)<.075 and sum(x>.02 for x in above)<260 and all(a>=b-.0008 for a,b in zip(profile,profile[1:]))
                s2=dict(s,P2=P);rays=s['V10'].actual_ray(bpy,ev,m,s2,oldray);want=s['prior']['actual_native_same_old_camera_slit_surface_rays'];assert len(rays)==len(want)==9
                for a,b in zip(rays,want):
                    x=a['new_actual_native_hits'][0];y=b['new_actual_native_hits'][0];assert a['label']==b['label']and a['pixel']==b['pixel']and x['source_indices']==y['source_indices']and abs(x['depth_m']-y['depth_m'])<3e-5 and abs(x['normal_dot_camera']-y['normal_dot_camera'])<3e-5
                ex=extra_ray(bpy,ev,m,s,s['cam'])
            obs.append(dict(frame=frame,actual_root_tip_highest_above_grade_m=max(tips),actual_root_visible_above_5mm_count=sum(x>.005 for x in above),actual_root_visible_above_20mm_count=sum(x>.02 for x in above),actual_root_highest_shoulder_m=max(above),actual_root_ring_crest_profile_m=profile,actual_finite_source_geometry=True))
        finally:ev.to_mesh_clear()
    S.frame_set(initial);assert rays and len(rays)==9 and ex and len(ex)==3
    assert A['keydigest'](s['leaf'])==expected['actual_original_leaves_sha256']and A['camera_digest'](S)==expected['actual_original_camera_sha256']and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q=dict(z,independent_reopen=True,actual_native_root_growth_and_season_readback=obs,actual_native_same_nine_ray_first_surfaces_exact=rays,actual_native_new_local_fork_and_real_foreground_rays=ex,native_sha256=disk(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,base,proof,cache,*outs=sys.argv[sys.argv.index('--')+1:];base,proof,cache=map(Path,(base,proof,cache));assert disk(proof)==PURE;expected=json.loads(proof.read_bytes())
    assert expected['source_V10_native_sha256']==MASTER and expected['source_V10_actual_independent_reopen_sha256']==PRIOR and expected['source_V10_actual_optic_sha256']==OPTIC
    s=state(bpy,base,expected,cache,mode=='verify')
    if mode=='author':assert len(outs)==2;author(bpy,base,s,expected,*map(Path,outs))
    elif mode=='verify':assert len(outs)==1;reopen(bpy,base,s,expected,Path(outs[0]))
    else:raise ValueError(mode)
