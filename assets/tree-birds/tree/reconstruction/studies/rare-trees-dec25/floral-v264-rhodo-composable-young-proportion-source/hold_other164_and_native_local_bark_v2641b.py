"""Future distinct partial root-only next source component, after actual
V2641 old135 was saved and independently verified, BEFORE new20 actors.
Hold old other164 genuine original same-metric leaf pair endpoints;
apply actual Rhodo native local bark age material on same raw body fields.
No global clock change, same root/adult material and original body source.
No worker native launch, no actual native result, no file edits."""
import json,hashlib
from array import array
from pathlib import Path
from exact_metric_handoff_by_scope import apply_metric_hold,need,digest
from native_true_rhododendron_young_bark import add_native_age_local_rho_juvenile_bark
D=Path(__file__).resolve().parent;P=D/'v264-actual-native-local-rhodo-bark-chronology-source-proof.json';PIN='5194b71cf102f700f42afb609febd310490f7ea506721fedda5226ece239a9cc';PH='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def native_fields(core):
 # Actual named raw native body point attributes, binary32 coordinates
 # independently source-proven in exact old native immutable master.
 need(len(core.data.vertices)==34265,'actual old body control count changed');h={}
 for key,typ,fmt in (('source_axis_id','INT','i'),('V243 actual cambial source reach frame','FLOAT','f'),('V243 actual nonroot living stem mask','FLOAT','f')):
  a=core.data.attributes.get(key);need(a is not None and a.domain=='POINT'and a.data_type==typ and len(a.data)==34265,'actual earlier native local tissue source attribute differs');buf=array(fmt,[0])*len(a.data);a.data.foreach_get('value',buf);need(buf.itemsize==4,'actual original raw body attribute32 format differs');h[key]=hashlib.sha256(memoryview(buf).cast('B')).hexdigest()
 return h
def objective(bpy,s,core,stage):
 need(sha(P)==PIN,'exact actual old local native cambial source age evidence changed');proof=json.loads(P.read_text());need(proof['actual_original_native_source_sha256']==PH and proof['actual_native_root_mask_zero_vertices']==2016 and proof['source_candidate_all_actual_original_root_mask_gate_exact']and proof['source_candidate_original_mature_f365_plus_exact_at_actual_source_dates']and s['v2641_actual_original_lower_leaf_scope_count']==135 and s['v2641_exact_original_local_master_sha256']==PH and s['v2641_original_developmental_clock_unchanged'],'actual preceding native low scope and old local bark/root source proof mismatch')
 before=apply_metric_hold(s,'135-existing-low',stage,verify_only=True);need(before['actual_stable_physical_source_witness_sha256']==s['v2641_real_metric_pair_scope_verified'],'actual preceding native low135 true whole metric source verified receipt differs')
 attrs=native_fields(core);need(attrs==proof['actual_original_native_raw_point_attribute_sha256'],'actual native current chronological/raw root body source field bytes changed');actions=sorted(x.name for x in bpy.data.actions);owners=sorted((o.name,o.data.name if o.data else None,o.parent.name if o.parent else None)for o in s.objects);stage('v2641b_actual_prior_low135_metric_and_original_bark_raw_fields_verified')
 old=apply_metric_hold(s,'164-other-original',stage);need(old['actual_native_genuine_same_metric_pair_count']==164 and len(old['actual_original_native_unique_target_scale_actions'])==328 and not set(old['actual_original_native_unique_target_scale_actions'])&set(before['actual_original_native_unique_target_scale_actions']),'actual other original true metric leaf pair scope/ownership not disjoint');stage('v2641b_actual_other_164_native_source_true_metric_handoffs_held')
 m=bpy.data.materials['rho_bark'];nd=m.node_tree.nodes;nodes={n.name:n.bl_idname for n in nd};ma=m.node_tree.animation_data.action;curve_names=sorted((f.data_path,f.array_index,len(f.keyframe_points))for f in ma.fcurves);original_action_name=ma.name
 bark=add_native_age_local_rho_juvenile_bark(bpy);need(bark['actual_original_mature_root_bark_recovered_by_zero_gate']and m.get('v263_actual_young_rho_local_age_source')and m.get('v263_species_primary_botanical_ref') and all(nd.get(n)is not None and nd[n].bl_idname==v for n,v in nodes.items())and len(nd)>len(nodes),'actual new age-local Rhodo native shader source or prior old material identity differs')
 need(m.node_tree.animation_data.action.name==original_action_name and sorted((f.data_path,f.array_index,len(f.keyframe_points))for f in ma.fcurves)==curve_names and native_fields(core)==attrs and actions==sorted(x.name for x in bpy.data.actions)and owners==sorted((o.name,o.data.name if o.data else None,o.parent.name if o.parent else None)for o in s.objects),'actual original timeline channel/owner/raw body fields changed by bark-only stage');s['v2641b_actual_old_other_metric_scope_count']=164;s['v2641b_actual_local_relative_bark_fields_exact']=PIN;s['v2641b_original_global_clock_still_unchanged']=True
 stage('v2641b_actual_native_old299_metric_scopes_and_relative_bark_source_complete')
 return dict(actual_partial_old_other_leaf_count=164,actual_native_total_old_genuine_metric_leaf_pairs_299=True,actual_previous_low135_metric_source_identity=before['actual_stable_physical_source_witness_sha256'],actual_new_other164_metric_source_scope={k:v for k,v in old.items()if k!='actual_evidence'},actual_no_new20_leaf_actors_yet=True,actual_original_native_raw_bark_fields_sha256=attrs,actual_original_global_material_age_action_name=original_action_name,actual_original_global_material_action_curve_identity=curve_names,actual_native_local_juvenile_bark_source=bark,actual_native_original_donor_material_nodes_preserved_count=len(nodes),actual_new_native_local_age_bark_nodes=len(nd)-len(nodes),actual_original_native_source_action_and_actors_unchanged_roster=True,actual_original_global_clock_unchanged=True)
