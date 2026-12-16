"""An editable fit of a flower's own base to the existing woody seat.
The original control rings, motions, and independent florets stay stored."""
import bpy,numpy as np
from mathutils import Vector as V
D=bpy.data
MOVE='Musubi · living ring displacement'
EDGE='Musubi · soft collar response'
HERO='A · arm2.side2.shoot1__n6__raceme__9'
def fresh_material():
    base=D.materials['08 · Raceme axis']
    mat=base.copy();mat.name='Musubi · living peduncle skin'
    native=bool(base.use_nodes)
    if not native:mat.use_nodes=True
    t=mat.node_tree;nodes=t.nodes;link=t.links.new
    stem=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    if not native:
        stem.inputs['Base Color'].default_value=base.diffuse_color[:]
        stem.inputs['Roughness'].default_value=base.roughness
        stem.inputs['Metallic'].default_value=base.metallic
    a=nodes.new('ShaderNodeAttribute');a.attribute_name=EDGE;a.label='Fade back into the original hanging axis'
    a.location=(-770,280)
    xy=nodes.new('ShaderNodeTexCoord');xy.location=(-1000,-160)
    stretch=nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.location=(-755,-140)
    stretch.inputs[1].default_value=(1.00,1.02,.41);link(xy.outputs['Object'],stretch.inputs[0])
    curls=nodes.new('ShaderNodeTexNoise');curls.location=(-486,-150);curls.label='Weathered outer collar and soft folds'
    curls.inputs['Scale'].default_value=826.;curls.inputs['Detail'].default_value=2.66;curls.inputs['Roughness'].default_value=.59
    link(stretch.outputs[0],curls.inputs['Vector'])
    silk=nodes.new('ShaderNodeBump');silk.location=(442,-222);silk.inputs['Distance'].default_value=.000065
    link(curls.outputs['Fac'],silk.inputs['Height'])
    intensity=nodes.new('ShaderNodeMath');intensity.operation='MULTIPLY';intensity.location=(-220,188)
    intensity.inputs[1].default_value=.45
    link(a.outputs['Fac'],intensity.inputs[0]);link(intensity.outputs[0],silk.inputs['Strength'])
    if stem.inputs['Normal'].is_linked:
        link(stem.inputs['Normal'].links[0].from_socket,silk.inputs['Normal'])
    link(silk.outputs[0],stem.inputs['Normal'])
    mask=nodes.new('ShaderNodeMath');mask.operation='MULTIPLY';mask.inputs[1].default_value=.48;mask.location=(-262,344)
    link(a.outputs['Fac'],mask.inputs[0])
    hue=nodes.new('ShaderNodeValToRGB');hue.location=(-212,-34)
    hue.color_ramp.elements[0].position=.15;hue.color_ramp.elements[0].color=(.087,.095,.038,1)
    hue.color_ramp.elements[1].position=.86;hue.color_ramp.elements[1].color=(.31,.272,.113,1)
    link(curls.outputs['Fac'],hue.inputs[0])
    swap=nodes.new('ShaderNodeMixRGB');swap.blend_type='MIX';swap.location=(264,322)
    link(mask.outputs[0],swap.inputs[0]);link(hue.outputs[0],swap.inputs[2])
    old=stem.inputs['Base Color']
    if old.is_linked:link(old.links[0].from_socket,swap.inputs[1])
    else:swap.inputs[1].default_value=old.default_value[:]
    link(swap.outputs[0],old)
    return mat

def group_for_collars(mat):
    g=D.node_groups.new('Musubi · a living collar on the same flower axis','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    nodes=g.nodes;link=g.links.new
    a=nodes.new('NodeGroupInput');a.location=(-650,86)
    field=nodes.new('GeometryNodeInputNamedAttribute');field.data_type='FLOAT_VECTOR';field.inputs['Name'].default_value=MOVE
    field.location=(-630,-98)
    move=nodes.new('GeometryNodeSetPosition');move.label='Only the three old basal rings';move.location=(-285,100)
    link(a.outputs['Geometry'],move.inputs['Geometry']);link(field.outputs['Attribute'],move.inputs['Offset'])
    layer=nodes.new('GeometryNodeSetMaterial');layer.location=(15,85);layer.inputs['Material'].default_value=mat
    link(move.outputs['Geometry'],layer.inputs['Geometry'])
    b=nodes.new('NodeGroupOutput');b.location=(345,91);link(layer.outputs['Geometry'],b.inputs['Geometry'])
    return g

def nudge(o,d,group):
    m=o.data;assert m.users==1 and not o.modifiers and len(m.vertices)==65
    arr=np.zeros((65,3),dtype='f');arr[:15]=d['arr']
    m.attributes.new(MOVE,'FLOAT_VECTOR','POINT').data.foreach_set('vector',arr.ravel())
    eta=np.zeros(65,dtype='f');eta[:20]=np.repeat((1.,.89,.72,.08),5)
    m.attributes.new(EDGE,'FLOAT','POINT').data.foreach_set('value',eta)
    g=o.modifiers.new('Musubi · original raceme at its wood seat','NODES');g.node_group=group
    o['Musubi · wood seat']=d['host']
    o['Musubi · original skin rings']=3
    o['Musubi · basal diameter mm']=d['root_diameter_mm']
    o['Musubi · native shoulder']=d['site']
    return {'seat':d['host'],'maximum_displacement_mm':d['largest_move_mm'],'diameter_mm':d['root_diameter_mm']}

def sight(s):
    # A second observation camera. Keep the old matching lens 83 intact.
    stage=next(c for c in D.collections if c.name.startswith('02  /  Photography'))
    original=D.objects[HERO]
    ray=V((-.61,.72,.325)).normalized()
    data=D.cameras.new('Musubi · Where the new flower leaves the wood')
    o=D.objects.new('84 · Where the spring flower starts',data)
    stage.objects.link(o);o['Width']=1160;o['Height']=916;o['Musubi · raceme']=original.name
    data.sensor_width=36.;data.lens=84.;radius=.047*data.lens/data.sensor_width
    data.clip_start=.001;data.dof.use_dof=True;data.dof.focus_distance=radius;data.dof.aperture_fstop=42.
    o.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    centre=sum((p.co for p in original.data.vertices[15:20]),V((0,0,0)))*.2
    for f in range(620,1094,4):
        root=world(original,f)
        spot=root@centre*.12+root.translation*.88
        o.location=spot+ray*radius
        o.keyframe_insert('location',frame=f)
    for c in o.animation_data.action.fcurves:
        for p in c.keyframe_points:p.interpolation='LINEAR'
        c.update()
