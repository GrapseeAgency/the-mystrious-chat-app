"""Exact topology-preserving progressive Albizia filament-extension candidate.
This is a local optical illustration, not measured bud/anther development.
All source stalk, calyx, and first filament ring vertices remain identical.
Only existing filament tube centerlines shorten in the early local target.
Separate staggered relative keys affect disjoint actual floret cohorts."""
import math, hashlib
import numpy as np
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def smooth(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def plan(v,variant,mat,loops,po):
 v=np.asarray(v,dtype='<f4');src=v.astype('f8')
 assert v.ndim==2 and v.shape[1]==3 and np.isfinite(v).all()
 assert variant in range(6)
 offset=0;face=0;florets=[]
 def tube(n,sides,materials):
  nonlocal offset,face
  j0=offset;n0=n*sides;f0=(n-1)*sides+2
  xyz=src[j0:j0+n0].reshape(n,sides,3)
  assert len(xyz)==n
  exp=[]
  for i in range(n-1):
   for j in range(sides):
    k=(j+1)%sides
    exp.append((j0+i*sides+j,j0+i*sides+k,j0+(i+1)*sides+k,j0+(i+1)*sides+j))
  exp.extend([tuple(j0+k for k in reversed(range(sides))),tuple(j0+(n-1)*sides+k for k in range(sides))])
  assert [tuple(loops[po[q]:po[q+1]])for q in range(face,face+f0)]==exp
  assert list(mat[face:face+f0])==[k for k in materials for _ in range(sides)]+[materials[0],materials[-1]]
  offset+=n0;face+=f0
  return j0,xyz
 _,ped=tube(3,6,[4,4]);head=ped[-1].mean(axis=0)
 for i in range(13+variant%3):
  _,sp=tube(4,7,[4,4,4]);_,cal=tube(3,6,[4,4])
  ctr=cal.mean(axis=1);axis=ctr[-1]-ctr[0];axis/=np.linalg.norm(axis)
  r=float(np.linalg.norm((ctr[0]-head)[:2]));filaments=[]
  for k in range(17+(i+variant)%9):
   j,xyz=tube(5,4,[0,0,1,2 if (i+k)%8 else 3])
   c=xyz.mean(axis=1);d=c-c[0];along=np.einsum('ij,j->i',d,axis)[:,None]*axis[None,:]
   shifted=.57*along+.43*(d-along)
   shift=shifted-d;shift[0]=0.
   target=xyz+shift[:,None,:]
   assert np.array_equal(target[0],xyz[0])
   oldlen=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum())
   newlen=float(np.linalg.norm(np.diff(target.mean(axis=1),axis=0),axis=1).sum())
   assert .42<=newlen/oldlen<=.58
   # Translation retains every cross-section shape, radius and area exactly
   # (apart from float32 coordinate storage). No tissue radius inflation.
   err=float(np.max(np.abs(np.linalg.norm(xyz-c[:,None,:],axis=-1)-np.linalg.norm(target-target.mean(axis=1)[:,None,:],axis=-1))))
   assert err<1.e-12
   filaments.append(dict(start=j,local_target=target.reshape(-1,3),length_ratio=newlen/oldlen,unfolded_length_m=oldlen,ring_radius_error_m=err))
  florets.append(dict(index=i,actual_radial_station=r,filaments=filaments))
 assert offset==len(v)and face==len(mat)
 # Spatially interleaved cohorts rather than a mechanically synchronized radial
 # sweep. Cohort ordering is an illustrative staging, not measured anthesis.
 order=sorted(florets,key=lambda x:(x['actual_radial_station'],x['index']))
 groups=[[],[],[]]
 for k,row in enumerate(order):groups[(k+(k//3)%2)%3].append(row)
 changed=[];targets=[];rows=[]
 for group,g in enumerate(groups):
  dest=src.copy();ix=[];nfil=0;rat=[];maxrad=0.
  for fl in g:
   for f in fl['filaments']:
    j=f['start'];dest[j:j+20]=f['local_target'];ix.extend(range(j+4,j+20));rat.append(f['length_ratio']);maxrad=max(maxrad,f['ring_radius_error_m']);nfil+=1
  target=dest.astype('<f4');actual=np.flatnonzero(np.any(v!=target,axis=1))
  assert set(actual)==set(ix) and not set(actual)&set(changed)
  changed.extend(actual.tolist())
  fixed=np.ones(len(v),dtype=bool);fixed[actual]=False
  assert np.array_equal(v[fixed],target[fixed])
  targets.append(target)
  rows.append(dict(group=group,floret_indices=[x['index']for x in g],native_filament_tubes=nfil,changed_vertices=len(actual),maximum_centerline_reduction_m=float(np.max(np.linalg.norm(target-v,axis=1))),minimum_local_centerline_length_ratio=float(min(rat)),maximum_local_centerline_length_ratio=float(max(rat)),maximum_f64_ring_radius_change_m=maxrad,native_compact_target_sha256=sha(target)))
 combined=src.copy()
 for target in targets:
  touched=np.any(v!=target,axis=1);combined[touched]=target[touched]
 # Actual original triangulated polygon area floor and interpolated target.
 # No changes in polygon topology; this is a degeneracy check, not collision proof.
 tri=[]
 for i in range(len(mat)):
  row=loops[po[i]:po[i+1]]
  tri.extend([(row[0],row[k],row[k+1])for k in range(1,len(row)-1)])
 tri=np.asarray(tri,dtype='i4')
 def area(p):
  p=p[tri];return .5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
 baseline=area(src)
 assert np.min(baseline)>0.
 ratios=[]
 for a in [0.,.25,.5,.75,1.]:
  p=src+(combined-src)*a
  ratio=area(p)/baseline
  assert np.isfinite(ratio).all()and np.min(ratio)>.12
  ratios.append(float(np.min(ratio)))
 assert len(changed)==sum(len(x['filaments'])*16 for row in florets for x in [row])
 return targets,dict(native_source_position_sha256=sha(v),native_florets=len(florets),native_total_filament_tubes=sum(len(x['filaments'])for x in florets),total_changed_filament_vertices=len(changed),all_other_vertices_exact=True,all_first_stamen_rings_exact=True,original_peduncle_and_calyx_vertices_exact=True,all_target_cohorts_disjoint=True,minimum_relative_triangle_area_through_local_blend=ratios,local_target_has_no_detected_degenerate_original_triangles=True,group_rows=rows)
def timing(first,ret):
 # Bounds are exact actual head normalized thresholds from audited native
 # gates, not invented calendar dates. No compression after mature opening.
 dates=np.arange(1,841,dtype='i4')
 vals=np.zeros((3,840),dtype='f4')
 for k in range(3):
  for bounds,start,end in [(first,1,612),(ret,766,840)]:
   a,b,c,d,_,_=bounds
   lo,hi=[(a-3,c),(a,b+(d-b)*.7),(b,d)][k]
   assert lo<hi and start<=lo<=hi<=end
   m=(dates>=start)&(dates<=end)
   vals[k,m]=(1.-smooth((dates[m]-lo)/(hi-lo))).astype('f4')
  # Restore compact target before the source return gate, entirely within
  # the original head's hidden f612–786 rest. No abrupt visible shape jump.
  m=(dates>=613)&(dates<766)
  vals[k,m]=smooth((dates[m]-720.)/43.).astype('f4')
 assert np.all(vals[:,533]==0.)and np.all(vals[:,737]==np.float32(smooth((738.-720.)/43.)))and np.all(vals[:,839]==0.)
 assert np.isfinite(vals).all()and np.max(np.abs(np.diff(vals)))<.17
 return dates,vals
