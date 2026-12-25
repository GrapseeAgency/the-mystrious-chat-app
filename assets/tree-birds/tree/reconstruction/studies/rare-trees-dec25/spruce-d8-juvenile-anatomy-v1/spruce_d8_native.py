"""D8 additive actual native juvenile cambium and true single-needle seats.
Original D7 source is opened read-only; only a new native checkpoint is saved.
No Blender launch here; only a separately reviewed guarded author may execute.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix,Euler
sys.dont_write_bytecode=True
BASE=Path('/workspace/shared/rare-trees-dec25')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(1,str(BASE/'colorado-blue-spruce/revision-d6/Source'))
import spruce_d8_geometry as D8
import spruce_juvenile_d6 as JR
from architecture import build
from continuity_wood import blueprint,branch_geometry
PROOF='2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051'
TEXT='D8 · living juvenile cambium, needles and mature source continuity'
OLD_G='D6 · actual live juvenile cambium'
NEW_G='D8 · actual evaluated wood surface and juvenile needles'
BARK='D8 living juvenile wood, exact old adult shader'
NEEDLE='D8 living juvenile individual needle tissue'
PROTO='D8 exact individual needle prototype'
D7_BASENAME='Colorado-Blue-Spruce-Native-D7.blend'
ROOTPROOF=BASE/'colorado-blue-spruce/native-author-guarded-d7/source-root-proof.json'
def coords(k):
    q=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',q);return q.reshape(-1,3)
def f32(a):return np.asarray(a,dtype='<f4').tobytes()
def H(x):return hashlib.sha256(x).hexdigest()
def driver(o,p,expr,C):
    d=o.driver_add(p).driver;d.type='SCRIPTED';d.expression=expr
    v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=C;v.targets[0].data_path='["Years"]'
    return d
def attrs(m,n,values,typ='FLOAT'):
    a=m.attributes.new(n,typ,'POINT')
    a.data.foreach_set('vector' if typ=='FLOAT_VECTOR'else'value',np.asarray(values,dtype='f4' if typ!='INT'else'i4').reshape(-1))
    return a
def sources(proofdir):
    p=Path(proofdir);assert D8.disk(p/'source-proof.json')==PROOF
    P=json.loads((p/'source-proof.json').read_bytes());q={}
    assert P['source_D7_native_sha256']==D8.D7 and P['source_selected_early_arms_and_roots']==156 and P['new_source_additive_actual_single_needles']==1635
    for r in P['local_cache']:
        b=(p/r['name']).read_bytes();assert len(b)==r['bytes']and H(b)==r['sha256'];q[r['name']]=b
    rows=json.loads(q['additive-single-needle-sites.json']);assert sum(map(len,rows.values()))==1635
    return P,q['juvenile-shape-keys.f32'],{int(k):v for k,v in rows.items()}
def knames(o):return [(q.name,H(f32(coords(q))))for q in o.data.shape_keys.key_blocks]
def source_key_records(proof,blob):
    offset=0;out={}
    for q in proof['source_actual_additive_key_records']:
        assert q['native_object'] not in out and len(q['keys'])==len(D8.AGES)-1
        for j,k in enumerate(q['keys']):
            assert k['index']==j and k['age']==D8.AGES[j] and k['driver_expression']==D8.expr(j)
            a,b=k['offset_bytes'],k['bytes'];assert a==offset and b==q['vertices']*12
            assert H(blob[a:a+b])==k['sha256'];offset+=b
        out[q['native_object']]=q
    assert offset==len(blob)
    return out
def old_key_count(o):
    K=o.data.shape_keys.key_blocks
    n=next((i for i,k in enumerate(K)if k.name.startswith('D8 living cambium correction')),len(K))
    return n
def install_keys(bpy,proof,blob,C):
    original={}
    for name,q in source_key_records(proof,blob).items():
        o=bpy.data.objects[name];K=o.data.shape_keys.key_blocks;assert len(K)==old_key_count(o) and H(f32(coords(K[0])))==q['original_basis_sha256'] and len(K[0].data)==q['vertices']
        original[name]=knames(o)
        for h in q['keys']:
            k=o.shape_key_add(name=h['key_name'],from_mix=False);k.relative_key=K[0]
            a,b=h['offset_bytes'],h['bytes'];k.data.foreach_set('co',np.frombuffer(blob[a:a+b],'<f4'))
            assert H(f32(coords(k)))==h['sha256']
            driver(k,'value',h['driver_expression'],C)
        assert knames(o)[:len(original[name])]==original[name]
    return original
def verify_keys(bpy,proof,blob,C,original):
    expected=source_key_records(proof,blob)
    assert set(expected)==set(original)
    found={o.name for o in bpy.context.scene.objects if o.type=='MESH'and o.data.shape_keys and old_key_count(o)<len(o.data.shape_keys.key_blocks)}
    assert found==set(expected)
    for name,q in expected.items():
        o=bpy.data.objects[name];K=o.data.shape_keys.key_blocks;n=old_key_count(o);assert n==len(original[name])and knames(o)[:n]==[tuple(a)for a in original[name]]
        assert H(f32(coords(K[0])))==q['original_basis_sha256'] and len(K)==n+len(q['keys'])
        fs={fc.data_path:fc.driver for fc in o.data.shape_keys.animation_data.drivers}
        for k,row in zip(list(K)[n:],q['keys']):
            assert k.name==row['key_name'] and k.relative_key==K[0]and H(f32(coords(k)))==row['sha256']
            d=fs['key_blocks["'+k.name+'"].value'];assert d.is_valid and d.is_simple_expression and d.expression==row['driver_expression'] and len(d.variables)==1
            v=d.variables[0];assert v.name=='a'and v.type=='SINGLE_PROP'and v.targets[0].id==C and v.targets[0].data_path=='["Years"]'
    return expected
def local_pose(o,age):
    K=o.data.shape_keys.key_blocks;A=coords(K[0]).astype('f8');out=A.copy();n=old_key_count(o)
    for i,k in enumerate(list(K)[1:],1):
        value=float(k.value)
        if i>=n:
            want=D8.weight(i-n,age);assert abs(value-want)<3e-6,(o.name,k.name,value,want)
            if age>=19.5:assert value==0.
        if value!=0.:out+=(coords(k).astype('f8')-coords(k.relative_key).astype('f8'))*value
    return out
def atom(x):
    if isinstance(x,(int,str,bool,float))or x is None:return x
    try:return tuple(float(v)for v in x)
    except (TypeError,ValueError):return str(type(x))
def graph_signature(g,names=None,without_surface=False):
    ids=set(n.name for n in g.nodes)if names is None else set(names)
    a=[]
    fields=('operation','blend_type','attribute_type','attribute_name','feature','voronoi_dimensions','vector_type','convert_from','convert_to','interpolation_type','clamp','distribution','noise_dimensions','normalize')
    for n in sorted((n for n in g.nodes if n.name in ids),key=lambda n:n.name):
        row=[n.name,n.bl_idname,[(q,atom(getattr(n,q)))for q in fields if hasattr(n,q)]]
        row.append([(s.identifier,s.bl_idname,atom(s.default_value))for s in n.inputs if hasattr(s,'default_value')])
        if hasattr(n,'color_ramp'):row.append([n.color_ramp.interpolation,[(float(e.position),tuple(e.color))for e in n.color_ramp.elements]])
        a.append(row)
    links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links if l.from_node.name in ids and l.to_node.name in ids and not(without_surface and l.to_node.type=='OUTPUT_MATERIAL' and l.to_socket.name=='Surface'))
    return H(json.dumps([a,links],sort_keys=True,separators=(',',':')).encode())
def young_bark(bpy,old,C):
    mat=old.copy();mat.name=BARK;g=mat.node_tree
    old_names=sorted(n.name for n in old.node_tree.nodes)
    core=graph_signature(old.node_tree,old_names,True);assert graph_signature(g,old_names,True)==core
    out=next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL');surface=out.inputs['Surface'];assert len(surface.links)==1
    original=surface.links[0].from_socket;g.links.remove(surface.links[0])
    def n(typ,label):z=g.nodes.new(typ);z.label='D8 '+label;return z
    def put(z,s):g.links.new(z,s)if not isinstance(z,(float,int,tuple))else setattr(s,'default_value',z)
    def maths(op,a,b):
        z=n('ShaderNodeMath',op);z.operation=op;put(a,z.inputs[0]);put(b,z.inputs[1]);return z.outputs[0]
    def ramp(a,points,label):
        z=n('ShaderNodeValToRGB',label);z.color_ramp.interpolation='EASE';el=z.color_ramp.elements
        el[0].position,el[0].color=points[0];el[1].position,el[1].color=points[-1]
        for x,c in points[1:-1]:el.new(x).color=c
        put(a,z.inputs['Fac']);return z.outputs['Color']
    age=n('ShaderNodeValue','same existing age clock');driver(age.outputs[0],'default_value','a',C)
    a=age.outputs[0]
    gain=n('ShaderNodeMapRange','age-mature exact fade');gain.clamp=True;gain.interpolation_type='SMOOTHERSTEP';put(a,gain.inputs['Value']);gain.inputs['From Min'].default_value=5.;gain.inputs['From Max'].default_value=19.5;gain.inputs['To Min'].default_value=1.;gain.inputs['To Max'].default_value=0.
    rest=n('ShaderNodeAttribute','original immutable bark coordinates');rest.attribute_type='GEOMETRY';rest.attribute_name='spruce_skin_rest_position'
    tissue=n('ShaderNodeAttribute','actual cambial tissue start');tissue.attribute_type='GEOMETRY';tissue.attribute_name='spruce_skin_tissue_start_y'
    v=n('ShaderNodeVectorMath','elongated living cork grain');v.operation='MULTIPLY';put(rest.outputs['Vector'],v.inputs[0]);v.inputs[1].default_value=(1.,1.,.42)
    def noise(coord,scale,detail,label):
        z=n('ShaderNodeTexNoise',label);z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=detail;z.inputs['Roughness'].default_value=.63;put(coord,z.inputs['Vector']);return z.outputs['Fac']
    mott=noise(v.outputs['Vector'],34.,2.9,'subtle irregular warm and green-brown tissue')
    grain=noise(v.outputs['Vector'],185.,2.1,'metric juvenile thin grain')
    shades=ramp(mott,[(0.,(.055,.054,.027,1)),(.28,(.108,.086,.042,1)),(.57,(.175,.129,.078,1)),(.81,(.245,.188,.113,1)),(1.,(.302,.246,.16,1))],'thin warm young bark rather than pale plaster')
    fresh=ramp(mott,[(0.,(.079,.102,.039,1)),(.48,(.159,.181,.074,1)),(1.,(.251,.264,.108,1))],'recent soft shoot bark')
    local=n('ShaderNodeMapRange','new soft twig to mature juvenile cortex');local.clamp=True;local.interpolation_type='SMOOTHERSTEP';put(maths('SUBTRACT',a,tissue.outputs['Fac']),local.inputs['Value']);local.inputs['From Min'].default_value=.22;local.inputs['From Max'].default_value=2.2
    mix=n('ShaderNodeMixRGB','individual living tissue ages');put(local.outputs[0],mix.inputs[0]);put(fresh,mix.inputs[1]);put(shades,mix.inputs[2])
    p=n('ShaderNodeBsdfPrincipled','thin young cortex');put(mix.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.69;p.inputs['Specular IOR Level'].default_value=.23
    bump=n('ShaderNodeBump','shallow fine cork only');bump.inputs['Distance'].default_value=.000073;bump.inputs['Strength'].default_value=.18;put(grain,bump.inputs['Height']);put(bump.outputs['Normal'],p.inputs['Normal'])
    blend=n('ShaderNodeMixShader','original unchanged mature shader at and after 19.5y');put(gain.outputs[0],blend.inputs[0]);put(original,blend.inputs[1]);put(p.outputs[0],blend.inputs[2]);put(blend.outputs[0],surface)
    assert graph_signature(g,old_names,True)==core
    return mat,dict(old_material=old.name,old_node_names=old_names,old_core=core,old_full=graph_signature(old.node_tree),new_full=graph_signature(g),new_material=mat.name)
def needle_proto(bpy):
    o=bpy.data.objects['D6 locally realized genuine needle prototype'];original=o.data.materials[0];assert len(o.data.vertices)==24
    d=o.data.copy();d.name='D8 exact D6 individual needle geometry';m=original.copy();m.name=NEEDLE;g=m.node_tree
    ramps=[q for q in g.nodes if q.type=='VALTORGB'];assert len(ramps)==1;el=ramps[0].color_ramp.elements;assert len(el)==5
    palette=[(.044,.078,.047,1),(.076,.142,.124,1),(.125,.219,.20,1),(.16,.258,.19,1),(.27,.348,.151,1)]
    for x,c in zip(el,palette):x.color=c
    p=next(q for q in g.nodes if q.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.65;p.inputs['Specular IOR Level'].default_value=.24
    d.materials[0]=m
    q=o.copy();q.data=d;q.name=PROTO
    assert len(o.users_collection)==1;o.users_collection[0].objects.link(q)
    q.hide_render=True;q.hide_set(True)
    assert q.hide_render and q.hide_get() and [tuple(v.co)for v in q.data.vertices]==[tuple(v.co)for v in o.data.vertices] and [tuple(p.vertices)for p in q.data.polygons]==[tuple(p.vertices)for p in o.data.polygons]
    return q,dict(old_needle_material=original.name,old_needle_material_sha256=graph_signature(original.node_tree),new_needle_material=m.name,new_needle_material_sha256=graph_signature(g))
def socket(node,kind,name):
    sockets=node.inputs if kind=='in'else node.outputs
    a=[s for s in sockets if s.name==name and s.enabled and not getattr(s,'is_unavailable',False)]
    assert len(a)==1,(node.name,kind,name,[(s.name,s.bl_idname,s.enabled)for s in sockets])
    return a[0]
def surface_group(bpy,proto,g0):
    assert g0.name==OLD_G
    g=g0.copy();g.name=NEW_G
    wood=g.interface.new_socket(name='Actual living cambium object',in_out='INPUT',socket_type='NodeSocketObject')
    I=next(n for n in g.nodes if n.type=='GROUP_INPUT')
    place=next(n for n in g.nodes if n.bl_idname=='GeometryNodeSetPosition')
    assert len(place.inputs['Position'].links)==1
    g.links.remove(place.inputs['Position'].links[0])
    def node(typ,label,pt):
        q=g.nodes.new(typ);q.label='D8 '+label;q.location=pt;return q
    info=node('GeometryNodeObjectInfo','actual evaluated Hook/shared ring wood surface',(-550,-1810));info.transform_space='RELATIVE';info.inputs['As Instance'].default_value=False;g.links.new(I.outputs[wood.name],info.inputs['Object'])
    pos=node('GeometryNodeInputPosition','source mesh evaluated indexed position',(-550,-1990))
    def attr(typ,name,x,y):
        q=node('GeometryNodeInputNamedAttribute',name,(x,y));q.data_type=typ;q.inputs['Name'].default_value=name;return q.outputs['Attribute']
    sam=[]
    for j,s in enumerate(('d6_wood_edge_first','d6_wood_edge_second')):
        a=node('GeometryNodeSampleIndex','persistent source edge end '+str(j),(-240,-1800-j*200));a.data_type='FLOAT_VECTOR';a.domain='POINT';a.clamp=False
        g.links.new(info.outputs['Geometry'],a.inputs['Geometry']);g.links.new(pos.outputs['Position'],socket(a,'in','Value'));g.links.new(attr('INT',s,-550,-2140-j*130),a.inputs['Index'])
        sam.append(socket(a,'out','Value'))
    delta=node('ShaderNodeVectorMath','actual source edge tangent between evaluated points',(0,-1810));delta.operation='SUBTRACT';g.links.new(sam[1],delta.inputs[0]);g.links.new(sam[0],delta.inputs[1])
    scale=node('ShaderNodeVectorMath','existing original exact barycentric wood station',(180,-1810));scale.operation='SCALE';g.links.new(delta.outputs['Vector'],scale.inputs[0]);g.links.new(attr('FLOAT','d6_wood_edge_fraction',-60,-2140),scale.inputs['Scale'])
    add=node('ShaderNodeVectorMath','real current living woody surface',(360,-1810));add.operation='ADD';g.links.new(sam[0],add.inputs[0]);g.links.new(scale.outputs['Vector'],add.inputs[1]);g.links.new(add.outputs['Vector'],place.inputs['Position'])
    organ=next(n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs['Object'].default_value==bpy.data.objects['D6 locally realized genuine needle prototype'])
    organ.inputs['Object'].default_value=proto
    return g,wood.identifier
def data_rows(m,rows):
    assert len(m.vertices)==len(rows)
    for n,key,typ in [(JR.NAMES[0],'thin','FLOAT_VECTOR'),(JR.NAMES[1],'full','FLOAT_VECTOR'),(JR.NAMES[2],'kind','FLOAT'),(JR.NAMES[3],'axis_birth','FLOAT'),('organ_birth','birth','FLOAT'),('organ_retire','retire','FLOAT'),('organ_length','length','FLOAT'),('tone_seed','tone','FLOAT'),('d6_wood_edge_fraction','edge_fraction','FLOAT'),('d6_wood_edge_first','wood_index0','INT'),('d6_wood_edge_second','wood_index1','INT')]:
        attrs(m,n,[q[key]for q in rows],typ)
    attrs(m,'organ_rotation',[tuple(Vector(q['direction']).to_track_quat('Z','Y').to_euler())for q in rows],'FLOAT_VECTOR')
def install_needles(bpy,rows,C):
    S=bpy.context.scene;trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];supports={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o}
    old={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};assert set(old)==set(rows)
    proto,mat=needle_proto(bpy)
    g0=bpy.data.node_groups[OLD_G];g0.use_fake_user=True
    g,ident=surface_group(bpy,proto,g0);births={}
    for i,q in sorted(old.items()):
        m=q.modifiers[0];assert m.node_group==g0 and len(q.animation_data.drivers)==2
        wood=trunk if int(q.data.attributes[JR.NAMES[2]].data[0].value)==0 else supports[i]
        before=[(fc.data_path,fc.driver.expression)for fc in q.animation_data.drivers]
        values={a.identifier:m[a.identifier]for a in g0.interface.items_tree if a.item_type=='SOCKET'and a.in_out=='INPUT'and a.name in ('Age','Local day')}
        m.node_group=g
        for k,v in values.items():m[k]=v
        m[ident]=wood;assert [(fc.data_path,fc.driver.expression)for fc in q.animation_data.drivers]==before
        q['d8_actual_wood_surface_input']=ident
        if rows[i]:
            z=q.copy();z.name=f'D8 supplementary genuine needles {i:04d}';z.data=bpy.data.meshes.new(f'D8 actual additional needle station mesh {i:04d}')
            z.data.from_pydata([r['thin']for r in rows[i]],[],[]);z.data.update();data_rows(z.data,rows[i])
            del z['d6_actual_juvenile_surface_owner'];z['d8_supplement_owner']=i;z['live_station_count']=len(rows[i]);z['source_axis_id']=i
            assert len(q.users_collection)==1;q.users_collection[0].objects.link(z)
            assert z.modifiers[0].node_group==g and z.modifiers[0][ident]==wood and z.parent==q.parent
            assert [(fc.data_path,fc.driver.expression)for fc in z.animation_data.drivers]==before
            births[str(i)]=len(rows[i])
    return dict(old_group=g0.name,new_group=g.name,wood_identifier=ident,source_old_744_sites_retained=True,new_1635_site_carriers=births,**mat)
def timing_ledger(bpy):
    S=bpy.context.scene
    C=bpy.data.objects['Clock · plant age apart from local weather']
    def drivers(id):
        if not id.animation_data:return []
        return sorted((f.data_path,int(f.array_index),f.driver.type,f.driver.expression,[(v.name,v.type,[(t.id.name if t.id else None,t.data_path,t.transform_type,t.transform_space)for t in v.targets])for v in f.driver.variables])for f in id.animation_data.drivers)
    def actions(id):
        if not id.animation_data or not id.animation_data.action:return None
        a=id.animation_data.action
        return [a.name,sorted((f.data_path,int(f.array_index),f.extrapolation,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation,k.handle_left_type,k.handle_right_type)for k in f.keyframe_points])for f in a.fcurves)]
    r=[]
    for o in sorted((o for o in S.objects if 'native_axis_id'in o),key=lambda o:int(o['native_axis_id'])):
        i=int(o['native_axis_id']);r.append([i,o.name,o.parent.name if o.parent else None,int(o['native_parent_id']),float(o['birth_year']),float(o['own_growth_years']),float(o['socket_fraction']),str(o['organ_class']),tuple(o.location),o.rotation_mode,drivers(o),actions(o)])
    assert len(r)==3110
    cams=[]
    for o in sorted((o for o in S.objects if o.type=='CAMERA'),key=lambda o:o.name):
        cams.append([o.name,o.data.name,o.parent.name if o.parent else None,o.rotation_mode,o.data.type,drivers(o),actions(o),drivers(o.data),actions(o.data)])
    marks=sorted((m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers)
    return H(json.dumps([r,cams,C.name,drivers(C),actions(C),S.camera.name,S.frame_start,S.frame_end,marks],sort_keys=True,separators=(',',':')).encode())
def author(bpy,proofdir,out,receipt):
    proof,blob,rows=sources(proofdir);master=Path(bpy.data.filepath);assert D8.disk(master)==D8.D7 and not out.exists()and not receipt.exists()
    S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];assert S.frame_current==43 and bpy.data.texts.get(TEXT)is None and not bpy.utils.blend_paths(absolute=False,packed=False)
    timing=timing_ledger(bpy);camera=S.camera;action=C.animation_data.action;rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert len(rig)==3110
    originals=install_keys(bpy,proof,blob,C);mat=bpy.data.objects['Wood continuous bole · shared annual rings'].data.materials[0]
    bark,mb=young_bark(bpy,mat,C)
    for name in originals:
        o=bpy.data.objects[name];assert o.data.materials[0]==mat;o.data.materials[0]=bark
    needles=install_needles(bpy,rows,C)
    S.frame_set(43);bpy.context.view_layer.update();assert S.camera==camera and C.animation_data.action==action
    verify_keys(bpy,proof,blob,C,originals);assert timing_ledger(bpy)==timing
    q=dict(scope='D8 actual native additive juvenile geometry; D7 originals retained, independent and optical gates required.',source_D7_sha256=D8.D7,source_pure_sha256=PROOF,actual_original_key_records=originals,actual_original_3110_axes=True,actual_original_camera_and_clock=True,actual_preserved_timing_parent_camera_sha256=timing,bark=mb,needle=needles)
    bpy.data.texts.new(TEXT).write(json.dumps(q,sort_keys=True));assert not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'}
    q.update(native_sha256=D8.disk(out),native_bytes=out.stat().st_size)
    with receipt.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    p,o,r=sys.argv[sys.argv.index('--')+1:];author(bpy,Path(p),Path(o),Path(r))
