"""Actual mature corrected source root material grade audit over ten exact adult mother positions. All original seven roots and both original source terrain cell triangulations, no native or full whole-wood crossing claim."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from derive_actual_mature_wood_tissue_material import grade,sha,need,pin
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4'
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('ginkgo','sweetgum'));p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh mature root grade only');sp=a.species;W=a.workspace
 if sp=='ginkgo':g=W/'ginkgo-dec28-v3-cache-cold';base='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a';tr=pin(G/'Ginkgo-Dec28-Actual-Mature-Source-Transport-Candidate.json','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907');me=pin(G/'Ginkgo-Dec28-Actual-0345-Original-Yard-Meadow-Source.json','a4dca2b01eac9bfc2b9e27bedd1afd54c7fab620433755a23cb8de39ef4a6944');prev=pin(G/'Ginkgo-Dec28-Actual-0404-0460-Source-Root-Grade.json','d9c8d1843630ff9b7cad5b64a60562b629a5a579980561058c2ae6fe9d9db16f');need(not prev['actual_new_root_grade_holds'],'actual earlier root-only qualification');v27=None
 else:g=W/'sweetgum-dec28-cold-source'/'geometry';base='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb';tr=pin(D/'Sweetgum-Dec28-Actual-Mature-Source-Transport-Candidate.json','b3a89ff3dfb5cd7bbc3f0efcd5f18b253f9b66c9621a94bd875bf21550bcd88c');me=pin(D/'Sweetgum-Dec28-Actual-0345-Original-Yard-Meadow-Source.json','3ba087167c6e780b15f69d666c5cb3fa0022a7e579f2007a1e2e3a27a34a56e5');prev=pin(D/'Sweetgum-Dec28-Actual-Five-V27-Age-Root-Grade-Source.json','c2b58381a471dd818c35c30473407408a7ae856a009b4922b3a66e5e5aa4c025');need(not prev['actual_new_root_tip_or_floating_ring_holds'],'actual earlier root-only qualification');v27=W/'sweetgum-dec28-v27-exact-mother-keys';vr=pin(v27/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json','543789327a3d8931307a96ef13b206953a0173de6939171c2518d17349710bb0')
 j=pin(g/'Reconstructed-Cambial-Source-Cache.json',base);keys=W/f'{sp}-dec28-mature-material-candidate';grid=np.asarray(me['true_source_ground_grid_axes_m']);need(len(grid)==183 and not tr['actual_growth_structure_holds'],'actual adult source structure and original terrain grid')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original source member');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 md=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');roots=[q for q in md['axes']if q['order']==-1];need([q['id']for q in roots]==list(range(1,8)),'actual seven original root identities');rows=[];held=[]
 for row in tr['actual_older_mother_rows']:
  age=row['age']
  if age<=.46:continue
  name=f'{sp.title()}-Dec28-Actual-Adult-Source-Transport-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));p=keys/name;need(sha(p)==row['actual_corrected_candidate_key_sha256'],'actual exact adult candidate');V=np.fromfile(p,'<f4').reshape(-1,3)
  if v27:
   r=next(q for q in vr['actual_regenerated_keys']if q['age']==age);p0=v27/r['path'];need(sha(p0)==r['exact_v27_sha256'],'actual exact original V27 mother');O=np.fromfile(p0,'<f4').reshape(-1,3)
  else:O=read('Wood-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le','<f4').reshape(-1,3)
  rr=[]
  for q in roots:
   i=q['id'];k=md['offset'][i];ring=d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(ring>=0),'actual complete root rings');ix=np.unique(np.r_[ring.ravel(),*[d[k:k+q['sides']]for k in md['collar_offsets'][i]]]);ix=ix[ix>=0];checks=[]
   for diag in (0,1):
    def metrics(X):
     R=X[ring];z=R[:,:,2]-grade(R.reshape(-1,3).astype(float),grid,diag).reshape(ring.shape);y=X[ix,2]-grade(X[ix].astype(float),grid,diag);r0=np.linalg.norm(X[ix,:2],axis=1);floating=np.flatnonzero((z.max(1)>.005)&(z.min(1)>.003));return z, y,r0,floating
    old,oh,orr,of=metrics(O);now,nh,nrr,nf=metrics(V);added=np.setdiff1d(nf,of);tip=float(now[-1].max());q0={'diag':diag,'actual_old_floating_rings':of.tolist(),'actual_new_floating_rings':nf.tolist(),'actual_added_floating_rings':added.tolist(),'actual_original_tip_max_grade_m':float(old[-1].max()),'actual_corrected_tip_max_grade_m':tip,'actual_new_tip_exposed':bool(np.any((now[-1]>1e-6)&(old[-1]<=1e-6))),'actual_new_exposed_radius_m':float(nrr[nh>.002].max())if np.any(nh>.002)else 0.,'actual_old_exposed_radius_m':float(orr[oh>.002].max())if np.any(oh>.002)else 0.};checks.append(q0)
    if len(added)or tip>=0 or q0['actual_new_tip_exposed']:held.append({'age':age,'root':i,'diag':diag,'actual_hold':q0})
   rr.append({'actual_root_id':i,'actual_source_root_points':len(ix),'actual_root_tip_xy_delta_m':float(np.max(np.abs(V[ring[-1],:2]-O[ring[-1],:2]))),'actual_root_checks':checks})
  rows.append({'age':age,'actual_geometry_key_sha256':sha(p),'actual_root_rows':rr})
 out={'schema':'anuxeve.rare_trees.dec28.actual_adult_root_grade_source','species':sp,'actual_source_mother_age_rows':rows,'actual_new_root_grade_holds':held,'scope':'Actual original and distinct mature corrected source root geometry only, all seven actual original root shafts and collar vertices, both original terrain cell diagonals. Existing full mature tree/optics/whole contact holds remain. No native or continuous physical claim.'};a.out.open('x').write(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held),[(r['age'],max(x['actual_corrected_tip_max_grade_m']for q in r['actual_root_rows']for x in q['actual_root_checks']))for r in rows],flush=True)
if __name__=='__main__':main()
