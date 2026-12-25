"""E6 exact E5 native additive author + independent local readback.
Preserves all existing native axis, supports, organs, cameras, animations,
mesh geometry and clocks except the explicitly derived root and free-lip
shape key positions and bark/soil material layers. No render.
"""
import sys,json,hashlib,math,collections,struct
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import e6_surface as E,e6_material as M,e6_original_driver_ledger as Compat
TEXT='E6 · native local bark and rooted crest proof'
def H(b):return hashlib.sha256(b).hexdigest()
def f32(v):return np.asarray(v,dtype='<f4').tobytes()
def iv(v):return np.asarray(v,dtype='<i4').tobytes()
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def vec(p):
    a=np.empty(len(p)*3,dtype='f4');p.foreach_get('co',a);return a.reshape(-1,3)
def faces(m):return [tuple(p.vertices)for p in m.polygons]
def fh(F):return H(b''.join(iv((len(q),*q))for q in F))
def primitive(v):
    if v is None or isinstance(v,(str,int,float,bool)):return v
    if isinstance(v,set):return sorted(v)
    if hasattr(v,'bl_rna') and hasattr(v,'name_full'):return dict(rna_type=v.bl_rna.identifier,id_name=v.name_full)
    if hasattr(v,'to_list'):return v.to_list()
    if hasattr(v,'keys'):return {str(k):primitive(v[k])for k in v.keys()}
    if hasattr(v,'__iter__'):return [primitive(x)for x in v]
    return str(v)
def drivers(id):
    a=getattr(id,'animation_data',None)
    if a is None:return []
    result=[]
    for f in a.drivers:
        d=f.driver
        q=dict(path=f.data_path,index=f.array_index,driver_type=d.type,expression=d.expression,variables=[dict(name=v.name,type=v.type,target=[dict(id=t.id.name if t.id else None,path=t.data_path,bone=t.bone_target)for t in v.targets])for v in d.variables])
        Compat.assert_channel(id,f)
        result.append(q)
    return result
def action(id):
    a=getattr(id,'animation_data',None)
    if a is None or a.action is None:return None
    return dict(name=a.action.name,curves=[dict(path=f.data_path,index=f.array_index,keys=[dict(co=list(q.co),interpolation=q.interpolation,handle_left=list(q.handle_left),handle_right=list(q.handle_right))for q in f.keyframe_points])for f in a.action.fcurves])
def group_digest(group):
    # Modifier payloads use native node groups; record all explicit node
    # identity, values, socket/link endpoints and interface declarations.
    # Stable RNA names rather than process pointer addresses.
    if group is None:return None
    def socket(q):
        d=dict(name=q.name,identifier=q.identifier,type=q.bl_idname,enabled=q.enabled)
        if hasattr(q,'default_value'):d['default']=primitive(q.default_value)
        return d
    nodes=[]
    for n in group.nodes:
        row=dict(name=n.name,type=n.bl_idname,inputs=[socket(q)for q in n.inputs],outputs=[socket(q)for q in n.outputs])
        for k in ('operation','data_type','domain','input_type','mode','transform_space','vector_type','integer','boolean','string','active_index','is_active_output'):
            if hasattr(n,k):row[k]=primitive(getattr(n,k))
        if hasattr(n,'node_tree')and n.node_tree is not None:row['nested_group']=n.node_tree.name
        nodes.append(row)
    it=[]
    for v in group.interface.items_tree:
        z=dict(name=v.name,item_type=v.item_type)
        for k in ('identifier','socket_type','in_out','default_value','attribute_domain','hide_value','force_non_field'):
            if hasattr(v,k):z[k]=primitive(getattr(v,k))
        it.append(z)
    return H(js(dict(name=group.name,nodes=nodes,interface=it,links=[dict(from_node=l.from_node.name,from_socket=l.from_socket.identifier,to_node=l.to_node.name,to_socket=l.to_socket.identifier)for l in group.links],drivers=drivers(group),action=action(group))))
def modifier_signature(m,ngcache):
    # These are the two actual E5 source-supported modifier RNA types only.
    # HookModifier in stock Blender 4.3 cannot store IDProperties. A typed,
    # observed unsupported result is proof of absence, not a discarded field.
    assert m.type in ('NODES','HOOK'),(m.name,m.type)
    try:
        names=list(m.keys())
    except TypeError as err:
        assert m.type=='HOOK'and "doesn't support IDProperties" in str(err)
        ids=dict(supported=False,actual_rna_type=m.bl_rna.identifier,observed_state='RNA type rejects IDProperties enumeration')
    else:
        assert m.type=='NODES'
        ids=dict(supported=True,actual_rna_type=m.bl_rna.identifier,all_native_modifier_ID_properties={str(k):primitive(m[k])for k in names})
    # All applicable persistent scalar/vector/enum properties. Runtime-only
    # timing, active UI focus and RNA metadata do not define source geometry.
    excluded={'rna_type','is_active','execution_time','is_override_data','is_expanded'}
    values={}
    for p in m.bl_rna.properties:
        if p.identifier in excluded or p.type not in ('BOOLEAN','INT','FLOAT','STRING','ENUM'):continue
        values[p.identifier]=primitive(getattr(m,p.identifier))
    d=dict(name=m.name,type=m.type,actual_RNA_type=m.bl_rna.identifier,scalar_and_array_RNA_properties=values,IDProperties=ids)
    if m.type=='HOOK':
        d.update(object=m.object.name if m.object else None,vertex_group=m.vertex_group,inverse=[list(row)for row in m.matrix_inverse],assigned_vertex_indices=list(m.vertex_indices)if hasattr(m,'vertex_indices')else [])
        if hasattr(m,'falloff_curve')and m.falloff_curve is not None:
            f=m.falloff_curve;d['falloff_curve']=[[(list(p.location),p.handle_type)for p in c.points]for c in f.curves]
        assert m.object is not None and m.vertex_group and m.falloff_type=='NONE'
    else:
        n=m.node_group;assert n is not None
        if n.name not in ngcache:ngcache[n.name]=group_digest(n)
        d.update(node_group=n.name,actual_native_graph_sha256=ngcache[n.name])
    return d
def mesh_digest(o,trunk,peels):
    m=o.data;h=hashlib.sha256();h.update(vec(m.vertices).astype('<f4').tobytes());h.update(fh(faces(m)).encode())
    # Underlying source material slots change deliberately; polygon material
    # index is preserved everywhere except the actual existing 48 thin rind meshes.
    if o.name not in peels:h.update(iv([q.material_index for q in m.polygons]))
    keys=m.shape_keys
    if keys:
        h.update(js([dict(name=k.name,relative=k.relative_key.name,interpolation=k.interpolation,slider_min=k.slider_min,slider_max=k.slider_max,mute=k.mute,vertex_group=k.vertex_group)for k in keys.key_blocks]))
        h.update(js(drivers(keys)));h.update(js(action(keys)))
        for j,k in enumerate(keys.key_blocks):
            if (o==trunk or o.name in peels)and j==2:continue
            h.update(k.name.encode());h.update(vec(k.data).astype('<f4').tobytes())
    # Exact persistent station and anatomical data. New local grade attr is
    # intentionally outside original ledger; trunk rest updated only for its new root shape.
    known={'FLOAT':('value',1,'f4'),'FLOAT_VECTOR':('vector',3,'f4'),'INT':('value',1,'i4'),'BOOLEAN':('value',1,'?'),'FLOAT2':('vector',2,'f4'),'FLOAT_COLOR':('color',4,'f4'),'BYTE_COLOR':('color',4,'f4'),'INT8':('value',1,'i4')}
    for a in sorted(m.attributes,key=lambda x:x.name):
        if a.name=='position'or a.name.startswith('.')or a.name=='E6 actual rest height above local soil' or (o.name in peels and a.name=='material_index') or (o==trunk and a.name=='bark_rest_position'):continue
        assert a.data_type in known,(o.name,a.name,a.data_type)
        key,n,typ=known[a.data_type];arr=np.empty(len(a.data)*n,dtype=typ);a.data.foreach_get(key,arr)
        h.update(js([a.name,a.domain,a.data_type]));h.update(arr.tobytes())
    for a in m.uv_layers:
        q=np.empty(len(a.data)*2,dtype='f4');a.data.foreach_get('uv',q);h.update(a.name.encode());h.update(q.astype('<f4').tobytes())
    return h.hexdigest()
def ledger(bpy,trunk,peels):
    S=bpy.context.scene;h=hashlib.sha256();hmesh=hashlib.sha256();seen={};n=0;ngcache={};id_counts=collections.Counter()
    for o in sorted(S.objects,key=lambda x:x.name):
        q=dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,matrix=[list(r)for r in o.matrix_local],hide_render=o.hide_render,hide_viewport=o.hide_viewport,drivers=drivers(o),action=action(o),properties={str(k):primitive(o[k])for k in o.keys()if k not in ('E6 root surface revision','E6 lip surface revision')})
        if o.type=='CAMERA':q['camera']=dict(type=o.data.type,ortho=o.data.ortho_scale,lens=o.data.lens,sensor_fit=o.data.sensor_fit,clip_start=o.data.clip_start,clip_end=o.data.clip_end,shift_x=o.data.shift_x,shift_y=o.data.shift_y,action=action(o.data),drivers=drivers(o.data))
        if o.type=='LIGHT':q['light']=[o.data.type,o.data.energy,list(o.data.color)]
        q['modifier_sources']=[modifier_signature(m,ngcache)for m in o.modifiers]
        for x in q['modifier_sources']:id_counts[x['type']+(' supported IDProperties'if x['IDProperties']['supported']else ' RNA rejects IDProperties')]+=1
        h.update(js(q))
        if o.type=='MESH':
            key=o.data.name
            if key not in seen:seen[key]=mesh_digest(o,trunk,peels)
            hmesh.update(js([o.name,key,seen[key]]));n+=1
    q=dict(frame_current=S.frame_current,timeline=[S.frame_start,S.frame_end,S.render.fps],camera=S.camera.name,objects=len(S.objects),mesh_objects=n,unique_meshes=len(seen),same_scene_object_and_action_ledger_sha256=h.hexdigest(),all_original_mesh_source_data_ledger_sha256=hmesh.hexdigest(),actual_modifier_RNA_IDProperties_census=dict(id_counts),actual_original_native_modifier_group_sha256=ngcache)
    return q
def imagehash(im):
    assert im.packed_file and tuple(im.size)==(768,3072)and im.colorspace_settings.name=='Non-Color'
    p=np.empty(len(im.pixels),dtype='f4');im.pixels.foreach_get(p);return H(np.rint(p*255).astype(np.uint8).tobytes())
def context(bpy,oldproof,cache,localcache,expected):
    S=bpy.context.scene;assert S.frame_current==43 and S.camera.name=='Profile · same root in the whole portrait'and len([o for o in S.objects if 'native_axis_id'in o])==1336
    clock=bpy.data.objects['Clock · plant age apart from local weather'];trunk=bpy.data.objects['Wood continuous bole · shared annual rings']
    assert trunk['single_closed_trunk'] and trunk['integrated_root_plate']
    p=[bpy.data.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)];assert all(o['actual_longitudinal_peel']for o in p) 
    assert E.disk(cache)==E.E5_CACHE
    S0=json.loads(Path(cache).read_bytes());grade=E.grade_fun(*S0['terrain']['ground'])
    localcache=Path(localcache);cr=localcache/'cache-receipt.json';assert E.disk(cr)=='a777ea63e34158ad3b12c4f2037126299d07eab3cf491af8dd0b86e96f22b09d'
    receipt=json.loads(cr.read_bytes());assert receipt['source_E5_cache_sha256']==E.E5_CACHE and receipt['source_E6_pure_proof_sha256']=='e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57'
    raw={}
    for row in receipt['files']:
        name=row['name'];assert Path(name).name==name;p0=localcache/name;assert p0.is_file()and not p0.is_symlink();b=p0.read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'];raw[name]=b
    assert set(raw)=={'root-full.f32','rind-curls.f32','phase-primary.raw','phase-neighbor.raw'}
    root=np.frombuffer(raw['root-full.f32'],'<f4').reshape(22913,3);curl=np.frombuffer(raw['rind-curls.f32'],'<f4').reshape(48,902,3)
    A=np.frombuffer(raw['phase-primary.raw'],np.uint8).reshape(3072,768,4);B=np.frombuffer(raw['phase-neighbor.raw'],np.uint8).reshape(3072,768,4)
    role=[[1 if all(q<451 for q in f)else 0 if all(q>=451 for q in f)else 2 for f in b['faces']]for b in S0['blueprint']['ribbons']]
    proof=expected;assert H(f32(root))==proof['root']['new_root_full_sha256'] and [H(f32(x))for x in curl]==[x['actual_new_curl_key_sha256']for x in proof['peels']]
    assert [H(A.tobytes()),H(B.tobytes())]==[proof['pigment']['new_primary_sha256'],proof['pigment']['new_neighbor_sha256']]
    assert oldproof['verified'] and oldproof['sha256']==E.E5_CLEAN and oldproof['persistent_timed_axes']==1336
    origin=S0['blueprint'];native_report=json.loads(trunk['continuous_bole_report']);assert native_report==oldproof['bark_ribbon_visibility']['static_blueprint']
    assert [q.name for q in trunk.data.shape_keys.key_blocks]==['Young continuous skin','Mature radial cambium','Root plate follows real root extension']
    assert faces(trunk.data)==[tuple(q)for q in origin['faces']] and len(trunk.data.vertices)==22913
    K=list(trunk.data.shape_keys.key_blocks);assert f32(vec(K[0].data))==f32(origin['thin'])and f32(vec(K[1].data))==f32(origin['full']) and K[2].relative_key==K[1]
    for i,(o,b) in enumerate(zip(p,origin['ribbons'])):
        k=list(o.data.shape_keys.key_blocks);assert [x.name for x in k]==['Young continuous skin','Mature radial cambium','Local released bark curl']and k[2].relative_key==k[1]
        assert f32(vec(k[0].data))==f32(b['thin']) and f32(vec(k[1].data))==f32(b['full'])
        assert faces(o.data)==[tuple(x)for x in b['faces']] and abs(float(o['strip_clock_offset'])-b['phase']*365)<1e-7
    return S,clock,trunk,p,S0,grade,root,curl,role,A,B,proof
def install_grade_attr(m,grade):
    a=m.attributes['bark_rest_position'];v=np.empty(len(a.data)*3,dtype='f4');a.data.foreach_get('vector',v);v=v.reshape(-1,3)
    g=m.attributes.new('E6 actual rest height above local soil','FLOAT','POINT');h=np.asarray([float(z)-grade(float(x),float(y))for x,y,z in v],dtype='f4');g.data.foreach_set('value',h);return H(h.astype('<f4').tobytes())
def material_users(S,name):
    return sorted([o.name for o in S.objects if o.type=='MESH'and any(m and m.name==name for m in o.data.materials)])
def author(bpy,oldproof,cache,localcache,expected,out,receipt):
    assert E.disk(bpy.data.filepath)==E.E5_CLEAN and not out.exists()and not receipt.exists()
    S,clock,t,peels,Q,grade,root,curl,roles,A,B,proof=context(bpy,oldproof,cache,localcache,expected);old=Q['blueprint']
    assert f32(vec(t.data.shape_keys.key_blocks[2].data))==f32(old['root_full'])
    assert all(f32(vec(o.data.shape_keys.key_blocks[2].data))==f32(r['curl'])for o,r in zip(peels,old['ribbons']))
    pnames={o.name for o in peels};initial_native_driver_proof=Compat.catalog(bpy,False);before=ledger(bpy,t,pnames);oldmat=t.data.materials[0];oldrind=peels[0].data.materials[0]
    assert oldmat.name.startswith('E5 Rainbow eucalyptus')and oldrind.name.startswith('E5 thin dry peeling edge')
    old_users=material_users(S,oldmat.name);assert len(old_users)>=123 and not set(old_users)&Compat.owner_names
    oldmat.use_fake_user=True;oldrind.use_fake_user=True
    old_images=[bpy.data.images['E5 living cork · first local exposed phase and torn margins'],bpy.data.images['E5 neighbouring exposure phase · natural weather and overlap']]
    assert [imagehash(i)for i in old_images]==E.E5_PHASE
    for im in old_images:im.use_fake_user=True
    images=M.shared_images(bpy,A,B);col=M.living(bpy,images,clock);outer,inner,rim=[M.rind(bpy,clock,x)for x in ('outer','inner','rim')]
    t.data.shape_keys.key_blocks[2].data.foreach_set('co',root.astype('f4').reshape(-1))
    t.data.attributes['bark_rest_position'].data.foreach_set('vector',root.astype('f4').reshape(-1))
    t['E6 root surface revision']='Round crest only; original shared rim and every XY/outer endpoint unchanged.'
    done={}
    for name in old_users:
        o=bpy.data.objects[name];m=o.data
        if m.name not in done:
            assert oldmat in [q for q in m.materials]
            for j,x in enumerate(m.materials):
                if x==oldmat:m.materials[j]=col
            done[m.name]=install_grade_attr(m,grade)
    for i,o in enumerate(peels):
        k=o.data.shape_keys.key_blocks[2];k.data.foreach_set('co',curl[i].astype('f4').reshape(-1))
        assert len(o.data.materials)==1 and o.data.materials[0]==oldrind
        o.data.materials[0]=outer;o.data.materials.append(inner);o.data.materials.append(rim)
        for p,r in zip(o.data.polygons,roles[i]):p.material_index=r
        o['E6 lip surface revision']='True two physical cork layers and closed rim; only free curl shapes revised.'
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];oldground=ground.data.materials[0];assert oldground.name.startswith('E5 uneven humid forest loam')
    oldground.use_fake_user=True;ground.data.materials[0]=M.loam(bpy)
    bpy.context.view_layer.update()
    assert ledger(bpy,t,pnames)==before
    driver_proof=Compat.catalog(bpy,True)
    ignore=('actual_new_strict_simple_valid_count','actual_new_material_driver_source_sha256','actual_new_material_driver_source_rows')
    assert {k:v for k,v in driver_proof.items()if k not in ignore}=={k:v for k,v in initial_native_driver_proof.items()if k not in ignore}
    assert f32(vec(t.data.shape_keys.key_blocks[2].data))==f32(root) and all(f32(vec(o.data.shape_keys.key_blocks[2].data))==f32(x)for o,x in zip(peels,curl))
    assert [imagehash(i)for i in images]==[proof['pigment']['new_primary_sha256'],proof['pigment']['new_neighbor_sha256']]
    z=dict(scope='E6 exact additive E5 source; layered bark and real crest source, optics not accepted.',source_E5_clean_sha256=E.E5_CLEAN,source_E5_independent_reopen_sha256=E.E5_READBACK,source_E5_cache_sha256=E.E5_CACHE,source_E6_exact_local_cache_receipt_sha256='a777ea63e34158ad3b12c4f2037126299d07eab3cf491af8dd0b86e96f22b09d',actual_same_original_all_other_native_data=before,actual_original_and_new_complete_driver_native_proof=driver_proof,actual_new_root_shape_sha256=proof['root']['new_root_full_sha256'],actual_new_48_curl_sha256=[x['actual_new_curl_key_sha256']for x in proof['peels']],actual_new_packed_phase_image_sha256=[imagehash(i)for i in images],actual_original_packed_phase_image_sha256=E.E5_PHASE,actual_living_bark_material_users=old_users,new_grade_field_hashes_by_mesh=done,new_layer_materials=[outer.name,inner.name,rim.name],new_living_material=col.name,new_ground_material=ground.data.materials[0].name,old_living_material_retained=oldmat.name,old_rind_material_retained=oldrind.name,old_ground_material_retained=oldground.name,old_source_crown_and_organ_geometry_intact=True)
    assert bpy.data.texts.get(TEXT)is None;bpy.data.texts.new(TEXT).write(json.dumps(z,sort_keys=True))
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'}
    z.update(native_bytes=out.stat().st_size,native_sha256=E.disk(out))
    with receipt.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
def verify(bpy,oldproof,cache,localcache,expected,out):
    from mathutils import Vector
    S,clock,t,peels,Q,grade,root,curl,roles,A,B,proof=context(bpy,oldproof,cache,localcache,expected);z=json.loads(bpy.data.texts[TEXT].as_string())
    assert z['source_E5_clean_sha256']==E.E5_CLEAN and z['source_E5_cache_sha256']==E.E5_CACHE
    assert ledger(bpy,t,{o.name for o in peels})==z['actual_same_original_all_other_native_data']
    assert Compat.catalog(bpy,True)==z['actual_original_and_new_complete_driver_native_proof']
    assert f32(vec(t.data.shape_keys.key_blocks[2].data))==f32(root) and f32([tuple(v.vector)for v in t.data.attributes['bark_rest_position'].data])==f32(root)
    assert H(f32(vec(t.data.shape_keys.key_blocks[2].data)))==z['actual_new_root_shape_sha256']
    assert [imagehash(bpy.data.images[n])for n in M.IMG_NAMES]==z['actual_new_packed_phase_image_sha256']
    assert [imagehash(bpy.data.images[n])for n in ('E5 living cork · first local exposed phase and torn margins','E5 neighbouring exposure phase · natural weather and overlap')]==E.E5_PHASE
    for n in (z['old_living_material_retained'],z['old_rind_material_retained'],z['old_ground_material_retained']):assert bpy.data.materials[n].use_fake_user
    assert material_users(S,z['new_living_material'])==z['actual_living_bark_material_users']
    for n,h in z['new_grade_field_hashes_by_mesh'].items():
        m=bpy.data.meshes[n];g=m.attributes['E6 actual rest height above local soil'];a=np.empty(len(g.data),dtype='f4');g.data.foreach_get('value',a);assert H(a.astype('<f4').tobytes())==h
    living=t.data.materials[0];tree=living.node_tree;assert len([n for n in tree.nodes if n.type=='TEX_IMAGE'])==2 and sum(n.type=='MATH'and n.operation=='ARCTAN2'for n in tree.nodes)==2
    assert len([n for n in tree.nodes if n.type=='TEX_NOISE'])>=4 and any(n.type=='TEX_VORONOI'for n in tree.nodes) and any(n.type=='BUMP'for n in tree.nodes)
    assert all(q.driver.is_simple_expression and q.driver.is_valid for q in tree.animation_data.drivers)
    for i,o in enumerate(peels):
        k=o.data.shape_keys.key_blocks[2];assert f32(vec(k.data))==f32(curl[i])and H(f32(vec(k.data)))==z['actual_new_48_curl_sha256'][i]
        assert [q.name for q in o.data.materials]==z['new_layer_materials'] and [q.material_index for q in o.data.polygons]==roles[i]
        assert all(q.driver.is_valid and q.driver.is_simple_expression for m in o.data.materials for q in m.node_tree.animation_data.drivers)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];assert ground.data.materials[0].name==z['new_ground_material']
    # Actual retained old phase visibility and root extension at same ages/days.
    observations=[];old={q['frame']:q for q in oldproof['bark_ribbon_visibility']['native_time_observations']}
    for f in (43,85,241,261,423,506,593,672,696):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();C=clock.evaluated_get(dg);age=float(C['Years']);day=float(C['Day']);visible=[]
        for i,o in enumerate(peels):
            d=(day+float(o['strip_clock_offset']))%365;ev=o.evaluated_get(dg);assert bool(ev.hide_render)==bool(ev.hide_viewport)==(age<7.8 or d<299)
            if not ev.hide_render:visible.append(i)
        if f in old:assert age==old[f]['age'] and day==old[f]['day'] and len(visible)==old[f]['visible_ribbons']
        e=t.evaluated_get(dg);m=e.to_mesh();G=ground.evaluated_get(dg);a=-1.;b=-1.
        try:
            for j in Q['blueprint']['root_outer_ring']:
                p=e.matrix_world@m.vertices[j].co;hit,z0,_,_=G.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;a=max(a,p.z-z0.z)
            assert a<.006
            if age>=27.49:
                for j in sum(Q['blueprint']['root_new_loops'][:-1],[]):
                    p=e.matrix_world@m.vertices[j].co;hit,z0,_,_=G.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;b=max(b,p.z-z0.z)
                assert b>.05
        finally:e.to_mesh_clear()
        observations.append(dict(frame=f,age_years=age,local_day=day,actual_visible_peel_ids=visible,actual_root_tip_highest_above_grade_m=a,actual_mature_root_crest_m=b,exact_dormant_legacy_state=Compat.phase(bpy,dg)))
    S.frame_set(43);assert ledger(bpy,t,{o.name for o in peels})==z['actual_same_original_all_other_native_data']
    # Material camera/clock probe has not saved the scene.
    q=dict(z,independent_reopen=True,actual_root_peel_lifecycle_observations=observations,native_sha256=E.disk(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,oldproof,cache,localcache,pure,pin,actual_driver_diag,*out=sys.argv[sys.argv.index('--')+1:];assert E.disk(oldproof)==E.E5_READBACK and E.disk(cache)==E.E5_CACHE and E.disk(pure)==pin
    prior=json.loads(Path(oldproof).read_bytes());expected=json.loads(Path(pure).read_bytes());Compat.bind(bpy,Path(actual_driver_diag))
    if mode=='author':assert len(out)==2;author(bpy,prior,Path(cache),Path(localcache),expected,*map(Path,out))
    elif mode=='verify':assert len(out)==1;verify(bpy,prior,Path(cache),Path(localcache),expected,Path(out[0]))
    else:raise ValueError(mode)
