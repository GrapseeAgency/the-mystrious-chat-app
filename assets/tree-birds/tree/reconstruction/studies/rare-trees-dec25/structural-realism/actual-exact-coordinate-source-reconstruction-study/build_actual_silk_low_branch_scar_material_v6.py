"""Native source helper: root-only duplicate current actual cortical material
and overlay two actual measured host fracture material footprints. No detached
geometry or mainfile save here. Scar stays on real bark skin, never a floating
painted-on mesh cap; dynamic source host position and axes/material radius."""
from pathlib import Path
import json,hashlib,math
import bpy
D=Path(__file__).resolve().parent
MAT='Silk cortical root | two actual aging twig scars'
SOURCE='20597fe3a729bd78f50a9f67e3d87741e60b0870d30a2cb8244e5f9b1cf9ab9f'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def source():
 p=D/'actual-silk-low-branch-scar-surface-station-v1.json';assert sha(p)==SOURCE;return json.loads(p.read_bytes())
def create(root):
 assert len(root.data.materials)==1 and MAT not in bpy.data.materials
 old=root.data.materials[0];assert old.use_nodes and old.name=='Silk mature bark | fine discontinuous longitudinal cork'
 old.use_fake_user=True;m=old.copy();m.name=MAT;m.use_fake_user=False;root.data.materials[0]=m;assert old!=m
 t=m.node_tree;N=t.nodes;L=t.links;p=N['Principled BSDF'];assert len(p.inputs['Base Color'].links)==1;previous=p.inputs['Base Color'].links[0].from_socket
 geo=N.new('ShaderNodeNewGeometry');geo.name='Actual current root bark scar surface coordinates'
 def mathn(label,op,a,b):
  q=N.new('ShaderNodeMath');q.name=label;q.label=label;q.operation=op
  for s,x in ((q.inputs[0],a),(q.inputs[1],b)):
   if isinstance(x,(float,int)):s.default_value=x
   else:L.new(x,s)
  return q.outputs[0]
 def vector(label,op,a,b):
  q=N.new('ShaderNodeVectorMath');q.name=label;q.label=label;q.operation=op;L.new(a,q.inputs[0])
  if isinstance(b,(tuple,list)):q.inputs[1].default_value=b
  else:L.new(b,q.inputs[1])
  return q
 def anim(sock,rows,key,vec=False,pre=None,fn=lambda x:x):
  vals=[(x['frame'],fn(x[key]))for x in rows]
  if pre is not None:vals=[pre]+vals
  for f,x in vals:sock.default_value=x;sock.keyframe_insert(data_path='default_value',frame=f)
  return vals
 for r in source()['actual_scar_rows']:
  i=r['axis'];tag=f'Actual branch {i} scar';rows=r['actual_scar_stations'];f0=r['actual_source_release_frame'];a=rows[0]
  v=vector(tag+' actual host surface center','SUBTRACT',geo.outputs['Position'],a['actual_tangent_center'])
  anim(v.inputs[1],rows,'actual_tangent_center')
  uv=[]
  for name,k,j in (('long','actual_tangent_long_axis',0),('short','actual_tangent_short_axis',1)):
   q=vector(tag+' tangent '+name,'DOT_PRODUCT',v.outputs['Vector'],a[k]);anim(q.inputs[1],rows,k)
   # Animated reciprocal radii from the actual fracture/callus material station.
   a0=mathn(tag+' normalize '+name,'MULTIPLY',q.outputs['Value'],1.0)
   anim(a0.node.inputs[1],rows,'actual_scar_material_radius_m',fn=lambda v:1./v[j])
   uv.append(mathn(tag+' squared '+name,'MULTIPLY',a0,a0))
  r2=mathn(tag+' radial squared','ADD',uv[0],uv[1]);rr=mathn(tag+' radius','SQRT',r2,0.)
  rough=N.new('ShaderNodeTexNoise');rough.name=tag+' natural imperfect callus edge';rough.inputs['Scale'].default_value=165.;rough.inputs['Detail'].default_value=2.0
  atlas=N['Persistent seam-free woody ring material coordinates'];L.new(atlas.outputs['Vector'],rough.inputs['Vector'])
  irregular=mathn(tag+' centred edge microrelief','SUBTRACT',rough.outputs['Fac'],.5);irregular=mathn(tag+' limited edge roughness','MULTIPLY',irregular,.12);rr=mathn(tag+' imperfect source rim','ADD',rr,irregular)
  q=vector(tag+' outward normal','DOT_PRODUCT',v.outputs['Vector'],a['actual_outward_normal']);anim(q.inputs[1],rows,'actual_outward_normal')
  dep=mathn(tag+' absolute depth','ABSOLUTE',q.outputs['Value'],0.);lim=mathn(tag+' actual skin-depth mask','LESS_THAN',dep,.006)
  anim(lim.node.inputs[1],rows,'actual_source_max_plane_deviation_m',fn=lambda d:max(.003,.003+2*d))
  no=vector(tag+' outward side only','DOT_PRODUCT',geo.outputs['Normal'],a['actual_outward_normal']);anim(no.inputs[1],rows,'actual_outward_normal')
  front=mathn(tag+' visible normal side','GREATER_THAN',no.outputs['Value'],.32)
  fall=N.new('ShaderNodeMapRange');fall.name=tag+' finite soft outer scar margin';fall.clamp=True;fall.interpolation_type='SMOOTHERSTEP';fall.inputs['From Min'].default_value=.96;fall.inputs['From Max'].default_value=1.10;fall.inputs['To Min'].default_value=1.;fall.inputs['To Max'].default_value=0.;L.new(rr,fall.inputs['Value']);mask=fall.outputs['Result'];mask=mathn(tag+' actual on-skin footprint','MULTIPLY',mask,lim);mask=mathn(tag+' outward on-skin footprint','MULTIPLY',mask,front)
  gate=N.new('ShaderNodeValue');gate.name=tag+' actual detach clock';gate.outputs[0].default_value=0.;gate.outputs[0].keyframe_insert(data_path='default_value',frame=f0-.001);gate.outputs[0].default_value=1.;gate.outputs[0].keyframe_insert(data_path='default_value',frame=f0)
  mask=mathn(tag+' actual released scar only','MULTIPLY',mask,gate.outputs[0])
  rim=N.new('ShaderNodeValToRGB');rim.name=tag+' exposed core and raised callus rim';rim.color_ramp.interpolation='EASE'
  el=rim.color_ramp.elements;el[0].position=0.;el[0].color=(.38,.205,.102,1.);el[1].position=1.;el[1].color=(.13,.077,.041,1.)
  el.new(.79).color=(.29,.14,.063,1.);el.new(.91).color=(.105,.055,.029,1.);L.new(rr,rim.inputs[0])
  mature=N.new('ShaderNodeMixRGB');mature.name=tag+' mature suberized color';mature.inputs[2].default_value=(.135,.095,.069,1.);L.new(rim.outputs['Color'],mature.inputs[1])
  anim(mature.inputs[0],rows,'actual_callus_mature_fraction')
  blend=N.new('ShaderNodeMixRGB');blend.name=tag+' blend within actual source scar extent';L.new(mask,blend.inputs[0]);L.new(previous,blend.inputs[1]);L.new(mature.outputs[0],blend.inputs[2]);previous=blend.outputs[0]
 L.new(previous,p.inputs['Base Color'])
 assert t.animation_data and t.animation_data.action
 for fc in t.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'if 'actual detach clock' in fc.data_path else 'LINEAR'
  fc.update()
 return m

def verify_material(root):
 """Actual serialized node graph and animated station channels, independent
 from creation. Compare raw float32 curves and interpolation on every source
 center/basis/radius/depth/age socket, not only node labels."""
 import numpy as np
 from verify_reauthored_v1_native_editable_stock_v1 import coords
 assert len(root.data.materials)==1 and root.data.materials[0].name==MAT
 t=root.data.materials[0].node_tree;N=t.nodes;A=t.animation_data.action;checked=0
 def check(sock,frames,values,interp='LINEAR'):
  nonlocal checked
  path=sock.path_from_id('default_value');v=np.asarray(values,dtype='f4')
  if v.ndim==1:v=v[:,None]
  for j in range(v.shape[1]):
   fc=A.fcurves.find(path,index=j);assert fc is not None,(path,j)
   p=np.column_stack((frames,v[:,j])).astype('f4');assert np.array_equal(coords(fc.keyframe_points,'co',2),p)and all(k.interpolation==interp for k in fc.keyframe_points),(path,j)
   checked+=1
 for r in source()['actual_scar_rows']:
  i=r['axis'];tag=f'Actual branch {i} scar';rows=r['actual_scar_stations'];f=[x['frame']for x in rows]
  q=N[tag+' actual host surface center'];assert q.operation=='SUBTRACT';check(q.inputs[1],f,[x['actual_tangent_center']for x in rows])
  for name,k,j in (('long','actual_tangent_long_axis',0),('short','actual_tangent_short_axis',1)):
   q=N[tag+' tangent '+name];assert q.operation=='DOT_PRODUCT';check(q.inputs[1],f,[x[k]for x in rows])
   q=N[tag+' normalize '+name];assert q.operation=='MULTIPLY';check(q.inputs[1],f,[1./x['actual_scar_material_radius_m'][j]for x in rows])
  for label in ('outward normal','outward side only'):check(N[tag+' '+label].inputs[1],f,[x['actual_outward_normal']for x in rows])
  check(N[tag+' actual skin-depth mask'].inputs[1],f,[max(.003,.003+2*x['actual_source_max_plane_deviation_m'])for x in rows])
  check(N[tag+' mature suberized color'].inputs[0],f,[x['actual_callus_mature_fraction']for x in rows])
  f0=r['actual_source_release_frame'];check(N[tag+' actual detach clock'].outputs[0],[f0-.001,f0],[0.,1.],'CONSTANT')
  assert N[tag+' finite soft outer scar margin'].interpolation_type=='SMOOTHERSTEP' and len(N[tag+' blend within actual source scar extent'].inputs[0].links)==1
 assert checked==40 and len(A.fcurves)==checked
 return checked
