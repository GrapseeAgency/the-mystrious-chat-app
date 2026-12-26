"""V12 separate adult annual return for the exact V11 Japanese maple.
Native artist candidate only: existing V11 starter/wood/leaf/soil/camera
source retained, new true attached next-year organs and physical wing fall.
No render in this source; no native execution by source worker.
"""
import sys,json,hashlib,math,collections,importlib.util
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix,Euler,Quaternion
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE))
import maple_v12_phenology_source as P
SROOT=BASE/'japanese-maple'
PROOF=SROOT/'v12-adult-phenology-source-proof.json';CACHE=SROOT/'v12-adult-phenology-expectations'
QSHA='c714f385d76b10d0dde1c8fe58ffbd1eef3bbb7f609f0360911f4ec47dea730b'
OLD=SROOT/'native-author-guarded-structural-v11';MASTER0=OLD/'Japanese-Maple-Structural-V11.blend'
OP=SROOT/'native-structural-scout-v11-root-profile-fixed/root-adult-matched-v11-root-profile-fixed'
OPT='6b8be9fa7b2db58f340452dc22210401335da695220f564d8de6505d144deebb';RGB='67a756614a02e30d99fc883876a7e1fe4434278dd4a56920f3d11b5913579f90'
ROOT=SROOT/'native-author-guarded-adult-year-v12-material-binding-fixed';MASTER=ROOT/'Japanese-Maple-Adult-Year-V12.blend';AUTH=ROOT/'author-proof.json'
TEXT='V12 · same tree, second living adult year'
LEAF='V12 adult year two · true existing leaf stations'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):return P.disk(Path(p))
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
def inputs(bpy,new=False):
    assert disk(MASTER0)==P.V11 and disk(OLD/'author-proof.json')==P.AUTHOR and disk(OLD/'reopen-proof.json')==P.STOCK and disk(PROOF)==QSHA and disk(OP/'native-exposures.jsonl')==OPT
    r=json.loads((OP/'safe-archive/archive-receipt.json').read_bytes());assert r['native_pixel_sha256']==RGB
    q=json.loads(PROOF.read_bytes());raw={}
    for y in q['local_source_files']:
        p=CACHE/y['name'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==y['bytes'] and disk(p)==y['sha256'];raw[y['name']]=p.read_bytes()
    assert q['actual_existing_leaf_mount_count']==3306 and q['actual_3304_adult_source_leaf_mounts']==3304 and q['actual_true_species_sized_flower_count']==584 and q['actual_true_paired_samara_count']==199 and q['actual_separate_wing_flight_plans']==398
    V=load('v11',BASE/'japanese-maple-structural-v11/maple_v11_author.py');prior=json.loads((OLD/'reopen-proof.json').read_bytes());qp=SROOT/'v11-native-expectations/source-proof.json';assert disk(qp)==P.PURE
    s=V.state(bpy,BASE,json.loads(qp.read_bytes()),qp.parent,True);A=s['api'];wood=A['unique'](bpy.data.objects,V.NEW);grass=A['unique'](bpy.data.objects,V.GRASS);exact=V.verify_native(bpy,s,json.loads(qp.read_bytes()),wood,grass);assert exact==prior['actual_native_readback']
    S=bpy.context.scene;assert S.frame_current==484 and S.frame_start==1 and S.frame_end==(1085 if new else 720)
    assert A['keydigest'](s['leaf'])==prior['actual_exact_original_leaves_sha256']and A['camera_digest'](S)==prior['actual_exact_original_camera_sha256']
    # Actual source exact first-year keys, body and source lights unchanged.
    leaf=s['leaf'];proto=next(n.inputs['Object'].default_value for n in leaf.modifiers[0].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo');assert proto.name==q['actual_existing_leaf_prototype']
    return dict(q=q,raw=raw,V=V,A=A,old=s,wood=wood,grass=grass,leaf=leaf,proto=proto,prior=prior,S=S,old_exact=exact,old_source_q=json.loads(qp.read_bytes()),sites=json.loads(raw['adult-real-source-sites.json']),organ=json.loads(raw['adult-organ-prototypes.json']),poses=np.frombuffer(raw['adult-leaf-poses.f32'],'<f4').reshape(27,3306,3))
def primitive(v):
    if v is None or isinstance(v,(float,int,str,bool)):return v
    if hasattr(v,'bl_rna')and hasattr(v,'name_full'):return [v.bl_rna.identifier,v.name_full]
    if hasattr(v,'to_list'):return v.to_list()
    if hasattr(v,'__iter__'):return [primitive(q)for q in v]
    return str(type(v))
def graph(g):
    nodes=[]
    for n in g.nodes:
        row=[n.name,n.bl_idname,[(k,primitive(getattr(n,k)))for k in ('operation','data_type','input_type','transform_space','clamp','interpolation_type','attribute_name')if hasattr(n,k)]]
        row.append([(s.identifier,s.name,s.bl_idname,primitive(s.default_value))for s in n.inputs if hasattr(s,'default_value')])
        if hasattr(n,'color_ramp'):row.append([n.color_ramp.interpolation,[(a.position,list(a.color))for a in n.color_ramp.elements]])
        nodes.append(row)
    links=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier]for l in g.links)
    return dict(nodes=nodes,links=links)
def action_rows(action):
    return [dict(data_path=f.data_path,index=f.array_index,coords=[list(k.handle_left)+list(k.co)+list(k.handle_right)for k in f.keyframe_points],interpolation=[k.interpolation for k in f.keyframe_points],handle_types=[[k.handle_left_type,k.handle_right_type]for k in f.keyframe_points],extrapolation=f.extrapolation)for f in action.fcurves]
def check_action_against_pure(action,expected):
    actual=action_rows(action);want=expected['curves'];assert len(actual)==len(want)
    for a,b in zip(actual,want):
        assert a['data_path']==b['data_path'] and a['index']==b['index']and f32(a['coords'])==f32(np.asarray(b['actual_control_samples'])[:,[0,1,3,4,6,7]])
    return actual
def shift_action(id,new_id,source,shift=365):
    a=id.animation_data.action;old=check_action_against_pure(a,source);n=a.copy();n.name='V12 year two · '+a.name
    new_id.animation_data_create();new_id.animation_data.action=n
    for f,o in zip(n.fcurves,a.fcurves):
        for k,j in zip(f.keyframe_points,o.keyframe_points):
            v=j.co.copy();l=j.handle_left.copy();r=j.handle_right.copy();v.x+=shift;l.x+=shift;r.x+=shift
            k.co=v;k.handle_left=l;k.handle_right=r
        f.update()
    assert action_rows(a)==old
    actual=action_rows(n)
    for a,b in zip(old,actual):
        assert all(a[k]==b[k]for k in ('data_path','index','interpolation','handle_types','extrapolation'))
        want=np.asarray(a['coords'],'f8');got=np.asarray(b['coords'],'f8');want[:,::2]+=shift
        assert np.max(np.abs(got-want))<2e-4
    return dict(original_action=id.animation_data.action.name,new_action=n.name,actual_original_action_sha256=H(js(old)),actual_shifted_action_sha256=H(js(actual)))
def simple(id,path,expr):
    f=id.driver_add(path);d=f.driver;d.type='SCRIPTED';d.expression=expr;assert len(d.variables)==0
def sock(node,name,inputs=True):
    a=[s for s in (node.inputs if inputs else node.outputs)if s.name==name and s.enabled and not getattr(s,'is_unavailable',False)];assert len(a)==1,(node.name,name);return a[0]
def new_collection(bpy,S,name):
    assert bpy.data.collections.get(name)is None;g=bpy.data.collections.new(name);S.collection.children.link(g);return g
def original_adult_gate(g):
    # Actual archived GN wiring has the original first-growth gate fade
    # completely by relative f356. The adult gate begins independently at
    # 369+leaf_phase*38 and grows for 27f. Shift the same authentic annual
    # gate, not the original juvenile 'leaf_open' attribute. Thus at frame
    #721 there is no blade pop; the new cohort unfolds between f734/f799.
    assert g.nodes['Map Range.001'].inputs['From Min'].default_value==306 and g.nodes['Map Range.001'].inputs['From Max'].default_value==356
    assert g.nodes['Math.014'].operation=='SUBTRACT'and g.nodes['Math.014'].inputs[0].default_value==1.
    assert g.nodes['Math.015'].operation=='MULTIPLY'and g.nodes['Math.016'].inputs[1].default_value==38.
    assert g.nodes['Math.017'].operation=='ADD'and g.nodes['Math.017'].inputs[0].default_value==369.
    assert g.nodes['Math.018'].operation=='ADD'and g.nodes['Math.018'].inputs[1].default_value==27.
    assert g.nodes['Math.019'].operation=='SUBTRACT'and g.nodes['Math.019'].inputs[0].default_value==1.
    assert g.nodes['Math.020'].operation=='MULTIPLY'and g.nodes['Math.021'].operation=='MAXIMUM'
    assert g.nodes['Named Attribute.002'].inputs['Name'].default_value=='leaf_phase'and g.nodes['Named Attribute.001'].inputs['Name'].default_value=='leaf_early'
    assert g.nodes['Math.043'].operation=='GREATER_THAN'
    return dict(actual_first_growth_gate_zero_relative_f356=True,actual_adult_open_start_relative_f369_plus_leaf_phase_times38=True,actual_adult_open_duration27=True,actual_new_adult_first_frame721_has_no_blade_instances=True)
def clone_leaf(bpy,c,source):
    old=c['leaf'];q=c['q'];data=old.data.copy();data.name='V12 true mature adult leaf station mesh'
    assert data.shape_keys is not None and data.shape_keys!=old.data.shape_keys
    new=old.copy();new.name=LEAF;new.data=data;source.objects.link(new)
    assert new.parent==old.parent and new.matrix_world.is_identity
    oldK=old.data.shape_keys;K=data.shape_keys
    data.vertices.foreach_set('co',c['poses'][0].reshape(-1));data.update()
    for i,(a,b,r)in enumerate(zip(oldK.key_blocks,K.key_blocks,q['actual_new_adult_leaf_pose_records'])):
        assert a.name==b.name==r['shape_key']and H(f32(c['A']['getpts'](a)))==r['source_original_exact_shape_sha256']
        b.data.foreach_set('co',c['poses'][i].reshape(-1));assert H(f32(c['A']['getpts'](b)))==r['new_source_shape_sha256']
    assert all(H(f32(c['A']['getpts'](k)))==r['new_source_shape_sha256']for k,r in zip(K.key_blocks,q['actual_new_adult_leaf_pose_records']))
    key_act=shift_action(oldK,K,q['actual_original_leaf_key_action'])
    # The three exact existing geometry materials retain their original
    # graphs, but the new prototype has independent shifted seasonal
    # action handles. No material action used by the first year is edited.
    oldp=c['proto'];pm=oldp.data.copy();pm.name='V12 exact original palmate blade geometry';pr=oldp.copy();pr.name='V12 adult year two original-shape prototype';pr.data=pm;source.objects.link(pr)
    assert f32([tuple(x.co)for x in pm.vertices])==f32([tuple(x.co)for x in oldp.data.vertices])and [tuple(x.vertices)for x in pm.polygons]==[tuple(x.vertices)for x in oldp.data.polygons]
    mats={x['material']:x for x in q['actual_new_leaf_material_copies_with_exact_shifted_bezier_time_handles']};records=[]
    for i,mat in enumerate(oldp.data.materials):
        assert mat.name in mats;orig=graph(mat.node_tree);n=mat.copy();n.name='V12 adult year two · '+mat.name;pm.materials[i]=n
        assert graph(n.node_tree)==orig
        shifted=shift_action(mat.node_tree,n.node_tree,mats[mat.name]['original_action'])
        records.append(dict(original_material=mat.name,new_material=n.name,original_graph_sha256=H(js(orig)),shift=shifted))
    pr.hide_render=True;pr.hide_set(True)
    m=new.modifiers[0];g0=old.modifiers[0].node_group;g=g0.copy();g.name='V12 year two · true annual phenology distinct from growth and wind';m.node_group=g
    annual=original_adult_gate(g0);t=g.nodes['Scene Time'];phase=g.nodes.new('ShaderNodeMath');phase.name='V12 local adult annual frame';phase.operation='SUBTRACT';phase.inputs[1].default_value=365.;g.links.new(t.outputs['Frame'],phase.inputs[0])
    for n in q['actual_native_leaf_geometry_graph_linkage']['redirect_only_actual_geometry_phase_value_sockets']:
        node=g.nodes[n];v=node.inputs['Value'];assert len(v.links)==1 and v.links[0].from_node==t and v.links[0].from_socket.name=='Frame'
        g.links.remove(v.links[0]);g.links.new(phase.outputs[0],v)
    for n in q['actual_native_leaf_geometry_graph_linkage']['preserve_exact_true_elapsed_wind_and_wood_age_sockets']:
        assert any(l.from_node==t for v in g.nodes[n].inputs for l in v.links)
    info=next(x for x in g.nodes if x.bl_idname=='GeometryNodeObjectInfo');assert info.inputs['Object'].default_value==oldp;info.inputs['Object'].default_value=pr
    out=next(x for x in g.nodes if x.type=='GROUP_OUTPUT');v=out.inputs['Geometry'];link=v.links[0];origin=link.from_socket;g.links.remove(link)
    gate=g.nodes.new('GeometryNodeSwitch');gate.name='V12 old frames physically empty viewport';gate.input_type='GEOMETRY';compare=g.nodes.new('ShaderNodeMath');compare.operation='LESS_THAN';compare.name='V12 not yet born';compare.inputs[1].default_value=721.
    g.links.new(t.outputs['Frame'],compare.inputs[0]);g.links.new(compare.outputs[0],gate.inputs['Switch']);g.links.new(origin,gate.inputs['False']);g.links.new(gate.outputs['Output'],v)
    simple(new,'hide_render','frame<721');new.hide_viewport=False
    # Exact non-coordinate biological source fields remain identical.
    for name,r in q['actual_original_leaf_scalar_fields'].items():
        for me in (old.data,data):
            a=me.attributes[name];vals=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',vals);assert H(vals.astype('<f4').tobytes())==r['sha256']
    return new,dict(original_leaf=c['leaf'].name,new_leaf=new.name,new_leaf_mesh=data.name,new_leaf_materials=records,actual_separate_adult_action=key_act,actual_old_leaf_graph_sha256=H(js(graph(g0))),actual_new_phenology_graph_sha256=H(js(graph(g))),actual_new_source_pose_sha256=H(c['raw']['adult-leaf-poses.f32']),actual_original_blade_geometry_exact=True,actual_720_old_frames_new_cohort_empty=True,actual_original_adult_separate_open_gate=annual)
def material(bpy,name,rgb):
    m=bpy.data.materials.new('V12 '+name);m.use_nodes=True;m.diffuse_color=rgb;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=rgb;bs.inputs['Roughness'].default_value=.64 if 'wing' in name or 'petal' in name else .72
    if name in ('nutlet','samara_wing','samara_edge','samara_vein'):
        base=bs.inputs['Base Color']
        for frame,color in [(721,rgb),(806,rgb),(880,(.45,.25,.08,1)),(926,(.34,.14,.055,1)),(960,(.24,.12,.055,1)),(1085,(.20,.105,.048,1))]:
            base.default_value=color;base.keyframe_insert('default_value',frame=frame)
    return m
def mesh_prototype(bpy,blob,collection,mat,name):
    d=bpy.data.meshes.new('V12 '+name);d.from_pydata(blob['vertices_m'],[],blob['faces']);d.update()
    slots=sorted(set(blob['face_materials']))
    for n in slots:d.materials.append(mat[n])
    for f,n in zip(d.polygons,blob['face_materials']):f.material_index=slots.index(n);f.use_smooth=True
    assert len(d.vertices)==blob['actual_vertex_count']and len(d.polygons)==blob['actual_face_count']and f32([tuple(v.co)for v in d.vertices])==f32(blob['vertices_m'])
    o=bpy.data.objects.new('V12 '+name,d);collection.objects.link(o);o.hide_render=True;o.hide_set(True);return o
def peduncle_only(variant):
    roots,ped=P.cluster_layout(variant);m=P.Mesh();P.cluster_stems(m,variant,roots,ped,True)
    for q in ped:
        if q['fertile']:
            a=np.asarray(q['flower_center_m']);b=a+np.asarray(q['axis'])*.0011;m.tube([a,b],[.000075,.00010],'pedicel',5)
    return m.pack('fruiting exact same peduncle '+str(variant),dict(actual_original_fertile_flower_seats=True))
def attrs(mesh,name,values,ty):
    a=mesh.attributes.new(name,ty,'POINT');v=np.asarray(values,dtype='i4'if ty=='INT'else'f4').reshape(-1)
    a.data.foreach_set('vector'if ty=='FLOAT_VECTOR'else'value',v)
def body_group(bpy,wood,proto,name):
    g=bpy.data.node_groups.new('V12 physical organ source '+name,'GeometryNodeTree');g.is_modifier=True
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    n=g.nodes.new;L=g.links.new
    I=n('NodeGroupInput');O=n('NodeGroupOutput');OB=n('GeometryNodeObjectInfo');OB.transform_space='RELATIVE';OB.inputs['Object'].default_value=wood;OB.inputs['As Instance'].default_value=False
    PO=n('GeometryNodeInputPosition')
    def att(nm,typ):
        a=n('GeometryNodeInputNamedAttribute');a.data_type=typ;a.inputs['Name'].default_value=nm;return a.outputs['Attribute']
    sample=n('GeometryNodeSampleIndex');sample.data_type='FLOAT_VECTOR';sample.domain='POINT';sample.clamp=False;L(OB.outputs['Geometry'],sample.inputs['Geometry']);L(PO.outputs['Position'],sock(sample,'Value'));L(att('support_vertex','INT'),sample.inputs['Index'])
    add=n('ShaderNodeVectorMath');add.operation='ADD';L(sock(sample,'Value',False),add.inputs[0]);L(att('local_world_offset','FLOAT_VECTOR'),add.inputs[1])
    place=n('GeometryNodeSetPosition');L(I.outputs['Geometry'],place.inputs['Geometry']);L(add.outputs['Vector'],place.inputs['Position'])
    time=n('GeometryNodeInputSceneTime').outputs['Frame'];born=att('organ_birth','FLOAT');full=att('organ_full','FLOAT');fade=att('organ_fade','FLOAT');end=att('organ_release','FLOAT')
    def maprange(a,b):
        z=n('ShaderNodeMapRange');z.clamp=True;z.interpolation_type='SMOOTHERSTEP';L(time,z.inputs['Value']);L(a,z.inputs['From Min']);L(b,z.inputs['From Max']);z.inputs['To Min'].default_value=0.;z.inputs['To Max'].default_value=1.;return sock(z,'Result',False)
    def mathnode(op,a,b):
        z=n('ShaderNodeMath');z.operation=op
        if isinstance(a,(int,float)):z.inputs[0].default_value=a
        else:L(a,z.inputs[0])
        if isinstance(b,(int,float)):z.inputs[1].default_value=b
        else:L(b,z.inputs[1])
        return z.outputs[0]
    live=mathnode('MULTIPLY',mathnode('GREATER_THAN',time,born),mathnode('LESS_THAN',time,end));opening=maprange(born,full);fadeg=mathnode('SUBTRACT',1.,mathnode('MULTIPLY',maprange(fade,end),att('organ_fade_enabled','FLOAT')));scale=mathnode('MULTIPLY',mathnode('MULTIPLY',opening,fadeg),att('organ_scale','FLOAT'))
    sc=n('ShaderNodeCombineXYZ')
    for x in ('X','Y','Z'):L(scale,sc.inputs[x])
    rot=n('FunctionNodeEulerToRotation');L(att('organ_rotation','FLOAT_VECTOR'),rot.inputs['Euler'])
    info=n('GeometryNodeObjectInfo');info.transform_space='ORIGINAL';info.inputs['Object'].default_value=proto;info.inputs['As Instance'].default_value=False
    inst=n('GeometryNodeInstanceOnPoints');L(place.outputs['Geometry'],inst.inputs['Points']);L(live,inst.inputs['Selection']);L(info.outputs['Geometry'],inst.inputs['Instance']);L(sc.outputs['Vector'],inst.inputs['Scale']);L(rot.outputs['Rotation'],inst.inputs['Rotation']);L(inst.outputs['Instances'],O.inputs['Geometry'])
    return g
def carrier(bpy,c,proto,name,rows,col):
    me=bpy.data.meshes.new('V12 '+name+' exact source seats');me.from_pydata([q['source_seat']for q in rows],[],[]);me.update()
    for attrname,key,typ in [('support_vertex','support_vertex','INT'),('local_world_offset','offset','FLOAT_VECTOR'),('organ_rotation','rotation','FLOAT_VECTOR'),('organ_birth','birth','FLOAT'),('organ_full','full','FLOAT'),('organ_fade','fade','FLOAT'),('organ_release','release','FLOAT'),('organ_scale','scale','FLOAT'),('organ_fade_enabled','fade_enabled','FLOAT')]:attrs(me,attrname,[q.get(key,1.)if key=='fade_enabled'else q[key]for q in rows],typ)
    obj=bpy.data.objects.new('V12 '+name,me);col.objects.link(obj);g=body_group(bpy,c['wood'],proto,name);m=obj.modifiers.new('Live actual original wood surface and local phenology','NODES');m.node_group=g;obj.hide_viewport=False
    simple(obj,'hide_render','frame<721')
    return obj,dict(object=obj.name,mesh=me.name,geometry_group=g.name,prototype=proto.name,count=len(rows),actual_geometry_graph_sha256=H(js(graph(g))),actual_rows=rows)
def organ_rows(c):
    sites=c['sites'];organ=c['organ'];buds=[];winter=[];fl=[[]for i in range(3)];ped=[[]for i in range(3)];wings=[];wing_lookup={}
    for q in sites['actual_133_existing_opposed_bud_sites']:
        i=q['axis'];phase=(i*7)%11;S=.83+.28*((i*31)%17)/16
        for j,(k,b0,d)in enumerate(zip(q['actual_bud_opposite_surface_indices'],q['actual_bud_opposite_surface_seats_m'],q['actual_bud_outward_directions'])):
            r=list(Vector(d).to_track_quat('Z','Y').to_euler());a=dict(support_vertex=k,axis=i,source_seat=b0,offset=[0.,0.,0.],rotation=r,scale=S,birth=721+phase,full=730+phase,fade=738+phase,release=751+phase,actual_opposite_site=j);buds.append(a)
            winter.append(dict(a,birth=945+phase,full=991+phase,fade=1191.,release=1200.))
    site_by={q['axis']:q for q in sites['actual_40_existing_inflorescence_support_sites']}
    for i,q in sorted(site_by.items()):
        variant=q['cluster_prototype_variant'];delta=q['actual_year_spring_offset_frames'];rot=Vector(q['actual_half_pendent_cluster_direction']).to_track_quat('Z','Y');r=list(rot.to_euler());a=dict(support_vertex=q['actual_terminal_flower_support_index'],axis=i,source_seat=q['actual_terminal_flower_surface_seat_m'],offset=[0.,0.,0.],rotation=r,scale=1.)
        fl[variant].append(dict(a,birth=740+delta,full=750+delta,fade=770+delta,release=783+delta))
        ped[variant].append(dict(a,birth=769+delta,full=790+delta,fade=981+delta,release=1008+delta))
        wing_lookup[i]=(q,rot)
    for q in sites['actual_separated_samara_flight_site_plans']:
        i=q['source_axis'];site,rot=wing_lookup[i];a=Vector(q['actual_local_member_wing_axis']).normalized()
        # Recover the exact member wing plane from the real prototype pair.
        fruit=organ['paired_fruit_clusters'][site['cluster_prototype_variant']]
        pair=next(x for x in fruit['actual_fertile_pair_rows']if x['fertile_flower_index']==q['actual_fertile_flower_index']);m=pair['members'][q['mericarps_member']];u=Vector(m['wing_plane_vector']);u=(u-a*a.dot(u)).normalized();n=a.cross(u).normalized();w=rot@Matrix((u,n,a)).transposed().to_quaternion();offset=rot@Vector(q['actual_local_member_attachment_m'])
        # Retire the attached member at the exact frame its physical
        # detached actor becomes visible. Full-size at that real release.
        row=dict(support_vertex=site['actual_terminal_flower_support_index'],axis=i,source_seat=site['actual_terminal_flower_surface_seat_m'],offset=list(offset),rotation=list(w.to_euler()),actual_quaternion=list(w),scale=1.,birth=773+site['actual_year_spring_offset_frames'],full=826+site['actual_year_spring_offset_frames'],fade=q['release_frame'],release=q['release_frame']+.00001,flight_source=q)
        # The fade is an instantaneous release at native integer frame;
        # set retire to the first detached frame. Full scale before release.
        row['release']=q['release_frame'];row['fade']=q['release_frame']-1.;row['fade_enabled']=0.  # fade cannot precede release, GNode selection controls visibility
        wings.append(row)
    assert len(buds)==len(winter)==266 and sum(map(len,fl))==40 and len(wings)==398
    return buds,winter,fl,ped,wings

def world_surface(obj,bpy):
    e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();assert len(m.vertices)==53505 and len(m.polygons)==49971 and e.matrix_world.is_identity
    p=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',p);e.to_mesh_clear();return p.reshape(-1,3)
def grade(bpy,c,x,y):
    # Ground is the original evaluated world object, not a flat plane or
    # synthetic level. Actual root shapes and all new organs use this same grade.
    from mathutils.bvhtree import BVHTree
    g=c['old']['t'];assert g.matrix_world.is_identity
    if 'ground_bvh'not in c:
        # Actual static original terrain geometry measured once, same
        # native BVH for every physical wing vertex. Independent original
        # ray intersections confirm the evaluated terrain BVH, not a plane.
        assert not g.animation_data and not g.data.shape_keys
        dg=bpy.context.evaluated_depsgraph_get();c['ground_bvh']=BVHTree.FromObject(g,dg,epsilon=0.)
        for rx,ry in ((0.,0.),(-.25,.31),(.44,-.27),(-1.,.2),(1.05,.5)):
            origin=Vector((rx,ry,4.));di=Vector((0,0,-1));hit,v,_,_=g.ray_cast(origin,di,distance=12.);w,_,_,_=c['ground_bvh'].ray_cast(origin,di,12.);assert hit and w is not None and (w-v).length<1e-6
    w,_,_,_=c['ground_bvh'].ray_cast(Vector((float(x),float(y),4.)),Vector((0,0,-1)),12.);assert w is not None and math.isfinite(w.z);return float(w.z)
def sample_release(bpy,c,wings):
    by=collections.defaultdict(list)
    for i,q in enumerate(wings):by[q['release']].append(i)
    launch={};S=c['S']
    for f,indices in sorted(by.items()):
        S.frame_set(f);bpy.context.view_layer.update();p=world_surface(c['wood'],bpy)
        for i in indices:
            q=wings[i];x=Vector(p[q['support_vertex']])+Vector(q['offset']);launch[str(i)]=list(x)
        print('V12 actual source release support',f,len(indices),flush=True)
    S.frame_set(484);assert len(launch)==398;return launch
def empty_gate(bpy):
    g=bpy.data.node_groups.new('V12 real wing visible exactly on separation','GeometryNodeTree');g.is_modifier=True
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');d=g.interface.new_socket(name='Not released',in_out='INPUT',socket_type='NodeSocketBool');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');I=g.nodes.new('NodeGroupInput');O=g.nodes.new('NodeGroupOutput');sw=g.nodes.new('GeometryNodeSwitch');sw.input_type='GEOMETRY';g.links.new(I.outputs['Not released'],sw.inputs['Switch']);g.links.new(I.outputs['Geometry'],sw.inputs['False']);g.links.new(sw.outputs[0],O.inputs['Geometry']);return g,d.identifier
def gate_actor(o,g,sid,frame):
    m=o.modifiers.new('Real native geometry absent until separation','NODES');m.node_group=g;m[sid]=True;simple(o,m.path_from_id()+'["'+sid+'"]','frame<'+str(frame));simple(o,'hide_render','frame<'+str(frame));o.hide_viewport=False
    return m

def make_flights(bpy,c,rows,launch,proto,coll):
    gate,sid=empty_gate(bpy);pv=[v.co.copy()for v in proto.data.vertices];out=[]
    for i,q in enumerate(rows):
        p=q['flight_source'];f=q['release'];dur=p['flight_duration_frames'];start=Vector(launch[str(i)]);q0=Quaternion(q['actual_quaternion']);q0.normalize();r0=q0.to_euler()
        end=Vector(p['actual_ground_destination_world_source_m']);heading=r0.z+.31*math.sin(i*2.13);up=Vector((0.,0.,1.));z=Vector((math.cos(heading),math.sin(heading),0.));u=up.cross(z);last=Matrix((u,up,z)).transposed().to_quaternion();offsets=[last@v for v in pv];end.z=max(grade(bpy,c,end.x+a.x,end.y+a.y)-a.z for a in offsets)+.00020
        upspin=(-1 if i%2 else 1)*(2.1+.65*math.sin(i*1.17));prev=r0.copy();actor=bpy.data.objects.new('V12 wing %03d'%i,proto.data);coll.objects.link(actor);actor.rotation_mode='XYZ';gate_actor(actor,gate,sid,f)
        keys=[];fractions=(0.,.17,.36,.57,.77,.91,1.);n=Vector((math.sin(i*1.313),math.cos(i*1.313),0.));assert abs(n.length-1)<1e-6
        for j,h in enumerate(fractions):
            date=f+round(dur*h);assert not keys or date>keys[-1]['frame'];s=h*h*(3-2*h);loc=start.lerp(end,h);loc.z=start.z+(end.z-start.z)*h**1.26
            loc+=n*(math.sin(math.tau*h)*math.sin(math.pi*h)*(.018+.021*(i%13)/12))
            spin=Quaternion(up,upspin*h)@q0;rot=spin.slerp(last,s**4);r=rot.to_euler('XYZ',prev);prev=r.copy()
            if j==0:loc=start.copy();r=r0.copy()
            if j==len(fractions)-1:loc=end.copy();r=last.to_euler('XYZ',prev)
            # At every exposed intermediate sample protect the real wing
            # against prematurely passing through actual terrain.
            if j not in (0,len(fractions)-1):
                pp=[r.to_matrix()@a for a in pv];floor=max(grade(bpy,c,loc.x+a.x,loc.y+a.y)-a.z for a in pp);loc.z=max(loc.z,floor+.0002)
            actor.location=loc;actor.rotation_euler=r;actor.keyframe_insert(data_path='location',frame=date);actor.keyframe_insert(data_path='rotation_euler',frame=date)
            keys.append(dict(frame=date,location=list(loc),rotation=list(r)))
        for a in actor.animation_data.action.fcurves:
            for k in a.keyframe_points:k.interpolation='LINEAR'
        assert keys[0]['frame']==f and keys[-1]['frame']==f+dur and abs((Vector(keys[0]['location'])-start).length)<1e-9
        out.append(dict(object=actor.name,mesh=proto.data.name,actual_support_vertex=q['support_vertex'],actual_support_offset=q['offset'],actual_same_attached_rotation=q['rotation'],actual_local_release_frame=f,actual_exact_sampled_release_origin=list(start),actual_all_7_second_year_native_motion_keys=keys,actual_terrain_separation_m=.00020,actual_native_action_sha256=H(js(action_rows(actor.animation_data.action)))))
    assert len(out)==398 and len({x['object']for x in out})==398
    return out,dict(geometry_group=gate.name,actual_geometry_group_sha256=H(js(graph(gate))),native_boolean_input=sid)

def mesh_signature(m):
    v=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',v)
    return dict(vertices=len(m.vertices),faces=len(m.polygons),actual_vertex_f32_sha256=H(f32(v)),actual_face_sha256=H(js([list(f.vertices)for f in m.polygons])),actual_face_material_sha256=H(js([f.material_index for f in m.polygons])),actual_materials=[o.name for o in m.materials])
def attrs_signature(m):
    result={}
    for a in m.attributes:
        if a.name not in ('support_vertex','local_world_offset','organ_rotation','organ_birth','organ_full','organ_fade','organ_release','organ_scale','organ_fade_enabled'):continue
        c=3 if a.data_type=='FLOAT_VECTOR'else 1;d=np.empty(len(a.data)*c,dtype='i4'if a.data_type=='INT'else'f4');a.data.foreach_get('vector'if c==3 else'value',d);result[a.name]=[a.domain,a.data_type,H(d.tobytes())]
    assert len(result)==9;return result

def driver_rows(o):
    return sorted([dict(path=x.data_path,index=x.array_index,expression=x.driver.expression,driver_type=x.driver.type,variables=len(x.driver.variables),simple=bool(x.driver.is_simple_expression),valid=bool(x.driver.is_valid))for x in o.animation_data.drivers],key=lambda x:x['path'])
def proof_leaf(bpy,c,z,new):
    q=c['q'];old=c['leaf'];orig=c['proto'];b=bpy.data.objects[z['new_leaf']];assert new==b and b.data!=old.data and b.data.shape_keys!=old.data.shape_keys and b.parent==old.parent and b.matrix_world.is_identity
    assert all(H(f32(c['A']['getpts'](k)))==r['new_source_shape_sha256']for k,r in zip(b.data.shape_keys.key_blocks,q['actual_new_adult_leaf_pose_records']))and len(b.data.shape_keys.key_blocks)==27
    assert H(js(action_rows(b.data.shape_keys.animation_data.action)))==z['actual_separate_adult_action']['actual_shifted_action_sha256']and H(js(action_rows(old.data.shape_keys.animation_data.action)))==z['actual_separate_adult_action']['actual_original_action_sha256']
    g=b.modifiers[0].node_group;g0=old.modifiers[0].node_group;assert original_adult_gate(g0)==z['actual_original_adult_separate_open_gate']==original_adult_gate(g);assert H(js(graph(g)))==z['actual_new_phenology_graph_sha256']and H(js(graph(g0)))==z['actual_old_leaf_graph_sha256']
    phase=g.nodes['V12 local adult annual frame'];assert phase.operation=='SUBTRACT' and phase.inputs[1].default_value==365 and phase.inputs[0].links[0].from_node.name=='Scene Time'
    for n in q['actual_native_leaf_geometry_graph_linkage']['redirect_only_actual_geometry_phase_value_sockets']:assert g.nodes[n].inputs['Value'].links[0].from_node==phase
    for n in q['actual_native_leaf_geometry_graph_linkage']['preserve_exact_true_elapsed_wind_and_wood_age_sockets']:assert any(l.from_node.name=='Scene Time'for v in g.nodes[n].inputs for l in v.links)
    proto=next(n.inputs['Object'].default_value for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo');assert proto!=orig and proto.data!=orig.data
    assert f32([tuple(v.co)for v in proto.data.vertices])==f32([tuple(v.co)for v in orig.data.vertices])and [tuple(f.vertices)for f in proto.data.polygons]==[tuple(f.vertices)for f in orig.data.polygons]
    assert len(orig.data.materials)==len(z['new_leaf_materials'])==len(proto.data.materials)==3
    for a,x in zip(orig.data.materials,z['new_leaf_materials']):
        m=bpy.data.materials[x['new_material']];assert a.name==x['original_material']and m in list(proto.data.materials);assert H(js(graph(a.node_tree)))==x['original_graph_sha256']and H(js(action_rows(a.node_tree.animation_data.action)))==x['shift']['actual_original_action_sha256']and H(js(action_rows(m.node_tree.animation_data.action)))==x['shift']['actual_shifted_action_sha256']
        # Same full node structure, only actual animated input values may
        # differ; stored exact geometry material action hashes are separate.
        assert [(n.name,n.bl_idname)for n in a.node_tree.nodes]==[(n.name,n.bl_idname)for n in m.node_tree.nodes]and graph(a.node_tree)['links']==graph(m.node_tree)['links']
    for name,r in q['actual_original_leaf_scalar_fields'].items():
        for me in (old.data,b.data):
            a=me.attributes[name];vals=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',vals);assert H(vals.astype('<f4').tobytes())==r['sha256']
    ds=driver_rows(b);assert len(ds)==1 and ds[0]['expression']=='frame<721'and ds[0]['simple']and ds[0]['valid']
    return dict(leaf=b.name,prototype=proto.name,actual_exact_source_mount_and_pose_hashes=True,actual_same_three_animated_geometry_materials=True,actual_new_leaf_graph_sha256=z['actual_new_phenology_graph_sha256'])

def proof_organs(bpy,c,z):
    for name,p in z['prototypes'].items():
        o=bpy.data.objects[name];assert o.hide_render and mesh_signature(o.data)==p
    for row in z['attached_carriers']:
        o=bpy.data.objects[row['object']];assert mesh_signature(o.data)==row['actual_mesh_signature']and attrs_signature(o.data)==row['actual_native_attributes']and o.matrix_world.is_identity and len(o.modifiers)==1
        g=o.modifiers[0].node_group;assert g.name==row['geometry_group']and H(js(graph(g)))==row['actual_geometry_graph_sha256']
        info=[x.inputs['Object'].default_value for x in g.nodes if x.bl_idname=='GeometryNodeObjectInfo'];assert info==[c['wood'],bpy.data.objects[row['prototype']]]
        d=driver_rows(o);assert len(d)==1 and d[0]['expression']=='frame<721'and d[0]['valid']and d[0]['simple']and not o.hide_viewport
    gate=bpy.data.node_groups[z['flight_gate']['geometry_group']];assert H(js(graph(gate)))==z['flight_gate']['actual_geometry_group_sha256']
    for row in z['detached_wing_actors']:
        o=bpy.data.objects[row['object']];assert o.data.name==row['mesh'] and H(js(action_rows(o.animation_data.action)))==row['actual_native_action_sha256']and len(o.modifiers)==1 and o.modifiers[0].node_group==gate and not o.hide_viewport
        d=driver_rows(o);assert len(d)==2 and all(x['expression']=='frame<'+str(row['actual_local_release_frame'])and x['simple']and x['valid']and x['variables']==0 for x in d)
    assert len(z['detached_wing_actors'])==398 and sum(row['count']for row in z['attached_carriers'] if row['prototype'].endswith('single actual samara member'))==398
    return dict(actual_266_spring_266_autumn_opposed_buds=True,actual_true_40_flower_and_40_same_fertile_peduncle_sites=True,actual_398_separate_attached_and_398_detached_wing_members=True,actual_all_native_simple_valid_drivers_and_mesh_attributes_exact=True,actual_native_attached_groups=len(z['attached_carriers']),actual_native_wing_actor_count=len(z['detached_wing_actors']))

def author(bpy,c):
    assert disk(bpy.data.filepath)==P.V11 and not MASTER.exists()and not AUTH.exists()
    S=c['S'];buds,winter,flower,ped,wing=organ_rows(c);launch=sample_release(bpy,c,wing)
    source=new_collection(bpy,S,'V12 exact year-two biological source');living=new_collection(bpy,S,'V12 only second adult year new seasonal organs');fall=new_collection(bpy,S,'V12 same 199 pairs, separate measured wing flights')
    new,leaf=clone_leaf(bpy,c,source);new.users_collection[0].objects.unlink(new);living.objects.link(new)
    organ=c['organ'];mats={n:material(bpy,n,v)for n,v in organ['palette_linear_rgb'].items()};proto={}
    def mk(key,data,name):
        o=mesh_prototype(bpy,data,source,mats,name);proto[key]=o;return o
    bud=mk('bud',organ['winter_bud'],'opposed living winter bud');wingp=mk('wing',organ['separate_identical_single_wing'],'single actual samara member')
    fp=[mk('fl%d'%i,p,'small actual flower cluster %d'%i)for i,p in enumerate(organ['small_flower_clusters'])];pp=[mk('ped%d'%i,peduncle_only(i),'same fertile peduncle %d'%i)for i in range(3)]
    attached=[]
    def add(p,name,rows):
        o,r=carrier(bpy,c,p,name,rows,living);r.update(actual_mesh_signature=mesh_signature(o.data),actual_native_attributes=attrs_signature(o.data));attached.append(r)
    add(bud,'real opposed spring buds',buds);add(bud,'real following-year dormant buds',winter)
    for i in range(3):add(fp[i],'real flower stations %d'%i,flower[i]);add(pp[i],'same fertile support stems %d'%i,ped[i])
    add(wingp,'real paired attached wing members',wing)
    actors,gate=make_flights(bpy,c,wing,launch,wingp,fall)
    S.frame_end=1085;S.frame_set(484);bpy.context.view_layer.update();assert c['A']['camera_digest'](S)==c['prior']['actual_exact_original_camera_sha256']and c['A']['keydigest'](c['leaf'])==c['prior']['actual_exact_original_leaves_sha256']
    z=dict(scope='V12 distinct adults second real growing season from exact V11; first 720 source dates, existing wood, clock, optics, materials and original ground remain immutable. Native source candidate, optics separately.',source_V11_sha256=P.V11,source_V11_stock_sha256=P.STOCK,source_V11_optic_RGB_sha256=RGB,source_pure_SHA256=QSHA,original_first_720_source_frames_preserved=True,original_V11_native_wood_readback=c['old_exact'],original_exact_leaf_sha256=c['prior']['actual_exact_original_leaves_sha256'],original_exact_camera_sha256=c['prior']['actual_exact_original_camera_sha256'],new_adult_source_frame_span=[721,1085],leaf=leaf,prototypes={p.name:mesh_signature(p.data)for p in proto.values()},attached_carriers=attached,detached_wing_actors=actors,flight_gate=gate,actual_spring_flower_count=584,actual_paired_fertile_samara_count=199)
    z['actual_leaf_native_static']=proof_leaf(bpy,c,leaf,new);z['actual_organ_native_static']=proof_organs(bpy,c,z)
    assert bpy.data.texts.get(TEXT)is None and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    # Compact embedded source identities; full exact independent rows in the
    # external receipt, not a many-MB duplicate editable Text datablock.
    embedded=dict(scope=z['scope'],source_V11_sha256=P.V11,source_pure_SHA256=QSHA,actual_full_author_ledger_sha256=H(js(z)),actual_new_adult_year=[721,1085]);bpy.data.texts.new(TEXT).write(json.dumps(embedded,sort_keys=True));bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=disk(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')

def source_receipt(bpy,c):
    a=json.loads(AUTH.read_bytes());assert a['native_sha256']==disk(bpy.data.filepath)and a['source_V11_sha256']==P.V11 and a['source_pure_SHA256']==QSHA
    e=json.loads(bpy.data.texts[TEXT].as_string());assert e['actual_full_author_ledger_sha256']==H(js({k:v for k,v in a.items()if k not in ('native_sha256','native_bytes')}))
    assert a['original_V11_native_wood_readback']==c['old_exact']and c['A']['keydigest'](c['leaf'])==a['original_exact_leaf_sha256']and c['A']['camera_digest'](c['S'])==a['original_exact_camera_sha256']
    b=bpy.data.objects[a['leaf']['new_leaf']];assert proof_leaf(bpy,c,a['leaf'],b)==a['actual_leaf_native_static']and proof_organs(bpy,c,a)==a['actual_organ_native_static'];return a

def realize(bpy,o):
    # Read-only loaded scene only. Temporarily realize the actual stored
    # instances solely for measured evidence, restore the exact original
    # group topology immediately. Never save a modified scene.
    g=o.modifiers[0].node_group;out=next(x for x in g.nodes if x.type=='GROUP_OUTPUT');dst=out.inputs['Geometry'];assert len(dst.links)==1;old=dst.links[0].from_socket
    before=H(js(graph(g)));r=g.nodes.new('GeometryNodeRealizeInstances');g.links.remove(dst.links[0]);g.links.new(old,r.inputs['Geometry']);g.links.new(r.outputs['Geometry'],dst);o.update_tag();bpy.context.view_layer.update()
    try:
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',v);result=v.reshape(-1,3).copy(),len(m.polygons);e.to_mesh_clear()
    finally:
        g.nodes.remove(r);g.links.new(old,dst);o.update_tag();bpy.context.view_layer.update()
    assert H(js(graph(g)))==before;return result

def smooth5(t):
    t=max(0.,min(1.,t));return t*t*t*(10+t*(-15+6*t))
def active_rows(rows,frame):
    out=[]
    for q in rows:
        if not q['birth']<frame<q['release']:continue
        s=smooth5((frame-q['birth'])/(q['full']-q['birth']));s*=1-smooth5((frame-q['fade'])/(q['release']-q['fade']))*q.get('fade_enabled',1.);out.append((q,s*q['scale']))
    return out

def prove_carrier_pose(bpy,c,row,frame,p):
    o=bpy.data.objects[row['object']];proto=bpy.data.objects[row['prototype']];pv=np.asarray([tuple(v.co)for v in proto.data.vertices],dtype='f8');n=len(pv);active=active_rows(row['actual_rows'],frame);points,faces=realize(bpy,o)
    assert len(points)==len(active)*n and faces==len(active)*len(proto.data.polygons),(o.name,frame,len(points),len(active),n)
    max_error=0.
    for i,(q,scale) in enumerate(active):
        mat=np.asarray(Euler(q['rotation']).to_matrix(),dtype='f8');expected=(pv*scale)@mat.T+np.asarray(p[q['support_vertex']],'f8')+np.asarray(q['offset'],'f8')
        actual=points[i*n:(i+1)*n].astype('f8');err=float(np.max(np.abs(actual-expected)));assert err<6e-6,(o.name,frame,i,err);max_error=max(max_error,err)
    return dict(object=o.name,prototype=proto.name,actual_native_active_instance_count=len(active),actual_realized_mesh_vertices=len(points),actual_realized_mesh_faces=faces,actual_max_evaluated_native_surface_seat_geometry_error_m=max_error)

def prove_year(bpy,c,a,dates):
    S=c['S'];new=bpy.data.objects[a['leaf']['new_leaf']];proto=next(n.inputs['Object'].default_value for n in new.modifiers[0].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo');rows=[];npv=len(proto.data.vertices)
    for f in dates:
        S.frame_set(f);bpy.context.view_layer.update();p=world_surface(c['wood'],bpy);lp,lf=realize(bpy,new);assert len(lp)%npv==0;count=len(lp)//npv;org=[prove_carrier_pose(bpy,c,r,f,p)for r in a['attached_carriers']]
        if f<=721:assert count==0 and lf==0 and all(x['actual_native_active_instance_count']==0 for x in org)
        if f==845:assert count>=3304 and len(lp)>0 and float(np.max(lp[:,2]))>1.0
        if f==1085:assert all(x['actual_native_active_instance_count']==0 for x in org if 'following-year'not in x['object']) and sum(x['actual_native_active_instance_count']for x in org if 'following-year'in x['object'])==266
        # Existing original leaf object and old actual camera are never
        # redirected; save no modified file from this read-only proof.
        active=[r for r in a['detached_wing_actors'] if r['actual_local_release_frame']<=f];hidden=[r for r in a['detached_wing_actors'] if r['actual_local_release_frame']>f]
        for r in active+hidden:
            o=bpy.data.objects[r['object']];assert o.hide_render==(r in hidden) and not o.hide_viewport
        landed=[]
        if f==1085:
            dg=bpy.context.evaluated_depsgraph_get();assert len(active)==398
            for r in active:
                o=bpy.data.objects[r['object']];e=o.evaluated_get(dg);last=r['actual_all_7_second_year_native_motion_keys'][-1]
                assert (e.matrix_world.translation-Vector(last['location'])).length<2e-6 and max(abs(e.matrix_world[i][j]-Euler(last['rotation']).to_matrix()[i][j])for i in range(3)for j in range(3))<2e-6
                m=e.to_mesh();assert len(m.vertices)==len(o.data.vertices);ptr=[e.matrix_world@v.co for v in m.vertices];e.to_mesh_clear();delta=[x.z-grade(bpy,c,x.x,x.y)for x in ptr];assert 0<min(delta)<.00024;landed.append(dict(object=o.name,actual_final_world_mesh_nearest_terrain_m=min(delta)))
        rows.append(dict(frame=f,actual_native_final_wing_terrain_landed_rows=landed,actual_native_new_leaf_instances=count,actual_native_new_leaf_faces=lf,actual_native_new_leaf_bounds_m=[lp.min(0).tolist(),lp.max(0).tolist()]if len(lp)else None,actual_native_organ_instances=org,actual_native_detached_wings_released_count=len(active)))
        print('V12 actual independent phase',f,count,flush=True)
    S.frame_set(484);assert c['A']['camera_digest'](S)==a['original_exact_camera_sha256']and c['A']['keydigest'](c['leaf'])==a['original_exact_leaf_sha256'];return rows

def prove_flights(bpy,c,a,release_lo,release_hi):
    S=c['S'];by=collections.defaultdict(list)
    for r in a['detached_wing_actors']:
        if release_lo<=r['actual_local_release_frame']<=release_hi:by[r['actual_local_release_frame']].append(r)
    result=[]
    for f,rr in sorted(by.items()):
        S.frame_set(f-1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        for r in rr:
            o=bpy.data.objects[r['object']];e=o.evaluated_get(dg);m=e.to_mesh();assert len(m.vertices)==0 and len(m.polygons)==0 and o.hide_render;e.to_mesh_clear()
        S.frame_set(f);bpy.context.view_layer.update();p=world_surface(c['wood'],bpy);dg=bpy.context.evaluated_depsgraph_get()
        for r in rr:
            o=bpy.data.objects[r['object']];e=o.evaluated_get(dg);m=e.to_mesh();start=Vector(p[r['actual_support_vertex']])+Vector(r['actual_support_offset']);err=(e.matrix_world.translation-start).length;rot=Euler(r['actual_same_attached_rotation']).to_matrix();assert err<3e-6 and max(abs(e.matrix_world[i][j]-rot[i][j])for i in range(3)for j in range(3))<2e-6 and len(m.vertices)==len(o.data.vertices)and not o.hide_render;e.to_mesh_clear()
            last=r['actual_all_7_second_year_native_motion_keys'][-1];R=Euler(last['rotation']).to_matrix();pos=Vector(last['location']);ptr=[R@v.co+pos for v in o.data.vertices];delta=[x.z-grade(bpy,c,x.x,x.y)for x in ptr];assert min(delta)>0 and min(delta)<.00024
            result.append(dict(object=o.name,release=f,actual_Evaluated_world_release_support_error_m=err,actual_final_wing_mesh_closest_grade_m=min(delta),actual_no_renderable_or_evaluated_geometry_before_release=True,actual_exact_real_size_mesh_on_release=True))
        print('V12 actual independent wing release',f,len(rr),flush=True)
    S.frame_set(484);assert result;return result

def write_proof(out,r):
    with out.open('x')as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,*arguments=sys.argv[sys.argv.index('--')+1:];assert mode in ('author','verify-source','verify-year','verify-flight')
    if mode=='author':assert not arguments;c=inputs(bpy);author(bpy,c)
    else:
        assert len(arguments)>=1 and Path(bpy.data.filepath)==MASTER;out=Path(arguments[0]);assert not out.exists();c=inputs(bpy,True);a=source_receipt(bpy,c);z=dict(scope=mode,source_V11_sha256=P.V11,native_sha256=disk(MASTER),exact_author_sha256=disk(AUTH),independent_reopen=True,actual_original_and_new_source_full_static_ledger_valid=True)
        if mode=='verify-source':assert len(arguments)==1;z['actual_source_leaf']=a['actual_leaf_native_static'];z['actual_source_organs']=a['actual_organ_native_static']
        elif mode=='verify-year':assert len(arguments)>1;dates=tuple(map(int,arguments[1:]));assert dates in ((43,484,720),(721,750,770),(810,845,880),(930,970,1085));z['actual_clock_and_organic_seat_dates']=prove_year(bpy,c,a,dates)
        elif mode=='verify-flight':assert len(arguments)==3;lo,hi=map(int,arguments[1:]);assert (lo,hi)in ((937,943),(944,950),(951,957),(958,963));z['actual_all_native_wing_member_release_rows']=prove_flights(bpy,c,a,lo,hi)
        assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False);write_proof(out,z)
