"""Afterlight / same year-one leaves, retained after their original cutoff.
Literature establishes leaf fall and decay, not the chosen calendar or fractions.
No original object, animation, material, mesh or ground settings are mutated."""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def xyz(mesh):
    p=np.empty(len(mesh.vertices)*3,'f'); mesh.vertices.foreach_get('co',p)
    return p.reshape(-1,3)

def at_frame(s,fr):
    s.frame_set(fr); bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()

def k(owner, prop, v, f):
    setattr(owner,prop,v); owner.keyframe_insert(data_path=prop,frame=f)

def active_range(o,start,end):
    for prop in ('hide_render','hide_viewport'):
        for f,v in [(start-1,True),(start,False),(end-1,False),(end,True)]:
            k(o,prop,v,f)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path not in ('hide_render','hide_viewport'):continue
        for q in fc.keyframe_points:q.interpolation='CONSTANT'

def ground_index(sc,dg):
    # Use only the inherited continuous floor. Grass blades are not sampled
    # as collision geometry; actual leaf edges may be visually screened.
    o=next((o for o in sc.objects if o.type=='MESH' and o.name.startswith('Orchard floor')),None)
    if o is None: return None,None
    ob=o.evaluated_get(dg)
    return BVHTree.FromObject(o,dg),ob.matrix_world.copy()

def height(terrain,x,y):
    b,M=terrain
    if not b: return None
    I=M.inverted(); high=I@Vector((x,y,.75)); low=I@Vector((x,y,-.8))
    p,*_=b.ray_cast(high,low-high,(low-high).length)
    return (M@p).z if p is not None else None

def weather_mat(mat,name,start,retire):
    if mat is None or not mat.use_nodes:return mat
    new=mat.copy();new.name=name; new.use_fake_user=False
    t=new.node_tree; ns=t.nodes; ls=t.links
    if t.animation_data and t.animation_data.action:t.animation_data.action=t.animation_data.action.copy()
    b=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
    out=next(n for n in ns if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    if not b or not out.inputs['Surface'].is_linked:return new
    value=ns.new('ShaderNodeValue'); value.name='Weather / original on day one'
    value.location=b.location+Vector((-800,410))
    for d,f in [(0,start),(.04,start+16),(.42,1194),(.70,1253),(.88,1282),(1,retire)]:k(value.outputs[0],'default_value',d,f)
    coord=ns.new('ShaderNodeTexCoord'); coord.location=b.location+Vector((-1220,130))
    n=ns.new('ShaderNodeTexNoise');n.location=b.location+Vector((-1010,120))
    n.inputs['Scale'].default_value=6.3;n.inputs['Detail'].default_value=3.0;n.inputs['Roughness'].default_value=.67
    ls.new(coord.outputs['Generated'],n.inputs['Vector'])
    ramp=ns.new('ShaderNodeValToRGB');ramp.label='Irregular weathered brown tissue'; ramp.location=b.location+Vector((-760,140))
    for el,pos,col in [(ramp.color_ramp.elements[0],0.,(.023,.010,.004,1)),
                       (ramp.color_ramp.elements[1],1.,(.238,.139,.052,1))]:el.position=pos;el.color=col
    ls.new(n.outputs['Fac'],ramp.inputs[0])
    co=b.inputs['Base Color']; saved=co.links[0].from_socket if co.is_linked else None
    mix=ns.new('ShaderNodeMixRGB');mix.label='Loss of ochre and dry patching';mix.location=b.location+Vector((-320,340))
    if saved:ls.new(saved,mix.inputs[1])
    else:mix.inputs[1].default_value=co.default_value
    ls.new(value.outputs[0],mix.inputs[0]);ls.new(ramp.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],co)
    rough=b.inputs['Roughness']
    dry=ns.new('ShaderNodeMixRGB');dry.label='Dry matte cuticle';dry.location=b.location+Vector((-312,60))
    ls.new(value.outputs[0],dry.inputs[0])
    if rough.is_linked:ls.new(rough.links[0].from_socket,dry.inputs[1])
    else:dry.inputs[1].default_value=(rough.default_value,)*3+(1.,)
    dry.inputs[2].default_value=(.86,.86,.86,1.)
    ls.new(dry.outputs[0],rough)
    rem=ns.new('ShaderNodeMapRange');rem.label='Fragmentation after thaw'; rem.location=b.location+Vector((-300,-280))
    rem.inputs['From Min'].default_value=.72;rem.inputs['From Max'].default_value=1.
    rem.inputs['To Min'].default_value=-.11;rem.inputs['To Max'].default_value=1.10
    ls.new(value.outputs[0],rem.inputs['Value'])
    gate=ns.new('ShaderNodeMath');gate.operation='GREATER_THAN';gate.location=b.location+Vector((0,-290))
    ls.new(rem.outputs['Result'],gate.inputs[0]);ls.new(n.outputs['Fac'],gate.inputs[1])
    transparent=ns.new('ShaderNodeBsdfTransparent');transparent.location=out.location+Vector((-260,-270))
    prior=out.inputs['Surface'].links[0].from_socket
    surface=ns.new('ShaderNodeMixShader');surface.location=out.location+Vector((-100,0))
    ls.new(gate.outputs[0],surface.inputs[0]);ls.new(prior,surface.inputs[1]);ls.new(transparent.outputs[0],surface.inputs[2]);ls.new(surface.outputs[0],out.inputs['Surface'])
    return new

def curl_group():
    old=bpy.data.node_groups.get('Afterlight first litter · weathered silhouette')
    if old:return old
    G=bpy.data.node_groups.new('Afterlight first litter · weathered silhouette','GeometryNodeTree')
    add=lambda n,i,t:G.interface.new_socket(name=n,in_out=i,socket_type=t)
    add('Geometry','INPUT','NodeSocketGeometry')
    for k in ('Wear','X minimum','Length','Centre X','Half width','Curl world','World lift from X','World lift from Y','Z response'):
        add(k,'INPUT','NodeSocketFloat')
    add('Geometry','OUTPUT','NodeSocketGeometry')
    N=G.nodes; L=G.links
    inp=N.new('NodeGroupInput');inp.location=(-1060,170)
    read=N.new('GeometryNodeInputPosition');read.location=(-1060,-70)
    sep=N.new('ShaderNodeSeparateXYZ');sep.location=(-862,-70);L.new(read.outputs[0],sep.inputs[0])
    def w(v,t):
        if isinstance(v,(int,float)):t.default_value=v
        else:L.new(v,t)
    def m(op,a,b,x,y):
        q=N.new('ShaderNodeMath');q.operation=op;q.location=(x,y);w(a,q.inputs[0])
        if b is not None:w(b,q.inputs[1])
        return q.outputs[0]
    x,y,z=[sep.outputs[n]for n in 'XYZ'];src=lambda n:inp.outputs[n]
    along=m('DIVIDE',m('SUBTRACT',x,src('X minimum'),-680,-130),src('Length'),-510,-130)
    edge=m('DIVIDE',m('ABSOLUTE',y,None,-688,-298),src('Half width'),-510,-298)
    dX=m('MULTIPLY',m('SUBTRACT',x,src('Centre X'),-690,385),m('ADD',-.12,m('MULTIPLY',edge,-.06,-330,260),-150,260),20,368)
    sy=m('MULTIPLY',m('ADD',.07,m('MULTIPLY',along,.23,-321,65),-143,61),
        m('ADD',.5,m('MULTIPLY',edge,.5,-330,-158),-157,-157),20,60)
    dY=m('MULTIPLY',sy,m('MULTIPLY',y,-1.,-140,-330),190,75)
    bend=m('MULTIPLY',m('POWER',edge,1.6,-315,-460),
        m('SINE',m('MULTIPLY',m('ADD',.16,m('MULTIPLY',along,.69,-339,-690),-163,-688),3.14159265358979,22,-689),None,194,-689),366,-478)
    bump=m('MULTIPLY',bend,src('Curl world'),537,-475)
    delta=m('ADD',m('MULTIPLY',dX,src('World lift from X'),360,400),m('MULTIPLY',dY,src('World lift from Y'),359,165),535,294)
    dZ=m('DIVIDE',m('SUBTRACT',bump,delta,716,57),src('Z response'),902,57)
    v=N.new('ShaderNodeCombineXYZ');v.location=(1098,42)
    for j,p in enumerate((dX,dY,dZ)):L.new(p,v.inputs[j])
    scale=N.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.location=(1290,40)
    L.new(v.outputs[0],scale.inputs[0]);L.new(src('Wear'),scale.inputs['Scale'])
    s=N.new('GeometryNodeSetPosition');s.location=(1490,205);L.new(src('Geometry'),s.inputs['Geometry']);L.new(scale.outputs['Vector'],s.inputs['Offset'])
    out=N.new('NodeGroupOutput');out.location=(1690,204);L.new(s.outputs['Geometry'],out.inputs['Geometry'])
    return G

def juvenile(sc,scene_id):
    col=bpy.data.collections.new(scene_id+' · Afterlight / first autumn litter');sc.collection.children.link(col)
    donors=sorted((o for o in sc.objects if ' / First Wood / Leaf ' in o.name),key=lambda o:o.name)
    assert len(donors)==8
    report=[]
    for i,o in enumerate(donors):
        fc=next(fc for fc in o.animation_data.action.fcurves if fc.data_path=='hide_render')
        cutoff=int(max(q.co.x for q in fc.keyframe_points if q.co.y>.5))
        # A scene switch can leave previously hidden meshes unscheduled
        # until entering their active range; revisit from the flight date.
        at_frame(sc,cutoff-10)
        g=at_frame(sc,cutoff-1)
        ev=o.evaluated_get(g)
        assert not o.hide_render and not ev.hide_render, (sc.name,o.name,sc.frame_current,cutoff,o.hide_render,ev.hide_render,fc.evaluate(cutoff-1))
        M=ev.matrix_world.copy();P=xyz(ev.data)
        me=o.data
        orig_materials=[m.name for m in me.materials]
        name=scene_id+' · Afterlight / settled blade '+str(i+1)
        n=bpy.data.objects.new(name,me);col.objects.link(n);n.matrix_world=M
        n['Afterlight source object']=o.name;n['Original landing phase last visible']=cutoff-1
        n['Wind stays archived']='Inherited leaf mesh shared unchanged. Exact last resting blade continues on its own track.'
        end=1309+5*(i%4)+i
        for m_idx,mat in enumerate(list(me.materials)):
            slot=n.material_slots[m_idx];slot.link='OBJECT';slot.material=weather_mat(mat,n.name+' · '+str(m_idx),cutoff,end)
        assert all(slot.material is not None for slot in n.material_slots)
        A=np.asarray(M,dtype='f8')
        wide=.0012+.00145*(i%3)
        G=curl_group();md=n.modifiers.new('A few millimetres of uneven curl','NODES');md.node_group=G
        mn=float(P[:,0].min());ell=float(np.ptp(P[:,0]));other=float(np.max(abs(P[:,1])))
        if abs(A[2,2])<.041:q=math_copysign(.041,A[2,2])
        else:q=float(A[2,2])
        inputs={'Wear':0.,'X minimum':mn,'Length':ell,'Centre X':float(np.median(P[:,0])),'Half width':max(.001,other),
                'Curl world':wide,'World lift from X':float(A[2,0]),'World lift from Y':float(A[2,1]),'Z response':q}
        keys={z.name:z.identifier for z in G.interface.items_tree if z.in_out=='INPUT' and z.name!='Geometry'}
        for label,v in inputs.items():md[keys[label]]=v
        tag=keys['Wear']
        for f,v in [(cutoff,0.),(cutoff+19,.14),(1198,.51),(1258,.87),(end,1.)]:
            md[tag]=v;md.keyframe_insert(data_path='["'+tag+'"]',frame=f)
        active_range(n,cutoff,end)
        g=at_frame(sc,cutoff);assert o.hide_render and not n.hide_render,(sc.name,n.name,cutoff)
        nd=n.evaluated_get(g)
        assert np.array_equal(xyz(nd.data),P) and np.max(abs(np.asarray(nd.matrix_world)-A))<1e-6
        # Independent physical support witness on the inherited terrain
        # at the proof pose. Grass remains untouched and may screen.
        W=P@A[:3,:3].T+A[:3,3]
        terr=ground_index(sc,g)
        floor=np.array([height(terr,x,y) for x,y,z in W[::37]],dtype='f8')
        has=np.isfinite(floor)
        report.append(dict(original=o.name,new=n.name,match_frame=cutoff-1,new_start=cutoff,retire_frame=end,vertices=len(P),
            matrix=A.tolist(),handeval_equal=True,original_materials=orig_materials,sampled_ground_rays=int(has.sum()),
            xy_m=[float(t) for t in A[:2,3]],maximum_authored_curl_mm=wide*1000))
        print(sc.name,'settled',o.name,cutoff,end,len(P),int(has.sum()),flush=True)
    return report
from math import copysign as math_copysign
