"""Aster Relay — original nonliteral beacon art, Blender/Cycles."""
from pathlib import Path
from mathutils import Vector
import math
import bpy

HERE=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=192
scene.cycles.use_denoising=False
scene.render.image_settings.color_management='FOLLOW_SCENE'
scene.cycles.seed=431
scene.render.resolution_x=192
scene.render.resolution_y=192
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.image_settings.color_depth='16'
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=-0.25

def surface(name, rgb, metallic, rough, light=0, transmission=0, etched=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*rgb,1)
    tree=mat.node_tree
    p=tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Emission Color'].default_value=(*rgb,1)
    p.inputs['Emission Strength'].default_value=light
    p.inputs['Metallic'].default_value=metallic
    p.inputs['Roughness'].default_value=rough
    p.inputs['IOR'].default_value=1.45
    p.inputs['Transmission Weight'].default_value=transmission
    if etched:
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.label='Tiny frosted engravings'
        noise.inputs['Scale'].default_value=19.0
        noise.inputs['Detail'].default_value=2.0
        noise.inputs['Roughness'].default_value=.63
        ramp=tree.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.19
        ramp.color_ramp.elements[0].color=(*(v*.36 for v in rgb),1)
        ramp.color_ramp.elements[1].position=.87
        ramp.color_ramp.elements[1].color=(*(min(1,v*1.34) for v in rgb),1)
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.15
        bump.inputs['Distance'].default_value=.032
        tree.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return mat

def shade(obj, material):
    if not obj.data.materials:
        obj.data.materials.append(material)
    else:
        obj.data.materials[0]=material
    for f in obj.data.polygons:f.use_smooth=True

def sphere(name,z,scale):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,location=(0,0,z))
    obj=bpy.context.object
    obj.name=name
    obj.scale=scale
    return obj

def torus(name,z,size,tube):
    bpy.ops.mesh.primitive_torus_add(major_segments=112,minor_segments=12,major_radius=size,
        minor_radius=tube,location=(0,0,z))
    obj=bpy.context.object
    obj.name=name
    return obj

lens=sphere('Convex frosted lens',.01,(.54,.54,.18))
body=sphere('Recessed opal body',-.035,(.482,.482,.173))
core=sphere('Off-axis luminous seed',.153,(.206,.187,.072))
core.location.x=-.052
core.location.y=.069
rim=torus('Fine dark enclosing rim',.036,.549,.017)
inner=torus('Quiet inset filament',.137,.355,.009)
inner.scale.x=1.009
inner.scale.y=.993
# Two actual curved lens highlights from area lights, not painted white dots.
data=bpy.data.cameras.new('Orthographic product plate')
camera=bpy.data.objects.new('Orthographic product plate',data)
scene.collection.objects.link(camera)
camera.location=(.02,-.04,4)
camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat('-Z','Y').to_euler()
data.type='ORTHO'
data.ortho_scale=1.80
scene.camera=camera

world=bpy.data.worlds.new('Quiet neutral lighting environment')
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.14,.18,.27,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.30
scene.world=world
def area(name,pos,power,color,size,shape='DISK',size_y=.4):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.color=color
    data.shape=shape
    data.size=size
    if shape=='RECTANGLE': data.size_y=size_y
    light=bpy.data.objects.new(name,data)
    scene.collection.objects.link(light)
    light.location=pos
    light.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
area('Long moon-white reflection',(-2.4,2.7,3.4),141,(.79,.87,1.0),2.3,'RECTANGLE',.38)
area('Low violet edge',(2.8,-.7,1.7),49,(.63,.58,1.0),1.65)
area('Soft amber return',(-.5,-2.4,2.1),27,(1.0,.77,.54),1.55)

variants={
 'anchor': [
  ('Anchor · honey glass',(.61,.35,.15),.11,.25,.03,.28,True),
  ('Anchor · amber opal',(.78,.38,.11),.44,.38,.125,0,True),
  ('Anchor · shell core',(1,.84,.48),.12,.34,.62,0,True),
  ('Anchor · antique bronze',(.36,.20,.105),.67,.28,.07,0,False),
  ('Anchor · edge light',(.96,.69,.28),.10,.40,.145,0,True),
 ],
 'link': [
  ('Link · blue frost',(.20,.34,.67),.12,.25,.03,.28,True),
  ('Link · violet opal',(.27,.39,.74),.44,.38,.12,0,True),
  ('Link · shell core',(.71,.85,1),.10,.34,.59,0,True),
  ('Link · blue-black silver',(.18,.24,.40),.69,.29,.07,0,False),
  ('Link · edge light',(.52,.70,.97),.10,.40,.125,0,True),
 ],
}
allm={k:[surface(*spec) for spec in specs] for k,specs in variants.items()}
for materials in allm.values():
    for material in materials:material.use_fake_user=True
objs=[lens,body,core,rim,inner]
def select(k):
    for obj,mat in zip(objs,allm[k]):shade(obj,mat)

select('anchor')
scene['Artwork']='Aster Relay, compact Story navigation material, not a physical star photograph.'
scene['Materials']='Original anchor and link editions are retained in the editable material library.'
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//raw-anchor.png'
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'aster-relay.blend'),compress=True)
for key in variants:
    select(key)
    scene.render.filepath=str(HERE/('raw-'+key+'.png'))
    bpy.ops.render.render(write_still=True)
