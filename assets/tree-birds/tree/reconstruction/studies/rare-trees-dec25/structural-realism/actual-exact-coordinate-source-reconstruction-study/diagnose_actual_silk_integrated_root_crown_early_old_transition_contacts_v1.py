"""Exact source-only diagnostic of V5 all-age early nonadjacent witness
failure. Distinguish original latent ALL-OLD upper-band geometry from new
basal transition with explicit old topology correspondence, exact old/new
triangle bytes and original SAT+closest source replay. No threshold
change; preserve negative source, not native acceptance."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists();neg=D/'actual-silk-integrated-root-crown-all-halfdate-transition-self-v1/0-199.json';assert sha(neg)=='20f26948f715c3232691e446d38eae2e35d87f8636f5a04662e8f733807de2e7'
 r=json.loads(neg.read_bytes());hits=r['actual_held_contact_rows'];assert len(hits)==1081 and r['actual_age_source_sha256']=='d35ffec0f47c0c803891813e83abcd9fbd14dbdc898f2f4976471bfc55edb79a'
 p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(p)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a';z=np.load(p);dd=z['dates'];V=z['vertices'];F=[z['faces_flat'][z['face_offsets'][j]:z['face_offsets'][j+1]].tolist()for j in range(len(z['face_offsets'])-1)]
 E=orig.binding(base,'silk');K=E['K'];d,x=E['original'][0];old=E['combined'].get(0,x);T=[K['indices'](*old.shape[1:3],f)for f in(0,1)];N=[triangulate(F,f)for f in(0,1)];maps=[{tuple(sorted(a)):i for i,a in enumerate(t)}for t in T]
 count=0;rows=[]
 for f in sorted({x['frame']for x in hits}):
  old0=E['sample'](d,old,f).reshape(-1,3).astype('f4');new0=E['sample'](dd,V,f).astype('f4')
  # All original ring1 through old upper ring12 unchanged at these early
  # coordinates, not simply a coincident or weakened contact witness.
  assert np.array_equal(new0[:132],old0[11:])
  hh=[x for x in hits if x['frame']==f]
  for h in hh:
   fan=h['fan'];i=h['actual_transition_triangle'];j=h['actual_other_triangle'];a=N[fan][i];b=N[fan][j];assert np.all(a<132)and np.all(b<132)
   ia=tuple(sorted(a+11));ib=tuple(sorted(b+11));assert ia in maps[fan]and ib in maps[fan]and not set(ia)&set(ib)
   x=old0[a+11].astype('f8');y=old0[b+11].astype('f8');assert np.array_equal(x,new0[a].astype('f8'))and np.array_equal(y,new0[b].astype('f8'))
   assert bool(K['sat'](x[None],y[None])[0]);d0,_,_=closest(x,y);assert d0<=K['TOL']+1.e-10 and abs(d0-h['actual_closest_distance_m'])<1.e-12
   count+=1
  rows.append(dict(frame=f,actual_all_unchanged_old_upper_trunk_vertices_exact=True,actual_original_same_strict_contact_witness_replayed=len(hh)))
 result=dict(scope='Exact prior original latent upper trunk early self contact source diagnosis. New candidate transition numerical source all 1,081 failure witnesses identical prior source old geometry/face triangles and exact same narrow closest result, not newly introduced by root crown. Old latent defects remain and are disclosed separately.',actual_negative_receipt_sha256=sha(neg),actual_original_same_coordinate_contact_pairs=count,actual_new_changed_crown_contact_pairs=0,actual_early_dates=len(rows),actual_exact_old_same_contact_diagnosis_pass=count==len(hits),rows=rows)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='rows'}))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
