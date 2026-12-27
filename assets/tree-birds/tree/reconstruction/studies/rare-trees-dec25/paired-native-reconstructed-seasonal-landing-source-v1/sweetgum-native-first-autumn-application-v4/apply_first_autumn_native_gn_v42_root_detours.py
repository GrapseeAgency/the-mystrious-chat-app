"""Apply first autumn GN to exact stocked Sweetgum .blend; run only in authorized native lane.
No destructive change to baseline; native independent eval and visual review still required.
"""
import sys
sys.dont_write_bytecode=True
import argparse,json,hashlib,math,re
from pathlib import Path
import numpy as np
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def arrsha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
PLAN_SHA='f4d2942787a529da4d230ca49462527943c9b6fdffeb26e5d2ac06c20eb806f4'
MASTER_SHA='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
def main():
 p=argparse.ArgumentParser()
 for n in ('master','plan','stage','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==MASTER_SHA and sha(a.plan)==PLAN_SHA,'exact stocked master and proven plan')
 need(not a.output.exists()and not a.receipt.exists(),'new candidate only')
 need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact GN original builder')
 sys.path.insert(0,str(a.stage));from botanical_nodes import G,AGE,YEAR,socket,prop_driver
 import bpy
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False)
 scene=bpy.context.scene;doc=json.loads(a.plan.read_text());need(doc['source_master_sha256']==MASTER_SHA and doc['source_validation_v42']['all_early_sampled_root_terrain_clear'] and doc['source_validation_v42']['solid_trunk_landing_clear'] and not doc['source_validation_v42']['held_rows'],'exact V42 plan master and clear sampled predicates')
 field=bpy.data.collections['01 | The same living plant'];bank=bpy.data.collections['02 | Editable anatomical source organ meshes']
 def read(o,n):
  at=o.data.attributes[n];v=at.data;typ=at.data_type;out=np.empty((len(v),3),np.float32)if typ=='FLOAT_VECTOR'else np.empty(len(v),np.int32 if typ=='INT'else np.float32)
  v.foreach_get('vector' if typ=='FLOAT_VECTOR' else 'value',out.reshape(-1));return out
 def add(o,n,t,v):
  need(o.data.attributes.get(n)is None,'fresh source attribute '+n)
  x=o.data.attributes.new(n,t,'POINT');x.data.foreach_set('vector'if t=='FLOAT_VECTOR'else 'value',np.asarray(v,np.float32 if t!='INT'else np.int32).reshape(-1))
 def patch_mask(o,ids,mode):
  orig=read(o,'stable_organ_id');phase=read(o,'leaf_phase');mask=np.isin(orig,ids).astype(np.float32)
  add(o,'first_autumn_replacement', 'FLOAT',mask)
  mods=[m for m in o.modifiers if m.type=='NODES'];need(len(mods)==1,'exact original one GN modifier')
  t=mods[0].node_group;need(t.users==1,'independent original GN group')
  g=object.__new__(G);g.t=t;g.i=len(t.nodes)+20;g.d={}
  g.a=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');g.z=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput')
  yr=g.a.outputs[YEAR];maskfield=g.attr('first_autumn_replacement','FLOAT')
  if mode=='litter':
   active=g.M('LESS_THAN',yr,1.32)
  else:
   ph=g.attr('leaf_phase','FLOAT');drop=g.plus(doc['spec']['fall_base'],g.times(ph,doc['spec']['fall_spread']))
   active=g.times(g.invert(g.M('LESS_THAN',yr,drop)),g.M('LESS_THAN',yr,1.))
  inst=[n for n in t.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints'];need(len(inst)==1,'exact instance node')
  selection=inst[0].inputs['Selection'];need(len(selection.links)==1,'original linked selection')
  link=selection.links[0];original=link.from_socket;t.links.remove(link)
  # Keep every original noneligible/other-year field and modify only selected first-autumn visibility.
  g.set(selection,g.times(original,g.invert(g.times(maskfield,active))))
  return int(mask.sum())
 def donor_copy(orig,variant,mode):
  d=orig.copy();d.data=orig.data.copy();d.name=f'First-autumn persistence donor {mode} {variant}';bank.objects.link(d)
  # Source donor geometry remains byte-identical. Its own clock is clamped to first autumn
  # after first year so winter litter cannot recolor itself spring green.
  for k,mat in enumerate(d.data.materials):
   m=mat.copy();d.data.materials[k]=m
   nt=m.node_tree
   value_nodes=[n for n in nt.nodes if n.bl_idname=='ShaderNodeValue'];need(len(value_nodes)==1,'exact donor seasonal value node')
   v=value_nodes[0].outputs[0]
   try:v.driver_remove('default_value')
   except (TypeError,RuntimeError):pass
   prop_driver(v,'default_value',scene,YEAR,'min(v,0.999999)')
   # Keep every physical vertex at full proven scale: fade optical opacity,
   # never shrink a donor through its proven terrain floor.
   alpha=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled').inputs['Alpha']
   prop_driver(alpha,'default_value',scene,YEAR,'max(0,min(1,(1.32-v)/0.185))**2*(3-2*max(0,min(1,(1.32-v)/0.185)))')
  return d
 def new_actor(actor,donor):
  rows=actor['rows'];name='First autumn physical descent and winter '+actor['name'];md=bpy.data.meshes.new(name);md.from_pydata([r['origin']for r in rows],[],[]);md.update()
  o=bpy.data.objects.new(name,md);field.objects.link(o)
  for n,key,t in (('first_stable_organ_id','stable_id','INT'),('first_original_host','host','INT'),('first_phase','phase','FLOAT'),('first_release','release','FLOAT'),('first_duration','duration','FLOAT'),('first_origin','origin','FLOAT_VECTOR'),('first_ground','ground','FLOAT_VECTOR'),('first_release_euler','release_euler','FLOAT_VECTOR'),('first_settled_euler','settled_euler','FLOAT_VECTOR'),('first_scale','scale','FLOAT')):
   add(o,n,t,[r[key]for r in rows])
  add(o,'first_early_arc','FLOAT_VECTOR',[r['early_lateral_arc_xy_m']+[0.]for r in rows])
  g=G('Physical first-autumn descent | '+actor['name'],True);yr=g.a.outputs[YEAR]
  release=g.attr('first_release','FLOAT');duration=g.attr('first_duration','FLOAT');f=g.unit(g.divide(g.minus(yr,release),duration))
  u=g.smooth(f,0.,.78);v=g.smooth(f,.78,1.)
  origin=g.attr('first_origin','FLOAT_VECTOR');ground=g.attr('first_ground','FLOAT_VECTOR');z=g.split(origin)[2];gz=g.split(ground)[2]
  h=g.M('MAXIMUM',.06,g.M('MINIMUM',.42,g.times(.2,g.minus(z,gz))))
  pos=g.V('ADD',g.mix(origin,ground,u),g.c(0.,0.,g.times(h,g.times(u,g.invert(v)))))
  arc=g.attr('first_early_arc','FLOAT_VECTOR');wave=g.sin(g.times(math.pi,u));pos=g.V('ADD',pos,g.V('SCALE',arc,g.times(g.times(wave,wave),g.M('LESS_THAN',f,.78))))
  # Exact stored release orientation, smoothly damped tumbling; settled pose is
  # constant from f=.78 onward, preserving the prior true-donor floor/root proof.
  rot0=g.attr('first_release_euler','FLOAT_VECTOR');rot1=g.attr('first_settled_euler','FLOAT_VECTOR');ph=g.attr('first_phase','FLOAT')
  w=g.times(g.sin(g.times(math.pi,u)),g.sin(g.plus(g.times(12.,u),g.times(13.,ph))))
  angles=g.V('ADD',g.mix(rot0,rot1,u),g.c(g.times(.42,w),g.times(.3,w),g.times(.5,w)))
  # g.sin(pi) has a small float residue; enforce exactly settled Euler during the proven vertical phase.
  angles=g.mix(angles,rot1,g.invert(g.M('LESS_THAN',f,.78)))
  fac=g.attr('first_scale','FLOAT')
  visible=g.times(g.invert(g.M('LESS_THAN',yr,release)),g.M('LESS_THAN',yr,1.32))
  n=g.node('GeometryNodeSetPosition');g.set(n.inputs['Geometry'],g.a.outputs['Geometry']);g.set(n.inputs['Position'],pos)
  rr=g.node('FunctionNodeEulerToRotation');g.set(socket(rr.inputs,'Euler'),angles)
  inst=g.node('GeometryNodeInstanceOnPoints','Persistent actual first-season physical leaf donor')
  g.set(inst.inputs['Points'],n.outputs['Geometry']);g.set(inst.inputs['Instance'],g.obj(donor));g.set(inst.inputs['Selection'],g.times(visible,g.M('GREATER_THAN',fac,.018)));g.set(inst.inputs['Scale'],g.c(fac,fac,fac));g.set(inst.inputs['Rotation'],socket(rr.outputs,'Rotation'))
  g.finish(o,scene,inst.outputs['Instances']);return o
 metrics=[]
 for actor in doc['actors']:
  old=bpy.data.objects[actor['name']];rows=actor['rows'];need(len(old.data.vertices)==actor['source_row_count'],'exact actor original size')
  for n,h in actor['source_fields'].items():need(arrsha(read(old,n))==h,'unchanged actual native actor field '+n)
  ids=[r['stable_id']for r in rows];oldids=read(old,'stable_organ_id');hosts=read(old,'original_host')
  for r in rows:need(int(oldids[r['row']])==r['stable_id']and int(hosts[r['row']])==r['host'],'exact stable identity')
  n=patch_mask(old,ids,actor['mode']);need(n==len(ids),'only proven cohort original masking')
  n_litter=0
  if actor['mode']=='leaf':n_litter=patch_mask(bpy.data.objects[f"Own last-fall litter {actor['variant']}"],ids,'litter')
  dn=f"Nursery-only fewer shallow lobes | {actor['variant']}"if actor['mode']=='nursery'else f"True sweetgum leaf {actor['variant']} | lamina and veins"
  donor=donor_copy(bpy.data.objects[dn],actor['variant'],actor['mode']);o=new_actor(actor,donor)
  need(len(o.data.vertices)==len(ids),'exact new physical rows')
  metrics.append({'original_actor':actor['name'],'source_rows':actor['source_row_count'],'first_autumn_rows':n,'old_sampled_litter_suppressed':n_litter,'new_actor':o.name,'donor':donor.name})
 need(sum(m['first_autumn_rows']for m in metrics)==478,'all 478 proven native actor rows')
 scene['First autumn V4 lineage']='478 unchanged stable source leaf/nursery IDs; first-year only native masking; independent persistent donor; exact V42 solid-trunk cleared landing and sampled lateral root detours; whole-branch / continuous-flight collision and optics not certified.'
 # Explicit no overwrite, no save external resources, native author receipt is not stock/optics.
 bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.native.first-autumn-application-v42-author','source_master_sha256':MASTER_SHA,'plan_sha256':PLAN_SHA,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'actors':metrics,'status':'native author only; independent graph/donor/clock stock and optics pending'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
