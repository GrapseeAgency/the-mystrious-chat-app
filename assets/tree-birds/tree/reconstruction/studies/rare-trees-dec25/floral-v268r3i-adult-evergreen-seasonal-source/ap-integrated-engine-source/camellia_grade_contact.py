"""Camellia contact-tone field from the exact existing rooted soil grid.
A tiny embedded data texture holds the real inner-grid heights, not artwork
or displacement. It follows current world-space bark at every existing date;
no static adult root-color mask painted onto juvenile wood.
"""
import math
def cam_grade_samples(cfg,terrain,grade):
 b=cfg['base_radius'];g=grade.g;inner=g[32:97];assert len(inner)==65
 assert abs(inner[0]+3.9*b)<1e-12 and abs(inner[-1]-3.9*b)<1e-12
 N=len(inner);assert all(abs(inner[i]-(inner[0]+(inner[-1]-inner[0])*i/(N-1)))<1e-12 for i in range(N))
 # Twice-sampled source grade encodes both actual possible triangulations.
 inner=[inner[0]+(inner[-1]-inner[0])*i/128 for i in range(129)]
 rgba=[]
 # Texture rows are y, columns x. At existing grid vertices both
 # triangulations agree; at half-cell samples encode their exact interval.
 for y in inner:
  for x in inner:
   lo,hi=grade.pair(x,y)
   m,side=terrain.root_influence(x,y)
   moisture=max(0.,min(1.,.34+.28*side-.14*m+.10*math.sin(7*x/b+2.1*y/b)))
   rgba.extend((.5+10*lo,moisture,.5+10*hi,1.))
 assert all(0<=v<=1 for v in rgba)
 return inner,tuple(rgba)
def cam_contact_source_masks(height,grain,rad,b):
 # Height relative to actual sampled grade, not absolute world Z.
 h=max(0.,min(1.,(height-.006)/.065));fade=(1-h)
 r=max(0.,min(1.,(rad-b*2.)/(b*1.7)))
 return fade*(1-r)*(.6+.4*grain)
def refine_camellia_grade_contact(bpy,materials,M,color,cfg,terrain,grade):
 inner,rgba=cam_grade_samples(cfg,terrain,grade);N=len(inner);b=cfg['base_radius'];extent=inner[-1]
 im=bpy.data.images.new('Camellia existing root grade | 129 by 129 metric interval data',width=N,height=N,alpha=True,float_buffer=True)
 im.colorspace_settings.name='Non-Color';im.file_format='OPEN_EXR';im.pixels.foreach_set(rgba);im.update();im.pack()
 im['source']='Existing inner RootTerrain vertices and half-cell samples; no geometry or displacement; red and blue encode actual lower and upper grade, green organic dampness'
 for name in ('cam_bark','root_bark','soil'):
  ma=materials[M[name]];n=ma.node_tree.nodes;l=ma.node_tree.links;bs=n.get('Principled BSDF')
  def node(t,label):a=n.new(t);a.label=label;return a
  def put(a,k,v):
   if isinstance(v,(float,int,tuple)):a.inputs[k].default_value=v
   else:l.new(v,a.inputs[k])
  def calc(op,x,y,label):
   a=node('ShaderNodeMath',label);a.operation=op;put(a,0,x);put(a,1,y);return a.outputs[0]
  def span(x,A,B,C,D,label):
   a=node('ShaderNodeMapRange',label);a.clamp=True
   for k,v in (('From Min',A),('From Max',B),('To Min',C),('To Max',D)):a.inputs[k].default_value=v
   l.new(x,a.inputs['Value']);return a.outputs['Result']
  def mix(x,y,f,label):
   a=node('ShaderNodeMixRGB',label);put(a,0,f);put(a,1,x);put(a,2,y);return a.outputs[0]
  def vec(op,x,y,label):
   a=node('ShaderNodeVectorMath',label);a.operation=op;put(a,0,x)
   if op!='LENGTH':put(a,1,y)
   return a.outputs['Value'] if op=='LENGTH' else a.outputs['Vector']
  def input_value(k):return bs.inputs[k].links[0].from_socket if bs.inputs[k].is_linked else tuple(bs.inputs[k].default_value) if k=='Base Color' else bs.inputs[k].default_value
  world=node('ShaderNodeNewGeometry','Current actual rooted world-space tissue').outputs['Position']
  sep=node('ShaderNodeSeparateXYZ','Actual current world position');l.new(world,sep.inputs[0])
  xy=vec('MULTIPLY',world,(1.,1.,0.),'Horizontal actual position')
  radial=vec('LENGTH',xy,(0.,0.,0.),'Distance from original root plate')
  factor=(N-1)/(2*extent*N)
  uv=vec('ADD',vec('MULTIPLY',xy,(factor,factor,0.),'Actual inner grid pixel-centred sampling'),(.5,.5,0.),'Same exact terrain data coordinates')
  tex=node('ShaderNodeTexImage','Existing rooted soil metric grade data');tex.image=im;tex.interpolation='Linear';tex.extension='EXTEND';l.new(uv,tex.inputs['Vector'])
  rgb=node('ShaderNodeSeparateColor','Existing actual grade and habitat field');l.new(tex.outputs['Color'],rgb.inputs['Color'])
  low=calc('MULTIPLY',calc('SUBTRACT',rgb.outputs['Red'],.5,'Decode lower grade height'),.10,'Metric actual low ground grade')
  high=calc('MULTIPLY',calc('SUBTRACT',rgb.outputs['Blue'],.5,'Decode upper grade height'),.10,'Metric actual high ground grade')
  height=calc('MULTIPLY',calc('ADD',low,high,'Both actual terrain diagonals'),.5,'Midpoint of actual terrain grade interval')
  local=calc('SUBTRACT',sep.outputs['Z'],height,'Current tissue height above actual ground')
  noise=node('ShaderNodeTexNoise','Quiet metric organic transition');noise.inputs['Scale'].default_value=95.;noise.inputs['Detail'].default_value=2.1;l.new(world,noise.inputs['Vector'])
  grain=noise.outputs['Fac']
  fade=span(local,.006,.071,1.,0.,'Only root bark near actual grade')
  near=span(radial,b*2.,b*3.7,1.,0.,'Fade away before inner-grid boundary')
  mottled=calc('MULTIPLY',fade,calc('MULTIPLY',near,span(grain,0.,1.,.60,1.,'Subtle irregular dampness'),'Confined organic transition'),'Actual local root-bark contact tone')
  if name=='soil':
   # Existing soil micro-depressions have lightly damp humic variation;
   # this is not a dark painted adult root shadow or extra geometry.
   damp=calc('MULTIPLY',rgb.outputs['Green'],calc('MULTIPLY',near,span(grain,.12,.88,.55,1.,'Uneven humic coloration'),'Within actual rooted soil region'),'Restrained damp humus tone')
   l.new(mix(input_value('Base Color'),color('43352a'),calc('MULTIPLY',damp,.10,'Subtle organic soil tone'),'AA soil retains full original texture'),bs.inputs['Base Color'])
   ma['cam_grade_contact']='Moist humic tone on identical AA root-contact soil grade; no fake root shadow'
  else:
   l.new(mix(input_value('Base Color'),color('5a483a'),calc('MULTIPLY',mottled,.24,'Subtle grade-relative damp periderm tone'),'Camellia lower wood transitions gently into loam'),bs.inputs['Base Color'])
   roughness=calc('SUBTRACT',input_value('Roughness'),calc('MULTIPLY',mottled,.045,'Small dampness roughness reduction'),'Matte contact region')
   l.new(roughness,bs.inputs['Roughness'])
   ma['cam_grade_contact']='Actual current world position compared with embedded existing soil grade; roots and clocks unchanged'
