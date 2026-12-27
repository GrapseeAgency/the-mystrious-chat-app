"""Small Python source-path check; no Blender or fake native acceptance.
Explicit socket schemas are a conservative hand-audited subset of Blender 4.3.
Exercise both material branches, actual helper calls and name/slot use.
Generated grade samples are minimal stand-ins; real storage remains native-only.
"""
import ast,hashlib,json,sys,math,types
from pathlib import Path
from collections import Counter
A=Path(__file__).parent; E=A/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
T=types.SimpleNamespace
# scalar F, color C (4), vector V (3), shader S, string X.
schemas={
'ShaderNodeBsdfPrincipled':('Base Color:C,Roughness:F,Specular IOR Level:F,Subsurface Weight:F,Subsurface Radius:V,Subsurface Scale:F,Normal:V,Coat Weight:F,Sheen Weight:F,Sheen Roughness:F','BSDF:S'),
'ShaderNodeOutputMaterial':('Surface:S',''),
'ShaderNodeTexNoise':('Vector:V,Scale:F,Detail:F,Roughness:F','Fac:F,Color:C'),
'ShaderNodeTexCoord':('','Generated:V,Object:V'),
'ShaderNodeValToRGB':('Fac:F','Color:C'),
'ShaderNodeVectorMath':('Vector:V,Vector:V,Vector:V,Scale:F','Vector:V,Value:F'),
'ShaderNodeBump':('Strength:F,Distance:F,Height:F,Normal:V','Normal:V'),
'ShaderNodeBsdfTranslucent':('Color:C','BSDF:S'),
'ShaderNodeMixShader':('Fac:F,Shader:S,Shader:S','Shader:S'),
'ShaderNodeMixRGB':('Fac:F,Color1:C,Color2:C','Color:C'),
'ShaderNodeMath':('Value:F,Value:F,Value:F','Value:F'),
'ShaderNodeMapRange':('Value:F,From Min:F,From Max:F,To Min:F,To Max:F','Result:F'),
'ShaderNodeRGB':('','Color:C'),
'ShaderNodeValue':('','Value:F'),
'ShaderNodeAttribute':('','Color:C,Vector:V,Fac:F,Alpha:F'),
'ShaderNodeSeparateXYZ':('Vector:V','X:F,Y:F,Z:F'),
'ShaderNodeCombineXYZ':('X:F,Y:F,Z:F','Vector:V'),
'ShaderNodeTexVoronoi':('Vector:V,Scale:F','Distance:F,Color:C'),
'ShaderNodeObjectInfo':('','Color:C'),
'ShaderNodeSeparateColor':('Color:C','Red:F,Green:F,Blue:F'),
'ShaderNodeNewGeometry':('','Position:V'),
'ShaderNodeTexImage':('Vector:V','Color:C,Alpha:F'),
}
class Sock:
 def __init__(self,name,kind,node,output):self.name=name;self.kind=kind;self.node=node;self.output=output;self.links=[];self.default_value={'F':0.,'C':(0.,0.,0.,1.),'V':(0.,0.,0.),'S':None,'X':''}[kind]
 @property
 def is_linked(self):return bool(self.links)
 def __setattr__(self,k,v):
  if k=='default_value':
   assert (self.kind=='F' and isinstance(v,(float,int))) or (self.kind in 'CV' and isinstance(v,(tuple,list)) and len(v)==(4 if self.kind=='C' else 3)) or (self.kind=='S' and v is None) or (self.kind=='X' and isinstance(v,str)),(self.node.bl_idname,self.name,self.kind,v)
   self.node.tree.count['typed_defaults']+=1
  object.__setattr__(self,k,v)
 def keyframe_insert(self,**kw):
  self.node.tree.count['keyframes']+=1;self.node.tree.animation_data.action.fcurves.append(T(data_path=self.node.name,keyframe_points=[T(interpolation='BEZIER')]))
class Slots(list):
 def __getitem__(self,key):
  if isinstance(key,str):return next((s for s in self if s.name==key),None) or (_ for _ in ()).throw(KeyError(key))
  return super().__getitem__(key)
 def __contains__(self,key):
  return any(s.name==key for s in self) if isinstance(key,str) else super().__contains__(key)
class Node:
 def __init__(self,t,tree):
  self.tree=tree;self.bl_idname=t;self.name=t;self.inputs,self.outputs=[Slots(Sock(*s.split(':'),self,i==1) for s in q.split(',') if s) for i,q in enumerate(schemas[t])]
  self.color_ramp=T(elements=[T(position=0,color=(0,0,0,1)),T(position=1,color=(1,1,1,1))])
class Nodes(list):
 def __init__(self,tree):self.tree=tree
 def new(self,t):
  n=Node(t,self.tree);self.append(n);self.tree.count['nodes']+=1;return n
 def get(self,k):return next((n for n in self if n.name==k),None)
class Link:
 def __init__(self,tree):self.tree=tree
 def new(self,a,b):
  assert isinstance(a,Sock) and isinstance(b,Sock) and a.output and not b.output
  assert (a.kind=='S')==(b.kind=='S'),(a.kind,b.kind)
  b.links[:]=[T(from_socket=a)];self.tree.count['links']+=1
class Material(dict):
 def __init__(self,name,count):
  self.name=name;self.node_tree=T(count=count,animation_data=T(action=T(fcurves=[])));self.node_tree.nodes=Nodes(self.node_tree);self.node_tree.links=Link(self.node_tree)
  n=self.node_tree.nodes.new('ShaderNodeBsdfPrincipled');n.name='Principled BSDF';n=self.node_tree.nodes.new('ShaderNodeOutputMaterial');n.name='Material Output'
def run(rho):
 count=Counter();data=T(materials=T(new=lambda name:Material(name,count)))
 env=dict(bpy=T(data=data),rho=rho,stage=lambda *a,**k:None)
 source=(E/'author.py').read_text()
 tree=ast.parse(source)
 # Import the real exact material functions only, not Blender or mathutils.
 imports=[n for n in tree.body if isinstance(n,ast.ImportFrom) and n.module in ('bark_refinement','rhododendron_mature_surface','camellia_flower_surface','camellia_wood_surface','camellia_leaf_surface','rhododendron_flower_surface','leafy_shoot_transition','juvenile_emergence_surface','rhododendron_forest_floor','camellia_forest_floor','rhododendron_grade_contact','camellia_grade_contact')]
 # Pure shader modules with geometry dependencies: import exact function bodies,
 # only material-related globals needed; avoid loading mathutils.
 for n in imports:
  f=E/(n.module+'.py'); tt=ast.parse(f.read_text()); names={a.name for a in n.names if a.name.startswith('refine_')}
  selected=[v for v in tt.body if (isinstance(v,ast.FunctionDef) and v.name in names) or (isinstance(v,ast.Assign) and all(isinstance(t,ast.Name) and t.id.isupper() for t in v.targets) and isinstance(v.value,(ast.Constant,ast.Tuple)))]
  if selected:exec(compile(ast.Module(body=selected,type_ignores=[]),str(f),'exec'),env)
 exec(compile(source[source.index('def color('):source.index('# Fresh scene only')],'<color>','exec'),env)
 exec(compile(source[source.index('materials=[];M={}'):source.index('scale_templates={};')],'<exact materials>','exec'),env)
 # Exact grade shader code executed with small nonphysical fixture (shader only).
 class Image(dict):
  def __init__(self,name,**kwargs):super().__init__();self.name=name[:63];self.colorspace_settings=T(name='');self.pixels=T(foreach_set=lambda vs:len(vs));self.update=lambda:None;self.pack=lambda:None
 data.images=T(new=lambda name,**kw:Image(name,**kw))
 env.update(cfg={'base_radius':.1},terrain=None,grade=None)
 for name in ('cam_grade_samples','rho_grade_samples'):env[name]=lambda *args:([-.1,.1],(.5,.3,.5,1.)*4)
 env['refine_rhododendron_grade_contact' if rho else 'refine_camellia_grade_contact'](env['bpy'],env['materials'],env['M'],env['color'],env['cfg'],None,None)
 env['refine_juvenile_emergence'](env['materials'],env['M'],env['color'],rho)
 assert len(env['M'])==len(env['materials'])
 return dict(materials=len(env['materials']),**count)
if __name__=='__main__':
 print(json.dumps({'scope':'source-path schema fixture only, not native API/storage acceptance','camellia':run(False),'rhododendron':run(True)},sort_keys=True))
