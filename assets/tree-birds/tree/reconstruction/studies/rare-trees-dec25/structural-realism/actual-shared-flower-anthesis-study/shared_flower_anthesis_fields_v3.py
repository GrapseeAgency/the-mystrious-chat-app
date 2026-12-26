"""Exact native donor surface fields for species-specific opening.
Silk: prior actual topology-verified filament centerline extension,
keep every first filament ring, pedicel and calyx exact; conservatively
hold florets with sampled new capsule-envelope contacts.
Jac: only original distal tubular corolla rim narrows; existing lower
four rings, calyx, stamens, pedicels and central panicle remain. No
invented fully closed bud, organ count or full continuous collision claim.
All mature original points exact; shared geometry field, no duplicate heads.
"""
from pathlib import Path
import hashlib,json,numpy as np
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def smooth(x):
 u=np.clip(x,0,1);return u*u*(3.-2*u)
ON=np.array([0.,.15,.30],dtype='f4')
END=np.array([.70,.85,1.],dtype='f4')
def groupweight(p,group):
 a=ON[group.astype('i4')].astype('f8');b=END[group.astype('i4')].astype('f8')
 return 1-smooth((float(p)-a)/(b-a))
def triangulate(L,P,fan):
 ids=[]
 for i in range(len(P)-1):
  x=L[P[i]:P[i+1]]
  if fan:x=np.roll(x,-1)
  ids.extend((x[0],x[j],x[j+1])for j in range(1,len(x)-1))
 return np.asarray(ids,dtype='i4')
def cross(v,ids):
 t=v[ids];return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
def verify_samples(v,delta,g,L,P):
 result=[]
 for fan in (0,1):
  ids=triangulate(L,P,fan);y=v.astype('f8');n0=cross(y,ids);area0=np.linalg.norm(n0,axis=1)
  valid=area0>1.e-18
  # Old exact original potentially degenerate faces remain unchanged only.
  changed=np.any(delta[ids]!=0.,axis=(1,2));assert np.all(valid[changed])
  mn=1.;normal=1.
  for f in np.linspace(0.,1.,17):
   u=groupweight(f,g);p=(v.astype('f8')+delta.astype('f8')*u[:,None]).astype('f4').astype('f8')
   n=cross(p,ids);ar=np.linalg.norm(n,axis=1);m=changed&valid
   assert np.all(ar[m]>0)
   if np.any(m):
    mn=min(mn,float(np.min(ar[m]/area0[m])))
    normal=min(normal,float(np.min(np.sum(n[m]*n0[m],axis=1)/(ar[m]*area0[m]))))
  assert mn>.18 and normal>.05,(mn,normal)
  result.append(dict(fan=fan,actual_sampled_phase_minimum_touched_area_ratio=mn,actual_sampled_phase_minimum_touched_normal_dot=normal,actual_old_degenerate_unchanged_triangles=int(np.sum(~valid)),actual_changed_triangle_count=int(changed.sum())))
 assert np.array_equal((v.astype('f8')+delta.astype('f8')*groupweight(1.,g)[:,None]).astype('f4'),v)
 return result
def create_parser(v,L,P,M):
 offset=0;face=0;ts=[]
 def tube(n,sides,mats,kind='',fid=-1):
  nonlocal offset,face
  i=offset;f=face;n0=n*sides;nf=(n-1)*sides+2
  expect=[(i+a*sides+b,i+a*sides+(b+1)%sides,i+(a+1)*sides+(b+1)%sides,i+(a+1)*sides+b)for a in range(n-1)for b in range(sides)]
  expect.extend([tuple(i+b for b in reversed(range(sides))),tuple(i+(n-1)*sides+b for b in range(sides))])
  assert [tuple(L[P[k]:P[k+1]])for k in range(f,f+nf)]==expect
  assert M[f:f+nf].tolist()==[x for x in mats for _ in range(sides)]+[mats[0],mats[-1]]
  row=dict(start=i,faces=f,ring_count=n,sides=sides,floret=fid,kind=kind,xyz=v[i:i+n0].reshape(n,sides,3).astype('f8'));ts.append(row)
  offset+=n0;face+=nf;return row
 def take_corolla(var,i):
  nonlocal offset,face
  j=offset;ff=face;n=6;sides=20;nf=100
  expect=[(j+a*sides+b,j+a*sides+(b+1)%sides,j+(a+1)*sides+(b+1)%sides,j+(a+1)*sides+b)for a in range(5)for b in range(20)]
  mat=[([0,0,3,1,2 if (b//4+i+var)%3==0 else 1][a])for a in range(5)for b in range(20)]
  assert [tuple(L[P[k]:P[k+1]])for k in range(ff,ff+nf)]==expect and M[ff:ff+nf].tolist()==mat
  row=dict(start=j,faces=ff,xyz=v[j:j+120].reshape(6,20,3).astype('f8'));offset+=120;face+=100
  return row
 def take_lobes():
  nonlocal offset,face
  j=offset;f=face;assert [tuple(L[P[k]:P[k+1]])for k in range(f,f+5)]==[tuple(range(j+4*b,j+4*b+4))for b in range(5)]and M[f:f+5].tolist()==[4]*5
  y=v[j:j+20].astype('f8');offset+=20;face+=5
  return y
 def done():assert offset==len(v)and face==len(M)
 return tube,take_corolla,take_lobes,done,ts
def point_segment_distance_sq(p,a,b):
 v=b-a;f=np.clip(np.sum((p-a)*v,axis=1)/np.maximum(1.e-30,np.sum(v*v,axis=1)),0.,1.);w=p-a-v*f[:,None];return np.sum(w*w,axis=1)
def segment_distance_sq(a,b,c,d):
 u=b-a;v=d-c;w=a-c;A=np.sum(u*u,axis=1);B=np.sum(u*v,axis=1);C=np.sum(v*v,axis=1);D=np.sum(u*w,axis=1);E=np.sum(v*w,axis=1);den=A*C-B*B
 s=(B*E-C*D)/np.where(abs(den)>1.e-24,den,1.);t=(A*E-B*D)/np.where(abs(den)>1.e-24,den,1.)
 e=w+s[:,None]*u-t[:,None]*v
 inter=np.where((abs(den)>1.e-24)&(s>=0)&(s<=1)&(t>=0)&(t<=1),np.sum(e*e,axis=1),np.inf)
 return np.minimum.reduce([inter,point_segment_distance_sq(a,c,d),point_segment_distance_sq(b,c,d),point_segment_distance_sq(c,a,b),point_segment_distance_sq(d,a,b)])
def silk_field(v,L,P,M,var,prior_kernel,prior_top):
 # Prior stronger global compact target proved crowded in actual
 # sampled capsule tests (all first four native donor variants held).
 # New physically conservative approach: extend ONLY last existing
 # terminal ring along its own exact old final centerline segment.
 # Every other filament tissue ring, calyx and stem is byte-preserved.
 targets,ref=prior_kernel['plan'](v,var,M,L,P)
 assert ref['native_source_position_sha256']==prior_top['native_source_position_sha256']and ref['group_rows']==prior_top['group_rows']
 cohort={f:r['group']for r in ref['group_rows']for f in r['floret_indices']}
 tube,_,__,done,ts=create_parser(v,L,P,M);tube(3,6,[4,4],'stalk')
 G=np.zeros(len(v),dtype='i4');delta=np.zeros_like(v,dtype='f4');rows=[]
 for fl in range(13+var%3):
  tube(4,7,[4,4,4],'pedicel',fl);tube(3,6,[4,4],'calyx',fl);parts=[]
  for k in range(17+(fl+var)%9):parts.append(tube(5,4,[0,0,1,2 if (fl+k)%8 else 3],'filament',fl))
  # Entire floret uses one coherent terminal-extension amplitude;
  # measured actual triangle health for every original terminal strip
  # and cap, both actual face triangulations, all sampled phases.
  choice=None;trials=[]
  for amp in (.62,.50,.38,.25):
   mn=1.;dot=1.;valid=True;rr=[]
   for p0 in parts:
    x=p0['xyz'];old=x.reshape(-1,3);c=x.mean(1);u=c[-1]-c[-2];ln=np.linalg.norm(u);assert ln>0.
    d=np.zeros_like(x);d[-1]=-amp*u;dd=d.reshape(-1,3).astype('f4')
    ids=[]
    for fan in (0,1):
     f=p0['faces'];a=p0['start'];tri=[]
     # Old filament last side strip and actual terminal closed cap.
     for fi in list(range(f+12,f+16))+[f+17]:
      z=L[P[fi]:P[fi+1]]-a
      if fan:z=np.roll(z,-1)
      tri.extend((z[0],z[j],z[j+1])for j in range(1,len(z)-1))
     ids.append(np.asarray(tri,dtype='i4'))
    for tr in ids:
     n0=cross(old,tr);ar0=np.linalg.norm(n0,axis=1);assert min(ar0)>0.
     for w in np.linspace(0.,1.,9):
      y=(old+dd*w).astype('f4').astype('f8');n=cross(y,tr);ar=np.linalg.norm(n,axis=1)
      if min(ar)<=1.e-18:valid=False;continue
      mn=min(mn,float(np.min(ar/ar0)));dot=min(dot,float(np.min(np.sum(n*n0,axis=1)/(ar*ar0))))
    # Actual old terminal capsule radii and candidate terminal center.
    # In exact arithmetic every shortened final segment is a subset of
    # the old segment and radius unchanged. Float32 storage checked at
    # sampled interpolation phases, no new old capsule envelope claim.
    oldrad=float(np.linalg.norm(x[3:]-c[3:,None,:],axis=2).max())
    err=0.;rerr=0.;proj=[]
    for w in np.linspace(0.,1.,17):
     y=(old+dd*w).astype('f4').astype('f8').reshape(5,4,3);cy=y.mean(1)
     v0=cy[-1]-c[-2];t=float(v0@u/(ln*ln));err=max(err,float(np.linalg.norm(v0-t*u)));proj.append(t)
     rnew=float(np.linalg.norm(y[3:]-cy[3:,None,:],axis=2).max());rerr=max(rerr,max(0.,rnew-oldrad))
     assert np.array_equal(y[:4],x[:4])
     if min(proj)<-1.e-6 or max(proj)>1.+1.e-6 or err>2.e-8 or rerr>2.e-8:valid=False
    l0=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum());newratio=(l0-amp*ln)/l0
    rr.append(dict(filament_start=p0['start'],actual_old_own_terminal_segment_length_m=float(ln),actual_full_filament_compact_to_open_length_ratio=float(newratio),actual_terminal_centerline_residual_from_old_own_segment_m=err,actual_capsule_radius_excess_float32_m=rerr,actual_old_own_terminal_capsule_radius_m=oldrad,actual_sampled_terminal_projection_interval=[min(proj),max(proj)]))
   trials.append(dict(amplitude=amp,actual_local_triangle_area_floor=mn,actual_local_triangle_normal_cosine_floor=dot,actual_terminal_capsule_subset=bool(valid)))
   if valid and mn>.30 and dot>.25:choice=(amp,rr,mn,dot);break
  if choice:
   amp,rr,mn,dot=choice
   for p0 in parts:
    x=p0['xyz'];i=p0['start'];c=x.mean(1);delta[i+16:i+20]=(-amp*(c[-1]-c[-2])).astype('f4');G[i+16:i+20]=cohort[fl]
   selected=True
  else:amp=0.;rr=[];selected=False;mn=1.;dot=1.
  rows.append(dict(floret=fl,actual_whole_floret_tip_extension_selected=selected,actual_terminal_segment_compact_amplitude=amp,actual_original_four_earlier_filament_rings_exact=True,actual_local_triangle_area_floor=mn,actual_local_triangle_normal_cosine_floor=dot,actual_real_original_filament_count=len(parts),actual_floret_trials=trials,actual_native_filament_terminal_subset_witness=rr))
 done()
 n=sum(x['actual_whole_floret_tip_extension_selected']for x in rows)
 assert n>0
 proof=dict(actual_prior_full_global_compact_congested_approach_held=True,actual_prior_native_donor_target_hashes_exact=True,actual_old_native_florets=len(rows),actual_whole_florets_selected=n,actual_whole_florets_held_exact=[x['floret']for x in rows if not x['actual_whole_floret_tip_extension_selected']],actual_only_final_ring_translation_along_own_original_terminal_segment=True,actual_all_four_earlier_filament_rings_and_all_pedicel_calyx_stalk_exact=True,actual_changed_capsule_centerline_segment_subset_of_old_own_segment_through_phase=True,actual_terminal_capsule_envelope_radius_no_increase_except_float32_roundoff=True,actual_whole_body_actual_triangle_collision_not_asserted=True,actual_floret_rows=rows)
 return delta,G,proof
def jac_field(v,L,P,M,var):
 tube,corolla,lobes,done,ts=create_parser(v,L,P,M)
 stalk=tube(4,6,[4,4,4],'central stalk');allrows=[];delta=np.zeros_like(v,dtype='f4');groups=np.zeros(len(v),dtype='i4')
 for fl in range(14+var%4):
  ped=tube(3,5,[4,4],'pedicel',fl);co=corolla(var,fl);cal=lobes();st=[tube(3,5,[5,5],'anther',fl)for _ in range(4)]
  x=co['xyz'];c=x.mean(1);terminal=ped['xyz'][-1].mean(0);assert np.linalg.norm(c[0]-terminal)<4.e-7
  axis=c[-1]-c[0];axis/=np.linalg.norm(axis)
  # Real existing upper corolla rim, above the source anthers. Protect
  # first four entire rings AND all calyx/stamen/central stalk vertices.
  y=x.copy();ratio=[]
  for k,factor in ((4,.65),(5,.35)):
   tangent=c[min(5,k+1)]-c[k-1];tangent/=np.linalg.norm(tangent)
   d=x[k]-c[k];long=(d@tangent)[:,None]*tangent;trans=d-long
   y[k]=c[k]+long+trans*factor
   oldradius=float(np.linalg.norm(trans,axis=1).max());newradius=float(np.linalg.norm((y[k]-c[k])-((y[k]-c[k])@tangent)[:,None]*tangent,axis=1).max());ratio.append(newradius/oldradius)
  inside=np.concatenate([cal]+[s['xyz'].reshape(-1,3)for s in st]+[ped['xyz'].reshape(-1,3)])
  # The changed face strip starts at ring3. Source actual upper-lip
  # strip lies genuinely distal to protected internal reproductive tissue.
  minabove=min(float(np.min((p-c[0])@axis))for p in [x[3:].reshape(-1,3),y[3:].reshape(-1,3)])
  maxinside=float(np.max((inside-c[0])@axis));clear=minabove-maxinside
  a=x[3:].reshape(-1,3);b=y[3:].reshape(-1,3)
  extent=float(max(np.max(b.max(0)-a.max(0)),np.max(a.min(0)-b.min(0))))
  # Strong old V1 contraction actually overturned some native
  # triangles (normal cosine -0.985). Retain the genuine measured
  # source tissue and choose each actual floret's largest physically
  # tolerated compact expression; no weakening of either face fan.
  j=co['start'];q=(fl+var+(fl//3)%2)%3;choice=None;trials=[]
  if clear>.0003 and extent<2.e-6:
   rawd=(y-x).astype('f4');assert not np.any(rawd[:4])
   ids0=[]
   for fan in (0,1):
    arr=[]
    for fi in range(co['faces']+60,co['faces']+100):
     k=L[P[fi]:P[fi+1]]-j
     if fan:k=np.roll(k,-1)
     arr.extend((k[0],k[z],k[z+1])for z in range(1,len(k)-1))
    ids0.append(np.asarray(arr,dtype='i4'))
   for amp in (1.,.85,.70,.55,.40,.28,.18):
    d=(rawd.astype('f8')*amp).astype('f4');mn=1.;dot=1.
    for ids in ids0:
     old=x.reshape(-1,3);n0=cross(old,ids);ar0=np.linalg.norm(n0,axis=1);assert min(ar0)>1.e-18
     for w in np.linspace(0.,1.,17):
      cur=(old+d.reshape(-1,3)*w).astype('f4').astype('f8')
      nn=cross(cur,ids);ar=np.linalg.norm(nn,axis=1)
      mn=min(mn,float(np.min(ar/ar0)));dot=min(dot,float(np.min(np.sum(nn*n0,axis=1)/(ar*ar0))))
    trials.append(dict(amplitude=amp,actual_min_area_ratio=mn,actual_min_normal_cosine=dot))
    if mn>.18 and dot>.05:
     choice=(amp,d,mn,dot);break
  allowed=choice is not None
  if allowed:
   amp,d,mn,dot=choice;delta[j:j+120]=d.reshape(-1,3);groups[j:j+120]=q
   assert not np.any(d[:4])
  else:amp=0.;mn=1.;dot=1.
  allrows.append(dict(floret=fl,actual_native_pedicel_to_original_corolla_base_distance_m=float(np.linalg.norm(c[0]-terminal)),actual_upper_corolla_changed_strip_axial_separation_from_old_stamen_calyx_pedicel_m=clear,actual_upper_corolla_compact_AABB_expansion_m=extent,actual_full_requested_compact_ring4_ring5_radial_ratios=ratio,actual_accepted_compact_amplitude=amp,actual_accepted_radial_ratios=[1.0+(f-1.0)*amp for f in ratio],actual_selected_local_area_floor=mn,actual_selected_local_normal_cosine_floor=dot,actual_measured_local_candidate_trials=trials,actual_floret_compact_rim_selected=allowed,actual_first_four_corolla_rings_and_all_internal_tissue_exact=True))
 done()
 n=sum(r['actual_floret_compact_rim_selected']for r in allrows)
 assert n>0
 proof=dict(actual_source_native_florets=len(allrows),actual_corolla_rim_florets_selected=n,actual_corolla_florets_held_exact=[r['floret']for r in allrows if not r['actual_floret_compact_rim_selected']],actual_old_lower_four_tube_rings_and_calx_stamens_pedicels_exact=True,actual_source_selected_upper_strip_axially_clear_of_original_internal_tissue=True,actual_selected_upper_strip_AABB_within_old_upper_strip=True,actual_remaining_other_floret_exact_shell_contact_not_claimed=True,actual_floret_rows=allrows)
 return delta,groups,proof
