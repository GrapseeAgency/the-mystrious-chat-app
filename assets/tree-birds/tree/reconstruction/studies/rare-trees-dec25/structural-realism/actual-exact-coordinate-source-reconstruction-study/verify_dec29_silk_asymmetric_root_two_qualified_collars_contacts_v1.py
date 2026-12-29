"""Actual combined asymmetric root V3 and both source-proven lower
living collars, exact fixed triangulated geometry strict changed
root contacts against entire combined source and all external axes."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire
from verify_dec29_silk_mature_measured_root_shoulder_contacts_v3 import nonincident_unique
def main(out):
 H=D/'dec29-silk-asymmetric-root-two-qualified-collars-v1';p=need(H/'silk-asymmetric-root-two-qualified-collars.npz','c330250d7b414dfe1fc6d16d5deab538112c42a7e65fd2a26cc6e92a4e5c9a87');pr=need(H/'silk-asymmetric-root-two-qualified-collars-receipt.json','4c6195a36394916cba15e253734eb9407fa37ce9daa1ca7f3a2a7e0dbb21cf2d')
 C=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 assert json.loads(pr.read_bytes())['actual_source_closed_composition'];Z=np.load(p,allow_pickle=False);W=np.load(C,allow_pickle=False);V=Z['vertices'].astype('f8');F=Z['triangles'];ix=Z['actual_changed_root_triangle_indices'];tri=V[F];A=tri[ix];K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);n,non=nonincident_unique(tri,F,ix,K);lo=A.min((0,1));hi=A.max((0,1));old=W['actual_wood_ring_world'][0];o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];rows=[]
 for fan in(0,1):
  blocked=0;other=[]
  for ax in range(7,len(sh)):
   if ax in (451,459):continue
   v=old[o[ax]:o[ax+1]].astype('f8')
   if not np.all((v.max(0)>=lo-K['TOL'])&(v.min(0)<=hi+K['TOL'])):blocked+=1;continue
   nn,hh=pairs(A,v[wire(*sh[ax],fan)],K);other.append(dict(axis=ax,actual_broad_pairs=nn,actual_strict_contacts=len(hh),actual_first_pairs=hh[:24].tolist()))
  rows.append(dict(fan=fan,actual_other_original_axes_culled=blocked,actual_other_source_rows=other))
 assert not out.exists();out.mkdir();r=out/'silk-asymmetric-root-two-qualified-collars-contact-receipt.json';r.write_text(json.dumps(dict(scope='Actual exact source composition changed asymmetric basal geometry vs entire fixed joined triangulated structure and all untouched original axes both fans. Previous independently qualified collar geometry exact, original source preserved. Global other branch/leaf, continuous/optic held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(p,pr,C,CK)},actual_changed_basal_triangles=len(ix),actual_nonincident_unique_self_pairs=n,actual_nonincident_strict_self_contacts=len(non),actual_first_self_pairs=non[:40].tolist(),actual_external_axis_rows=rows,actual_combined_local_contacts_pass=len(non)==0 and all(all(x['actual_strict_contacts']==0 for x in rr['actual_other_source_rows'])for rr in rows)),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
