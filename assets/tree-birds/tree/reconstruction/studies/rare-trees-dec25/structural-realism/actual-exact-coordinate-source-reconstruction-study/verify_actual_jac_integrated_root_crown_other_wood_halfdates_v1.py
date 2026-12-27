"""Independent new basal integrated Jacaranda root crown changed geometry versus
all actual old nonroot wood across halfdates. Whole-life conservative exact
bilinear bounds prove 792 disjoint; remaining three real axes exact both
source face fans + closest witness. Actual direct child cambial crossings
only at contiguous centerline exit from parent; indirect contacts held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
from verify_actual_jac_integrated_root_crown_all_halfdate_seating_v1 import triangulate,rays,matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,plan,expected,bounds,bs,out,start,end):
 assert not out.exists()and sha(plan)==expected and sha(bounds)==bs
 p=json.loads(plan.read_bytes());B=json.loads(bounds.read_bytes());assert p['actual_new_topology_all_source_dates_pass']and B['actual_age_source_sha256']==expected and B['actual_proven_entire_life_disjoint_axis_count']==792 and B['actual_possible_axes']==[583,584,585]
 zpath=next(plan.parent.glob('*.npz'));assert sha(zpath)==p['actual_source_numeric_archive_sha256'];z=np.load(zpath);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate(F,f)for f in(0,1)];changed=[a[np.any((a<11)|(a>=132),axis=1)]for a in top]
 E=orig.binding(base,'jac');K=E['K'];owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha'];Q={};O={};T={}
 n=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(E['arr'],allow_pickle=False)as a,np.load(owner,allow_pickle=False)as o,np.load(n,allow_pickle=False)as m:
  for i in B['actual_possible_axes']:
   k=f'axis_{i:04d}';d=a[k+'_dates'];x=m[k+'_rings']if k+'_rings'in m else E['combined'].get(i,a[k+'_rings']);Q[i]=(d,x);O[i]=(o[k+'_dates'],o[k+'_uniform_scale'],o[k+'_location']);T[i]=[K['indices'](*x.shape[1:3],f)for f in(0,1)]
 mats=[matrix(x)for x in ([.013,.018,1.],[-.021,.017,1.],[.031,-.011,1.])]
 def contacts(a,b):
  al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);A=np.flatnonzero(np.all((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL']),axis=1));B=np.flatnonzero(np.all((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL']),axis=1))
  if not len(A)or not len(B):return 0,[]
  ii,jj=np.nonzero(np.all((al[A,None,:]<=bh[B][None,:,:]+K['TOL'])&(bl[B][None,:,:]<=ah[A,None,:]+K['TOL']),axis=2));ix=A[ii];jx=B[jj]
  if not len(ix):return 0,[]
  hit=K['sat'](a[ix],b[jx]);H=[]
  for i,j in zip(ix[hit],jx[hit]):
   d,_,_=closest(a[i],b[j])
   if d<=K['TOL']+1.e-10:H.append([int(i),int(j),float(d)])
  return len(ix),H
 rows=[];held=[]
 for k in range(start,end+1):
  f=1.+.5*k;v=E['sample'](dd,V,f).astype('f8');tests=0;intent=0;fail=[];active=0
  for i,(d,x)in Q.items():
   a=E['sample'](d,x,f);dd0,g,l=O[i];s=float(np.interp(f,dd0,g))
   if f<dd0[1]or s<=1.e-8:continue
   a=a*s+np.array([np.interp(f,dd0,l[:,j])for j in range(3)]);ct=a.mean(1);a=a.reshape(-1,3);active+=1;exit_=None;inside=None;ag=None
   for fan in(0,1):
    n,h=contacts(v[changed[fan]],a[T[i][fan]]);tests+=n
    if not h:continue
    if i in (583,585)and exit_ is None:
     r=[rays(v,t,ct,m)for t in top for m in mats];ag=np.all(np.stack(r)==r[0][None])
     inside=r[0];outside=np.flatnonzero(~inside);exit_=int(outside[0])if len(outside)else 13
    for ai,bi,dist in h:
     rings=T[i][fan][bi]//11;lo=int(rings.min());hi=int(rings.max())
     allowed=False
     if i in (583,585) and ag and bool(inside[0])and exit_<13 and not np.any(inside[exit_:]):
      allowed=lo>=max(0,exit_-2) and hi<=min(12,exit_+1)
     if allowed:intent+=1
     else:fail.append(dict(axis=i,fan=fan,changed_parent_face_triangle=int(ai),actual_child_triangle=int(bi),actual_child_ring_interval=[lo,hi],actual_source_parent_centerline_exit=exit_,actual_centerline_inside=inside.tolist()if inside is not None else None,actual_all_ray_fan_agree=bool(ag)if ag is not None else None,actual_distance_m=dist))
  rows.append(dict(frame=f,actual_active_possible_axes=active,actual_narrow_triangle_pairs=tests,actual_actual_direct_child_cambial_contact_pairs=intent,actual_held_source_contacts=fail));held.extend(dict(frame=f,**x)for x in fail)
 r=dict(scope='Actual connected Jacaranda root crown changed-region vs all old nonroot woods, 792 conservative disjoint and remaining three actual exact source both polygon fans. Strict direct child cambial contact only actual contiguous parent exit bracket. Indirect/unrelated held. Native/optical held.',actual_age_source_sha256=expected,actual_global_wood_bound_sha256=bs,actual_halfdate_index_range=[start,end],actual_halfdates=len(rows),actual_narrow_triangle_pairs=sum(x['actual_narrow_triangle_pairs']for x in rows),actual_intentional_actual_direct_child_cambial_contact_pairs=sum(x['actual_actual_direct_child_cambial_contact_pairs']for x in rows),actual_all_selected_halfdate_contacts_pass=not held,actual_held_contact_count=len(held),actual_held_contact_rows=held,rows=rows)
 out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k not in ('rows','actual_held_contact_rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve(),sys.argv[5],Path(sys.argv[6]).resolve(),int(sys.argv[7]),int(sys.argv[8]))
