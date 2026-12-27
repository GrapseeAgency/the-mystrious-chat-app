"""Fresh exact D6 small interwhorl source native module, independent of lost
historical D9/D10 authority. Reviewed D10 GN local host edge algorithm copied
from ordinary surviving source. Only new additive source twigs; original D6
root/needles/scaffold left intact. Native root-coordinated author only."""
import hashlib,json,math
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def f32(x):return np.asarray(x,'<f4').tobytes()
def make_materials(bpy,x):
    # New minor living twigs only. Existing D9 material node trees untouched.
    cols=[(.20,.145,.093,1),(.082,.173,.153,1),(.112,.22,.196,1),(.152,.264,.235,1),(.19,.097,.048,1)];names=['young twig cortex','slate green needle','glaucous blue green needle','bright new wax needle','papery small vegetative bud'];out=[]
    for i,(name,col) in enumerate(zip(names,cols)):
        m=bpy.data.materials.new('D10 '+name);m.use_nodes=True;m.diffuse_color=col;g=m.node_tree;bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=col;bs.inputs['Roughness'].default_value=.68 if i in (0,4)else .57;bs.inputs['Specular IOR Level'].default_value=.24
        if i in (1,2,3):
            n=g.nodes.new('ShaderNodeAttribute');n.attribute_name='D10 organ birth';n.attribute_type='GEOMETRY';a=g.nodes.new('ShaderNodeValue');a.name='D10 actual plant age';x['driver'](a.outputs[0],'default_value','a',x['VA']);z=g.nodes.new('ShaderNodeMath');z.operation='SUBTRACT';g.links.new(a.outputs[0],z.inputs[0]);g.links.new(n.outputs['Fac'],z.inputs[1]);mp=g.nodes.new('ShaderNodeMapRange');mp.clamp=True;mp.interpolation_type='SMOOTHERSTEP';mp.inputs['From Min'].default_value=.01;mp.inputs['From Max'].default_value=.70;g.links.new(z.outputs[0],mp.inputs['Value']);r=g.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(col[0]*1.46,col[1]*1.35,col[2]*1.17,1);r.color_ramp.elements[1].color=col;g.links.new(mp.outputs[0],r.inputs['Fac']);g.links.new(r.outputs['Color'],bs.inputs['Base Color'])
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


def install_interwhorl(bpy,D,S,driver,VA,source):
    from mathutils import Matrix
    p=Path(source);receipt=json.loads((p/'source-proof.json').read_bytes());raw=(p/'actual-interwhorl-shoot-meshes.json').read_bytes();assert H(raw)==receipt['actual_new_mesh_source_sha256'] and receipt['actual_new_shoot_count']==18
    C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));trunk=D.objects['Wood continuous bole · shared annual rings'];assert len(trunk.data.vertices)==9792
    plan=json.loads(raw);rows=plan['actual_source_sites'];protos=plan['actual_individual_twig_meshes'];assert len(rows)==len(protos)==18
    rigs={int(o['native_axis_id']):o for o in D.objects if 'native_axis_id'in o}
    x=dict(C=C,trunk=trunk,VA=VA,driver=driver)
    col=D.collections.new('Fresh D6 actual juvenile interwhorl small shoots');S.collection.children.link(col);mats=make_materials(bpy,x);rr=[]
    for r,pr in zip(rows,protos):
        name='Fresh D6 '+r['name'];assert D.objects.get(name)is None
        me=D.meshes.new(name);me.from_pydata(pr['vertices_m'],[],pr['faces']);me.update();assert len(me.vertices)==pr['native_vertex_count'] and len(me.polygons)==pr['native_face_count']
        coords=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',coords);assert H(coords.tobytes())==pr['actual_exact_vertex_f32_sha256']
        for m in mats:me.materials.append(m)
        for f,i in zip(me.polygons,pr['face_material_index']):f.material_index=i;f.use_smooth=i in (0,4)
        for n,val,t in [('D10 organ birth',pr['actual_organ_birth'],'FLOAT'),('D10 organ retirement',pr['actual_organ_retirement'],'FLOAT'),('D10 exact organ surface seat',pr['actual_organ_base_m'],'FLOAT_VECTOR'),('D10 organ kind',pr['actual_organ_kind'],'INT'),('D10 source vertex index',list(range(len(me.vertices))),'INT')]:
            a=me.attributes.new(n,t,'POINT');a.data.foreach_set('vector'if t=='FLOAT_VECTOR'else'value',np.asarray(val,'i4'if t=='INT' else'f4').reshape(-1))
        o=D.objects.new(name,me);col.objects.link(o);o.parent=rigs[r['actual_original_host_axis']];o.matrix_parent_inverse=Matrix.Identity(4);o.location=(0,0,0);o.rotation_mode='XYZ';o.rotation_euler=Matrix(r['actual_host_relative_axis_frame']).to_euler();o.scale=(1,1,1);o['fresh_D6_interwhorl_host']=r['actual_original_host_axis']
        g,aid=twig_group(bpy,x,r);md=o.modifiers.new('Actual evaluated living original stem surface','NODES');md.node_group=g;md[aid]=0.;driver(o,md.path_from_id()+'["'+aid+'"]','a',VA)
        assert o.animation_data.drivers[0].driver.is_simple_expression
        rr.append(dict(native_object=name,actual_source_mesh_sha256=H(coords.tobytes()),actual_original_host_axis=r['actual_original_host_axis'],actual_host_surface_indices=[r['actual_original_surface_index0'],r['actual_original_surface_index1']],actual_age_socket=aid))
    S.frame_set(43);bpy.context.view_layer.update()
    fact=dict(scope='Fresh D6 native source new interwhorl author only, independent stock/visual pending',actual_fresh_d6_source_receipt_sha256=H((p/'source-proof.json').read_bytes()),actual_18_new_twigs=rr,actual_501_new_needle_source_sites=True)
    D.texts.new('Fresh D6 actual new interwhorl source native receipt').write(json.dumps(fact,sort_keys=True,indent=2));return fact
