"""Actual seven roots descend gradually back into original soil instead of
visible spoke-like surface roots. Root/collar socket, distal material, all
nonroot source bytes untouched; candidate only at V7 .345/.404.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(P))
from screen_sweetgum_dec28_actual_age0236_taper_and_root_grade import pairs
from audit_ginkgo_dec28_actual_five_source_age_root_grade import grid_grade
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh V7 source root candidate directory')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');v7=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d');yard=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Original-Yard-Meadow-Source.json','57abc6808e45c42e5ec4e84b8d027cf5d4387fe25e57e4cf3cf81777a625af50');grid=np.asarray(yard['true_source_ground_grid_axes_m'])
 def read(n,t=None):q=g/n;need(sha(q)==j['members'][n]['sha256'],'actual topology source');return np.fromfile(q,t)if t else json.loads(q.read_bytes())
 m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));rootrows=[];local=np.zeros(d.max()+1,bool);root=np.zeros(len(local),bool)
 for q in m['axes'][:8]:
  i=q['id'];N=q['rings']if i else 13;R=d[m['offset'][i]:m['offset'][i]+N*q['sides']].reshape(N,q['sides']);local[R[R>=0]]=True
  if i:
   need(np.all(R>=0),'actual original root structure');root[R]=True;rootrows.append((q,R))
   for col in m['collar_offsets'][i]:ix=d[col:col+q['sides']];local[ix[ix>=0]]=True
 lf=np.unique(fi[local[f]]);lf=np.asarray([i for i in lf if np.all(local[f[o[i]:o[i+1]]])],np.int32)
 a.out.mkdir();reports=[]
 for age in (.516,):
  rr=pin(D/'Ginkgo-Dec29-Actual-0516-V7-Full-Material-Orientation-Source.json','884f43dcf2e3af0052342cf644193e4edb97b171c61459ef37c3783451007340');need(not rr['actual_held'],'actual V7 all original full changed face orientation both diagonals passed');key=W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p516.f32le';need(sha(key)==rr['actual_current_candidate_source_sha256'],'actual exact next living leader source')
  V=np.fromfile(key,'<f4').reshape(-1,3);B=V.copy();roots=[]
  for q,R in rootrows:
   P0=V[R].astype(float);C=P0.mean(1);s0=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];rad=float(np.median(np.linalg.norm(P0[0]-C[0],axis=1)))
   grade0=grid_grade(P0.reshape(-1,3),grid,0).reshape(R.shape);grade1=grid_grade(P0.reshape(-1,3),grid,1).reshape(R.shape);old=np.maximum(P0[:,:,2]-grade0,P0[:,:,2]-grade1);crest=old.max(1)
   # Actual root radius and actual current height define a smooth
   # downward material centreline recession. Original entire rings are
   # translated, never squeezed into visible flat or pointed fins.
   target=crest[0]*np.exp(-.5*(s0/(.72*rad))**2)-.09*rad*smooth((s0/rad-1.35)/1.5)
   # For original already buried rings no mutation. Preserve root ring0,
   # proximal socket and all distal ring geometry.
   delta=np.where(crest>0,np.maximum(0.,crest-target),0.);delta[0]=0.;delta[-1]=0.;need(np.all(delta>=0),'no artificial root lifting')
   B[R,2]=(P0[:,:,2]-delta[:,None]).astype('<f4')
   need(np.array_equal(B[R[0]],V[R[0]])and np.array_equal(B[R[crest<=0]],V[R[crest<=0]])and np.array_equal(B[R[-1]],V[R[-1]]),'socket and all prior buried and distal rows exact')
   rev=[]
   for diag in (0,1):
    oldh=P0[:,:,2]-grid_grade(P0.reshape(-1,3),grid,diag).reshape(R.shape);new=B[R].astype(float);newh=new[:,:,2]-grid_grade(new.reshape(-1,3),grid,diag).reshape(R.shape)
    need(np.all(newh<=oldh+1e-9),'never elevate prior source soil relation')
    oldfloat=np.flatnonzero(oldh.min(1)>1e-7);newfloat=np.flatnonzero(newh.min(1)>1e-7)
    rev.append({'diag':diag,'actual_prior_floating_rings':oldfloat.tolist(),'actual_new_floating_rings':newfloat.tolist(),'actual_new_tip_max_grade_m':float(newh[-1].max()),'actual_prior_exposed_ring_count':int(np.count_nonzero(oldh.max(1)>0)),'actual_new_exposed_ring_count':int(np.count_nonzero(newh.max(1)>0)),'actual_prior_exposed_centerline_reach_m':float(max(s0[oldh.max(1)>0],default=0)),'actual_new_exposed_centerline_reach_m':float(max(s0[newh.max(1)>0],default=0))})
   roots.append({'source_root_id':q['id'],'actual_proximal_median_radius_m':rad,'actual_root_ring_recession_m':delta.tolist(),'actual_root_grade_checks':rev})
  changed=np.any(B!=V,axis=1);need(np.all(root[changed])and np.array_equal(B[~root],V[~root]),'source nonroot, exact welded collar and trunk intact')
  af=np.unique(fi[changed[f]]);need(set(af)<=set(lf),'all changed source root faces in local scope');checks=[]
  for diag in (0,1):
   tri=[];role=[];ids=[]
   for i in lf:
    vv=f[o[i]:o[i+1]]
    if diag and len(vv)==4:vv=np.roll(vv,-1)
    for k in range(1,len(vv)-1):tri.append(vv[[0,k,k+1]]);role.append(2 if i in af else 1);ids.append(i)
   T=np.asarray(tri);R=np.asarray(role);F=np.asarray(ids);old=pairs(V,T,R,F);new=pairs(B,T,R,F)
   checks.append({'diag':diag,'actual_local_triangle_count':len(T),'actual_old_strict_face_pairs':len(old),'actual_new_strict_face_pairs':len(new),'actual_added_pair_ids':sorted(new-old),'actual_removed_pair_ids':sorted(old-new)})
  out=a.out/f'Ginkgo-Dec29-Actual-V7-Root-Flare-Recession-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));B.tofile(out)
  reports.append({'actual_age':age,'actual_previous_geometry_sha256':sha(key),'actual_new_geometry_sha256':sha(out),'actual_changed_root_vertices':int(changed.sum()),'actual_root_rows':roots,'actual_local_contact_checks':checks})
 r={'schema':'anuxeve.ginkgo.dec29.actual_v7_0516_root_flare_recession','actual_later_full_orientation_source_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-V7-Full-Material-Orientation-Source.json'),'actual_v7_source_sha256':sha(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json'),'actual_root_stage_rows':reports,'actual_held_source_stages':[q['actual_age']for q in reports if any(x['actual_added_pair_ids']for x in q['actual_local_contact_checks'])or any(x['actual_new_tip_max_grade_m']>=0 or set(x['actual_new_floating_rings'])-set(x['actual_prior_floating_rings'])for y in q['actual_root_rows']for x in y['actual_root_grade_checks'])],'scope':'Distinct .516 on exact actual later full V7 orientation-qualified source; more compact visible material recession beyond proximal flare. Each original root retains true socket/collars, exact distal and already-buried sections, original radius/cross-section, unchanged bole and crown. Actual contact/grade scoped, no native, continuous or whole-wood claim.'};(a.out/'manifest.json').open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),r['actual_held_source_stages'],flush=True)
if __name__=='__main__':main()
