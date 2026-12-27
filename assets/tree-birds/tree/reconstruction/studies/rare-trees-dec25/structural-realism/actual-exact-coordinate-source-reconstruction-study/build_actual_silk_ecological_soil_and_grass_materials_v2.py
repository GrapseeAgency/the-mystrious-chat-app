"""Future actual Silk ecological ground stage: replace only active bed
material in a distinct copy, preserving inherited distant transparent
edge fade and exact original terrain shape/clock. Physical meter-scale
multiscale humic loam shading and granular normal relief, real muted
green/tan variation for new individual true root-seated blades. Bump is
shader physical scale, not claimed geometric displacement."""
from pathlib import Path
import bpy
SOIL='Silk humic loam | irregular organic aggregate'
GRASS='Silk local understory | varied living grass blades'
ATTR='Actual Silk ecological blade pigment source'
def node(t,kind,name):
 N=t.nodes;assert name not in N;q=N.new(kind);q.name=name;q.label=name;return q
def noise(t,v,scale,detail,name):
 q=node(t,'ShaderNodeTexNoise',name);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=.66;t.links.new(v,q.inputs['Vector']);return q.outputs['Fac']
def math(t,op,name,a,b):
 q=node(t,'ShaderNodeMath',name);q.operation=op
 for x,s in ((a,q.inputs[0]),(b,q.inputs[1])):
  if isinstance(x,(int,float)):s.default_value=x
  else:t.links.new(x,s)
 return q.outputs[0]
def ramp(t,x,lo,hi,a,b,name):
 q=node(t,'ShaderNodeMapRange',name);q.clamp=True;q.interpolation_type='SMOOTHERSTEP'
 q.inputs['From Min'].default_value=lo;q.inputs['From Max'].default_value=hi;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b;t.links.new(x,q.inputs['Value']);return q.outputs['Result']
def color(t,x,stops,name):
 q=node(t,'ShaderNodeValToRGB',name);q.color_ramp.interpolation='EASE';el=q.color_ramp.elements;el[0].position=stops[0][0];el[0].color=stops[0][1];el[1].position=stops[-1][0];el[1].color=stops[-1][1]
 for f,c in stops[1:-1]:el.new(f).color=c
 t.links.new(x,q.inputs[0]);return q.outputs['Color']
def mix(t,f,a,b,name):
 q=node(t,'ShaderNodeMixRGB',name);q.blend_type='MIX'
 if isinstance(f,(float,int)):q.inputs[0].default_value=f
 else:t.links.new(f,q.inputs[0])
 for x,s in ((a,q.inputs[1]),(b,q.inputs[2])):
  if isinstance(x,tuple):s.default_value=x
  else:t.links.new(x,s)
 return q.outputs[0]
def bump(t,h,n,s,d,name):
 q=node(t,'ShaderNodeBump',name);q.inputs['Strength'].default_value=s;q.inputs['Distance'].default_value=d;t.links.new(h,q.inputs['Height'])
 if n is not None:t.links.new(n,q.inputs['Normal'])
 return q.outputs['Normal']
def build_soil(bed):
 assert bed.name=='Silk V3 • seamless planted bed' and len(bed.data.materials)==1 and SOIL not in bpy.data.materials
 old=bed.data.materials[0];assert old.name=='Silk V3 • rooted seamless loam'and old.use_nodes
 m=old.copy();m.name=SOIL;assert m.name==SOIL;old.use_fake_user=True;bed.data.materials[0]=m
 t=m.node_tree;N=t.nodes;L=t.links;p=N['Principled BSDF'];out=N['Material Output'];assert len(out.inputs['Surface'].links)==1;prior_fade=out.inputs['Surface'].links[0].from_node;assert prior_fade.bl_idname=='ShaderNodeMixShader'
 pos=node(t,'ShaderNodeNewGeometry','Actual world metre soil shading coordinates').outputs['Position']
 wet=noise(t,pos,6.8,3.1,'Organic humic moisture patch field | 14cm scale')
 col=color(t,wet,[(.15,(.061,.045,.032,1.)),(.48,(.129,.099,.069,1.)),(.80,(.211,.169,.115,1.))],'Natural humic loam with mineral brown variation')
 clod=noise(t,pos,33.,2.0,'Irregular physical 3cm aggregate surface')
 mid=color(t,clod,[(.20,(.082,.062,.043,1.)),(.52,(.168,.126,.081,1.)),(.82,(.223,.182,.127,1.))],'Natural loose mineral and humic aggregate')
 col=mix(t,.36,col,mid,'Mixed physical soil aggregates')
 gran=noise(t,pos,170.,2.,'Actual millimetric grit and organic granules')
 fleck=ramp(t,gran,.70,.86,0.,.33,'Sparse tiny dry mineral flecks');col=mix(t,fleck,col,(.265,.214,.150,1.),'Fine sparse soil mineral highlights')
 black=ramp(t,gran,.20,.38,.22,0.,'Tiny irregular darker organic grains');col=mix(t,black,col,(.055,.043,.031,1.),'Scattered decomposed organic fragments')
 L.new(col,p.inputs['Base Color'])
 norm=bump(t,clod,None,.45,.0031,'Real-scale shallow loam clod normal relief | 3.1mm')
 norm=bump(t,gran,norm,.56,.0013,'Actual fine earth grit normal relief | 1.3mm');L.new(norm,p.inputs['Normal'])
 rough=math(t,'ADD','Organic loam variable roughness',math(t,'MULTIPLY','Local drying roughness',wet,.18),.72);L.new(rough,p.inputs['Roughness'])
 assert out.inputs['Surface'].links[0].from_node==prior_fade
 m.diffuse_color=(.15,.12,.083,1.)
 return m
def build_blades():
 assert GRASS not in bpy.data.materials
 m=bpy.data.materials.new(GRASS);m.use_nodes=True;m.diffuse_color=(.105,.148,.045,1.);t=m.node_tree;N=t.nodes;L=t.links;p=N['Principled BSDF'];out=N['Material Output']
 attr=node(t,'ShaderNodeAttribute','Actual individual blade pigment attributes');attr.attribute_type='GEOMETRY';attr.attribute_name=ATTR
 sep=node(t,'ShaderNodeSeparateXYZ','Blade height, individual tint, natural clump source');L.new(attr.outputs['Vector'],sep.inputs['Vector']);height=sep.outputs['X'];tone=sep.outputs['Y']
 base=color(t,tone,[(0.,(.038,.072,.022,1.)),(.55,(.075,.135,.032,1.)),(1.,(.145,.198,.061,1.))],'Natural sage, olive and living blade variation')
 root=ramp(t,height,0.,.25,.44,0.,'Darker leaf sheath at true rooted base');base=mix(t,root,base,(.053,.060,.022,1.),'Real darker initial blade sheath')
 tip=ramp(t,height,.70,1.,0.,1.,'Gradual natural weathered blade tip')
 dry=ramp(t,tone,.56,.96,.05,.62,'Some blades weather more than others');base=mix(t,math(t,'MULTIPLY','Irregular dry tip pigment',tip,dry),base,(.26,.217,.090,1.),'Muted straw tip on separate living blades')
 L.new(base,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.76
 tr=node(t,'ShaderNodeBsdfTranslucent','Thin living blade transmission');L.new(base,tr.inputs['Color'])
 blend=node(t,'ShaderNodeMixShader','Subtle physical blade back transmission');blend.inputs[0].default_value=.17;L.new(p.outputs['BSDF'],blend.inputs[1]);L.new(tr.outputs['BSDF'],blend.inputs[2]);L.new(blend.outputs['Shader'],out.inputs['Surface'])
 return m
