"""Distinct native pair nursery biological birth fix on actual fully
stocked material parent. Original native GN source newborn flag was
overwritten with senescence only. Apply smooth born_age+host height
gate, exact original row IDs and actual source scales, Ginkgo outward
yaw for real attached growth. Native author only, no render.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
PROOFS={'ginkgo':'dff9f98ab3bd548ab66b5e2e9e13a6c9c7c2dbd533ee9995f87bd023f307cc87','sweetgum':'571be4a75b82358da2f7f204da684eccb052c605cdb13a15ca711d4dfd735e90'}
SCHEMAS={'ginkgo':('anuxeve.ginkgo.v43.weathered-lamellar-bark-native-author','anuxeve.ginkgo.v43.weathered-lamellar-bark-independent-full-stock'),'sweetgum':('anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author','anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock')}
AGE='anuxeve_actual_evaluated_wood_growth_age'
VISITS=(1,32,40,48,56,82,150)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def attr(o,n,typ):
 v=np.empty(len(o.data.vertices),typ);o.data.attributes[n].data.foreach_get('value',v);return v
def snapshot(s,wood,frame,proof,old):
 import bpy
 s.frame_set(frame);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();counts={};nur={};label='actual_old'if old else'actual_new'
 for inst in d.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  name=inst.parent.original.name;counts[name]=counts.get(name,0)+1
  if name.startswith('Nursery form '):
   n=int(name.rsplit(' ',1)[-1]);sc=float(inst.matrix_world.to_scale()[0]);nur.setdefault(n,[]).append(sc)
  if name.startswith('Original seed topology'):raise RuntimeError('unexpected original wood instance')
 expected=proof['actual_nursery_selected_frame_instance_scale_source'][str(frame)][label]
 for i in range(4):
  ex=sorted(float(x['scale'])for x in expected if x['variant']==i);observed=sorted(nur.get(i,[]));need(len(ex)==len(observed)and (not ex or max(abs(a-b)for a,b in zip(ex,observed))<.0003),'actual native nursery source instance scale/count '+str(frame)+' role '+str(i))
 e=wood.evaluated_get(d);m=e.to_mesh()
 try:
  v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);g=np.empty(len(m.vertices),np.float32);m.attributes[AGE].data.foreach_get('value',g);need(np.max(np.abs(g-float(s['Growth age'])))<.00002,'actual parent repaired evaluated wood material age retained')
  return {'frame':frame,'actual_nursery_count':sum(len(x)for x in nur.values()),'actual_nursery_scales':{str(k):sorted(v)for k,v in nur.items()},'actual_other_native_instance_counts':{k:v for k,v in counts.items()if not k.startswith('Nursery form ')},'actual_wood_geometry_sha256':digest(v),'actual_wood_shader_age_sha256':digest(g)}
 finally:e.to_mesh_clear()
def main():
 import bpy
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PROOFS),required=True)
 for n in ('master','author','stock','proof','stage','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.stock)==a.stock_sha and sha(a.proof)==PROOFS[a.species]and not a.output.exists()and not a.receipt.exists(),'exact actual original full material stock and source nursery proof')
 ar=json.loads(a.author.read_text());st=json.loads(a.stock.read_text());proof=json.loads(a.proof.read_text());aschema,sschema=SCHEMAS[a.species];need(ar['schema']==aschema and st['schema']==sschema and ar['output_sha256']==st['actual_master_sha256']==a.master_sha and st['actual_author_sha256']==a.author_sha and st['source_unchanged']and st['all_actual_evaluated_material_age_vertices_match_scene']and st['actual_failed_old_null_driver_replaced_with_verified_shader_field']and not proof['held_source_rows']and proof['actual_original_release_scale_preserved_all'],'actual independently full-stocked original repaired material and source nursery biology')
 need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact original native GN source');sys.path.insert(0,str(a.stage));from botanical_nodes import G,socket
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares'];before=[snapshot(s,wood,f,proof,True)for f in VISITS];rows={q['stable_id']:q for q in proof['rows']};actors=[]
 for o in s.objects:
  if not o.name.startswith('Nursery form '):continue
  ids=attr(o,'stable_organ_id',np.int32);hosts=attr(o,'original_host',np.int32);birth=attr(o,'born_age',np.float32);need(len(o.modifiers)==1 and o.modifiers[0].type=='NODES','exact original native nursery node modifier')
  t=o.modifiers[0].node_group;need(t.users==1,'exact independent original nursery GN');g=object.__new__(G);g.t=t;g.i=len(t.nodes)+20;g.d={};g.a=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');g.z=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput')
  for i,x in enumerate(ids):
   r=rows[int(x)];need(int(hosts[i])==r['actual_original_host']and abs(float(birth[i])-r['actual_original_birth_age'])<1e-7,'actual stable original nursery host and born age')
  sample=[n for n in t.nodes if n.bl_idname=='GeometryNodeSampleIndex'and n.label=='Bark vertex on evaluated growing and moving wood'];inst=[n for n in t.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints'];rot=[n for n in t.nodes if n.bl_idname=='FunctionNodeEulerToRotation'];need(len(sample)==len(inst)==len(rot)==1,'exact actual original anatomical sampling/instance/rotation nodes')
  b0=g.attr('born_age','FLOAT');age=g.a.outputs['Growth age'];z=g.split(socket(sample[0].outputs,'Value','VECTOR'))[2];grow=g.smooth(age,b0,g.plus(b0,.052));height=g.smooth(z,.035,.09);gate=g.times(grow,height)
  sc=inst[0].inputs['Scale'];sel=inst[0].inputs['Selection'];need(len(sc.links)==len(sel.links)==1,'actual original linked nursery scale and selection');oldvec=sc.links[0].from_socket;oldsel=sel.links[0].from_socket
  # Keep old exact original senescence/season scale, add actual anchored
  # source birth+height gate, enforce original same visible threshold.
  t.links.remove(sc.links[0]);t.links.remove(sel.links[0]);newvec=g.V('SCALE',oldvec,gate);newfac=g.split(newvec)[0];g.set(sc,newvec);g.set(sel,g.times(oldsel,g.M('GREATER_THAN',newfac,.018)))
  if a.species=='ginkgo':
   need(o.data.attributes.get('anuxeve_actual_nursery_outward_yaw_delta')is None,'fresh source yaw field')
   v=o.data.attributes.new('anuxeve_actual_nursery_outward_yaw_delta','FLOAT','POINT');v.data.foreach_set('value',np.asarray([rows[int(x)]['actual_outward_yaw_delta_rad']for x in ids],np.float32))
   delta=g.attr('anuxeve_actual_nursery_outward_yaw_delta','FLOAT');inp=socket(rot[0].inputs,'Euler');need(len(inp.links)==1,'exact native original attached rotation field');oldrot=inp.links[0].from_socket;t.links.remove(inp.links[0]);g.set(inp,g.V('ADD',oldrot,g.c(0.,0.,g.times(delta,grow))))
  o['Nursery birth anatomy']='Actual stable born age and host-height constrained smooth blade expansion; no premature visible leaf on seed.'
  actors.append({'name':o.name,'actual_stable_organ_ids':ids.tolist(),'actual_original_hosts':hosts.tolist(),'actual_original_birth_age_sha256':digest(birth)})
 need(sum(len(q['actual_stable_organ_ids'])for q in actors)==10 and len(actors)==4,'exact original four nursery forms and ten stable actors')
 after=[snapshot(s,wood,f,proof,False)for f in VISITS]
 for x,y in zip(before,after):
  need(x['frame']==y['frame']and x['actual_other_native_instance_counts']==y['actual_other_native_instance_counts']and x['actual_wood_geometry_sha256']==y['actual_wood_geometry_sha256']and x['actual_wood_shader_age_sha256']==y['actual_wood_shader_age_sha256'],'actual unchanged nonnursery instances, original woody and shader age geometry')
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':f'anuxeve.{a.species}.actual-nursery-birth-unfolding-v11-native-author','source_parent_sha256':a.master_sha,'source_parent_author_sha256':a.author_sha,'source_parent_full_stock_sha256':a.stock_sha,'actual_source_nursery_proof_sha256':PROOFS[a.species],'actual_native_nursery_actors':actors,'actual_original_native_before_frames':before,'actual_corrected_native_after_frames':after,'actual_all_other_native_geometry_unchanged':True,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual nursery biological birth/height/leaf unfolding native author, Ginkgo attached outward yaw. Exact old native full source stock preserved; independent cold stock and actual optics pending. No new native falling trajectory yet.'},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
