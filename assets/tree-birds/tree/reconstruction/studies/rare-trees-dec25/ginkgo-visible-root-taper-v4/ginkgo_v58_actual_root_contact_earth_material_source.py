"""Real native ground material under actual root-side microgeometry source.
Preserve original far meadow and terrain geometry; true current evaluated
mother wood surface proximity drives small irregular exposed earth patch
around living root/collar contacts, not a painted concentric ring. Actual
fine crumbs/grass source V581 is separate physical geometry. Native
author and independent exact field/source/visual validation separate."""
DIST='anuxeve_actual_soil_wood_distance_m';SOILAGE='anuxeve_actual_ground_growth_age'
def need(x,m):
 if not x:raise RuntimeError(m)
def srgb(c):
 def lin(x):a=x/255.;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
 return tuple(lin(x)for x in c)+(1.,)
def build(soil,wood,scene,G):
 import bpy
 import numpy as np
 need(len(soil.modifiers)==1 and len(soil.data.vertices)==73441 and len(soil.data.polygons)==72900 and np.array_equal(np.asarray(soil.matrix_world,float),np.eye(4)) and np.array_equal(np.asarray(wood.matrix_world,float),np.eye(4)),'actual real refined terrain and mother object coordinates')
 old=soil.data.materials[0];need(old.name.startswith('Layered dry soil and broken meadow haze')and old.use_nodes,'actual original meadow material source retained')
 # Sample exact currently evaluated rooted mother object from terrain.
 # The pre-existing terrain growth/age geometry graph remains; append
 # true geometry proximity and point field. No world-space radial mask.
 t=soil.modifiers[0].node_group;g=object.__new__(G);g.t=t;g.i=len(t.nodes)+12;g.d={};g.a=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');g.z=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput')
 l=g.z.inputs['Geometry'].links[0];src=l.from_socket;need(src.node.bl_idname=='GeometryNodeStoreNamedAttribute'and src.node.inputs['Name'].default_value==SOILAGE,'actual existing evaluated physical soil material age field')
 p=g.node('GeometryNodeProximity','True current living mother root surface proximity');p.target_element='FACES'
 target=next(x for x in p.inputs if x.name in ('Target','Geometry') and x.type=='GEOMETRY'and x.enabled);where=next(x for x in p.inputs if x.name in ('Source Position','Sample Position')and x.type=='VECTOR'and x.enabled);g.set(target,g.obj(wood));g.set(where,g.pos())
 store=g.node('GeometryNodeStoreNamedAttribute','Actual true root-contact distance field');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value=DIST;g.set(store.inputs['Geometry'],src);v=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled);g.set(v,p.outputs['Distance']);t.links.remove(l);g.set(g.z.inputs['Geometry'],store.outputs['Geometry'])
 # Preserve original material data as disconnected immutable source.
 old.use_fake_user=True;mat=old.copy();mat.name='Actual root-contact exposed loam into original meadow';soil.data.materials[0]=mat;nt=mat.node_tree;bs=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
 def node(k,label):
  n=nt.nodes.new(k);n.label=label;n.location=(350+(len(nt.nodes)//7)*210,-(len(nt.nodes)%7)*180);return n
 def set_(x,v):
  if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,x)
  else:x.default_value=v
 def smooth(x,a,b,label,y0=0.,y1=1.):
  n=node('ShaderNodeMapRange',label);n.clamp=True;n.interpolation_type='SMOOTHERSTEP';set_(n.inputs['Value'],x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=y0;n.inputs['To Max'].default_value=y1;return n.outputs['Result']
 def mathn(op,a,b,label):
  n=node('ShaderNodeMath',label);n.operation=op;set_(n.inputs[0],a);set_(n.inputs[1],b);return n.outputs[0]
 def mix(x,a,b,label):
  n=node('ShaderNodeMixRGB',label);n.blend_type='MIX';set_(n.inputs[0],x);set_(n.inputs[1],a);set_(n.inputs[2],b);return n.outputs[0]
 def noise(P,scale,detail,label):
  n=node('ShaderNodeTexNoise',label);n.noise_dimensions='3D';set_(n.inputs['Vector'],P);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.72;return n.outputs['Fac']
 dist=node('ShaderNodeAttribute','Actual evaluated local root-contact field');dist.attribute_type='GEOMETRY';dist.attribute_name=DIST
 proximity=smooth(dist.outputs['Fac'],.030,.22,'Actual irregular root-side exposed soil neighborhood',1.,0.);P=node('ShaderNodeTexCoord','True physical original ground coordinate');coarse=noise(P.outputs['Object'],13.5,3.3,'Broken near-root earth patches and original meadow gap');fine=noise(P.outputs['Object'],173.,2.,'Physically small loam crumb/grain pigment');mask=mathn('MULTIPLY',proximity,smooth(coarse,.22,.71,'Irregular partial contact soil, not continuous ring',.47,.98),'Actual source contact earth patch amount')
 loam=mix(coarse,srgb((73,53,37)),srgb((125,96,65)),'Natural dark damp earth to dry loam mottling');loam=mix(mathn('MULTIPLY',fine,.24,'Subtle soil grain pigment'),loam,srgb((147,125,95)),'Occasional fine pale dry earth grains')
 oldbase=bs.inputs['Base Color'].links[0];base=oldbase.from_socket;nt.links.remove(oldbase);set_(bs.inputs['Base Color'],mix(mask,base,loam,'Original far meadow retained; actual root-side loam'))
 # True physical source crumbs handle most relief. Residual local earth
 # grain is sub-millimetre-scale, no massive embossed fake root skirt.
 oldnormal=bs.inputs['Normal'].links[0];normal=oldnormal.from_socket;nt.links.remove(oldnormal);b=node('ShaderNodeBump','Fine actual root-side loam residual grain');set_(b.inputs['Height'],fine);set_(b.inputs['Strength'],mathn('MULTIPLY',mask,.32,'Subtle residual only close to actual roots'));b.inputs['Distance'].default_value=.0016;set_(b.inputs['Normal'],normal);set_(bs.inputs['Normal'],b.outputs['Normal'])
 return mat,old
