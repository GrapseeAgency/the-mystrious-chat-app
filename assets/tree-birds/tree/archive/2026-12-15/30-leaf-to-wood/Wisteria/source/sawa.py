"""Continue exact Uke by bending individual living pinnae at old contact seats."""
import bpy,hashlib,json,math,os
from pathlib import Path
D=bpy.data;s=bpy.context.scene
PARENT='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
with Path(D.filepath).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert s.name.startswith('Uke •')
plan=Path(os.environ.get('PLAN','contacts-plan.json'))
rows=json.loads(plan.read_text());assert rows['parent_sha256']==PARENT
target=Path(os.environ['TARGET']);assert not target.exists()
def make_group():
 g=D.node_groups.new('Sawa · Give way at the old leaflet joint','GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 a=g.interface.new_socket(name='Blade start',in_out='INPUT',socket_type='NodeSocketInt')
 a.min_value=0
 b=g.interface.new_socket(name='Leaflet rotation axis',in_out='INPUT',socket_type='NodeSocketVector')
 c=g.interface.new_socket(name='Contact bend (radians)',in_out='INPUT',socket_type='NodeSocketFloat')
 c.min_value=0.;c.max_value=.9
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 ids={x.name:x.identifier for x in (a,b,c)}
 n=g.nodes;l=g.links.new
 def node(ty,label=''):
  o=n.new(ty);i=len(n)-1;o.location=(-930+(i//9)*230,640-(i%9)*124)
  if label:o.label=label
  return o
 def put(dst,v):
  if isinstance(v,(int,float,bool,tuple,list)):dst.default_value=v
  else:l(v,dst)
 def f(op,a,b=0.):
  o=node('ShaderNodeMath');o.operation=op;put(o.inputs[0],a);put(o.inputs[1],b);return o.outputs[0]
 def vadd(a,b):
  o=node('ShaderNodeVectorMath');o.operation='ADD';put(o.inputs[0],a);put(o.inputs[1],b);return o.outputs[0]
 def scale(a,k):
  o=node('ShaderNodeVectorMath');o.operation='SCALE';put(o.inputs[0],a);put(o.inputs['Scale'],k);return o.outputs[0]
 p=node('NodeGroupInput','Exact existing animated blade and inherited rotation')
 geom=p.outputs['Geometry'];first=p.outputs['Blade start']
 pos=node('GeometryNodeInputPosition').outputs[0]
 idx=node('GeometryNodeInputIndex').outputs[0]
 def get(k):
  o=node('GeometryNodeSampleIndex');o.data_type='FLOAT_VECTOR';o.domain='POINT';o.clamp=False
  put(o.inputs['Geometry'],geom);put(o.inputs['Value'],pos);put(o.inputs['Index'],f('ADD',first,k));return o.outputs['Value']
 center=scale(vadd(vadd(get(40),get(41)),get(42)),1./3.)
 # Preserve every point of the actual petiolule base rim with the rachis.
 rel=f('SUBTRACT',idx,first)
 selects=f('MULTIPLY',f('GREATER_THAN',rel,-.1),f('LESS_THAN',rel,60.9))
 anchored=f('MULTIPLY',f('GREATER_THAN',rel,39.9),f('LESS_THAN',rel,42.1))
 sel=f('MULTIPLY',selects,f('SUBTRACT',1.,anchored))
 field=node('ShaderNodeVectorRotate','A small turn about its own moving base ring')
 field.rotation_type='AXIS_ANGLE'
 put(field.inputs['Center'],center);put(field.inputs['Vector'],pos);put(field.inputs['Axis'],p.outputs['Leaflet rotation axis']);put(field.inputs['Angle'],p.outputs['Contact bend (radians)'])
 result=node('GeometryNodeSetPosition','Do not change the original outline or mesh topology')
 put(result.inputs['Geometry'],geom);put(result.inputs['Selection'],sel);put(result.inputs['Position'],field.outputs['Vector'])
 out=node('NodeGroupOutput');put(out.inputs['Geometry'],result.outputs['Geometry'])
 return g,ids
g,ids=make_group()
c=D.collections.new('08  /  Sawa · Leaflet contact curves')
s.collection.children.link(c);c.hide_render=True
count=0
for p in rows['edited']:
 o=D.objects[p['leaf']]
 k=int(p['blade'])
 assert p['first_index']==len(o.data.vertices)-(o['Leaflets']-k)*61
 name='Sawa · brush relief %02d'%k
 assert name not in o.modifiers
 mod=o.modifiers.new(name,'NODES');mod.node_group=g
 o.modifiers.move(len(o.modifiers)-1,0)
 mod[ids['Blade start']]=int(p['first_index'])
 mod[ids['Leaflet rotation axis']]=p['axis']
 mod[ids['Contact bend (radians)']]=0.
 e=D.objects.new('Sawa · living contact %02d'%count,None);c.objects.link(e)
 e.hide_render=True;e.empty_display_size=.002
 e['Leaflet']=o.name+' / '+str(k+1);e['Excursion']=0.
 for f,d in p['keys']:
  e['Excursion']=math.radians(float(d));e.keyframe_insert(data_path='["Excursion"]',frame=float(f))
 for curve in e.animation_data.action.fcurves:
  for a in curve.keyframe_points:
   a.interpolation='BEZIER';a.handle_left_type='AUTO_CLAMPED';a.handle_right_type='AUTO_CLAMPED'
 e.animation_data.action.name=e.name+' · flex and release'
 fc=o.driver_add('modifiers["%s"]["%s"]'%(mod.name,ids['Contact bend (radians)']))
 d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.type='SINGLE_PROP';v.name='flex'
 v.targets[0].id=e;v.targets[0].data_path='["Excursion"]';d.expression='flex'
 count+=1
assert count==len(rows['edited']) and count
present=s.frame_current;s.name='Sawa • Japanese wisteria'
review=next(q for q in D.scenes if q.name.startswith('Hibiki |'))
assert all(q.scene==s for q in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Sawa · exact parent SHA256']=PARENT
s['Sawa · restrained local contact controls']=count
s.render.filepath='//renders/Sawa-'
s.frame_set(present)
T=D.texts.new('00 · Sawa | When a leaf brushes wood')
T.write('Same exact vine descended from Uke. Individual leaflets can give slightly at their living petiolules at known old-cane contacts. Their three fixed root points, the rachis, every previous curve and shape key, all wood and the old return dates remain. Disable each Sawa modifier to see the inherited position at the same frame.\n')
D.texts.new('Sawa · contact authoring source').write(Path(__file__).read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('SAVED SAWA',count,target.stat().st_size,flush=True)
