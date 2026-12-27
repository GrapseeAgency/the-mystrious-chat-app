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
 count=0;rows=[];maxres=0.;native_replay_pass=0
 for f in sorted({x['frame']for x in hits}):
  old0=E['sample'](d,old,f).reshape(-1,3).astype('f4');new0=E['sample'](dd,V,f).astype('f4')
  # Numeric sample arrays differ by float32 rounding when native source
  # date archive d is integer and added crown archive dd is float32.
  # Prove exact original stored endpoint identities and identical real
  # piecewise linear analytic geometry, rather than relax a tolerance.
  j=int(np.clip(np.searchsorted(d,f,side='right')-1,0,len(d)-2));k=int(np.clip(np.searchsorted(dd,f,side='right')-1,0,len(dd)-2))
  assert float(d[j])==float(dd[k])and float(d[j+1])==float(dd[k+1])
  o0=old[j].reshape(-1,3)[11:];o1=old[j+1].reshape(-1,3)[11:];n0=V[k,:132];n1=V[k+1,:132]
  assert np.array_equal(o0,n0)and np.array_equal(o1,n1)
  t=(float(f)-float(d[j]))/(float(d[j+1])-float(d[j]));exact=o0.astype('f8')*(1.-t)+o1.astype('f8')*t;exactnew=n0.astype('f8')*(1.-t)+n1.astype('f8')*t
  assert np.array_equal(exact,exactnew);res=float(np.max(np.abs(old0[11:].astype('f8')-new0[:132])));maxres=max(maxres,res)
  hh=[x for x in hits if x['frame']==f]
  for h in hh:
   fan=h['fan'];i=h['actual_transition_triangle'];j=h['actual_other_triangle'];a=N[fan][i];b=N[fan][j];assert np.all(a<132)and np.all(b<132)
   ia=tuple(sorted(a+11));ib=tuple(sorted(b+11));assert ia in maps[fan]and ib in maps[fan]and not set(ia)&set(ib)
   x=exact[a];y=exact[b];assert np.array_equal(x,exactnew[a])and np.array_equal(y,exactnew[b])
   assert bool(K['sat'](x[None],y[None])[0]);d0,_,_=closest(x,y);assert d0<=K['TOL']+1.e-10
   xx=old0[a+11].astype('f8');yy=old0[b+11].astype('f8')
   if bool(K['sat'](xx[None],yy[None])[0])and closest(xx,yy)[0]<=K['TOL']+1.e-10:native_replay_pass+=1
   count+=1
  rows.append(dict(frame=f,actual_old_new_stored_interval_endpoints_byte_exact_and_canonical_linear_geometry_exact=True,actual_float32_sample_representation_max_residual_m=res,actual_original_same_strict_contact_witness_replayed=len(hh)))
 result=dict(scope='Exact prior original latent upper trunk early self contact source diagnosis. New candidate transition numerical source all 1,081 failure witnesses identical prior source old geometry/face triangles and canonical identical linear source narrow contact, old float32 sample roundoff separately reported, not newly introduced by root crown. Old latent defects remain and are disclosed separately.',actual_negative_receipt_sha256=sha(neg),actual_original_same_coordinate_contact_pairs=count,actual_old_original_dtype_sample_strict_contact_replayed=native_replay_pass,actual_float32_sample_representation_max_residual_m=maxres,actual_new_changed_crown_contact_pairs=0,actual_early_dates=len(rows),actual_exact_old_same_contact_diagnosis_pass=count==len(hits),rows=rows)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='rows'}))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
