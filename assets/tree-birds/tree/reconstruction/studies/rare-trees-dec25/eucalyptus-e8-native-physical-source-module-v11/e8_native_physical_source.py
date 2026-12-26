"""Future root-only E8 native source author helpers. No CLI, no save/render.
Exact accepted E7 previous source and actual failed optical diagnostic;
native root/chart correction and cortex material separate from 120 real
new lamina actor geometry. Previous 6416 objects and 48 old sheet sources
must be strictly verified by outer native guard. Same existing local age
and exposure day driver, exact true old source UV and attachment seats."""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e8-real-layered-cortex-source-v1'));sys.path.insert(0,str(BASE/'eucalyptus-e8-native-cortex-material-v12'));sys.path.insert(0,str(BASE/'eucalyptus-e7-cortex-id-fixed-v1'))
import e8_source_authority as P
import e8_native_cortex_material as M
import e7_native_cortex as E7
C=E7.C;V=E7.V
ROOT='eddbf77455fbc51c28c4b3daddb29a5afb8c9da6c469f0db9e31a306bffd37fb';WEATHER='0d491fa746cc2285ffde9a5e41053c94bdec6d765e630250f13c06538e254f64';LAM='796eb30e93bc795ddd723ab969aba730afaa03d765bae822a9cd911b34d614cd';MASK='a4d4fb402b062c9b31caa68bce165ac5f5ab9cd67e9d3c2af979cf3428eb2d31'
TRUNK='Wood continuous bole · shared annual rings';CLOCK='Clock · plant age apart from local weather';COLL='E8 · actual thin bark laminae all source phases';MOD='E8 dormant physical lamina empty'
def H(b):return hashlib.sha256(b).hexdigest()
def f32(x):return np.asarray(x,'<f4')
def co(items):
    a=np.empty(len(items)*3,'<f4');items.foreach_get('co',a);return a.reshape(-1,3)
def readcache(p,h):
    q=json.loads(P.rd(p/'source-proof.json',h));rows=q.get('local_source_files')or [q['local_source_cache']];out={}
    for r in rows:
        v=P.rd(p/r['name'],r['sha256']);assert len(v)==r['bytes'];out[r['name']]=v
    return q,out
def load():
    c=P.load();p=BASE/'rainbow-eucalyptus';rr,z=readcache(p/'e8-monotone-root-chart-expectations-v42',ROOT);assert rr['actual_source_native_root_chart_ready'] and rr['actual_all_true_original_eight_underlying_root_sources_unchanged']and all(x['actual_new_projection_negative_triangle_count']==0 for x in rr['actual_all_13_true_developmental_age_projection_grade_witness'])
    wk,w=readcache(p/'e8-physical-cortex-weather-expectations-v1',WEATHER);assert wk['actual_original_phase_identity_entire_source_untouched']
    lk,l=readcache(p/'e8-phase-balanced-laminae-expectations-v12',LAM);mm,m=readcache(p/'e8-actual-new-sheet-underlay-expectations-v1',MASK);assert lk['actual_total_new_laminae']==120 and lk['actual_old45_exact_pose_bytes_and_records_retained']and mm['actual_each_sheet_RG_phase_bytes_exactly_existing_source_center']
    root=[np.frombuffer(z[n],'<f4').reshape(22913,3)for n in ('thin-root-chart.f32','full-root-chart.f32','root-full-chart.f32')];old=[f32(c['blueprint']['thin']),f32(c['blueprint']['full']),c['old_root']]
    S=json.loads(l['new-real-laminae-source.json']);rows=S['rows'];F=[tuple(x)for x in S['faces']];grid=S['physical_grid'];assert grid==[17,7]and len(rows)==120 and len(F)==236
    A=np.frombuffer(l['new-physical-lamina-poses.f32'],'<f4').reshape(120,4,238,3);assert all([H(v.tobytes())for v in A[i]]==rows[i]['source_physical_pose_sha256s']for i in range(120))
    return dict(c=c,root=root,old=old,rootproof=rr,weather=np.frombuffer(w['actual-phase-boundary-weather-field.raw'],'u1').reshape(3072,768,4),newmask=np.frombuffer(m['actual-new-sheet-physical-underlay.raw'],'u1').reshape(3072,768,4),A=A,rows=rows,F=F,weatherproof=wk,laminaproof=lk,maskproof=mm)
def exact_root_arrays(t,c,new):
    wanted=c['root']if new else c['old'];K=t.data.shape_keys;ks=list(K.key_blocks);assert len(ks)==3 and K.use_relative and ks[1].relative_key==ks[0]and ks[2].relative_key==ks[1]
    assert H(co(t.data.vertices).tobytes())==H(wanted[0].tobytes())
    assert [H(co(k.data).tobytes())for k in ks]==[H(v.tobytes())for v in wanted]
    assert E7.rest_hash(t.data)==H(wanted[2].tobytes());G=E7.P.grade_fun(*c['c']['source']['terrain']['ground']);grade=f32([float(z)-G(float(x),float(y))for x,y,z in wanted[2]])
    assert E7.grade_hash(t.data)==H(grade.tobytes())
    return dict(actual_exact_three_root_key_sha256s=[H(v.tobytes())for v in wanted],actual_mesh_basis_sha256=H(wanted[0].tobytes()),actual_root_rest_bark_position_sha256=H(wanted[2].tobytes()),actual_actual_grade_attribute_sha256=H(grade.tobytes()),actual_root_shape_key_names=[k.name for k in ks],actual_root_shape_driver_and_action_sha256=H(C.js([C.drivers(K),C.action(K)])))
def normalized_root_digest(t,c,new):
    # Reproduce original exact E6/E7 source mesh_digest. Only the actual
    # verified new generated root coordinate fields (mesh basis and old
    # shape keys 0/1) normalized to the old exact source bytes. All actual
    # stored UV, topology, attributes and shape actions hashed unchanged.
    exact_root_arrays(t,c,new);m=t.data;old=c['old'];h=hashlib.sha256();h.update(old[0].tobytes());h.update(C.fh(C.faces(m)).encode());h.update(C.iv([q.material_index for q in m.polygons]))
    K=m.shape_keys;h.update(C.js([dict(name=k.name,relative=k.relative_key.name,interpolation=k.interpolation,slider_min=k.slider_min,slider_max=k.slider_max,mute=k.mute,vertex_group=k.vertex_group)for k in K.key_blocks]));h.update(C.js(C.drivers(K)));h.update(C.js(C.action(K)))
    for j,k in enumerate(K.key_blocks):
        if j==2:continue
        h.update(k.name.encode());h.update(old[j].tobytes())
    known={'FLOAT':('value',1,'f4'),'FLOAT_VECTOR':('vector',3,'f4'),'INT':('value',1,'i4'),'BOOLEAN':('value',1,'?'),'FLOAT2':('vector',2,'f4'),'FLOAT_COLOR':('color',4,'f4'),'BYTE_COLOR':('color',4,'f4'),'INT8':('value',1,'i4')}
    for a in sorted(m.attributes,key=lambda x:x.name):
        if a.name=='position'or a.name.startswith('.')or a.name in ('E6 actual rest height above local soil','bark_rest_position'):continue
        key,n,typ=known[a.data_type];arr=np.empty(len(a.data)*n,dtype=typ);a.data.foreach_get(key,arr);h.update(C.js([a.name,a.domain,a.data_type]));h.update(arr.tobytes())
    for a in m.uv_layers:
        q=np.empty(len(a.data)*2,dtype='f4');a.data.foreach_get('uv',q);h.update(a.name.encode());h.update(q.astype('<f4').tobytes())
    return h.hexdigest()
def root_and_living_author(bpy,c):
    S=bpy.context.scene;t=bpy.data.objects[TRUNK];clock=bpy.data.objects[CLOCK];assert S.frame_current==43 and len(S.objects)==6416 and Path(bpy.data.filepath)==E7.MASTER
    # The actual E7 immutable accepted native authority must also be checked
    # by caller. Exact old root basis/full/rootFull source and all native
    # old mesh-domain/driver fields checked before any source mutation.
    old=exact_root_arrays(t,c,False);oldmesh=C.mesh_digest(t,t,{o.name for o in S.objects if o.name.startswith('Actual loose bark ribbon E ')})
    assert normalized_root_digest(t,c,False)==oldmesh
    current=E7.material_slots(bpy);oldmat=bpy.data.materials[E7.M.MATS[0]];oldgraph=E7.shader_signature(oldmat);users=C.material_users(S,oldmat.name);assert len(users)==143 and bpy.data.materials.get(M.LIVING)is None
    V0,V1,V2=c['root'];t.data.vertices.foreach_set('co',V0.reshape(-1))
    for k,x in zip(t.data.shape_keys.key_blocks,c['root']):k.data.foreach_set('co',x.reshape(-1))
    t.data.attributes['bark_rest_position'].data.foreach_set('vector',V2.reshape(-1));grade=E7.P.grade_fun(*c['c']['source']['terrain']['ground']);t.data.attributes['E6 actual rest height above local soil'].data.foreach_set('value',f32([float(z)-grade(float(x),float(y))for x,y,z in V2]));t.data.update()
    weather=M.data_image(bpy,M.WEATHER,c['weather']);mask=M.data_image(bpy,M.NEW_MASK,c['newmask']);assert C.imagehash(weather)==H(c['weather'].tobytes())and C.imagehash(mask)==H(c['newmask'].tobytes())
    ims=[bpy.data.images[n]for n in M.OLD_IMAGES];oldmask=bpy.data.images[M.UNDER];mat=M.living(bpy,ims,oldmask,weather,mask,clock);oldmat.use_fake_user=True
    for m in sorted({o.data for o in S.objects if o.type=='MESH'},key=lambda x:x.name):
        for i,a in enumerate(m.materials):
            if a==oldmat:m.materials[i]=mat
    S.frame_set(43);bpy.context.view_layer.update();new=exact_root_arrays(t,c,True);assert old['actual_root_shape_driver_and_action_sha256']==new['actual_root_shape_driver_and_action_sha256'] and normalized_root_digest(t,c,True)==oldmesh
    assert E7.material_slots(bpy,{mat.name:oldmat.name})==current and C.material_users(S,mat.name)==users and not C.material_users(S,oldmat.name)and E7.shader_signature(oldmat)==oldgraph
    assert all(f.driver.is_simple_expression and f.driver.is_valid and f.is_valid for f in mat.node_tree.animation_data.drivers)
    return dict(actual_original_root_exact_source_fields=old,actual_new_root_exact_source_fields=new,actual_normalized_old_whole_root_mesh_domain_and_action_digest=oldmesh,actual_original_old_living_material_source_graph_sha256=oldgraph,actual_new_native_cortex_graph_sha256=E7.shader_signature(mat),actual_same_143_existing_living_material_user_identity=users,actual_normalized_all_original_material_slots_sha256=current,actual_new_packed_weather_RGBA_sha256=C.imagehash(weather),actual_new_packed_real_lamina_underlay_RGBA_sha256=C.imagehash(mask),actual_prior_original_48_sheet_source_unchanged=True)
def attr(mesh,name,typ,values):
    a=mesh.attributes.new(name,typ,'POINT');v=f32(values);prop='vector'if typ=='FLOAT_VECTOR'else'value';a.data.foreach_set(prop,v.reshape(-1));q=np.empty(v.size,'f4');a.data.foreach_get(prop,q);assert q.tobytes()==v.tobytes();return H(q.tobytes())
def drv(id,path,expr,clock,withday):
    f=id.driver_add(path);d=f.driver;d.type='SCRIPTED';d.expression=expr
    for n,prop in [('a','Years')]+([('d','Day')]if withday else[]):
        v=d.variables.new();v.name=n;v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["'+prop+'"]'
    assert len(expr)<256 and d.is_simple_expression;return f
def expressions(phase):
    # Exact same existing biological growth law as original trunk, new
    # true locally anchored cortex layer gradually rises and curls only
    # after the actual old exposure clock warrants it. No user-age reset.
    p=format(float(phase)*365.,'.9f');a='min(1,max(0,a/27.5))';g=f'{a}*(.60+.40*{a})';z=f'((d+{p})%365)'
    def sm(u):return f'{u}*{u}*(3-2*{u})'
    u=f'min(1,max(0,({z}-265)/34))';v=f'min(1,max(0,({z}-299)/66))'
    r=dict(adult=g,layer=f'({g})*({sm(u)})',curl=f'({g})*({sm(v)})',dormant=f'a<7.8 or {z}<=265');assert all(len(q)<256 for q in r.values());return r
def layer_author(bpy,c):
    S=bpy.context.scene;clock=bpy.data.objects[CLOCK];t=bpy.data.objects[TRUNK];assert S.frame_current==43 and len(S.objects)==6416 and bpy.data.collections.get(COLL)is None
    assert exact_root_arrays(t,c,True);living=bpy.data.materials[M.LIVING];mats=[M.outer_lamina(bpy,living),M.inside_or_rim(bpy,'inside'),M.inside_or_rim(bpy,'rim')];assert [q.name for q in mats]==[M.OUTER,M.INNER,M.RIM]
    coll=bpy.data.collections.new(COLL);S.collection.children.link(coll);gate,sid=V.group_check(bpy);records=[];grade=E7.P.grade_fun(*c['c']['source']['terrain']['ground']);NV=119;F=c['F'];A=c['A']
    for i,(row,poses)in enumerate(zip(c['rows'],A)):
        name=f'E8 thin natural cortex lamina {i:03d}';assert row['index']==i and bpy.data.objects.get(name)is None;mesh=bpy.data.meshes.new(name);mesh.from_pydata(poses[0].tolist(),[],F);mesh.update();assert (len(mesh.vertices),len(mesh.polygons))==(238,236)and [tuple(p.vertices)for p in mesh.polygons]==F and H(co(mesh.vertices).tobytes())==H(poses[0].tobytes())
        for ma in mats:mesh.materials.append(ma)
        role=np.asarray([1 if all(x<NV for x in f)else 0 if all(x>=NV for x in f)else 2 for f in F],'i4');mesh.polygons.foreach_set('material_index',role);mesh.polygons.foreach_set('use_smooth',role!=2)
        uv=np.asarray(row['exact_real_source_seat_uv'],'<f4');vec=np.concatenate((uv,uv));a=mesh.uv_layers.new(name=M.UV);corners=[v for f in F for v in f];a.data.foreach_set('uv',vec[corners].reshape(-1));uvcheck=np.empty(len(a.data)*2,'f4');a.data.foreach_get('uv',uvcheck);assert uvcheck.tobytes()==vec[corners].reshape(-1).tobytes()
        lip=f32(row['exact_physical_free_margin_weights']);rest=poses[1];fields={};fields['bark_rest_position']=attr(mesh,'bark_rest_position','FLOAT_VECTOR',rest);fields['E6 actual rest height above local soil']=attr(mesh,'E6 actual rest height above local soil','FLOAT',[float(z)-grade(float(x),float(y))for x,y,z in rest]);fields['peel_phase']=attr(mesh,'peel_phase','FLOAT',np.full(238,row['phase'],'f4'));fields['peel_lip']=attr(mesh,'peel_lip','FLOAT',np.r_[lip,lip]);assert not mesh.shape_keys
        o=bpy.data.objects.new(name,mesh);coll.objects.link(o);assert o.name==name and o.parent is None and o.matrix_world.is_identity;ks=[]
        for z,p in zip(('Basis','Same adult bole substrate','Living outer rind rise','True ragged free lamina curl'),poses):
            k=o.shape_key_add(name=z,from_mix=False);k.data.foreach_set('co',p.reshape(-1));ks.append(k);assert H(co(k.data).tobytes())==H(p.tobytes())
        K=mesh.shape_keys;assert K.use_relative;ks[1].relative_key=ks[0];ks[2].relative_key=ks[1];ks[3].relative_key=ks[2];expr=expressions(row['phase']);drv(K,'key_blocks["'+ks[1].name+'"].value',expr['adult'],clock,False);drv(K,'key_blocks["'+ks[2].name+'"].value',expr['layer'],clock,True);drv(K,'key_blocks["'+ks[3].name+'"].value',expr['curl'],clock,True)
        o.hide_viewport=False;mod=o.modifiers.new(MOD,'NODES');mod.node_group=gate;mod[sid]=True;mod.show_in_editmode=True;drv(o,mod.path_from_id()+'["'+sid+'"]',expr['dormant'],clock,True);drv(o,'hide_render',expr['dormant'],clock,True)
        records.append(dict(index=i,object=o.name,mesh=mesh.name,source_phase=row['phase'],actual_exact_local_mesh_pose_sha256s=[H(p.tobytes())for p in poses],actual_exact_source_attribute_sha256s=fields,actual_source_uv_corner_F32_sha256=H(uvcheck.tobytes()),actual_native_material_role_sha256=H(role.tobytes()),actual_exact_native_simple_driver_expressions=expr))
        if (i+1)%30==0:print('E8 actual physical local sheet source',i+1,flush=True)
    S.frame_set(43);bpy.context.view_layer.update();assert len(coll.objects)==120 and len(S.objects)==6536
    return dict(actual_new_real_native_double_layer_sheet_count=120,actual_all_new_native_physical_source_records=records,actual_shared_existing_real_geometry_empty_gate_unchanged=True,actual_new_native_material_graph_sha256={m.name:E7.shader_signature(m)for m in mats})
