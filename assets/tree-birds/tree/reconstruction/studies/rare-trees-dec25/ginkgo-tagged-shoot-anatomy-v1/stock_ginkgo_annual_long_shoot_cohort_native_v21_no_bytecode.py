"""Cold independent native evaluated point field stock. Probe actual editable
GN selection/scale sockets by temporarily storing native source and gated
fields on real point mesh in memory. No render/save. All nonlong rows exact,
actual first-year cohorts/litter/bud chronology verified over source dates."""
import argparse,json,sys
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_ginkgo_annual_long_shoot_cohort_native_v21_no_bytecode import PLAN,PROOF,ATTR,sha,digest,need,vals,expected_mode
def probe_graph(o):
 t=o.modifiers[0].node_group;inst=next(n for n in t.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints');out=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput')
 def lab(s):z=[n for n in t.nodes if n.label==s];need(len(z)==1,'actual native authored gate/old-wire relay');return z[0]
 srcsel=lab('Annual source original Selection before gate').outputs[0];srcscale=lab('Annual source original Scale before gate').outputs['Vector'];newsel=lab('Annual actual new instance Selection').outputs[0];newscale=lab('Annual actual new instance Scale').outputs['Vector'];gate=lab('Annual long-shoot lifespan gate | all genuine short-spur rows pass').outputs[0]
 need(inst.inputs['Selection'].links[0].from_socket==newsel and inst.inputs['Scale'].links[0].from_socket==newscale,'actual authored source native selection and scale links')
 def separate(q):
  n=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(q,n.inputs[0]);return n.outputs['X']
 geom=inst.inputs['Points'].links[0].from_socket
 for name,x in [('old_native_selected',srcsel),('new_native_selected',newsel),('old_native_scale',separate(srcscale)),('new_native_scale',separate(newscale)),('actual_native_annual_gate',gate)]:
  n=t.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type='FLOAT';n.domain='POINT';n.inputs['Name'].default_value=name;t.links.new(geom,n.inputs['Geometry']);value=next(p for p in n.inputs if p.name=='Value'and p.type=='VALUE'and p.enabled and not getattr(p,'is_unavailable',False));t.links.new(x,value);geom=n.outputs['Geometry']
 t.links.remove(out.inputs['Geometry'].links[0]);t.links.new(geom,out.inputs['Geometry'])
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','plan','proof','stage','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.plan)==PLAN and sha(a.proof)==PROOF and not a.out.exists(),'exact actual native annual candidate and source')
 ar=json.loads(a.author.read_text());parent=json.loads(a.parent_stock.read_text());source=json.loads(a.proof.read_text());rows={r['stable_id']:r for r in json.loads(a.plan.read_text())['actual_order6_source_long_leaf_rows']}
 need(ar['schema']=='anuxeve.ginkgo.annual-long-shoot-cohort-v2-native-author' and ar['output_sha256']==a.master_sha and ar['source_parent_sha256']==parent['actual_master_sha256'] and ar['source_parent_stock_sha256']==a.parent_stock_sha and ar['source_unchanged'],'actual native source parent lineage')
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['ginkgo'];fallbase=float(spec['fall_base']);need(abs(fallbase-ar['actual_source_first_fall_base'])<1e-12,'same original actual season source')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares'];actors=[]
 raw=[]
 for k in wood.data.shape_keys.key_blocks:
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);raw.append(digest(v))
 need(raw==ar['actual_original_native_wood_key_sha256s'],'actual native unchanged mother shape keys after leaf/litter/bud gate')
 for n,h in ar['actual_original_native_wood_chart_sha256s'].items():
  at=wood.data.attributes[n];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);need(digest(v)==h,'actual original mother physical chart exact')

 for r in ar['actual_native_actors']:
  o=s.objects[r['name']];ids=vals(o,'stable_organ_id');host=vals(o,'original_host');bid=vals(o,'branch_id');birth=vals(o,'born_age');phase=vals(o,'leaf_phase');sc=vals(o,'leaf_scale');fy=vals(o,ATTR)
  for q,k in [(ids,'actual_original_stable_ids_sha256'),(host,'actual_original_host_ids_sha256'),(bid,'actual_original_source_axis_sha256'),(birth,'actual_original_birth_sha256'),(phase,'actual_original_phase_sha256'),(sc,'actual_original_scale_sha256'),(fy,'actual_new_first_annual_year_attribute_sha256')]:need(digest(q)==r[k],'exact original native actor rows and annual source attribute')
  want=np.array([rows[int(k)]['first_actual_season_year']if int(k) in rows else -1 for k in ids],np.float32);need(np.array_equal(fy,want),'actual independent all source original stable annual leaf year values')
  probe_graph(o);actors.append((o,r,ids,fy,phase))
 frames=[]
 witnesses={x['frame']:x for x in source['actual_source_lifecycle_witness_frames']}
 for f in sorted(witnesses):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();y=float(s['Season clock']);rows0=[];oldlong=0;newlong=0;tagold=[];tagnew=[]
  for o,r,ids,fy,phase in actors:
   e=o.evaluated_get(d);me=e.to_mesh()
   try:
    need(len(me.vertices)==len(ids),'actual diagnostic points preserve full original stable actor rows');vi=np.empty(len(ids),np.int32);me.attributes['stable_organ_id'].data.foreach_get('value',vi);need(np.array_equal(vi,ids),'actual evaluated stable point indices exact')
    fields={}
    for n in ('old_native_selected','new_native_selected','old_native_scale','new_native_scale','actual_native_annual_gate'):
     at=me.attributes[n];v=np.empty(len(at.data),np.float32);at.data.foreach_get('value',v);need(np.isfinite(v).all(),'actual native source/gated field finite');fields[n]=v
    exp=expected_mode(r['mode'],fy,y,fallbase);gate=fields['actual_native_annual_gate'];need(np.array_equal(gate,exp.astype(np.float32)),'actual native annual selection field vs source actual season clock');oldsel=fields['old_native_selected']>.5;newsel=fields['new_native_selected']>.5;os=fields['old_native_scale'];ns=fields['new_native_scale'];need(np.array_equal(newsel,oldsel&exp)and np.array_equal(ns,os*exp.astype(np.float32)),'actual native new annual visibility/scale exact, all true short-spur/native nonlong original actor behavior unchanged')
    if r['mode']=='leaf':
     p=y%1;drop=spec['fall_base']+phase*spec['fall_spread'];attached=(p<drop)&(fy>=0)
     # If source frame lands exactly at release zero, original Math clamp still
     # makes equality attached; use <= to match exact source diagnostic.
     attached=(p<=drop)&(fy>=0);oldlong+=int(np.count_nonzero(oldsel&attached));newlong+=int(np.count_nonzero(newsel&attached))
     tagold.extend(ids[oldsel&attached&np.isin(ids,[51356,51357,51358])].tolist());tagnew.extend(ids[newsel&attached&np.isin(ids,[51356,51357,51358])].tolist())
    rows0.append({'actor':o.name,'mode':r['mode'],'actual_native_old_selected_count':int(oldsel.sum()),'actual_native_new_selected_count':int(newsel.sum()),'actual_native_gate_enabled_rows':int(exp.sum()),'actual_native_nonlong_rows_identically_preserved':int((fy<0).sum())})
   finally:e.to_mesh_clear()
  e=wood.evaluated_get(d);wm=e.to_mesh()
  try:
   wa=np.empty(len(wm.vertices),np.float32);wm.attributes['anuxeve_actual_evaluated_wood_growth_age'].data.foreach_get('value',wa);need(len(wa)==529990 and np.max(np.abs(wa-float(s['Growth age'])))<.00002,'actual original mother repaired evaluated shader age retained');wv=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',wv);wvsha=digest(wv)
  finally:e.to_mesh_clear()
  w=witnesses[f];need(oldlong==w['old_all_long_shoot_attached_rows'] and newlong==w['new_annual_long_shoot_attached_rows'] and sorted(tagold)==sorted(w['actual_old_tagged_long_ids']) and sorted(tagnew)==sorted(w['actual_new_tagged_long_ids']),'actual same source original/annual attached leaf counts and tagged source stable IDs')
  frames.append({'frame':f,'actual_scene_season_clock':y,'actual_original_long_shoot_attached_rows':oldlong,'actual_annual_long_shoot_attached_rows':newlong,'actual_original_tagged_stable_ids':tagold,'actual_new_tagged_stable_ids':tagnew,'actual_evaluated_native_actor_fields':rows0,'actual_original_mother_evaluated_geometry_sha256':wvsha,'actual_original_mother_evaluated_shader_age_sha256':digest(wa)})
  print(f,oldlong,newlong,flush=True)
 need(sha(a.master)==a.master_sha,'actual native master unchanged; in-memory diagnostic only')
 a.out.write_text(json.dumps({'schema':'anuxeve.ginkgo.annual-long-shoot-cohort-v2-independent-full-native-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_full_stock_sha256':a.parent_stock_sha,'actual_source_plan_sha256':PLAN,'actual_original_stable_actor_rows_preserved':True,'actual_nonlong_native_field_exact':True,'actual_original_native_wood_key_sha256s':raw,'actual_original_wood_material_age_exact':True,'actual_evaluated_native_frames':frames,'source_unchanged':True,'scope':'Cold stock of actual authored geometry node point-level selection/scale gates all source actor rows. All selected native saved-clock dates exact source attached counts and tagged stable IDs; no native save/render.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
