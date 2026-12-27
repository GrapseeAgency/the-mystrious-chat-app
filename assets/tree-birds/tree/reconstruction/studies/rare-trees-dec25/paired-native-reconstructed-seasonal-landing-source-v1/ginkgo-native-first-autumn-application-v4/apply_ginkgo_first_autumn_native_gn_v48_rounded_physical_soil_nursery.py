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
PLAN_SHA='5e6b6fb2be6f2b618138fa8712e0e7aec59cd037ec375aaa1a2d6118874a967c'
NURSERY_SHA='dff9f98ab3bd548ab66b5e2e9e13a6c9c7c2dbd533ee9995f87bd023f307cc87'
SOIL_SHA='9fc9afe1f70bedee22107669f461c8725013116f2a5e7865f0e7416f9098e02d'
MASTER_SHA='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c'
def main():
 p=argparse.ArgumentParser()
 for n in ('master','plan','continuous-proof','clock-proof','root-author','root-stock','nursery-proof','stage','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','root-author-sha','root-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.root_author)==a.root_author_sha and sha(a.root_stock)==a.root_stock_sha and sha(a.clock_proof)=='d28b73e9433c24d4320598a25c06edc3d90e9f1762b56f8b9a7d77822f83aa05' and sha(a.plan)==PLAN_SHA and sha(a.nursery_proof)==NURSERY_SHA and sha(a.continuous_proof)=='58d82f5541974a757f0dde94b09cdb4c4ee72f5e0243592bf4336b79a166c289','exact stocked master and proven plan')
 proof=json.loads(a.continuous_proof.read_text());need(proof['source_plan_sha256']==PLAN_SHA and proof['all_continuous_early_root_terrain_clear'] and not proof['held_rows'] and proof['actual_rows']==793 and proof['prospective_v46_root_source_audit_sha256']=='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416' and proof['actual_new_physical_soil_source_proof_sha256']==SOIL_SHA,'exact continuous early root/soil source gate')
 need(not a.output.exists()and not a.receipt.exists(),'new candidate only')
 need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact GN original builder')
 sys.path.insert(0,str(a.stage));from botanical_nodes import G,AGE,YEAR,socket,prop_driver
 import bpy
 rootau=json.loads(a.root_author.read_text());rootst=json.loads(a.root_stock.read_text());nursery=json.loads(a.nursery_proof.read_text());kind=rootst['schema'];ok=(kind=='anuxeve.ginkgo.v54.integrated-cortex-soil-independent-full-native-stock' and rootau['schema']=='anuxeve.ginkgo.v54.integrated-cortex-soil-native-author' and rootst['actual_integrated_physical_soil_proof_sha256']==SOIL_SHA and rootst['actual_original_mother_bark_age_and_geometry_retained'] and rootst['actual_original_native_soil_retained']) or (kind=='anuxeve.ginkgo.v461.actual-physical-root-soil-microterrain-independent-full-stock' and rootau['schema']=='anuxeve.ginkgo.v461.actual-physical-root-soil-microterrain-native-author' and rootst['actual_new_source_grade_proof_sha256']==SOIL_SHA and rootst['actual_original_mother_geometry_preserved'] and rootst['actual_evaluated_soil_age_field_matches_scene']);need(ok and rootau['output_sha256']==rootst['actual_master_sha256']==a.master_sha and rootst['actual_author_sha256']==a.root_author_sha and rootst['source_unchanged'] and nursery['actual_new_before_birth_visible_leaf_frames']==0 and nursery['actual_original_release_scale_preserved_all'] and not nursery['held_source_rows'],'actual independently full-stocked true physical root/soil parent and actual source nursery birth')
 nrows={r['stable_id']:r for r in nursery['rows']}
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False)
 scene=bpy.context.scene;doc=json.loads(a.plan.read_text());need(doc['source_master_sha256']==MASTER_SHA and doc['source_validation_v42']['all_early_sampled_root_terrain_clear'] and doc['source_validation_v42']['solid_trunk_landing_clear'] and not doc['source_validation_v42']['held_rows'],'exact V47 original master lineage and prior source predicates')
 field=bpy.data.collections['01 | The same living plant'];bank=bpy.data.collections['02 | Editable anatomical source organ meshes']
 clock=json.loads(a.clock_proof.read_text());curves=clock['actual_native_growth_season_fcurves'];actual=scene.animation_data.action.fcurves
 need(len(actual)==2,'actual original native scene clock curves')
 for c in actual:
  rows=curves[c.data_path]['actual_native_key_rows'];need(len(c.keyframe_points)==len(rows),'actual preserved native clock rows')
  for k,r in zip(c.keyframe_points,rows):
   q=np.asarray([tuple(k.handle_left)+(0.,),tuple(k.co)+(0.,),tuple(k.handle_right)+(0.,)],np.float32);need(np.array_equal(q[:,:2],np.asarray(r['actual_native_bezier_vec'],np.float32)[:,:2])and k.interpolation=='BEZIER','actual original exact clock Bezier controls')
 for n,r in clock['actual_exact_native_donor_variants'].items():
  d=bpy.data.objects[n];v=np.empty(len(d.data.vertices)*3,np.float32);d.data.vertices.foreach_get('co',v);need(arrsha(v)==r['actual_native_position_sha256'],'actual original exact donor geometry '+n)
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
  if mode=='nursery':
   sample=[n for n in t.nodes if n.bl_idname=='GeometryNodeSampleIndex'and n.label=='Bark vertex on evaluated growing and moving wood'];rot=[n for n in t.nodes if n.bl_idname=='FunctionNodeEulerToRotation'];need(len(sample)==len(rot)==1,'actual original nursery host sampled rotation')
   ag=g.a.outputs[AGE];birth=g.attr('born_age','FLOAT');grow=g.smooth(ag,birth,g.plus(birth,.052));z=g.split(socket(sample[0].outputs,'Value','VECTOR'))[2];gate=g.times(grow,g.smooth(z,.035,.09));sc=inst[0].inputs['Scale'];need(len(sc.links)==1,'exact original nursery scale field');oldvec=sc.links[0].from_socket;t.links.remove(sc.links[0]);newvec=g.V('SCALE',oldvec,gate);g.set(sc,newvec)
   add(o,'anuxeve_actual_nursery_outward_yaw_delta','FLOAT',[nrows[int(x)]['actual_outward_yaw_delta_rad']for x in orig]);delta=g.attr('anuxeve_actual_nursery_outward_yaw_delta','FLOAT');ri=socket(rot[0].inputs,'Euler');need(len(ri.links)==1,'exact original native nursery rotation');ro=ri.links[0].from_socket;t.links.remove(ri.links[0]);g.set(ri,g.V('ADD',ro,g.c(0.,0.,g.times(grow,delta))))

  link=selection.links[0];original=link.from_socket;t.links.remove(link)
  # Keep every original noneligible/other-year field and modify only selected first-autumn visibility.
  if mode=='nursery':original=g.times(original,g.M('GREATER_THAN',g.split(newvec)[0],.018))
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
   output=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeOutputMaterial');old=output.inputs['Surface'].links[0];source=old.from_socket;nt.links.remove(old);transparent=nt.nodes.new('ShaderNodeBsdfTransparent');fade=nt.nodes.new('ShaderNodeMixShader');fade.label='First autumn persistence whole-shader opacity';nt.links.new(transparent.outputs[0],fade.inputs[1]);nt.links.new(source,fade.inputs[2]);nt.links.new(fade.outputs[0],output.inputs['Surface']);prop_driver(fade.inputs[0],'default_value',scene,YEAR,'max(0,min(1,(1.32-v)/0.185))**2*(3-2*max(0,min(1,(1.32-v)/0.185)))')
  return d
 def new_actor(actor,donor):
  rows=actor['rows'];name='First autumn physical descent and winter '+actor['name'];md=bpy.data.meshes.new(name);md.from_pydata([r['origin']for r in rows],[],[]);md.update()
  o=bpy.data.objects.new(name,md);field.objects.link(o)
  for n,key,t in (('first_stable_organ_id','stable_id','INT'),('first_original_host','host','INT'),('first_phase','phase','FLOAT'),('first_release','release','FLOAT'),('first_duration','duration','FLOAT'),('first_origin','origin','FLOAT_VECTOR'),('first_ground','ground','FLOAT_VECTOR'),('first_release_euler','release_euler','FLOAT_VECTOR'),('first_settled_euler','settled_euler','FLOAT_VECTOR'),('first_scale','scale','FLOAT')):
   add(o,n,t,[r[key]for r in rows])
  add(o,'first_early_arc','FLOAT_VECTOR',[r['early_lateral_arc_xy_m']+[0.]for r in rows])
  add(o,'first_outward_nursery_kick','FLOAT_VECTOR',[r.get('source_outward_detachment_vector_m',[0.,0.,0.])for r in rows])
  g=G('Physical first-autumn descent | '+actor['name'],True);yr=g.a.outputs[YEAR]
  release=g.attr('first_release','FLOAT');duration=g.attr('first_duration','FLOAT');f=g.unit(g.divide(g.minus(yr,release),duration))
  u=g.smooth(f,0.,.78);v=g.smooth(f,.78,1.)
  origin=g.attr('first_origin','FLOAT_VECTOR');ground=g.attr('first_ground','FLOAT_VECTOR');z=g.split(origin)[2];gz=g.split(ground)[2]
  h=g.M('MAXIMUM',.06,g.M('MINIMUM',.42,g.times(.2,g.minus(z,gz))))
  pos=g.V('ADD',g.mix(origin,ground,u),g.c(0.,0.,g.times(h,g.times(u,g.invert(v)))))
  arc=g.attr('first_early_arc','FLOAT_VECTOR');wave=g.sin(g.times(math.pi,u));pos=g.V('ADD',pos,g.V('SCALE',arc,g.times(g.times(wave,wave),g.M('LESS_THAN',f,.78))))
  kk=g.unit(g.divide(f,.24));kick=g.times(6.75,g.times(kk,g.times(g.invert(kk),g.invert(kk))));pos=g.V('ADD',pos,g.V('SCALE',g.attr('first_outward_nursery_kick','FLOAT_VECTOR'),kick))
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
  dn=f"True ginkgo leaf {actor['variant']} | lamina and veins"
  donor=donor_copy(bpy.data.objects[dn],actor['variant'],actor['mode']);o=new_actor(actor,donor)
  need(len(o.data.vertices)==len(ids),'exact new physical rows')
  metrics.append({'original_actor':actor['name'],'source_rows':actor['source_row_count'],'first_autumn_rows':n,'old_sampled_litter_suppressed':n_litter,'new_actor':o.name,'donor':donor.name})
 need(sum(m['first_autumn_rows']for m in metrics)==793,'all 793 proven native actor rows')
 scene['First autumn V48 lineage']='793 unchanged stable source leaf/nursery IDs with true born-age nursery growth; physical soil donor seats; exact V46 outward host releases and V48 actual rounded root/physical terrain continuous source. Full branch flight/optical separate.'
 sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'paired-nursery-live-growth-source-v1'));from apply_actual_pair_nursery_birth_unfolding_native import snapshot
 wood=scene.objects['Original seed topology | anatomical rings and rooted flares'];early=[snapshot(scene,wood,f,nursery,False)for f in (1,48,56)]
 need([q['actual_nursery_count']for q in early]==[0,5,10],'actual newborn native gradual attachment before first fall')
 # Explicit no overwrite, no save external resources, native author receipt is not stock/optics.
 bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.native.first-autumn-v48-physical-soil-nursery-birth-author','source_master_sha256':MASTER_SHA,'source_actual_physical_parent_sha256':a.master_sha,'source_actual_physical_parent_author_sha256':a.root_author_sha,'source_actual_physical_parent_stock_sha256':a.root_stock_sha,'source_actual_nursery_birth_proof_sha256':NURSERY_SHA,'source_actual_physical_soil_proof_sha256':SOIL_SHA,'actual_native_early_nursery_frames':early,'plan_sha256':PLAN_SHA,'continuous_root_terrain_proof_sha256':sha(a.continuous_proof),'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'actors':metrics,'status':'native author only; independent graph/donor/clock stock and optics pending'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
