"""Reusable native mesh and node primitives; Blender 4.3.2."""
import bpy, math, random
from math import pi,sin,cos
from mathutils import Vector

def lin(s):
 def c(x):
  x=int(x,16)/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*[c(s[i:i+2]) for i in (0,2,4)],1)
def slerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def node(tree,k,x=0,y=0):
 n=tree.nodes.new(k);n.location=(x,y);return n
def link(t,a,b):t.links.new(a,b)
def sw(inp,v):
 if inp is not None:inp.default_value=v
def ramp(t,x,y,stops):
 n=node(t,'ShaderNodeValToRGB',x,y);r=n.color_ramp
 for j,(p,c) in enumerate(stops):
  e=r.elements[j] if j<2 else r.elements.new(p);e.position=p;e.color=lin(c) if isinstance(c,str) else c
 return n
def material(name,color,rough=.52):
 m=bpy.data.materials.new(name);m.diffuse_color=lin(color);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=lin(color);p.inputs['Roughness'].default_value=rough
 return m,p,m.node_tree
def texture_noise(t,x,y,sc,det=2,vec=None,rough=.57):
 n=node(t,'ShaderNodeTexNoise',x,y);n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det
 n.inputs['Roughness'].default_value=rough
 if vec:link(t,vec,n.inputs['Vector'])
 return n
def shader_detail(t,normal_sink,noise,strength,dist):
 b=node(t,'ShaderNodeBump',-150,-110);b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist
 link(t,noise,b.inputs['Height']);link(t,b.outputs['Normal'],normal_sink)
 return b
def frost_texture(m,p,t):
 tex=node(t,'ShaderNodeTexCoord',-660,-120);s=texture_noise(t,-425,-130,72,2,tex.outputs['Object'])
 shader_detail(t,p.inputs['Normal'],s.outputs['Fac'],.19,.0025)
def wood_material(name,level):
 if level==0: pal=('4d4b3a','726e59','969084','b2ae9a');rough=.72
 elif level==1:pal=('554c38','716343','968868','aaa178');rough=.66
 else:pal=('493d2b','706146','8c7b56','9b895d');rough=.64
 m,p,t=material(name,pal[1],rough);c=node(t,'ShaderNodeTexCoord',-950,130)
 broad=texture_noise(t,-710,140,3.6,3,c.outputs['Object'],.63)
 r=ramp(t,-485,120,[(.20,pal[0]),(.44,pal[1]),(.64,pal[2]),(.82,pal[3])]);link(t,broad.outputs['Fac'],r.inputs['Fac'])
 link(t,r.outputs['Color'],p.inputs['Base Color'])
 fine=texture_noise(t,-724,-173,79,2,c.outputs['Object']); b=shader_detail(t,p.inputs['Normal'],fine.outputs['Fac'],.16,.006 if level==0 else .0025)
 # Bark is deliberately smooth gray with small cross-grain and diffuse patina,
 # not fissured oak. Young wood shades into olive and tawny at its tips.
 secondary=texture_noise(t,-730,-370,24,3,c.outputs['Object']);b2=node(t,'ShaderNodeBump',-375,-300)
 b2.inputs['Strength'].default_value=.20;b2.inputs['Distance'].default_value=.011 if level==0 else .0035
 link(t,secondary.outputs['Fac'],b2.inputs['Height']);link(t,b2.outputs['Normal'],b.inputs['Normal'])
 return m
def tint_material(name,fallback,rough=.49,sub=.025,trans=.0,phase=None):
 m,p,t=material(name,fallback,rough);p.inputs['Subsurface Weight'].default_value=sub
 s=node(t,'ShaderNodeVertexColor',-730,50);s.layer_name='Body tint'
 if phase is None:src=s.outputs['Color']
 else:
  mix=node(t,'ShaderNodeMixRGB',-370,65);mix.blend_type='MIX'
  link(t,s.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=lin(phase[0])
  for f,k in phase[1]:
   mix.inputs[0].default_value=k;mix.inputs[0].keyframe_insert(data_path='default_value',frame=f)
  src=mix.outputs[0]
 link(t,src,p.inputs['Base Color'])
 c=node(t,'ShaderNodeTexCoord',-710,-233)
 n=texture_noise(t,-496,-171,72,2,c.outputs['Generated'])
 shader_detail(t,p.inputs['Normal'],n.outputs['Fac'],.11,.0007)
 if trans:
  sh=node(t,'ShaderNodeBsdfTranslucent',10,36);link(t,src,sh.inputs['Color'])
  mix=node(t,'ShaderNodeMixShader',310,50);mix.inputs[0].default_value=trans
  link(t,p.outputs[0],mix.inputs[1]);link(t,sh.outputs[0],mix.inputs[2]);link(t,mix.outputs[0],t.nodes.get('Material Output').inputs['Surface'])
 return m

class Soup:
 def __init__(self):self.v=[];self.faces=[];self.cols=[];self.m=[];self.alt=[]
 def pt(self,p,c=None,alt=None):
  i=len(self.v);self.v.append(tuple(p));self.alt.append(tuple(alt if alt is not None else p));self.cols.append(c or lin('7a8566'));return i
 def face(self,p,m=0):self.faces.append(p);self.m.append(m)
 def patch(self,grid,m=0,rev=False):
  for i in range(len(grid)-1):
   for j in range(len(grid[0])-1):
    p=[grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j]]
    self.face(p[::-1] if rev else p,m)
 def tube(self,points,radii,colors,m=0,sides=6,alt_points=None):
  zlist=[]
  def rvec(p,i,j,n,r):
   tr=Vector(p[min(i+1,len(p)-1)])-Vector(p[max(i-1,0)])
   if tr.length<1e-8:tr=Vector((0,0,1))
   tr.normalize();ref=Vector((0,0,1)) if abs(tr.z)<.82 else Vector((1,0,0))
   u=tr.cross(ref).normalized();v=tr.cross(u).normalized()
   th=2*pi*j/n
   return Vector(p[i])+r*(u*cos(th)+v*sin(th))
  for i in range(len(points)):
   zlist.append([self.pt(rvec(points,i,j,sides,radii[i]),colors[min(i,len(colors)-1)],rvec(alt_points,i,j,sides,radii[i]) if alt_points else None) for j in range(sides)])
  for i in range(len(points)-1):
   for j in range(sides):
    k=(j+1)%sides;self.face((zlist[i][j],zlist[i][k],zlist[i+1][k],zlist[i+1][j]),m)
  self.face(zlist[0][::-1],m);self.face(zlist[-1],m)
 def ellipsoid(self,center,radii,colors,m=0,count=10,bands=7,variation=0):
  rows=[]
  for i in range(bands+1):
   z=-cos(pi*i/bands);r=max(.003,sin(pi*i/bands));colors_i=colors[min(len(colors)-1,i*len(colors)//(bands+1))]
   rows.append([self.pt((center[0]+radii[0]*r*cos(2*pi*j/count),center[1]+radii[1]*r*sin(2*pi*j/count),
                  center[2]+radii[2]*(z+variation*.08*cos(j*2*pi/count)*r)),colors_i) for j in range(count)])
  for i in range(bands):
   for j in range(count):
    k=(j+1)%count;self.face((rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j]),m)
  self.face(rows[0][::-1],m);self.face(rows[-1],m)
 def object(self,name,col,mats,shape=None):
  m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.faces);m.update()
  for mat in mats:m.materials.append(mat)
  m.polygons.foreach_set('material_index',self.m)
  m.polygons.foreach_set('use_smooth',[True]*len(self.faces))
  c=m.color_attributes.new(name='Body tint',type='FLOAT_COLOR',domain='POINT');c.data.foreach_set('color',[v for p in self.cols for v in p])
  o=bpy.data.objects.new(name,m);col.objects.link(o)
  if shape:
   o.shape_key_add(name='Basis',from_mix=False);key=o.shape_key_add(name=shape,from_mix=False)
   key.data.foreach_set('co',[x for p in self.alt for x in p])
   return o,key
  return o

