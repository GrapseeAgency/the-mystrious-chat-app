"""Measure actual first physical lateral emergence at source owner f31--70.
Only use exact corrected coordinate/owner archives; no new source clock or
anatomical branch geometry. Jac physical growth field not recovered, so
Jac is explicitly pre-affine source, not actual world physical scale.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,sample,unit,hits
from derive_dec28_silk_actual_070_cambial_fan_reseat_v1 import K
def main(out):
 assert not out.exists();results={}
 data={
 'silk':(451,'0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe','persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a','8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'),
 'jac':(583,'539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3','cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json',str((D/'dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz').relative_to(R)),'1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849','92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b')}
 g=need(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2');G=json.loads(g.read_bytes());clock=np.asarray(G['actual_positive_monotone_growth_clock'],dtype='f4');assert hd(clock)==G['actual_growth_clock_sha256'];plane=G['actual_fixed_initial_original_ground_plane_m']
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);tf=[Q['indices'](13,11,k)for k in(0,1)]
 for sp,(i,hh,ap,p,ph,oh)in data.items():
  auth=need(R/ap,hh);raw=need(R/p,ph);owner=need(D/f'dec28-system-owner-curve-source-{sp}-v1/owner-curve-archive-reconstruction-candidate.npz',oh);A=json.loads(auth.read_bytes());W=A['stable_axis_history'];row=W[i];assert row['id']==i and row['parent']==0 and row['parent_station']==.09 and row['born']==31
  rootleaves=[x for x in A['leaf_anchor_witnesses']if x['axis']==0];assert len(rootleaves)==11;near=sorted(rootleaves,key=lambda x:abs(x['station']-.09))[:2]
  Z=np.load(raw,allow_pickle=False);O=np.load(owner,allow_pickle=False);d=Z['axis_0000_dates'];v=Z['axis_0000_rings'];cd=Z[f'axis_{i:04d}_dates'];cv=Z[f'axis_{i:04d}_rings'];od=O[f'axis_{i:04d}_dates'];sc=O[f'axis_{i:04d}_uniform_scale'];loc=O[f'axis_{i:04d}_location'];assert list(od[:2])==[1,31]and sc[1]==0 and sc[2]>0
  rows=[]
  for f in(30.,31.,31.5,32.,33.,34.,36.,40.,43.5,48.,56.,70.):
   a=sample(d,v,f);c=sample(cd,cv,f);q=float(sample(od,sc,f));w=sample(od,loc,f);x=q*c+w
   b=sample(d,v,f);prex=x.copy();preb=b.copy()
   field=float(np.interp(f,clock[:,0],clock[:,1]))if sp=='silk'else None
   if field is not None:
    for t in (b,x):t[...,2]=plane+np.minimum(t[...,2]-plane,0.)+field*np.maximum(t[...,2]-plane,0.)
   c0=b.mean(1);cx=x.mean(1);u=.09*12;idx=int(u);u-=idx;center=(1-u)*c0[idx]+u*c0[idx+1];tg=unit(c0[idx+1]-c0[idx]);dr=cx[0]-center
   if q>0:
    direction=unit(cx[1]-cx[0]);radial=direction-tg*(direction@tg);radial=unit(radial);ra=float(np.linalg.norm(x[0]-cx[0],axis=1).mean());rr=float(np.linalg.norm(b[idx]-c0[idx],axis=1).mean())
    # Direct physical radial seat exit from actual material station and
    # branch's proximal tangent. Independent both original face fan choices.
    exits=[hits(b.reshape(-1,3)[t],center,radial)for t in tf];seat=[]
    for fan,t in enumerate(tf):
     h=hits(b.reshape(-1,3)[t],cx[0],radial);n=hits(b.reshape(-1,3)[t],cx[0],-radial)
     seat.append(dict(fan=fan,actual_material_socket_exits_m=exits[fan].tolist(),actual_base_ray_outward_crossings=len(h),actual_base_ray_inward_crossings=len(n),actual_inside_base=bool(len(h)%2 and len(n)%2)))
    extent=float(np.linalg.norm(cx-cx[0],axis=1).max());off=float(np.linalg.norm(dr));radii=np.linalg.norm(x-cx[:,None],axis=2).mean(1)
    rows.append(dict(frame=f,actual_owner_scale=q,actual_height_field_scale=field,actual_source_root0_material_station_center_m=center.tolist(),actual_branch_base_center_m=cx[0].tolist(),actual_branch_base_offset_to_exact_station_m=off,actual_first_branch_extent_m=extent,actual_first_branch_base_radius_m=ra,actual_parent_radius_at_lower_material_ring_m=rr,actual_child_to_parent_base_ratio=ra/rr,actual_extent_to_branch_radius=extent/ra,actual_source_branch_radii_m=radii.tolist(),actual_source_original_azimuth_rad=float(np.arctan2(direction[1],direction[0])),actual_both_material_fan_base_witnesses=seat,actual_owner_translated_original_pre_affine_sha256=hd(prex.astype('f4'))))
   else:rows.append(dict(frame=f,actual_owner_scale=q,actual_zero_visible_branch=True,actual_height_field_scale=field,actual_branch_base_offset_to_exact_station_m=float(np.linalg.norm(dr))))
  results[sp]=dict(source_hashes={str(auth.relative_to(R)):hh,str(raw.relative_to(R)):ph,str(owner.relative_to(R)):oh},scope='Exact physical young affine source' if sp=='silk'else 'Exact corrected and owner pre-affine numeric source only; Jac original whole growth field absent; no claimed physical world scale',actual_first_original_lateral_axis=row,actual_original_neighbor_leaf_stations=near,actual_actual_owner_first_nonzero_frame=int(od[np.flatnonzero(sc>0)[0]]),actual_root0_and_child_branch_source_dates=rows)
 result=dict(scope='Actual first-lateral existing source onset. Original owner scale zero at declared f31, source first nonzero f32. Parent material .09 sits very near original leaf .094/.07; independent authentic juvenile axillary attachment must be checked with actual leaves and parent/child topology, not merely existing root proof. No retiming, new branch or local source correction yet. Geometry archive is original pre-affine stored shape plus exact owner scale/translation. Late Jac physical field missing, no fabricated replacement.',actual_jac_missing_growth_field_sha256='6aba40d0dd13e80b022234079f15525b11789d963681f6daecaac4c4301e7ef5',actual_silk_growth_field_sha256=sha(g),actual_species_rows=results)
 out.write_text(json.dumps(result,indent=2)+'\n');print(sha(out));print([(s,[(r['frame'],r.get('actual_first_branch_extent_m'),r.get('actual_first_branch_base_radius_m'),[x['actual_inside_base']for x in r.get('actual_both_material_fan_base_witnesses',[])])for r in v['actual_root0_and_child_branch_source_dates']])for s,v in results.items()])
if __name__=='__main__':main(Path(sys.argv[1]))
