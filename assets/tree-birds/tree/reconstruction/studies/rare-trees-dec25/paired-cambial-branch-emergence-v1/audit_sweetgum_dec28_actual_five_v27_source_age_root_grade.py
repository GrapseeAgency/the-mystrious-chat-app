"""Five exact V27 original and V6-transported source mother age samples
root material vs the exact authored terrain mesh, both quad diagonals.
Measure actual last root rings and near-surface grade sign changes. Do
not claim native or natural artistic soil/root acceptance from geometry.
"""
import argparse,json
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
BASE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
D=Path(__file__).resolve().parent
TRANSPORT='136adb7b77d83fbfcad125218ef9e537f88640b94090697f307da878a5c62b31'
V27='543789327a3d8931307a96ef13b206953a0173de6939171c2518d17349710bb0'
MEADOW='fe47237b530e2d392b2cbc5fef46cbbbcda4ff8aee50ae0f9d024716dc2c3544'
def land(x,y):return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def grid_grade(pos,g,diag):
 x,y=pos[:,:2].T;i=np.clip(np.searchsorted(g,x,side='right')-1,0,len(g)-2);j=np.clip(np.searchsorted(g,y,side='right')-1,0,len(g)-2);u=(x-g[i])/(g[i+1]-g[i]);v=(y-g[j])/(g[j+1]-g[j]);a=land(g[i],g[j]);b=land(g[i+1],g[j]);c=land(g[i+1],g[j+1]);d=land(g[i],g[j+1])
 if diag==0:return np.where(u>=v,a+(b-a)*u+(c-b)*v,a+(c-d)*u+(d-a)*v)
 return np.where(u+v<=1,a+(b-a)*u+(d-a)*v,c+(d-c)*(1-u)+(b-c)*(1-v))
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','v27','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';tr=D/'Sweetgum-Dec28-Actual-Continuous-V6-Material-Transport-To0460-Source.json';mi=a.v27/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json';me=D/'Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Source-Restore.json'
 need(not a.out.exists()and sha(mf)==BASE and sha(tr)==TRANSPORT and sha(mi)==V27 and sha(me)==MEADOW,'actual exact old source, exact V27 mother and source terrain');j=json.loads(mf.read_bytes());tr=json.loads(tr.read_bytes());mi=json.loads(mi.read_bytes());g=np.asarray(json.loads(me.read_bytes())['true_source_ground_grid_axes_m']);need(len(g)==183 and np.all(np.diff(g)>0),'actual original native terrain mesh axes')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json')
 def rings(i):
  q=md['axes'][i];k=md['offset'][i];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collars(i):
  q=md['axes'][i];return [d[k:k+q['sides']]for k in md['collar_offsets'][i]]
 roots=[q['id']for q in md['axes']if q['order']==-1];need(roots==list(range(1,8)),'actual seven original root identities');reports=[]
 for age in (.236,.290,.345,.404,.460):
  r=next(x for x in tr['actual_source_rows']if x['age']==age);old=next(x for x in mi['actual_regenerated_keys']if x['age']==age);p0=a.v27/old['path'];p1=a.keys/r['actual_candidate_key'];h0=old['exact_v27_sha256'];h1=r['actual_candidate_key_sha256']
  need(sha(p0)==h0 and sha(p1)==h1,'actual exact sampled source keys');V=np.fromfile(p0,'<f4').reshape(-1,3);W=np.fromfile(p1,'<f4').reshape(-1,3)
  rows=[]
  for i in roots:
   rr=rings(i);ids=np.unique(np.r_[rr.ravel(),*collars(i)]);ids=ids[ids>=0];tip=rr[-1];tip=tip[tip>=0];mid=rr[len(rr)//2];mid=mid[mid>=0];checks=[]
   for diag in (0,1):
    old=V[ids,2]-grid_grade(V[ids].astype(float),g,diag);new=W[ids,2]-grid_grade(W[ids].astype(float),g,diag);oldtip=V[tip,2]-grid_grade(V[tip].astype(float),g,diag);newtip=W[tip,2]-grid_grade(W[tip].astype(float),g,diag);r0=np.linalg.norm(V[ids,:2],axis=1);r1=np.linalg.norm(W[ids,:2],axis=1);oldmax=float(r0[old>.002].max())if np.any(old>.002)else 0.;newmax=float(r1[new>.002].max())if np.any(new>.002)else 0.
    oldr=V[rr.reshape(-1),2]-grid_grade(V[rr.reshape(-1)].astype(float),g,diag);newr=W[rr.reshape(-1),2]-grid_grade(W[rr.reshape(-1)].astype(float),g,diag);oldr=oldr.reshape(rr.shape);newr=newr.reshape(rr.shape);oldfloat=(oldr.max(1)>.005)&(oldr.min(1)>.003);newfloat=(newr.max(1)>.005)&(newr.min(1)>.003)
    checks.append({'diag':diag,'actual_original_floating_ring_ids':np.flatnonzero(oldfloat).tolist(),'actual_corrected_floating_ring_ids':np.flatnonzero(newfloat).tolist(),'actual_new_floating_ring_ids':np.flatnonzero(newfloat&~oldfloat).tolist(),'old_tip_max_grade_m':float(oldtip.max()),'new_tip_max_grade_m':float(newtip.max()),'old_exposed_rows_above_2mm':int((old>.002).sum()),'new_exposed_rows_above_2mm':int((new>.002).sum()),'old_exposed_radius_m':oldmax,'new_exposed_radius_m':newmax,'new_tip_exposure_vs_original':bool(np.any((newtip>.000001)&(oldtip<=.000001))),'actual_root_tip_max_position_delta_m':float(np.max(np.abs(W[tip]-V[tip])))})
   rows.append({'actual_root_axis':i,'source_birth':md['axes'][i]['start'],'actual_material_count':len(ids),'actual_checks':checks})
  reports.append({'age':age,'actual_original_geometry_sha256':h0,'actual_corrected_geometry_sha256':h1,'actual_root_rows':rows})
 held=[(r['age'],x['actual_root_axis'],q['diag'])for r in reports for x in r['actual_root_rows']for q in x['actual_checks']if q['new_tip_exposure_vs_original'] or q['actual_new_floating_ring_ids']]
 # Keep original source pre-existing exposures explicit. No inferred plant
 # ecology from a terrain plane. Report actual exterior radial extent.
 out={'schema':'anuxeve.sweetgum.dec28.actual_five_age_root_grade_source','actual_transport_source_sha256':TRANSPORT,'actual_exact_v27_mother_source_sha256':V27,'actual_original_meadow_native_grid_sha256':MEADOW,'actual_original_and_corrected_sample_rows':reports,'actual_new_root_tip_or_floating_ring_holds':held,'scope':'All seven true source root axes and both triangulations of exact old native terrain grid, exact V27 mother geometry .236/.290/.345/.404/.460. No new tip emergence claim if held; existing exposures separate. Grade and radial exposure only, not native raycast/whole soil/optical/artistic acceptance.'}
 with a.out.open('x')as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),held,[(r['age'],max(q['new_tip_max_grade_m']for x in r['actual_root_rows']for q in x['actual_checks']),max(q['new_exposed_radius_m']for x in r['actual_root_rows']for q in x['actual_checks']))for r in reports],flush=True)
if __name__=='__main__':main()
