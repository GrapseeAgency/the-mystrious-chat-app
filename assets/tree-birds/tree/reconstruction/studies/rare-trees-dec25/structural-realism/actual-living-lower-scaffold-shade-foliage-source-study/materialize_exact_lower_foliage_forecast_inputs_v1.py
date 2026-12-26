"""Readable old recipe forecast for all forty actual existing lower
leaf actors, to bind later exact native stock source readback. Reuses
the already accepted oriented source plan and pinned original axis
recipe. No heavy native decode, source source-only.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
PIN={'jac':'417f611ba617720c71a8ad58566eae0d0ea5f44953e236e06a81c79dd83e59ec','silk':'65b368251dd1440c4a5a3ade687d1fd1319a77f056280a183d51d157f8e80283'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,sp):
 folder=base/'structural-realism/actual-living-lower-scaffold-shade-foliage-source-study';k=folder/'retained_lower_actual_site_shade_foliage_source_v1.py';v=folder/'oriented_actual_lower_site_shade_foliage_source_v2.py';plan=folder/'actual-source-lower-scaffold-shade-foliage-oriented-v2-attempt1'/(sp+'.json')
 assert sha(k)=='31d34af7b55661e00a31af29432cb727fb7101902cab0c9a754e138f14b8d7da'and sha(v)=='277b8bae8827f4cfb8e699e99db133bb123280b576698071bfd23299f4b66f4f'and sha(plan)==PIN[sp]
 K={'__name__':'source_recipe'};V={'__name__':'source_oriented_recipe'};exec(compile(k.read_bytes(),k.name,'exec'),K);exec(compile(v.read_bytes(),v.name,'exec'),V);p=K['PIN'][sp]
 A=base/p['source_author'];S=base/p['spec'];l=base/'structural-realism/persian-jacaranda-reviewed-v4-v3/living_structural_axes.py';assert sha(A)==p['A']and sha(S)==p['SPEC']and sha(l)==K['KPIN']
 a=json.loads(A.read_text());q=json.loads(S.read_text());m=json.loads(plan.read_text());Z={};exec(compile(l.read_bytes(),l.name,'exec'),Z);axes,donor,origsha,vecsha=V['build_recipe'](base,sp,q);F=np.array(a['physical_pose_frames'],dtype='i4');wmap={x['actor']:x for x in m['actual_source_original_forty_existing_actor_forecast_inputs']};out=[]
 for i,r in enumerate(a['leaf_anchor_witnesses']):
  if r['name']not in wmap:continue
  x=wmap[r['name']];j,v0,v1=K['source_leaf_size'](sp,p['seed'],i,r['first'],F,Z);jj,rot=V['old_rot'](axes,p['seed'],i,r,F);assert j==jj==x['variant']and hd(v1)==x['old_scale_prediction_sha256']and hd(rot)==x['old_rotation_prediction_sha256']
  out.append(dict(actual_existing_leaf_actor=r['name'],actual_existing_owner_axis=r['axis'],actual_existing_source_material_station=r['station'],actual_existing_first_leaf_source_date=r['first'],source_expected_original_juvenile_donor_name='Native twice-divided compound leaf • %02d'%j,source_original_structural_old_scale_key_xyz_forecast=v1.tolist(),source_original_mature_rotation_key_xyz_forecast=rot.tolist(),source_actual_old_scale_forecast_sha256=hd(v1),source_actual_old_rotation_forecast_sha256=hd(rot)))
 assert len(out)==len(wmap)==40
 return dict(scope='Readable exact source recipe forecast for all forty existing original lower leaf actors and two juvenile mesh recipe bounding boxes. Original actual native actor curve values and mesh coordinates must be independently read and match before native author. Source prediction not substituted for actual native stock input. No native decode/launch.',species_slug=sp,source_current_native_master_sha256=p['M'],source_current_native_author_sha256=p['A'],exact_existing_oriented_source_candidate_sha256=sha(plan),exact_original_recipe_native_author_source_sha256=origsha,exact_original_vec_helper_sha256=vecsha,source_original_physical_key_dates=F.tolist(),source_juvenile_donor_recipe_bounds=[dict(variant=r['variant'],lo=r['lo'].tolist(),hi=r['hi'].tolist(),root_radius_bound_m=r['root'],source_actual_recipe_prior_broadened_target_forecast_sha256=r['forecasts'])for r in donor],source_all_actual_existing_lower_leaf_forecast_rows=out,actual_stock_native_curve_readback_pending=True)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PIN
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
