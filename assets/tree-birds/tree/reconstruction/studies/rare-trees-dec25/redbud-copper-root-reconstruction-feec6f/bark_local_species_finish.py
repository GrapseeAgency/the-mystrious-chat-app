"""Editable native material delta for Redbud and Copper Beech.

No displacement or geometry change. Apply only to a stock-reopened derivative
with a complete mature local axial VECTOR attribute. Existing juvenile pigment,
source age clock, geometry, roots and seasonal animation remain in place.
No Blender execution is claimed by this source module.
"""
from __future__ import annotations
import math
POLICY={
 'rising-sun-redbud':{
   'palette':('51463e','7c6a5b','aa9681'),
   'broad_scale':(20.,20.,6.), 'edge_scale':(110.,110.,23.),
   'warp_m':.0065,'bump_m':.0016,'bump':.27,'color_strength':.46,
   'root_color_scale':.65,'existing_mature_bump_scale':.45,
   'description':'Longitudinally elongated, irregular shallow mature scales over muted gray-brown cortex; younger cane remains smooth.'
 },
 'copper-beech':{
   'palette':('656964','898d86','b2b3aa'),
   'broad_scale':(3.5,3.5,3.5), 'edge_scale':(57.,57.,225.),
   'warp_m':.002,'bump_m':.00020,'bump':.12,'color_strength':.30,
   'root_color_scale':.50,'existing_mature_bump_scale':.30,
   'description':'Smooth silver-gray exterior, low-contrast weather mottling and sparse shallow horizontal lenticel-like marks; no deep cork scales.'
 }}
ATTR='Bark local axial grain coordinates'
def srgb(s):
 v=[int(s[i:i+2],16)/255. for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)
def apply_material(m,slug):
 import bpy
 p=POLICY[slug]; t=m.node_tree; nodes=t.nodes; links=t.links
 bsdf=nodes.get('Principled BSDF')
 assert bsdf and not any(n.label.startswith('Species exterior finish V1:') for n in nodes)
 assert all(len(bsdf.inputs[n].links)==1 for n in ('Base Color','Normal'))
 old=next(n.outputs[0] for n in nodes if n.label=='Smooth age-conditioned old bark weight')
 root=next(n.outputs['Fac'] for n in nodes if n.bl_idname=='ShaderNodeAttribute' and n.attribute_name=='Bark root tissue weight')
 prefix='Species exterior finish V1: '
 prior_color=bsdf.inputs['Base Color'].links[0].from_socket
 prior_normal=bsdf.inputs['Normal'].links[0].from_socket
 existing=[n for n in nodes if n.bl_idname=='ShaderNodeBump' and n.inputs['Strength'].is_linked and n.label!='Smooth young skin, shallow microtexture only']
 def node(kind,label):
  n=nodes.new(kind);n.label=prefix+label;n.location=(-2400+(len(nodes)%10)*210,-1700-(len(nodes)//10)*135);return n
 def val(dst,x):
  if isinstance(x,bpy.types.NodeSocket):links.new(x,dst)
  else:dst.default_value=x
 def mul(a,b,label):
  n=node('ShaderNodeMath',label);n.operation='MULTIPLY';val(n.inputs[0],a);val(n.inputs[1],b);return n.outputs[0]
 def sub(a,b,label):
  n=node('ShaderNodeMath',label);n.operation='SUBTRACT';val(n.inputs[0],a);val(n.inputs[1],b);return n.outputs[0]
 def vop(op,a,b,label):
  n=node('ShaderNodeVectorMath',label);n.operation=op;val(n.inputs[0],a);val(n.inputs['Scale'] if op=='SCALE' else n.inputs[1],b);return n.outputs[0]
 def noise(coord,scale,label,detail=2.):
  n=node('ShaderNodeTexNoise',label);val(n.inputs['Vector'],coord);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.66;return n
 def ramp(s,stops,label):
  n=node('ShaderNodeValToRGB',label);r=n.color_ramp;r.interpolation='EASE'
  for e,st in zip(r.elements,stops[:2]):e.position,e.color=st
  for pos,col in stops[2:]:r.elements.new(pos).color=col
  val(n.inputs['Fac'],s);return n.outputs['Color']
 def mix(f,a,b,label):
  n=node('ShaderNodeMixRGB',label);n.blend_type='MIX'
  for i,x in enumerate((f,a,b)):val(n.inputs[i],x)
  return n.outputs[0]
 def gray(x):return (x,x,x,1.)
 attr=node('ShaderNodeAttribute','measured attached local bark field');attr.attribute_type='GEOMETRY';attr.attribute_name=ATTR;co=attr.outputs['Vector']
 warp=noise(co,11.,'non-periodic local field perturbation').outputs['Color']
 wobble=vop('ADD',co,vop('SCALE',warp,p['warp_m'],'subcentimeter warp'),'continuous perturbed local coordinates')
 broad=noise(vop('MULTIPLY',wobble,p['broad_scale'],'broad tissue anisotropy'),1.,'age-appropriate surface weathering',3.).outputs['Fac']
 colors=tuple(map(srgb,p['palette']))
 tone=ramp(broad,[(.15,colors[0]),(.70,colors[2]),(.43,colors[1])],'nonuniform matte bark pigment')
 field=vop('MULTIPLY',wobble,p['edge_scale'],'species-specific fine bark aspect')
 if slug=='rising-sun-redbud':
  vor=node('ShaderNodeTexVoronoi','irregular axial fissures');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=1.;val(vor.inputs['Vector'],field)
  distance=vor.outputs['Distance']
  height=ramp(distance,[(.005,gray(0.)),(.20,gray(1.)),(.065,gray(.36))],'rounded shallow plate lips')
  seam=ramp(distance,[(.009,srgb('433a35')),(.17,srgb('aa9681')),(.055,srgb('6e5e50'))],'aged fissure interior')
  tone=mix(.36,tone,seam,'weathered ribs with restrained fissure pigment')
 else:
  spot=noise(field,1.,'fine horizontal exterior lenticel field',1.).outputs['Fac']
  sparse=ramp(spot,[(.0,gray(0.)),(.80,gray(.55)),(.68,gray(0.))],'widely spaced low-contrast superficial marks')
  tone=mix(sparse,tone,srgb('676a64'),'discrete shallow lenticel shading')
  height=sparse
 root_scale=sub(1.,mul(root,1.-p['root_color_scale'],'muted root finish factor'),'preserve original root-specific tones')
 age_strength=mul(old,root_scale,'species finish follows exact original local cambial age')
 color=mix(mul(age_strength,p['color_strength'],'small mature pigment finish only'),prior_color,tone,'old exterior finish, original young pigment exact')
 # Reduce old mature generic noise rather than piling more patterns on top.
 for n in existing:
  original=n.inputs['Strength'].links[0].from_socket
  links.remove(n.inputs['Strength'].links[0]);val(n.inputs['Strength'],mul(original,p['existing_mature_bump_scale'],'restrained inherited mature microtexture'))
 bump=node('ShaderNodeBump','species exterior microrelief; no mesh displacement')
 bump.inputs['Distance'].default_value=p['bump_m'];val(bump.inputs['Strength'],mul(age_strength,p['bump'],'old local age only'));val(bump.inputs['Height'],height);val(bump.inputs['Normal'],prior_normal)
 for k,src in [('Base Color',color),('Normal',bump.outputs['Normal'])]:
  links.remove(bsdf.inputs[k].links[0]);val(bsdf.inputs[k],src)
 return {'material':m.name,'species':slug,'inherited_mature_bumps_restrained':len(existing),'native_local_axial_attribute':ATTR,'original_age_gate_preserved':True,'physical_mesh_displacement':False}
