"""D10 actual native young Picea pungens from exact D9. Root-only bounded author.
All original source objects, 3110 axes, 5488 later sprays, 2379 directed
needles, seven root shapes, native camera/weather clocks and materials exact.
Only separate real measured juvenile twig geometry and additive trunk keys.
No render, no worker-native execution, no app edits.
"""
import sys,json,hashlib,math,collections,importlib.util
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE));sys.path.insert(1,str(BASE/'spruce-d9-juvenile-continuity-v1'))
import spruce_d10_interwhorl_source as P,spruce_d9_native_continuity_import_anchored as D
assert Path(P.__file__).resolve()==HERE/'spruce_d10_interwhorl_source.py' and Path(D.__file__).resolve()==BASE/'spruce-d9-juvenile-continuity-v1/spruce_d9_native_continuity_import_anchored.py'
V=D.V;N=D.N;SROOT=BASE/'colorado-blue-spruce';CACHE=SROOT/'d10-juvenile-interwhorl-expectations';PURE='b1499c9c562d6e8da0a83c3689192d696a0277af3a2e192a5736df6c31bb16ac'
ROOT=SROOT/'native-author-guarded-d10-interwhorl-optimized-v1';VERIFY_ROOT=SROOT/'native-reopen-d10-material-canonical-v1';DIAG=SROOT/'native-d10-material-canonical-diagnostic-v1/proof.json';MASTER=ROOT/'Colorado-Blue-Spruce-Native-D10.blend';AUTH=ROOT/'author-proof.json';TEXT='D10 · tiny interwhorl shoots and living taper';PREFIX='D10 natural juvenile bole taper '
def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def disk(p):return P.disk(p)
def progress(stage):print("D10 optimized "+stage,flush=True)
def source(bpy,new=False):
    progress("pin immutable native sources and cached source data")
    assert disk(D.MASTER)==P.D9 and disk(D.AUTH)==P.AUTHOR
    for name,h in [('verify-source',P.STOCK),('verify-root',P.ROOT),('verify-root-lifecycle',P.LIFE),('verify-needle',P.NEEDLE)]:assert disk(D.ROOT/name/'proof.json')==h
    assert disk(CACHE/'source-proof.json')==PURE;q=json.loads((CACHE/'source-proof.json').read_bytes());assert q['source_D9_native_sha256']==P.D9 and q['source_D9_stock_sha256']==P.STOCK and q['source_D9_f43_actual_RGB_sha256']==P.RGB
    raw={}
    for x in q['local_source_cache']:
        p=CACHE/x['name'];assert p.stat().st_size==x['bytes'] and disk(p)==x['sha256'];raw[x['name']]=p.read_bytes()
    progress('original D9 input authority');a=D.input_authority();progress('original D9 carrier context');c=N.carrier_context(bpy,D.NEEDLEPROOF,False);prior=json.loads(D.AUTH.read_bytes());assert c['S'].frame_current==43
    progress('5488 exact linked old sites and 60 carrier meshes');assert N.linked_source(bpy,c)==prior['actual_new_needle_native_records']['actual_exact_original_5488_linked_native_source_sha256'];N.compare_carriers(bpy,c,prior['actual_new_needle_native_records']['actual_60_original_native_carrier_meshes_retained'])
    progress('exact original D8/D9 shape records and frozen pure meshes');
    if not new:assert disk(bpy.data.filepath)==P.D9 and D.exact_old_and_new_shape_sources(bpy,c,a,True)['actual_all_original_D8_key_source_records_exact']
    plan=json.loads(raw['actual-interwhorl-shoot-meshes.json']);assert len(plan['actual_source_sites'])==len(plan['actual_individual_twig_meshes'])==q['actual_new_source_short_interwhorl_sites']==18
    assert plan['actual_source_sites']==q['actual_new_surface_sites']and sum(x['actual_needle_count']for x in plan['actual_source_sites'])==501
    assert H(f32([tuple(v.co)for v in c['proto'].data.vertices]))==q['actual_source_D9_original_24_vertex_needle_prototype_f32_sha256']
    return dict(c=c,a=a,prior=prior,q=q,raw=raw,plan=plan,S=c['S'],C=c['C'],trunk=c['trunk'])

# Full D9 canonical ledger, exact applicable source fields. The only new
# exclusion is the explicitly listed D10 additive trunk keys; all original
# keys/drivers, vertex attrs/materials/modifiers and native parents retained.
def exact_group_update(h,verts):
    # Same ordered byte stream as D9.inherited_mesh_hash and original
    # D10.normalized_mesh_hash: js(list of group-index,weight pairs) per vertex.
    # Empty rows are exactly b"[]"; batch consecutive rows without omitting
    # any vertex, then serialize each actual nonempty membership individually.
    empty=0
    for v in verts:
        g=v.groups
        if not len(g):
            empty+=1;continue
        if empty:h.update(b'[]'*empty);empty=0
        h.update(js([(q.group,float(q.weight))for q in g]))
    if empty:h.update(b'[]'*empty)
def normalized_mesh_hash(mesh,normalize=False):
    h=hashlib.sha256();h.update(js([mesh.name,len(mesh.vertices),len(mesh.edges),len(mesh.polygons),len(mesh.loops),[x.name_full if x else None for x in mesh.materials]]))
    D.hash_array(h,mesh.vertices,'co','f4',3);D.hash_array(h,mesh.edges,'vertices','i4',2);D.hash_array(h,mesh.loops,'vertex_index','i4')
    for k in ('loop_start','loop_total','material_index'):D.hash_array(h,mesh.polygons,k,'i4')
    D.hash_array(h,mesh.polygons,'use_smooth','?')
    exact_group_update(h,mesh.vertices)
    fields={'FLOAT':('value','f4',1),'FLOAT_VECTOR':('vector','f4',3),'INT':('value','i4',1),'BOOLEAN':('value','?',1),'FLOAT2':('vector','f4',2),'INT8':('value','i4',1),'FLOAT_COLOR':('color','f4',4),'BYTE_COLOR':('color','f4',4),'INT32_2D':('value','i4',2)}
    for a in sorted(mesh.attributes,key=lambda z:z.name):
        if a.name=='position'or a.name.startswith('.'):continue
        assert a.data_type in fields;prop,d,n=fields[a.data_type];h.update(js([a.name,a.domain,a.data_type,len(a.data)]));D.hash_array(h,a.data,prop,d,n)
    for a in mesh.uv_layers:h.update(a.name.encode());D.hash_array(h,a.data,'uv','f4',2)
    if mesh.shape_keys:
        K=mesh.shape_keys;keys=[k for k in K.key_blocks if not(normalize and k.name.startswith(PREFIX))];exclude=tuple(k.path_from_id('value')for k in K.key_blocks if k not in keys)
        h.update(js([K.name,K.use_relative,D.anim(K,exclude)]))
        for k in keys:h.update(js([k.name,k.relative_key.name,k.interpolation,float(k.slider_min),float(k.slider_max),bool(k.mute),k.vertex_group]));h.update(f32(V.coords(k)))
    return h.hexdigest()

def normalized_scene(bpy,x):
    S=x['S'];objects=hashlib.sha256();mesh=hashlib.sha256();seen={};mats=set();groups=set();n=0;roster=[]
    progress('full exhaustive original-scene comparison begin')
    for o in sorted((o for o in S.objects if 'd10_exact_interwhorl_host'not in o),key=lambda x:x.name):
        if n%2500==0:progress('hashed '+str(n)+' objects; unique mesh count '+str(len(seen)))
        dat=o.data;d=dat.name_full if dat else None;scalar=D.scalar;roster.append(o.name)
        info=[o.name,o.type,o.parent.name_full if o.parent else None,o.parent_type,o.parent_bone,d,scalar(o.location),o.rotation_mode,scalar(o.rotation_euler),scalar(o.rotation_quaternion),scalar(o.rotation_axis_angle),scalar(o.scale),scalar(o.delta_location),scalar(o.delta_rotation_euler),scalar(o.delta_rotation_quaternion),scalar(o.delta_scale),scalar(o.matrix_parent_inverse),bool(o.hide_render),bool(o.hide_viewport),[q.name_full for q in o.users_collection],{str(k):scalar(o[k])for k in o.keys()},D.anim(o),[(g.name,g.index)for g in o.vertex_groups]]
        mods=[]
        for m in o.modifiers:
            try:mprop={str(k):scalar(m[k])for k in m.keys()}
            except TypeError as err:assert "doesn't support IDProperties"in str(err);mprop={'actual_RNA_rejects_IDProperties':m.bl_rna.identifier}
            values={k:scalar(getattr(m,k))for k in ('show_viewport','show_render','show_in_editmode','show_on_cage','node_group','object','vertex_group','matrix_inverse','falloff_type','strength')if hasattr(m,k)}
            if getattr(m,'node_group',None):groups.add(m.node_group.name_full)
            mods.append([m.name,m.type,mprop,values])
        info.append(mods)
        if dat and o.type=='MESH':
            if d not in seen:seen[d]=normalized_mesh_hash(dat,o==x['trunk'])
            mesh.update(js([o.name,d,seen[d]]));mats.update(m.name_full for m in dat.materials if m)
        elif dat and o.type=='CAMERA':info.append([dat.type,dat.lens,dat.ortho_scale,dat.sensor_fit,dat.shift_x,dat.shift_y,dat.clip_start,dat.clip_end,D.anim(dat)])
        elif dat and o.type=='LIGHT':info.append([dat.type,float(dat.energy),list(dat.color),D.anim(dat)])
        objects.update(js(info));n+=1
    assert n==17555 and len(seen)==8813
    progress('object and mesh full source hashes complete; original graph signatures')
    material={name:V.graph_signature(bpy.data.materials[name].node_tree)if bpy.data.materials[name].use_nodes else js(list(bpy.data.materials[name].diffuse_color)).hex()for name in sorted(mats)};graphs={name:V.graph_signature(bpy.data.node_groups[name])for name in sorted(groups)}
    return dict(scene_object_count=n,actual_all_inherited_object_source_sha256=objects.hexdigest(),actual_all_inherited_mesh_source_sha256=mesh.hexdigest(),actual_inherited_unique_mesh_count=len(seen),actual_original_material_graphs=material,actual_original_native_modifier_groups=graphs,actual_all_original_object_names_sha256=H(js(roster)))

def taper_keys(bpy,x):
    o=x['trunk'];K=o.data.shape_keys.key_blocks;N0=len(K);old=V.knames(o);a0=H(js(D.anim(o.data.shape_keys)));blob=x['raw']['juvenile-bole-additive-pose.f32'];rows=x['q']['actual_source_new_taper_key_records'];basis=V.coords(K[0]);assert len(rows)==16 and len(basis)==9792
    for r in rows:
        a,b=r['offset_bytes'],r['bytes'];raw=blob[a:a+b];assert H(raw)==r['sha256']and raw[:64*12]==f32(basis[:64]);k=o.shape_key_add(name=r['key_name'],from_mix=False);k.relative_key=K[0];k.data.foreach_set('co',np.frombuffer(raw,'<f4'));V.driver(k,'value',r['driver_expression'],x['C']);assert H(f32(V.coords(k)))==r['sha256']
    result=dict(actual_original_key_count=N0,actual_original_keys_and_names=old,actual_original_driver_ledger_sha256=a0,actual_new_exact_keys=rows);return result

def verify_taper(x,receipt):
    o=x['trunk'];K=o.data.shape_keys.key_blocks;n=receipt['actual_original_key_count'];assert V.knames(o)[:n]==[tuple(x)for x in receipt['actual_original_keys_and_names']]and len(K)==n+len(receipt['actual_new_exact_keys'])
    keys=list(K)[n:];ex=tuple(k.path_from_id('value')for k in keys);assert H(js(D.anim(o.data.shape_keys,ex)))==receipt['actual_original_driver_ledger_sha256']
    d={f.data_path:f for f in o.data.shape_keys.animation_data.drivers};basis=V.coords(K[0]);assert receipt['actual_new_exact_keys']==x['q']['actual_source_new_taper_key_records']
    for k,r in zip(keys,receipt['actual_new_exact_keys']):
        z=V.coords(k);assert k.name==r['key_name']and k.relative_key==K[0]and H(f32(z))==r['sha256']and f32(z[:64])==f32(basis[:64]);drv=d[k.path_from_id('value')].driver;assert drv.expression==r['driver_expression']and drv.is_simple_expression and drv.is_valid and len(drv.variables)==1 and drv.variables[0].targets[0].id==x['C']and drv.variables[0].targets[0].data_path=='["Years"]'
    return keys,[d[k.path_from_id('value')]for k in keys]

def make_materials(bpy,x):
    # New minor living twigs only. Existing D9 material node trees untouched.
    cols=[(.20,.145,.093,1),(.082,.173,.153,1),(.112,.22,.196,1),(.152,.264,.235,1),(.19,.097,.048,1)];names=['young twig cortex','slate green needle','glaucous blue green needle','bright new wax needle','papery small vegetative bud'];out=[]
    for i,(name,col) in enumerate(zip(names,cols)):
        m=bpy.data.materials.new('D10 '+name);m.use_nodes=True;m.diffuse_color=col;g=m.node_tree;bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=col;bs.inputs['Roughness'].default_value=.68 if i in (0,4)else .57;bs.inputs['Specular IOR Level'].default_value=.24
        if i in (1,2,3):
            n=g.nodes.new('ShaderNodeAttribute');n.attribute_name='D10 organ birth';n.attribute_type='GEOMETRY';a=g.nodes.new('ShaderNodeValue');a.name='D10 actual plant age';V.driver(a.outputs[0],'default_value','a',x['C']);z=g.nodes.new('ShaderNodeMath');z.operation='SUBTRACT';g.links.new(a.outputs[0],z.inputs[0]);g.links.new(n.outputs['Fac'],z.inputs[1]);mp=g.nodes.new('ShaderNodeMapRange');mp.clamp=True;mp.interpolation_type='SMOOTHERSTEP';mp.inputs['From Min'].default_value=.01;mp.inputs['From Max'].default_value=.70;g.links.new(z.outputs[0],mp.inputs['Value']);r=g.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(col[0]*1.46,col[1]*1.35,col[2]*1.17,1);r.color_ramp.elements[1].color=col;g.links.new(mp.outputs[0],r.inputs['Fac']);g.links.new(r.outputs['Color'],bs.inputs['Base Color'])
        out.append(m)
    return out

def sock(n,k,input=True):
    a=[s for s in (n.inputs if input else n.outputs)if s.name==k and s.enabled and not getattr(s,'is_unavailable',False)];assert len(a)==1,(n.name,k);return a[0]
def twig_group(bpy,x,r):
    g=bpy.data.node_groups.new(r['name']+' live geometry','GeometryNodeTree');g.is_modifier=True
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');age=g.interface.new_socket(name='True plant age',in_out='INPUT',socket_type='NodeSocketFloat');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n=g.nodes.new;L=g.links.new;I=n('NodeGroupInput');O=n('NodeGroupOutput');a=I.outputs['True plant age']
    def att(name,typ):z=n('GeometryNodeInputNamedAttribute');z.data_type=typ;z.inputs['Name'].default_value=name;return z.outputs['Attribute']
    def put(node,j,s):
        if isinstance(s,(int,float)):node.inputs[j].default_value=s
        else:L(s,node.inputs[j])
    def mathnode(op,u,v):z=n('ShaderNodeMath');z.operation=op;put(z,0,u);put(z,1,v);return z.outputs[0]
    def mapnode(q,lo,hi):z=n('ShaderNodeMapRange');z.clamp=True;z.interpolation_type='SMOOTHSTEP';L(q,z.inputs['Value']);put(z,'From Min',lo);put(z,'From Max',hi);z.inputs['To Min'].default_value=0.;z.inputs['To Max'].default_value=1.;return sock(z,'Result',False)
    def scale(q,t):z=n('ShaderNodeVectorMath');z.operation='SCALE';L(q,z.inputs[0]);put(z,'Scale',t);return z.outputs['Vector']
    def vec(op,u,v):z=n('ShaderNodeVectorMath');z.operation=op;L(u,z.inputs[0]);L(v,z.inputs[1]);return z.outputs['Vector']
    born=att('D10 organ birth','FLOAT');end=att('D10 organ retirement','FLOAT');kind=att('D10 organ kind','INT');base=att('D10 exact organ surface seat','FLOAT_VECTOR')
    active=mathnode('MULTIPLY',mathnode('GREATER_THAN',a,born),mathnode('LESS_THAN',a,end));off=mathnode('SUBTRACT',1.,active)
    delete=n('GeometryNodeDeleteGeometry');delete.domain='POINT';L(I.outputs['Geometry'],delete.inputs['Geometry']);L(off,delete.inputs['Selection'])
    opening=mapnode(a,born,mathnode('ADD',born,.21));decay=mathnode('SUBTRACT',1.,mapnode(a,mathnode('SUBTRACT',end,.48),end));factor=mathnode('MULTIPLY',opening,decay);wood=mathnode('LESS_THAN',kind,.5);factor=mathnode('MAXIMUM',factor,wood)
    pos=n('GeometryNodeInputPosition').outputs['Position'];morph=vec('ADD',base,scale(vec('SUBTRACT',pos,base),factor))
    start=r['actual_birth_age_years'];full=r['actual_full_extension_age_years'];ret=r['actual_twigs_short_lived_under_original_later_crown_retire_age'];growth=mathnode('MULTIPLY',mapnode(a,start,full),mathnode('SUBTRACT',1.,mapnode(a,ret-1.4,ret)))
    # ObjectInfo evaluated in this real host child's local space, so trunk
    # Hook deformation and wind/age transforms carry all new geometry.
    OB=n('GeometryNodeObjectInfo');OB.transform_space='RELATIVE';OB.inputs['Object'].default_value=x['trunk'];OB.inputs['As Instance'].default_value=False
    points=n('GeometryNodeInputPosition').outputs['Position']
    def smp(i):
        z=n('GeometryNodeSampleIndex');z.data_type='FLOAT_VECTOR';z.domain='POINT';z.clamp=False;L(OB.outputs['Geometry'],z.inputs['Geometry']);L(points,sock(z,'Value'));z.inputs['Index'].default_value=i;return sock(z,'Value',False)
    u=r['actual_original_edge_fraction'];seat=vec('ADD',scale(smp(r['actual_original_surface_index0']),1-u),scale(smp(r['actual_original_surface_index1']),u));y=vec('ADD',seat,scale(morph,growth));s=n('GeometryNodeSetPosition');L(delete.outputs['Geometry'],s.inputs['Geometry']);L(y,s.inputs['Position']);L(s.outputs['Geometry'],O.inputs['Geometry']);return g,age.identifier

def group_signature(g):
    fields=('data_type','domain','mode','transform_space','clamp','operation','interpolation_type','input_type')
    return H(js([V.graph_signature(g),[(n.name,n.bl_idname,[(k,D.scalar(getattr(n,k)))for k in fields if hasattr(n,k)])for n in g.nodes]]))
def material_signature(m):
    return dict(graph=V.graph_signature(m.node_tree),actual_native_shader_drivers=D.anim(m.node_tree),diffuse=list(m.diffuse_color))
def source_mesh(bpy,x,r,p,mat,col):
    m=bpy.data.meshes.new(r['name']);m.from_pydata(p['vertices_m'],[],p['faces']);m.update();assert len(m.vertices)==p['native_vertex_count']and len(m.polygons)==p['native_face_count']and H(f32([tuple(v.co)for v in m.vertices]))==p['actual_exact_vertex_f32_sha256']
    for a in mat:m.materials.append(a)
    for f,i in zip(m.polygons,p['face_material_index']):f.material_index=i;f.use_smooth=i==0 or i==4
    for name,val,typ in [('D10 organ birth',p['actual_organ_birth'],'FLOAT'),('D10 organ retirement',p['actual_organ_retirement'],'FLOAT'),('D10 exact organ surface seat',p['actual_organ_base_m'],'FLOAT_VECTOR'),('D10 organ kind',p['actual_organ_kind'],'INT'),('D10 source vertex index',list(range(len(m.vertices))),'INT')]:V.attrs(m,name,val,typ)
    o=bpy.data.objects.new(r['name'],m);col.objects.link(o);o.parent=x['c']['rig'][r['actual_original_host_axis']];o.matrix_parent_inverse=Matrix.Identity(4);o.location=(0,0,0);o.rotation_mode='XYZ';o.rotation_euler=Matrix(r['actual_host_relative_axis_frame']).to_euler();o.scale=(1,1,1);o['d10_exact_interwhorl_host']=r['actual_original_host_axis'];o.hide_render=False;o.hide_viewport=False
    g,aid=twig_group(bpy,x,r);md=o.modifiers.new('Actual evaluated living original stem surface','NODES');md.node_group=g;md[aid]=0.;V.driver(o,md.path_from_id()+'["'+aid+'"]','a',x['C'])
    return o,dict(object=o.name,host=o.parent.name,mesh=m.name,group=g.name,age_identifier=aid,exact_native_mesh_sha256=D.inherited_mesh_hash(m),exact_native_group_sha256=group_signature(g),actual_new_point_source_count=len(m.vertices))

def material_exact(m,expected):
    # Full same values. D.anim uses nested tuples, receipt JSON uses lists;
    # JSON canonical encoding is exact, independently diagnosed on local
    # Blender. Explicit graph, diffuse, driver rows and full object equality.
    actual=material_signature(m)
    return actual['graph']==expected['graph'] and actual['diffuse']==expected['diffuse'] and js(actual['actual_native_shader_drivers'])==js(expected['actual_native_shader_drivers']) and js(actual)==js(expected)
def bind_material_diagnostic(diag,mp,ap):
    assert disk(DIAG)==diag;v=json.loads(DIAG.read_bytes())
    assert v['complete']and v['actual_original_native_source_unchanged'] and v['actual_native_material_and_driver_canonical_exact_tuple_list_only'] and v['native_sha256']==mp and v['source_author_sha256']==ap
    assert v['source_failed_verify_native_log_sha256']=='49ec12344e2c49d40b1b82d0432b74e0865a3a1ec32a1555532bedcf4ed0b7c1' and v['source_exact_original_raw_baseline_sha256']=='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff'
    a=json.loads(AUTH.read_bytes());m=a['actual_new_native_materials'];rows=v['actual_all_5_material_rows'];assert len(rows)==len(m)==5
    for q in rows:
        z=m[q['name']];assert q['actual_graph_equal'] and q['actual_diffuse_equal'] and q['actual_full_material_canonical_bytes_equal'] and q['actual_driver_canonical_bytes_equal'] and q['expected_full_material_canonical_sha256']==H(js(z))==q['actual_full_material_canonical_sha256']
    return v
def verify_twigs(bpy,x,a):
    rows=x['plan']['actual_source_sites'];pp=x['plan']['actual_individual_twig_meshes'];rec=a['actual_new_native_twigs'];assert all(material_exact(bpy.data.materials[name],row) for name,row in a['actual_new_native_materials'].items());assert len(rec)==len(rows)==18 and {o.name for o in x['S'].objects if 'd10_exact_interwhorl_host'in o}=={r['name']for r in rows}
    for r,p,z in zip(rows,pp,rec):
        o=bpy.data.objects[r['name']];assert z['object']==o.name and o.data.name==z['mesh']and o.parent==x['c']['rig'][r['actual_original_host_axis']]and o.parent.name==z['host']and o['d10_exact_interwhorl_host']==r['actual_original_host_axis'];assert o.matrix_parent_inverse.is_identity and tuple(o.location)==(0.,0.,0.)and tuple(o.scale)==(1.,1.,1.)and max(abs(o.rotation_euler.to_matrix()[i][j]-r['actual_host_relative_axis_frame'][i][j])for i in range(3)for j in range(3))<2e-6
        assert D.inherited_mesh_hash(o.data)==z['exact_native_mesh_sha256']and H(f32([tuple(v.co)for v in o.data.vertices]))==p['actual_exact_vertex_f32_sha256']and [list(f.vertices)for f in o.data.polygons]==p['faces']and [f.material_index for f in o.data.polygons]==p['face_material_index']
        assert len(o.modifiers)==1 and o.modifiers[0].node_group.name==z['group'];g=o.modifiers[0].node_group;assert group_signature(g)==z['exact_native_group_sha256'];ob=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo'];assert len(ob)==1 and ob[0].inputs['Object'].default_value==x['trunk']and ob[0].transform_space=='RELATIVE'
        ids=[n.inputs['Index'].default_value for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'];assert ids==[r['actual_original_surface_index0'],r['actual_original_surface_index1']]
        ds=o.animation_data.drivers;assert len(ds)==1 and ds[0].driver.expression=='a'and ds[0].driver.is_simple_expression and ds[0].driver.is_valid and ds[0].driver.variables[0].targets[0].id==x['C']and ds[0].driver.variables[0].targets[0].data_path=='["Years"]';assert not o.hide_render and not o.hide_viewport
    return True

def baseline_raw(bpy,mp,ap,prev,out):
    # Independently loaded exact immutable D9, same initial frame and full
    # legacy unmodified hash implementation. Do NOT use D9's old D8-normalized
    # acceptance hash; record actual current D9 with all its 60 remapped meshes.
    assert mp==P.D9 and ap==P.AUTHOR and prev=='-' and disk(Path(bpy.data.filepath))==mp and Path(bpy.data.filepath)==D.MASTER and disk(D.AUTH)==ap and disk(D.ROOT/'verify-source/proof.json')==P.STOCK
    assert not out.exists() and out==ROOT/'baseline-raw/proof.json'
    S=bpy.context.scene;assert S.frame_current==43 and not any('d10_exact_interwhorl_host'in o for o in S.objects) and not bpy.data.texts.get(TEXT)
    progress('independent unmodified full raw D9 original scene ledger')
    r=D.inherited_scene(bpy,{'S':S},{})
    assert r['scene_object_count']==17555 and r['actual_inherited_unique_mesh_count']==8813
    names=sorted(o.name for o in S.objects);assert len(names)==len(set(names))==17555
    r['actual_all_original_object_names_sha256']=H(js(names))
    assert disk(D.MASTER)==mp and disk(D.AUTH)==ap and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q=dict(complete=True,mode='baseline-raw',native_sha256=mp,author_sha256=ap,previous_source_sha256=prev,source_D9_independent_stock_sha256=P.STOCK,source_D10_pure_sha256=PURE,actual_exact_full_raw_D9_ledger_with_roster=r)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    progress('independent original D9 full baseline complete')
def author(bpy,x,prev):
    assert not MASTER.exists()and not AUTH.exists()and not bpy.data.texts.get(TEXT)
    bp=ROOT/'baseline-raw/proof.json';assert disk(bp)==prev
    q=json.loads(bp.read_bytes());assert q['complete'] and q['mode']=='baseline-raw' and q['native_sha256']==P.D9 and q['author_sha256']==P.AUTHOR and q['source_D9_independent_stock_sha256']==P.STOCK and q['source_D10_pure_sha256']==PURE and q['previous_source_sha256']=='-'
    before=q['actual_exact_full_raw_D9_ledger_with_roster'];assert before['scene_object_count']==len(x['S'].objects)==17555 and before['actual_inherited_unique_mesh_count']==8813 and before['actual_all_original_object_names_sha256']==H(js(sorted(o.name for o in x['S'].objects)))
    assert disk(Path(bpy.data.filepath))==P.D9
    progress('exact pinned original D9 pre-mutation ledger bound; add 16 taper keys')
    t=taper_keys(bpy,x);col=bpy.data.collections.new('D10 actual early minor interwhorl twigs');x['S'].collection.children.link(col);m=make_materials(bpy,x);rec=[]
    progress('authoring exact 18 separate small twigs')
    for r,p in zip(x['plan']['actual_source_sites'],x['plan']['actual_individual_twig_meshes']):
        o,z=source_mesh(bpy,x,r,p,m,col);rec.append(z)
        if len(rec)%3==0:progress('authored exact '+str(len(rec))+' twigs')
    progress('update actual scene and prove exact new taper key bytes');x['S'].frame_set(43);bpy.context.view_layer.update();verify_taper(x,t);assert normalized_scene(bpy,x)==before and V.timing_ledger(bpy)==x['c']['oldauthor']['actual_preserved_timing_parent_camera_sha256'];progress('full exhaustive scene matched independently measured pre-mutation raw ledger; repeat original linked source');assert N.linked_source(bpy,x['c'])==x['prior']['actual_new_needle_native_records']['actual_exact_original_5488_linked_native_source_sha256']
    z=dict(scope='D10 distinct juvenile Picea pungens source; actual visual separate.',source_D9_sha256=P.D9,source_D9_stock_sha256=P.STOCK,source_D9_optic_RGB_sha256=P.RGB,source_D10_pure_sha256=PURE,actual_original_D9_full_normalized_scene=before,actual_independent_full_raw_D9_baseline_sha256=prev,actual_exact_original_timing=x['c']['oldauthor']['actual_preserved_timing_parent_camera_sha256'],actual_new_taper_keys=t,actual_new_native_twigs=rec,actual_new_native_materials={v.name:material_signature(v)for v in m},actual_new_individual_needle_count=501,actual_orig_D9_roots_2379_needle_sites_3110_axes_5488_adult_sprays_remain_exact=True,actual_original_source_geometry_not_overwritten=True)
    progress('verify every native new twig, graph, material, parent and driver before save');assert verify_twigs(bpy,x,z)and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False);bpy.data.texts.new(TEXT).write(json.dumps(z,sort_keys=True));bpy.context.preferences.filepaths.save_version=0;progress('save exact new native master');assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=disk(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')

def world_trunk(bpy,x):
    e=x['trunk'].evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();assert len(m.vertices)==9792;pts=np.asarray([tuple(e.matrix_world@v.co)for v in m.vertices],dtype='f8');faces=[tuple(f.vertices)for f in m.polygons];e.to_mesh_clear();return pts,faces

def prove_taper(bpy,x,a,frame):
    S=x['S'];S.frame_set(frame);bpy.context.view_layer.update();age=float(x['C'].evaluated_get(bpy.context.evaluated_depsgraph_get())['Years']);keys,drivers=verify_taper(x,a['actual_new_taper_keys']);vals=[k.value for k in keys];assert max(abs(v-P.D8.weight(i,age))for i,v in enumerate(vals))<3e-6
    new,F=world_trunk(bpy,x);initial=H(f32(new));assert all(not d.mute for d in drivers)
    # Independent original-D9 comparison on the same loaded source, in
    # memory only. Restore exact new driver values and world geometry;
    # neither the new nor original master is written by verification.
    try:
        for k,d in zip(keys,drivers):d.mute=True;k.value=0.
        x['trunk'].data.shape_keys.update_tag();S.frame_set(frame);bpy.context.view_layer.update();old,F0=world_trunk(bpy,x);assert F==F0
    finally:
        for d in drivers:d.mute=False
        x['trunk'].data.shape_keys.update_tag();S.frame_set(frame);bpy.context.view_layer.update()
    restored,_=world_trunk(bpy,x);assert H(f32(restored))==initial and max(abs(k.value-v)for k,v in zip(keys,vals))<2e-6
    A=old.reshape(-1,32,3);B=new.reshape(-1,32,3);cent=float(np.max(np.linalg.norm(A.mean(1)-B.mean(1),axis=1)));base=float(np.max(np.linalg.norm(old[:64]-new[:64],axis=1)));assert cent<4e-6 and base<2e-7
    radii=np.mean(np.linalg.norm(A-A.mean(1)[:,None,:],axis=2),axis=1);r2=np.mean(np.linalg.norm(B-B.mean(1)[:,None,:],axis=2),axis=1)
    if frame==43:assert .002<r2[12]<radii[12]*.83 and .0035<radii[12]<.005
    if age>=19.5:assert np.array_equal(old,new)and all(v==0. for v in vals)
    return dict(frame=frame,age_years=age,actual_original_64_root_socket_vertices_error_m=base,actual_all_306_ring_center_nonmovement_m=cent,actual_source_D9_same_clock_old_world_sha256=H(f32(old)),actual_D10_world_sha256=initial,actual_mid_ring_12_old_radius_m=float(radii[12]),actual_mid_ring_12_new_radius_m=float(r2[12]),actual_original_mature_geometry_exact=age>=19.5,actual_native_new_16_key_values=vals)

def smooth(x):return P.smooth(x)
def prove_twigs(bpy,x,a,f):
    S=x['S'];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();C=x['C'].evaluated_get(dg);age=float(C['Years']);day=float(C['Day']);w,F=world_trunk(bpy,x);tree=BVHTree.FromPolygons(w.tolist(),F,all_triangles=False,epsilon=0.);out=[];total=opened=count=0;error=0.
    for r,p,z in zip(x['plan']['actual_source_sites'],x['plan']['actual_individual_twig_meshes'],a['actual_new_native_twigs']):
        o=bpy.data.objects[r['name']];ev=o.evaluated_get(dg);m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg);start=r['actual_birth_age_years'];full=r['actual_full_extension_age_years'];ret=r['actual_twigs_short_lived_under_original_later_crown_retire_age'];g=smooth((age-start)/(full-start))*(1-smooth((age-(ret-1.4))/1.4));u=float(np.float32(r['actual_original_edge_fraction']));seat=Vector((1-u)*w[r['actual_original_surface_index0']]+u*w[r['actual_original_surface_index1']]);ids=[i for i,(b,e) in enumerate(zip(p['actual_organ_birth'],p['actual_organ_retirement']))if float(np.float32(b))<age<float(np.float32(e))];live=start<age<ret
        try:
            if not ids:assert len(m.vertices)==len(m.polygons)==0;continue
            idx=m.attributes['D10 source vertex index'];assert len(idx.data)==len(m.vertices)==len(ids)and {q.value for q in idx.data}==set(ids);assert live;count+=1
            mat=ev.matrix_world.to_3x3();scale=ev.matrix_world.to_scale();assert max(abs(float(v)-1.)for v in scale)<3e-5
            pts={q.value:ev.matrix_world@vv.co for q,vv in zip(idx.data,m.vertices)};err=0.
            for i in ids:
                b,e=float(np.float32(p['actual_organ_birth'][i])),float(np.float32(p['actual_organ_retirement'][i]));kind=p['actual_organ_kind'][i];factor=1. if kind==0 else smooth((age-b)/.21)*(1-smooth((age-e+.48)/.48));base=Vector(p['actual_organ_base_m'][i]);v=Vector(p['vertices_m'][i]);expected=seat+mat@(g*(base+(v-base)*factor));err=max(err,(pts[i]-expected).length)
            assert err<6e-6,(f,o.name,err);error=max(error,err)
            # A real physical overlap into the old trunk, not a point-only
            # parent or floating branch. The first eight ring vertices are
            # actually inside the source surface with a tiny curved collar.
            center=sum((pts[i]for i in range(8)),Vector((0.,0.,0.)))/8;near,norm,_,dist=tree.find_nearest(center);inside=float((center-near).dot(norm));assert near is not None and (center-seat).length>0 and inside<-max(.000002,r['actual_twig_base_radius_m']*.14*g) and dist<.002
            ns=0;no=0;maxlen=0.
            for n in p['actual_real_source_needle_sites']:
                i=n['vertex_start']
                if i not in pts:continue
                assert set(range(i,i+24))<=set(pts);ns+=1;needle_base=sum((pts[j]for j in range(i,i+4)),Vector((0,0,0)))/4;tip=sum((pts[j]for j in range(i+20,i+24)),Vector((0,0,0)))/4;L=(needle_base-tip).length;maxlen=max(maxlen,L);assert L<.025
                if L>.005:no+=1
                # Same actual twig edge station and opening source.
                k=n['actual_source_twig_ring_side'];j0=n['actual_source_twig_ring0']*8+k;j1=n['actual_source_twig_ring1']*8+k;target=pts[j0].lerp(pts[j1],n['actual_source_twig_ring_fraction']);assert (needle_base-target).length<4e-6
            total+=ns;opened+=no;out.append(dict(object=o.name,actual_support_vertex_ids=[r['actual_original_surface_index0'],r['actual_original_surface_index1']],actual_native_realized_vertices=len(m.vertices),actual_exact_source_point_reconstruction_max_m=err,actual_proximal_collar_inside_source_signed_m=inside,actual_native_needles=ns,actual_native_opened_needles=no,actual_native_largest_individual_length_m=maxlen))
        finally:ev.to_mesh_clear()
    if f in (1,43,85,241,593):
        q=min(x['q']['actual_new_shoot_phenology_observations'],key=lambda q:abs(q['age_years']-age));assert abs(q['age_years']-age)<3e-5 and count==q['actual_distinct_interwhorl_minor_shoot_count']and total==q['actual_individual_needle_count']and opened==q['actual_individual_open_needle_count'],(f,count,total,opened,q)
    if age>=19.5:assert count==total==0
    return dict(frame=f,age_years=age,day=day,actual_real_small_wood_shoot_count=count,actual_individual_new_needles=total,actual_individual_new_open_needles=opened,actual_all_real_source_seats_and_surface_error_m=error,actual_native_shoot_rows=out)

def independent(bpy,x,mode,mp,ap,prev,out,diag):
    bind_material_diagnostic(diag,mp,ap)
    assert disk(MASTER)==mp and disk(AUTH)==ap and Path(bpy.data.filepath)==MASTER and not out.exists();q=json.loads(AUTH.read_bytes());assert q['native_sha256']==mp and all(q[k]==v for k,v in json.loads(bpy.data.texts[TEXT].as_string()).items());bp=ROOT/'baseline-raw/proof.json';assert disk(bp)==q['actual_independent_full_raw_D9_baseline_sha256'] and json.loads(bp.read_bytes())['actual_exact_full_raw_D9_ledger_with_roster']==q['actual_original_D9_full_normalized_scene'];verify_taper(x,q['actual_new_taper_keys']);verify_twigs(bpy,x,q)
    if mode=='verify-source':assert prev=='-';assert normalized_scene(bpy,x)==q['actual_original_D9_full_normalized_scene'];result=dict(actual_all_old_D9_source_normalized_exact=True,actual_all_new_native_twig_meshes_and_driver_source_exact=True,actual_old_source_roster_and_full_parent_clock_exact=True)
    else:
        p=VERIFY_ROOT/'verify-source/proof.json';assert disk(p)==prev and json.loads(p.read_bytes())['native_sha256']==mp and json.loads(p.read_bytes())['complete'] and json.loads(p.read_bytes())['actual_material_canonical_diagnostic_sha256']==diag
        if mode=='verify-young':
            result=dict(actual_native_young_taper=[prove_taper(bpy,x,q,f)for f in (1,43,85)],actual_native_young_interwhorl=[prove_twigs(bpy,x,q,f)for f in (1,43,85)])
        elif mode=='verify-mature':
            result=dict(actual_native_mature_taper=[prove_taper(bpy,x,q,f)for f in (241,423,593)],actual_native_mature_new_geometry_physically_absent=[prove_twigs(bpy,x,q,f)for f in (241,423,593)])
        elif mode=='verify-original-needle':result=N.lifecycle(bpy,x['c'],x['prior']['actual_new_needle_native_records'])
        elif mode=='verify-original-root':
            result=dict(actual_original_D9_f43_root=D.root_native_pose(bpy,x['c'],x['a'],x['prior']['actual_new_root_native_shape_records'],43,True))
        else:raise ValueError(mode)
    x['S'].frame_set(43);bpy.context.view_layer.update();assert V.timing_ledger(bpy)==q['actual_exact_original_timing']and disk(D.MASTER)==P.D9 and disk(MASTER)==mp and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    result.update(complete=True,mode=mode,native_sha256=mp,author_sha256=ap,original_D9_native_sha256=P.D9,source_pure_sha256=PURE,previous_source_sha256=prev,actual_material_canonical_diagnostic_sha256=diag)
    with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,mp,ap,prev,diag,out=sys.argv[sys.argv.index('--')+1:];out=Path(out)
    progress('existing actual native opened; corrected independent '+mode)
    assert mode in ('verify-source','verify-young','verify-mature','verify-original-needle','verify-original-root') and out==VERIFY_ROOT/mode/'proof.json'
    independent(bpy,source(bpy,True),mode,mp,ap,prev,out,diag)
