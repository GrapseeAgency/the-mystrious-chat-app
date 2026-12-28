"""Five actual source age samples (two directly evaluated, not interpolated)
root material vs the exact authored terrain mesh, both quad diagonals.
Measure actual last root rings and near-surface grade sign changes. Do
not claim native or natural artistic soil/root acceptance from geometry.
"""
import argparse,json
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
D=Path(__file__).resolve().parent
TRANSPORT='a574b1cc42ba7009e581083eb62273d433969e933e7fe284d942ed39416c6385'
MID='4f4ad6e500484656005eb6d1469e23811809d998aad60114fa848430e92aa454'
MEADOW='f21a3d1718446e7d577ee363ffa5a800ae0f069d5e64843393398df9b86ed497'
def land(x,y):return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def grid_grade(pos,g,diag):
 x,y=pos[:,:2].T;i=np.clip(np.searchsorted(g,x,side='right')-1,0,len(g)-2);j=np.clip(np.searchsorted(g,y,side='right')-1,0,len(g)-2);u=(x-g[i])/(g[i+1]-g[i]);v=(y-g[j])/(g[j+1]-g[j]);a=land(g[i],g[j]);b=land(g[i+1],g[j]);c=land(g[i+1],g[j+1]);d=land(g[i],g[j+1])
 if diag==0:return np.where(u>=v,a+(b-a)*u+(c-b)*v,a+(c-d)*u+(d-a)*v)
 return np.where(u+v<=1,a+(b-a)*u+(d-a)*v,c+(d-c)*(1-u)+(b-c)*(1-v))
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','mid','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';tr=D/'Ginkgo-Dec28-Actual-0236-0290-0345-Continuous-Material-Transport-Source.json';mi=a.mid/'receipt.json';me=D/'Ginkgo-Dec28-Actual-Young236-Original-Near-Meadow-Source.json'
 need(not a.out.exists()and sha(mf)==BASE and sha(tr)==TRANSPORT and sha(mi)==MID and sha(me)==MEADOW,'actual exact old source, direct midpoint and native terrain source');j=json.loads(mf.read_bytes());tr=json.loads(tr.read_bytes());mi=json.loads(mi.read_bytes());g=np.asarray(json.loads(me.read_bytes())['true_source_ground_grid_axes_m']);need(len(g)==183 and np.all(np.diff(g)>0),'actual original native terrain mesh axes')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json')
 def rings(i):
  q=md['axes'][i];k=md['offset'][i];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collars(i):
  q=md['axes'][i];return [d[k:k+q['sides']]for k in md['collar_offsets'][i]]
 roots=[q['id']for q in md['axes']if q['order']==-1];need(roots==list(range(1,8)),'actual seven original root identities');reports=[]
 for age in (.236,.263,.290,.3175,.345):
  if age in (.263,.3175):
   r=next(x for x in mi['actual_midpoint_rows']if x['age']==age);p0=a.mid/r['actual_original_key'];p1=a.mid/r['actual_corrected_key'];h0=r['actual_original_key_sha256'];h1=r['actual_corrected_key_sha256']
  else:
   r=next(x for x in tr['actual_source_rows']if x['age']==age);p0=a.cache/('Wood-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le');p1=a.keys/r['actual_candidate_key'];h0=r['actual_original_key_sha256'];h1=r['actual_candidate_key_sha256']
  need(sha(p0)==h0 and sha(p1)==h1,'actual exact sampled source keys');V=np.fromfile(p0,'<f4').reshape(-1,3);W=np.fromfile(p1,'<f4').reshape(-1,3)
  rows=[]
  for i in roots:
   rr=rings(i);ids=np.unique(np.r_[rr.ravel(),*collars(i)]);ids=ids[ids>=0];tip=rr[-1];tip=tip[tip>=0];mid=rr[len(rr)//2];mid=mid[mid>=0];checks=[]
   for diag in (0,1):
    old=V[ids,2]-grid_grade(V[ids].astype(float),g,diag);new=W[ids,2]-grid_grade(W[ids].astype(float),g,diag);oldtip=V[tip,2]-grid_grade(V[tip].astype(float),g,diag);newtip=W[tip,2]-grid_grade(W[tip].astype(float),g,diag);r0=np.linalg.norm(V[ids,:2],axis=1);r1=np.linalg.norm(W[ids,:2],axis=1);oldmax=float(r0[old>.002].max())if np.any(old>.002)else 0.;newmax=float(r1[new>.002].max())if np.any(new>.002)else 0.
    checks.append({'diag':diag,'old_tip_max_grade_m':float(oldtip.max()),'new_tip_max_grade_m':float(newtip.max()),'old_exposed_rows_above_2mm':int((old>.002).sum()),'new_exposed_rows_above_2mm':int((new>.002).sum()),'old_exposed_radius_m':oldmax,'new_exposed_radius_m':newmax,'new_tip_exposure_vs_original':bool(np.any((newtip>.000001)&(oldtip<=.000001))),'actual_root_tip_max_position_delta_m':float(np.max(np.abs(W[tip]-V[tip])))})
   rows.append({'actual_root_axis':i,'source_birth':md['axes'][i]['start'],'actual_material_count':len(ids),'actual_checks':checks})
  reports.append({'age':age,'actual_original_geometry_sha256':h0,'actual_corrected_geometry_sha256':h1,'actual_root_rows':rows})
 held=[(r['age'],x['actual_root_axis'],q['diag'])for r in reports for x in r['actual_root_rows']for q in x['actual_checks']if q['new_tip_exposure_vs_original']]
 # Keep original source pre-existing exposures explicit. No inferred plant
 # ecology from a terrain plane. Report actual exterior radial extent.
 out={'schema':'anuxeve.ginkgo.dec28.actual_five_age_root_grade_source','actual_transport_source_sha256':TRANSPORT,'actual_direct_midpoint_source_sha256':MID,'actual_original_meadow_native_grid_sha256':MEADOW,'actual_original_and_corrected_sample_rows':reports,'actual_new_root_tip_exposure_holds':held,'scope':'All seven true source root axes and both triangulations of exact old native terrain grid, direct .263/.3175 and exact mother geometry .236/.290/.345. No new tip emergence claim if held; existing exposures separate. Grade and radial exposure only, not native raycast/whole soil/optical/artistic acceptance.'}
 with a.out.open('x')as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),held,[(r['age'],max(q['new_tip_max_grade_m']for x in r['actual_root_rows']for q in x['actual_checks']),max(q['new_exposed_radius_m']for x in r['actual_root_rows']for q in x['actual_checks']))for r in reports],flush=True)
if __name__=='__main__':main()
