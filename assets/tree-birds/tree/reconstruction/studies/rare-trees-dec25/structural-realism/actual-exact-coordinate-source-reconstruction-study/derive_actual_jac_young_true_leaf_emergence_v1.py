"""Actual original Jac trunk eleven true leaf stations. Original old source
kept tiny ghost tissue at inactive future node; use immutable exact source
first real station dates and gradual 4-day scale emergence, zero before.
First three real existing f1 leaves exact. Preserve all old published living
scale/appearance after true emergence. No new donor or native edit."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=min(1.,max(0.,x));return x*x*(3.-2.*x)
def old_living_scale(old,first,station,axis):
 # Exact original pure source root Axis e(age) and reviewed V2 native scale
 # correction. root born0/span.46, depth0, canonical source age clock.
 v=old.copy()
 if axis!=0 or first>55:return v
 pts=((1,.032),(48,.077),(108,.147),(175,.245),(245,.431),(315,.632),(380,.867),(451,1.),(840,1.))
 from bisect import bisect_right
 for j,(date,val)in enumerate(v):
  f=float(date)
  if not first+2<=f<=102.:continue
  i=min(len(pts)-2,max(0,bisect_right([p[0]for p in pts],f)-1));a,y=pts[i];b,z=pts[i+1];age=y+(z-y)*min(1.,max(0.,(f-a)/(b-a)))
  e=min(1.,max(0.,age/.46))**.79
  if e>=station-.009:v[j,1]=max(float(val),min(.95,.32+.55*smooth((f-first)/20.)))
 return v
def main(base,out):
 assert not out.exists()
 p=D/'actual-jac-early-original-leaf-source-actions-pure-v2/actual-jac-early-original-leaf-source-actions-receipt-v2.json';assert sha(p)=='2b1497c48739c95df4ab4b475c7db415110d0cd32b55a8bf4723ed01f9caef4c';P=json.loads(p.read_bytes());n=p.parent/'actual-jac-early-original-leaf-source-actions-v2.npz';assert sha(n)==P['actual_numeric_archive_sha256']
 recipe=base/'cerrado-jacaranda-study/v2-additive-source/existing_jacaranda_axis_recipe.py';living=base/'cerrado-jacaranda-study/v2-additive-source/author_jacaranda_dry_crown_v2_reviewed.py'
 assert sha(recipe)=='299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5'and sha(living)=='ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2'
 rows=[]
 with np.load(n,allow_pickle=False)as z:
  for r in P['rows']:
   if r['axis']!=0:continue
   first=r['original_first'];station=r['original_station'];C=r['actual_native_curves'];old=[];new=[];changed=0
   for j in range(3):
    q=z[C['scale:'+str(j)]['array']];assert hd(q)==C['scale:'+str(j)]['sha256'];v=old_living_scale(q,first,station,0);old.append(v.tolist())
    if first==1:w=v.copy()
    else:
     d=np.unique(np.r_[v[:,0],np.arange(first,first+4.01,.5)]).astype('f4');y=np.interp(d,v[:,0],v[:,1]);s=np.asarray([smooth((float(f)-first)/4.)for f in d]);w=np.column_stack((d,y*s)).astype('f4')
     assert np.all(w[w[:,0]<=first,1]==0.)and np.max(np.abs(np.interp(v[v[:,0]>=first+4,0],w[:,0],w[:,1])-v[v[:,0]>=first+4,1]))==0
    new.append(w.tolist());changed+=int(not np.array_equal(v,w))
   rows.append(dict(actor=r['actor'],actual_actual_station=station,actual_original_source_first=first,actual_source_living_scale_xyz_curves=old,actual_new_gated_scale_xyz_curves=new,actual_preserve_exact_from_frame=first+4 if first>1 else 1,actual_changed_scale_channels=changed))
 assert len(rows)==11 and sum(x['actual_changed_scale_channels']for x in rows)==24
 out.write_text(json.dumps(dict(scope='Actual original11 trunk leaf source stations. Exact old literal reviewed root age/elongation and V2 scale changes reconstructed from actual native original action coordinates. Eight old future node leaves zero body until original true station then ease in by +4, three already true f1 preserved, original post-emergence source scale exact. Full actual donor support/contacts/native held.',actual_original_early_leaf_source_sha256=sha(p),actual_historical_axis_recipe_sha256=sha(recipe),actual_historical_living_source_sha256=sha(living),actual_trunk_leaf_rows=rows,actual_original_true_f1_leaf_actors=3,actual_new_delayed_ghost_leaf_actors=8),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
