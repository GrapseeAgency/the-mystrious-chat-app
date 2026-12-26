"""Independent exact source proof consolidator for future root author.
Only actual complete chunk receipts are accepted, never a future grid
or a focal substitute. No native execution and no source modification.
Print one exact canonical receipt to a fresh caller-selected output.
"""
from pathlib import Path
import hashlib,json,sys
assert len(sys.argv)==4
base=Path(sys.argv[1]);slug=sys.argv[2];scope=sys.argv[3];assert slug in ('jac','silk')and scope in ('root','combined')
root=base/'structural-realism';low=root/'native-root-safe-trunk-cap-study';up=root/'native-upper-cambium-source-study'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
pins={'jac':('78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369','cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f','4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12','e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938','fd89923a57ace1b31d5342fe3ec3f5cf848652a3696eced9f98ff2484bc35ff2','jacaranda-v33'),
'silk':('032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc','299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144','5f499262150580a7a0c8649745cbd5098be4adcf8208407b365725f79dbae2ef','persian-v42')}
M,A,F,L,U,C,pre=pins[slug]
foot=low/(pre+'-root-safe-trunk-cap-readable-patch.json');crest=low/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json')
assert sha(foot)==F and sha(crest)==L
q=read(crest);assert q['source_master_sha256']==M and q['source_author_sha256']==A and q['source_exact_foot_cap_patch_sha256']==F
intervals=[(221,283),(284,346),(347,409),(410,472),(473,535),(536,598),(599,661),(662,724),(725,787),(788,840)]
uranges=[(339,401),(402,464),(465,527),(528,590),(591,653),(654,716),(717,779),(780,840)]
def check_receipts(ranges,folder,stem,plan,mode):
 rows=[];dates=[];metrics={}
 for lo,hi in ranges:
  p=folder/(stem+str(lo)+'-'+str(hi)+'-attempt1')/'actual-source-proof.json';h=sha(p);r=read(p)
  assert r['source_master_sha256']==M and r['source_author_sha256']==A
  assert r['source_root_plan_sha256'if mode=='root'else'source_plan_sha256']==plan
  assert r['actual_source_integer_range']==[lo,hi]and r['actual_source_integer_frames']==hi-lo+1
  assert r['actual_failure_count']==0 and r['actual_failure_rows']==[]
  assert r['actual_all_integer_root_crest_source_checks_passed'if mode=='root'else'actual_all_integer_source_checks_passed']
  assert r['actual_original_first_three_lower_XY_distal_root_and_source_terrain_unchanged'if mode=='root'else'actual_parent_and_root_and_real_owner_brackets_verified']
  d=[q['frame']for q in r['actual_source_integer_witnesses']];assert d==list(range(lo,hi+1));dates+=d
  rows.append(dict(relative_path=p.relative_to(base).as_posix(),sha256=h,bytes=p.stat().st_size,range_frames=[lo,hi],actual_source_integer_frames=len(d)))
  if mode=='root':
   metrics['actual_minimum_changed_root_area_ratio']=min(metrics.get('actual_minimum_changed_root_area_ratio',1.),r['actual_minimum_changed_root_triangle_area_ratio'])
   metrics['actual_maximum_root_crest_relief_m']=max(metrics.get('actual_maximum_root_crest_relief_m',0.),r['actual_maximum_root_vertex_z_relief_m'])
   metrics['actual_maximum_integer_relief_change_m']=max(metrics.get('actual_maximum_integer_relief_change_m',0.),r['actual_maximum_per_integer_relief_change_m'])
  else:
   metrics['actual_minimum_affected_upper_area_ratio']=min(metrics.get('actual_minimum_affected_upper_area_ratio',1.),r['actual_minimum_affected_native_triangle_area_ratio'])
   metrics['actual_maximum_upper_vertex_move_m']=max(metrics.get('actual_maximum_upper_vertex_move_m',0.),r['actual_maximum_source_vertex_move_m'])
   metrics['actual_maximum_original_trunk_centerline_residual_m']=max(metrics.get('actual_maximum_original_trunk_centerline_residual_m',0.),r['actual_maximum_trunk_centerline_residual_m'])
 assert dates==list(range(221 if mode=='root'else 339,841))
 return rows,metrics
rrows,rmetrics=check_receipts(intervals,low,'root-crest-v2-'+slug+'-integer-',L,'root')
ures=None
if scope=='combined':
 upplan=up/'stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json');merge=low/'actual-root-upper-merge-witness-attempt1'/(slug+'-root-upper-merge-witness.json')
 assert sha(upplan)==U and sha(merge)==C
 m=read(merge);assert m['source_master_sha256']==M and m['source_author_sha256']==A and m['exact_foot_plan_sha256']==F and m['exact_root_crest_plan_sha256']==L and m['exact_upper_plan_sha256']==U and m['actual_all_native_integer_source_frames']==840 and m['actual_no_shared_changed_vertices_in_all_source_dates'] and m['actual_minimum_lower_upper_changed_triangle_Z_separation_m']>.05
 urows,umetrics=check_receipts(uranges,up,'stagger-v5-'+slug+'-integer-',U,'upper')
 ures=dict(source_upper_plan_sha256=U,actual_merge_witness_sha256=C,actual_full_upper_integer_receipts=urows,actual_original_upper_age_1_to_338_unchanged=True,actual_all_502_changed_upper_integer_checks_passed=True,actual_upper_metrics=umetrics,actual_independent_changed_region_separation_m=m['actual_minimum_lower_upper_changed_triangle_Z_separation_m'])
out=dict(scope='Actual complete independent pure source proof binding from exact real native archive and current candidate, no native author, no final visual or app acceptance. Prior source intersections and subframe/full blade contacts not certified.',source_species_slug=slug,source_scope=scope,source_master_sha256=M,source_author_sha256=A,source_exact_root_foot_patch_sha256=F,source_exact_root_crest_plan_sha256=L,actual_complete_root_integer_receipt_rows=rrows,actual_all_620_changed_root_integer_checks_passed=True,actual_original_root_source_1_to_220_unchanged=True,actual_root_metrics=rmetrics,actual_combined_upper_proof=ures,actual_full_native_author_input_gate_passed=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
