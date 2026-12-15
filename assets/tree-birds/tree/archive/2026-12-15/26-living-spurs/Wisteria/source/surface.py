"""Non-destructive refinement of the native wooden tube islands.
The five/six-wire cages, independent bud islands, and clocks are still there."""
from pathlib import Path
import bpy,numpy as np
D=bpy.data
FACE='Fushi · native wood only'
SHIFT='Fushi · seated offset'
AXIAL='Fushi · old basal station'
AGE='Fushi · rind at the heel'
PIN='Fushi · seated basal ring'
CAP='Fushi · original base cap'
RIM='Fushi · foot edge held in the older wood'

def find(s,*labels):
    for name in labels:
        p=s.get(name)
        if p:return p
    raise KeyError((labels,[q.name for q in s]))

def weathered_surface():
    old=D.materials.get('03 · Cinnamon spur');assert old is not None and old.use_nodes
    material=old.copy();material.name='Fushi · Cinnamon over living wood'
    t=material.node_tree;n=t.nodes;link=t.links.new
    bs=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    coord=n.new('ShaderNodeTexCoord');coord.label='Millimetres on this same edit';coord.location=(-870,-160)
    bump=n.new('ShaderNodeBump');bump.location=(420,-432)
    bump.inputs['Strength'].default_value=.26
    bump.inputs['Distance'].default_value=.000074
    bark=n.new('ShaderNodeTexNoise');bark.location=(-420,-190);bark.label='Uneven cork of the older heel'
    aspect=n.new('ShaderNodeVectorMath');aspect.operation='MULTIPLY';aspect.location=(-635,-155)
    aspect.inputs[1].default_value=(.44,1.31,1.24)
    link(coord.outputs['Object'],aspect.inputs[0]);link(aspect.outputs[0],bark.inputs['Vector'])
    bark.inputs['Scale'].default_value=980.
    bark.inputs['Detail'].default_value=3.0
    bark.inputs['Roughness'].default_value=.57
    bark.inputs['Distortion'].default_value=.33
    a=n.new('ShaderNodeAttribute');a.attribute_name=AGE;a.location=(-630,290);a.label='Fades along existing woody surface'
    way=n.new('ShaderNodeMath');way.operation='MULTIPLY';way.location=(-250,300);way.inputs[1].default_value=.42
    link(a.outputs['Fac'],way.inputs[0]);link(way.outputs[0],bump.inputs['Strength'])
    link(bark.outputs['Fac'],bump.inputs['Height'])
    if bs.inputs['Normal'].is_linked:
        link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])
    colour=n.new('ShaderNodeMixRGB');colour.blend_type='MIX';colour.label='Keep original bark hue; age the base'
    shade=n.new('ShaderNodeValToRGB');shade.location=(-145,-80)
    r=shade.color_ramp
    r.elements[0].position=.19;r.elements[0].color=(.118,.085,.047,1.)
    r.elements[1].position=.81;r.elements[1].color=(.325,.250,.156,1.)
    link(bark.outputs['Fac'],shade.inputs[0]);link(shade.outputs['Color'],colour.inputs[2])
    colour.location=(303,295)
    mask=n.new('ShaderNodeMath');mask.operation='MULTIPLY';mask.location=(-15,305);mask.inputs[1].default_value=.22
    link(a.outputs['Fac'],mask.inputs[0]);link(mask.outputs[0],colour.inputs[0])
    dst=bs.inputs['Base Color']
    if dst.is_linked:link(dst.links[0].from_socket,colour.inputs[1])
    else:colour.inputs[1].default_value=dst.default_value[:]
    link(colour.outputs[0],dst)
    return material

def get_surface_group(material):
    t=D.node_groups.new('Fushi · round old wood; retain the live buds','GeometryNodeTree')
    t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    n=t.nodes;link=t.links.new
    i=n.new('NodeGroupInput');i.location=(-790,88)
    out=n.new('NodeGroupOutput');out.location=(835,89)
    pick=n.new('GeometryNodeSeparateGeometry');pick.domain='FACE';pick.location=(-515,80)
    solid=n.new('GeometryNodeInputNamedAttribute');solid.data_type='BOOLEAN';solid.inputs['Name'].default_value=FACE;solid.location=(-790,-125)
    link(i.outputs['Geometry'],pick.inputs['Geometry']);link(solid.outputs['Attribute'],pick.inputs['Selection'])
    link(pick.outputs['Selection'],find((p:=n.new('GeometryNodeSetPosition')).inputs,'Geometry','Mesh'))
    p.location=(-220,170);p.label='Short basal adjustment only'
    a=n.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=SHIFT;a.location=(-510,-54)
    link(a.outputs['Attribute'],p.inputs['Offset'])
    sub=n.new('GeometryNodeSubdivisionSurface');sub.location=(18,170);sub.label='Round the same little woody tube'
    find(sub.inputs,'Level').default_value=2
    edge=sub.inputs.get('Edge Crease')
    if edge is not None:
        corners=n.new('GeometryNodeInputNamedAttribute');corners.data_type='FLOAT';corners.inputs['Name'].default_value=RIM;corners.location=(-238,-222)
        link(corners.outputs['Attribute'],edge)
    pin=n.new('GeometryNodeInputNamedAttribute');pin.data_type='FLOAT';pin.inputs['Name'].default_value=PIN;pin.location=(-240,-70)
    link(pin.outputs['Attribute'],find(sub.inputs,'Vertex Crease','Crease'))
    link(p.outputs['Geometry'],find(sub.inputs,'Mesh','Geometry'))
    m=n.new('GeometryNodeSetMaterial');m.inputs['Material'].default_value=material;m.location=(265,165)
    link(find(sub.outputs,'Mesh','Geometry'),m.inputs['Geometry'])
    join=n.new('GeometryNodeJoinGeometry');join.location=(590,75)
    link(m.outputs['Geometry'],join.inputs['Geometry'])
    link(pick.outputs['Inverted'],join.inputs['Geometry'])
    link(join.outputs['Geometry'],out.inputs['Geometry'])
    return t

def attr(mesh,key,ty,domain,values):
    a=mesh.attributes.new(key,ty,domain)
    pack='vector' if ty=='FLOAT_VECTOR' else 'value'
    a.data.foreach_set(pack,values.ravel())
    return a

def refine(o,q,push,ratio,sample_id,group):
    m=o.data
    n,L,rows,j0,j1,caps=q
    coords=np.array([v.co[:] for v in m.vertices[:L]],dtype='d').reshape(-1,n,3)
    rad=coords-coords.mean(1)[:,None,:]
    face=np.zeros(len(m.polygons),dtype=np.bool_);face[:caps[-1]+1]=True
    disp=np.zeros((len(m.vertices),3),dtype='f')
    radii=np.linalg.norm(rad,axis=2).mean(1)
    # Let the root run under the older skin. Fade over one short section
    # and leave the later shoots, fruit axes and all bud islands intact.
    disp[:n]+=push
    disp[n:2*n]+=.12*np.array(push)
    # Match the actual older supporting cane, rather than leave a wide
    # six-sided plate at the end of a fraction-millimetre twig. This is
    # a scalar correction around the inherited tube's existing centre.
    disp[:n]+=(rad[0]*(ratio-1.)).astype('f')
    disp[n:2*n]+=(rad[1]*(ratio-1.)*.35).astype('f')
    if o.name.startswith('Whip')and rows>3:
        disp[2*n:3*n]+=(rad[2]*(ratio-1.)*.065).astype('f')
    axial=np.ones(len(m.vertices),dtype='f')*(-9)
    axial[:L]=np.repeat(np.arange(rows,dtype='f'),n)
    pos=np.zeros(len(m.vertices),dtype='f')
    pos[:L]=np.repeat(np.exp(-np.arange(rows)*.265),n)
    attr(m,FACE,'BOOLEAN','FACE',face);attr(m,SHIFT,'FLOAT_VECTOR','POINT',disp)
    attr(m,AXIAL,'FLOAT','POINT',axial);attr(m,AGE,'FLOAT','POINT',pos)
    pin=np.zeros(len(m.vertices),dtype='f');pin[:n]=1.
    cap=np.zeros(len(m.polygons),dtype=np.bool_);cap[caps[0]]=True
    attr(m,PIN,'FLOAT','POINT',pin);attr(m,CAP,'BOOLEAN','FACE',cap)
    rim=np.full(len(m.edges),.06,dtype='f')
    for e in m.edges:
        if max(e.vertices)<n:rim[e.index]=1.
    attr(m,RIM,'FLOAT','EDGE',rim)
    mod=o.modifiers.new('Fushi · living sheath at the native spur','NODES');mod.node_group=group
    o['Fushi · axis sides']=n;o['Fushi · woody vertices']=L
    o['Fushi · camera sample']=int(sample_id)
    o['Fushi · local heel displacement metres']=list(push)
    o['Fushi · heel radius ratio']=ratio
    o['Fushi · unchanged bud vertices']=len(m.vertices)-L
    return {'root_mm':float(j0*1e3),'distal_mm':float(j1*1e3),'shift_mm':float(np.linalg.norm(push)*1e3),'wood_vertices':L,
            'new_control_heel_mm':float(ratio*j0*1e3),'nonwood_vertices':len(m.vertices)-L,'rows':rows,'sides':n}
