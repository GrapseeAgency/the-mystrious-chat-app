"""Future distinct independent actual local stock reopen for V2641 partial
lower retention. All135 original donor meshes/source clock/true physical
world and whole metric handoff, all56 original body arrays and static
identity. No all319 claim or new source changes. Exact root-observed
native/master/metadata/author/guard hashes still needed after actual save.
No worker native launch."""
import sys,argparse,math,json,hashlib
from pathlib import Path
from author_actual_v2641_lower_retention import (bpy,SPEC,PH,RH,GH,oldpins,inventory,verify_all_native_body_keys,graph,RootTerrain,MeshGrade,materials,actual_low_world,stage,sha,need,apply_metric_hold,curve)
from native_real_low_leaf_retention import P as PLAN,PIN as PINPLAN
from juvenile_living_organs_v241 import split_donor,age_rgba
from organs_traced import foliage_geo,Geo
from exact_metric_handoff_by_scope import digest
def main():
 p=argparse.ArgumentParser()
 for n in ('input','sha256','author','author-sha256','output'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(a.input);ar=Path(a.author);out=Path(a.output)
 need(src.is_file()and not src.is_symlink()and sha(src)==a.sha256 and ar.is_file()and not ar.is_symlink()and sha(ar)==a.author_sha256 and not out.exists(),'actual root-observed exact local partial clean master and original actual author receipt required')
 oldpins();doc=json.loads(ar.read_text());need(doc['species']==SPEC and doc['actual_prior_native_master_sha256']==PH and doc['actual_prior_composed_stock_sha256']==RH and doc['actual_prior_composed_guard_sha256']==GH and doc['actual_original_body_and_native_static_ids_unchanged']and doc['actual_no_global_clock_or_body_retime']and doc['actual_partial_metric_handoff']['actual_native_genuine_same_metric_pair_count']==135 and doc['actual_partial_metric_handoff']['actual_native_scope_only_not_full319'] is True,'actual guarded author scope/custody differs');stage('v2641_independent_stock_input_exact_before_open')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);stage('v2641_independent_actual_clean_native_reopened');s=bpy.context.scene;core=s.objects['Connected cambial wood | roots and scaffold'];need(s['v2641_actual_original_lower_leaf_scope_count']==135 and s['v2641_exact_original_local_master_sha256']==PH and s['v2641_original_developmental_clock_unchanged']and s['v2641_real_metric_pair_scope_verified']==doc['actual_partial_metric_handoff']['actual_stable_physical_source_witness_sha256'],'actual partial saved native metadata differs')
 keys=verify_all_native_body_keys(core,SPEC);inv=inventory(s);need(keys==doc['actual_original_full_raw_body_key_contract']and inv==doc['actual_original_static_identity_inventory'],'actual independently reopened full original body keys or source static IDs changed');stage('v2641_independent_original_body_all56_and_static_source_identity_exact')
 cfg,axes,sites=graph(SPEC);M=materials();terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);need(sha(PLAN)==PINPLAN,'exact old lower retention pure source plan changed');plan=json.loads(PLAN.read_text())['source_retained_low_evergreen_leaf_ownership_and_dates'];cache={};results=[];scale_witnesses=0;max_scale_err=0.
 for r in plan:
  i,j=r['source_old_existing_juvenile_site'],r['source_original_leaf'];site=sites[i];v=site['variant']
  if v not in cache:
   g,S=foliage_geo(True,cfg,v,M,False);_,pieces=split_donor(g,Geo,M,True);cache[v]=pieces
  piece=cache[v][j];o=s.objects['V24 attached juvenile leaf %04d-%02d'%(i,j)];f=s.objects['V24 fallen juvenile leaf %04d-%02d'%(i,j)];w=s.objects['V24 durable juvenile twig %04d'%i];need(o.parent==w.parent and f.parent is None and o.data==f.data and o.parent.get('v241_actual_surface_support')and tuple(piece.pivot)==tuple(r['source_old_true_pivot_m']) and len(o.data.vertices)==len(piece.geo.v)and len(o.data.polygons)==len(piece.geo.f),'actual old true retained original lower leaf source parent/pivot/mesh differs')
  source_sha=hashlib.sha256(json.dumps([piece.geo.v,piece.geo.f,piece.geo.mi],separators=(',',':')).encode()).hexdigest();need(source_sha==r['source_old_exact_original_leaf_geometry_sha256']and max(math.dist(tuple(a.co),v)for a,v in zip(o.data.vertices,piece.geo.v))<3e-7 and all(tuple(a.vertices)==b for a,b in zip(o.data.polygons,piece.geo.f)),'actual independent original lower same leaf donor coordinates/face identities differ')
  new=r['source_new_retained_true_drop'];sen=r['source_actual_new_senescence'];need(o['abscission_frame']==f['abscission_frame']==new and o['v263_original_native_old_drop_frame']==f['v263_original_native_old_drop_frame']==r['source_old_actual_drop']and o['complete_expansion_frame']==r['source_actual_old_full']==r['source_actual_new_full'],'actual saved exact individual lower leaf retention/expansion clock differs')
  for date,val in r['source_new_exact_attached_scale_rows']:
   for k in range(3):
    err=abs(curve(o,'scale',k).evaluate(date)-val);max_scale_err=max(err,max_scale_err);scale_witnesses+=1;need(err<2e-6,'actual saved exact original lower leaf expansion/retention metric scale differs')
  for date,val in ((1,age_rgba(0)),(sen,age_rgba(0)),(new-1,age_rgba(.60)),(new,age_rgba(.61))):
   for k in range(4):need(abs(curve(o,'color',k).evaluate(date)-val[k])<2e-6,'actual saved old lower leaf physical senescence color curve differs')
  results.append(dict(site=i,leaf=j,actual_original_exact_source_donor_sha256=source_sha,actual_real_new_original_biological_drop_frame=new,actual_old_leaf_full_frame=o['complete_expansion_frame']))
 need(len(results)==135,'actual independent exact lower source roster differs');stage('v2641_independent_actual_original_135_donors_and_expansion_clocks_verified')
 hold=apply_metric_hold(s,'135-existing-low',stage,verify_only=True);auth=doc['actual_partial_metric_handoff'];need(hold['actual_stable_physical_source_witness_sha256']==auth['actual_stable_physical_source_witness_sha256']and hold['actual_pair_name_roster_sha256']==auth['actual_pair_name_roster_sha256']and hold['actual_native_scope_only_not_full319']is True and hold['actual_original_native_unique_target_scale_actions']==auth['actual_original_native_unique_target_scale_actions'],'actual independent same-metric native contact scope source differs')
 world=actual_low_world(s,doc['actual_retained_lower_leaf_source'],grade);need(world['actual_physical_oldclock_low_world_pair_count']==135 and world['actual_native_max_same_leaf_handoff_gap_m']<3e-6 and world['actual_native_max_same_leaf_handoff_rotation_rad']<.008 and world['actual_native_max_ground_lower_m']<=.0009 and world['actual_native_min_ground_upper_m']>=-.003,'actual independent whole true physical low leaf world handoff and soil differs')
 stage('v2641_independent_actual_135_whole_metric_world_handoff_and_grade_verified')
 need(sha(src)==a.sha256 and sha(ar)==a.author_sha256 and sha(PLAN)==PINPLAN,'actual original input or authored receipts changed during independent stock')
 q=dict(species=SPEC,scope='Independent actual local partial V2641 lower135 leaf pairs only. No remaining164 old/new20/global retime/optical claim; original all56 raw keys and exact original static IDs retained.',actual_partial_clean_master_sha256=a.sha256,actual_partial_author_receipt_sha256=a.author_sha256,actual_original_native_master_sha256=PH,actual_original_complete_composed_stock_sha256=RH,actual_independent_original_56_body_keys=keys,actual_original_static_source_identity_inventory=inv,actual_independent_original_lower_true_leaf_donor_count=len(results),actual_independent_exact_old_expansion_calendar_scale_witnesses=scale_witnesses,actual_independent_exact_old_expansion_scale_error_max=max_scale_err,actual_independent_original_source_donor_receipts=results,actual_real_partial_metric_pair_readback={k:v for k,v in hold.items()if k!='actual_evidence'},actual_real_partial_native_world_and_ground_readback=world,local_only=True,remote_readback_verified=False,actual_full319_scope_claim=False)
 out.mkdir(mode=0o700);receipt=out/'native-reopen-scope.json';receipt.write_text(json.dumps(q,indent=2)+'\n');print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species=SPEC,scope='partial-original-135-low-leaves',actual_partial_clean_master_sha256=a.sha256,actual_partial_author_receipt_sha256=a.author_sha256,actual_partial_scope_receipt_sha256=sha(receipt)),separators=(',',':')),flush=True)
if __name__=='__main__':main()
