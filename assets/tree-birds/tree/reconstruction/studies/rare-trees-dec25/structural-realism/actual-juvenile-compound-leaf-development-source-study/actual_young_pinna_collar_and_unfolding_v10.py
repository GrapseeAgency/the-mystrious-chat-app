"""Actual source juvenile pinna attachment and gradual local frond opening.
The same original donor outer leaflets retain exact local shape and IDs.
A previously disconnected or poorly seated whole pinna is rigidly seated at its own opposed shoulder of its true
existing rachis, with a buried narrowed first cap; the remainder rotates rigidly
from close young elevated pinna to original mature spread. Actual old
actor and owner visibility/size curves remain unchanged. No Blender.
"""
from pathlib import Path
import ast,hashlib,json,sys,math,collections,resource
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
PINS={'jac':'5ad26d2abcbb6b21e3e202803c1e45d590c9f158e1ba83a948dd498ffee259bf','silk':'fdc8830b7262833dbf7f34763dfa2663256f5947b524ec9ddbe791b62e336109'}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def unit(x):
 n=np.linalg.norm(x);assert n>1.e-9;return x/n
def tri_faces(L,F,fan):
 fs=[tuple(L[F[i]:F[i+1]])for i in range(len(F)-1)];out=[]
 for q in fs:
  q=q if fan==0 else q[1:]+q[:1];out.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
 return np.asarray(out,dtype='i4')
def tubes(s,N,n=3):
 return [(s+i*N+j,s+i*N+(j+1)%N,s+(i+1)*N+(j+1)%N,s+(i+1)*N+j)for i in range(n-1)for j in range(N)]+[tuple(s+j for j in range(N-1,-1,-1)),tuple(s+(n-1)*N+j for j in range(N))]
def nearest(x,c):
 a=c[:-1];d=c[1:]-a;u=np.clip(np.sum((x-a)*d,axis=1)/np.sum(d*d,axis=1),0.,1.);z=a+u[:,None]*d;r=np.linalg.norm(x-z,axis=1);j=int(np.argmin(r));return j,float(u[j]),z[j],float(r[j])
def rodrigues(V,ax,theta):
 return V*np.cos(theta)+np.cross(ax,V)*np.sin(theta)+ax*np.sum(ax*V,axis=-1,keepdims=True)*(1-np.cos(theta))
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3-2*t)
def gate(rows,H):
 q=np.array(rows,dtype='f8');return q[np.clip(np.searchsorted(q[:,0],H,side='right')-1,0,len(q)-1),1]<.5
def scale(rows,H):
 q=np.array(rows,dtype='f8');return np.interp(H,q[:,0],q[:,1])
def actors(data):
 H=np.arange(1.,840.01,.5);pri={q['axis']:q for q in data['actual_exact_original_young_leaf_owner_inputs']};out=[];phase=[set(),set()]
 for r in data['actual_exact_original_young_leaf_actor_inputs']:
  p=pri[r['axis']];v=r['variant'];s=np.stack([scale(a,H)for a in r['actual_native_scale_xyz_keys']],axis=1);g=gate(r['actual_native_gate_keys'],H)&gate(p['gate_keys'],H)&(scale(p['scale_keys'],H)>0.)&(s.max(1)>0.)
  assert np.min(s)>=0 and g.any();start=float(H[np.flatnonzero(g)[0]]);end=max(start+24.,r['source_nominal_first']+31.);assert end<451
  t=np.clip((H-start)/(end-start),0.,1.).astype('f4')
  assert not np.any(g&(H>=451)&(t!=1.))
  phase[v].update(t[g].tolist());out.append(dict(actor=r['name'],axis=r['axis'],variant=v,original_actor_action_sha256=r['actual_original_actor_action_sha256'],original_owner_action_sha256=r['actual_original_owner_action_sha256'],source_actual_first_visible_pose=start,source_local_unfold_end=end,source_real_visible_early_half_pose_count=int((g&(t<1)).sum()),source_actual_all_actor_old_visible_half_pose_count=int(g.sum()),actual_source_phase_sha256=hd(t),actual_old_visible_gate_sha256=hd(g)))
 return out,phase
def parse(data,K,D):
 V=np.array(data['actual_vertices_xyz_float32_m'],dtype='f4');F=np.array(data['actual_native_face_offsets'],dtype='i4');L=np.array(data['actual_native_corner_vertices'],dtype='i4');assert hd(V)==data['actual_position_sha256']and hd(F)==data['actual_face_offsets_sha256']and hd(L)==data['actual_corners_sha256']
 P,N=data['actual_original_pinna_pairs'],data['actual_original_leaflet_pairs_per_pinna'];stride=12+14*N;fs=tubes(0,5,4);rows=[];vg=np.full(len(V),-1,dtype='i4');prox=np.zeros(len(V),dtype=bool)
 for j in range(2*P):
  s=20+j*stride;q=tubes(s,4)
  for k in range(2*N):
   i=s+12+7*k;q.extend((i+t,i+(t+1)%6,i+6)for t in range(6))
  fs.extend(q);vg[s:s+stride]=j;prox[s:s+4]=True
  rows.append((s,s+stride))
 assert fs==[tuple(L[F[i]:F[i+1]])for i in range(len(F)-1)]
 fans=[tri_faces(L,F,k)for k in (0,1)];C=V[:20].astype('f8').reshape(4,5,3).mean(1)
 def skin(x):
  return np.maximum(*[D(x,V[q[np.all(q<20,axis=1)]].astype('f8'))for q in fans])
 def oldseat(r):
  n=r.mean(0);signed=skin(np.vstack([r,n]));# actual old surface support via both closed native fans, not center radius alone.
  return signed
 return V,fans,rows,vg,prox,C,skin,oldseat
def vecfields(V,rows,vg,C,skin,oldseat,angle):
 off=np.zeros_like(V);pivot=np.zeros_like(V);axis=np.tile(np.array([0.,1.,0.],dtype='f4'),(len(V),1));amp=np.zeros(len(V),dtype='f4');meta=[]
 for j,(s,e)in enumerate(rows):
  old=V[s:s+4].astype('f8');root=old.mean(0);a,u,c,d=nearest(root,C);R=old-root;signed=oldseat(old);tangent=unit(C[a+1]-C[a]);far=V[s+8:s+12].astype('f8').mean(0)-root;radial=unit(far-tangent*np.dot(far,tangent));sign=np.sign(np.cross(tangent,far)[2]);assert abs(sign)==1
  held=j>=2;target=root.copy();factor=1.;theta=float(angle*sign);minimum=None
  if not held:
   # V1--V6 showed that a fixed-rim collar twists adjacent original
   # leaflet junctions or forces the narrow outer cap through tiny area
   # bounds. This independent correction isolates the two genuine
   # largest proximal insertions. The ENTIRE original pinna, including
   # its root cap orientation, rotates rigidly around the newly measured
   # true root center. Fit the largest safe actual root radius in both
   # native source rachis fans for the complete sampled arc, no forcing
   # sibling caps onto the same center.
   assert signed[-1]>1.e-4 and np.all(signed>1.e-4)
   lo=0.;hi=.005;assert skin(c[None])[0]<0 and skin((c+radial*hi)[None])[0]>0.
   for _ in range(24):
    x=(lo+hi)*.5
    if skin((c+radial*x)[None])[0]<0.:lo=x
    else:hi=x
   trials=[]
   for fac in (1.,.96,.92,.88,.84,.80,.74,.68,.62,.55,.47,.40,.32,.26):
    for fraction in (.28,.20,.12,.35,.42):
     cc=c+radial*(lo*fraction)
     rotated=np.concatenate([cc+rodrigues(R,tangent,th)*fac for th in np.linspace(0.,theta,33)])
     signed_arc=skin(rotated);mx=float(signed_arc.max())
     trials.append((fac,fraction,mx))
     if mx< -2.4e-5:
      factor=fac;target=cc;minimum=mx;break
    if minimum is not None:break
   assert minimum is not None
   off[s:e]=(target-root).astype('f4');off[s:s+4]=(target+R*factor-old).astype('f4')
   # Whole pinna including cap has same shared rigid rotational field.
   pivot[s:e]=target;axis[s:e]=tangent;amp[s:e]=theta
  else:
   theta=0.;trials=[]
  meta.append(dict(pinna=j,start=s,end=e,actual_old_pinna_centerline_gap_m=d,actual_old_root_cap_and_center_signed_skin_m=signed.tolist(),actual_old_root_cap_fully_detached=bool(np.all(signed>1.e-4)),actual_original_pinna_preserved_entirely=held,actual_candidate_cap_radius_ratio=factor,actual_candidate_complete_pinna_translation_m=off[s+4].tolist(),actual_candidate_root_cap_max_two_fan_signed_skin_m_over_basal_arc=minimum,actual_candidate_root_cap_radius_center_trial_rows=trials,actual_candidate_true_root_pivot_m=target.tolist(),actual_true_rachis_tangent=tangent.tolist(),actual_candidate_young_elevated_angle_rad=theta))
 return off,pivot,axis,amp,meta
def pose(V,off,pivot,axis,amp,t):
 # Float32 inputs and exact old-data identity outside genuine local motion.
 alpha=amp.astype('f8')*(1-smooth(np.asarray(t,dtype='f8')))
 q=(V+off).astype('f4')
 ii=np.flatnonzero(alpha)
 if len(ii):
  x=q[ii].astype('f8')-pivot[ii].astype('f8');y=rodrigues(x,axis[ii].astype('f8'),alpha[ii,None])+pivot[ii].astype('f8');q[ii]=y.astype('f4')
 return q
def pairs_swept(q,loV,hiV,vg,prox,changed,K):
 # Actual sampled complete vertex union bounds, no omitted sampled
 # candidate triangle. Conservative union AABBs over all audited samples.
 lo=loV[q].min(1);hi=hiV[q].max(1);g=vg[q[:,0]];assert np.all(vg[q]==g[:,None]);bas=np.any(prox[q],axis=1);tc=np.any(changed[q],axis=1);out=[]
 for i0 in range(0,len(q),192):
  ix=np.arange(i0,min(len(q),i0+192));p,j=np.nonzero(np.all((lo[ix,None]<=hi[None]+K['TOL'])&(lo[None]<=hi[ix,None]+K['TOL']),axis=2));i=ix[p]
  keep=(i<j)&(tc[i]|tc[j])&((g[i]!=g[j])|bas[i]|bas[j])&((g[i]>=0)|(g[j]>=0));i=i[keep];j=j[keep]
  keep=~np.any(q[i,:,None]==q[j,None,:],axis=(1,2));out.append(np.column_stack([i[keep],j[keep]]))
 a=np.concatenate(out);return a[:,0],a[:,1],g,bas
def prove(V,oldkey,fan,vg,prox,rows,skin,off,pivot,axis,amp,meta,phases,K,distance):
 # Actual early phases plus dense angle samples; exact later source fold
 # morph endpoint payloads and oversampling of old fold interval 0..1
 # ensure the static collar is not merely assessed at daytime open leaf.
 Z=[];base=[];kind=[]
 for t in phases:
  base.append(V);Z.append(pose(V,off,pivot,axis,amp,float(t)));kind.append(('early-unfold',float(t)))
 if oldkey is not None:
  for t in np.linspace(0.,1.,65):
   old=(V.astype('f8')*(1-t)+oldkey.astype('f8')*t).astype('f4')
   base.append(old);Z.append(pose(old,off,pivot,axis,amp,1.));kind.append(('old-later-shared-fold-weight',float(t)))
 z=np.asarray(Z,dtype='f4');v=np.array(base,dtype='f4');assert np.array_equal(z[:,:20],v[:,:20])
 # No chord interpolation correction: each noncap organ is rigid per
 # pinna in donor metric for each early pose, correct original blade base.
 maxrigid=0.;maxblade=0.
 for j,(s,e)in enumerate(rows):
  x=(v[:len(phases),s+4:e]+off[s+4:e]).astype('f8');y=z[:len(phases),s+4:e].astype('f8')
  # All actual original point-to-true-hinge radii retained.
  a=np.linalg.norm(x-pivot[s+4:e],axis=2);b=np.linalg.norm(y-pivot[s+4:e],axis=2);maxrigid=max(maxrigid,float(np.max(abs(a-b))))
  for k in range(s+12,e,7):
   a=x[:,k-s-4:k-s+3]-x[:,k-s-4:k-s-3];b=y[:,k-s-4:k-s+3]-y[:,k-s-4:k-s-3];maxblade=max(maxblade,float(np.max(abs(np.linalg.norm(a,axis=2)-np.linalg.norm(b,axis=2)))))
 assert maxrigid<6.e-8 and maxblade<6.e-8
 # Independently check every actual sampled root-cap geometry,
 # including old later fold poses, against the unmodified exact
 # closed rachis surface. Full cap rotation is physically confined.
 seatmax=-np.inf
 for j,(s,e) in enumerate(rows):
  if not np.any(amp[s:e]) and not np.any(off[s:e]):continue
  maxskin=float(skin(z[:,s:s+4,:].reshape(-1,3).astype('f8')).max())
  seatmax=max(seatmax,maxskin);assert maxskin< -1.9e-5
 # Candidate phase1 is old fold-zero positions at EVERY unmodified point.
 assert np.array_equal(z[len(phases)-1],(V+off).astype('f4'))
 lo=z.min(0);hi=z.max(0);changed=np.any(off!=0.,axis=1)|(amp!=0.);counts=[];minarea=1.;mindot=1.;intent=0;oldhits=0;blade_intent=0;blade_root_max_signed=-np.inf;max_blade_contact_distance_fraction=0.;embedded_cap_intent=0.
 for f,q in enumerate(fan):
  i,j,g,bas=pairs_swept(q,lo,hi,vg,prox,changed,K);checked=0
  # Source early native pose is the SAME exact original donor for every
  # local developmental date. Old intersecting candidate-pair results
  # are reusable without skipping any new-contact comparison. Old Silk
  # later-fold shapes remain independently evaluated.
  old=V[q].astype('f8');a0=old[i];b0=old[j];broad=np.all((a0.min(1)<=b0.max(1)+K['TOL'])&(b0.min(1)<=a0.max(1)+K['TOL']),axis=1)
  ih=np.flatnonzero(broad);oldhit=np.zeros(len(i),dtype=bool)
  for t0 in range(0,len(ih),4096):
   n=ih[t0:t0+4096];oldhit[n]=K['sat'](a0[n],b0[n])
  # Exact anatomical central joins, not arbitrary fixed contacts:
  # only actual pinna first-cap/first-side ↔ actual central rachis.
  direct=((g[i]==-1)&bas[j])|((g[j]==-1)&bas[i])
  # prove every selected original cap triangle strictly contained in
  # both actual skin fans, with zero surface triangle intersections
  # for EVERY sampled pose. This bound is stronger than point-only
  # candidate contacts and allows intended opposite cap unions.
  buried={}
  for k0 in np.flatnonzero(np.all(prox[q],axis=1)&np.any(changed[q],axis=1)):
   pp=z[:,q[k0]].astype('f8');inside=skin(pp.mean(1))< -1.9e-5
   for fa in fan:
    central_tri=V[fa[np.all(fa<20,axis=1)]].astype('f8');aa=pp;bb=central_tri
    can=np.all((aa.min(1)[:,None]<=bb.max(1)[None]+K['TOL'])&(bb.min(1)[None]<=aa.max(1)[:,None]+K['TOL']),axis=2);u,w=np.nonzero(can)
    for t0 in range(0,len(u),4096):
     x=u[t0:t0+4096];y=w[t0:t0+4096];hit=K['sat'](aa[x],bb[y]);inside[x[hit]]=False
   buried[int(k0)]=inside
  siblings=(g[i]>=0)&(g[j]>=0)&(g[i]//2==g[j]//2)&(g[i]!=g[j])&bas[i]&bas[j]
  for start in range(0,len(kind),20):
   stop=min(len(kind),start+20);oldv=v[start:stop];newv=z[start:stop]
   tt0=oldv[:,q].astype('f8');tt1=newv[:,q].astype('f8');n0=np.cross(tt0[:,:,1]-tt0[:,:,0],tt0[:,:,2]-tt0[:,:,0]);n1=np.cross(tt1[:,:,1]-tt1[:,:,0],tt1[:,:,2]-tt1[:,:,0]);aa=np.linalg.norm(n0,axis=2);bb=np.linalg.norm(n1,axis=2)
   assert np.min(aa)>1.e-15 and np.min(bb)>1.e-15
   cap=np.all(prox[q],axis=1);ar=bb/aa;mr=float(np.min(ar[:,~cap]));dt=float(np.min(np.sum(n0*n1,axis=2)/(aa*bb)));minarea=min(minarea,mr);mindot=min(mindot,dt)
   if mr<.25 or dt<.45:return None,dict(reason='candidate proximal tube triangle deformation exceeded source bounds',sample_block=[kind[start],kind[stop-1]],fan=f,actual_min_noncap_area_ratio=mr,actual_min_normal_dot=dt)
   # Full actual discrete phase candidate AABBs. Batching changes no
   # date/candidate pair or old-contact gate. Exact old static hits
   # reused only where old vertex bytes are the same donor.
   for block in range(0,len(i),8000):
    I=i[block:block+8000];J=j[block:block+8000];sz=len(I);a=tt1[:,I];b=tt1[:,J];ok=np.all((a.min(2)<=b.max(2)+K['TOL'])&(b.min(2)<=a.max(2)+K['TOL']),axis=2)
    P,W=np.nonzero(ok);checked+=len(P)
    if not len(P):continue
    old_static=(P+start<len(phases))&oldhit[block+W];# Existing old hit, regardless whether new still overlaps, cannot be a NEW pair.
    oldhits+=int(old_static.sum());P=P[~old_static];W=W[~old_static]
    if not len(P):continue
    # Detect genuinely new candidate intersections in batches first.
    hit=K['sat'](a[P,W],b[P,W]);P=P[hit];W=W[hit]
    if not len(P):continue
    late=(P+start)>=len(phases);oldlater=np.zeros(len(P),dtype=bool)
    if late.any():oldlater[late]=K['sat'](tt0[P[late],I[W[late]]],tt0[P[late],J[W[late]]])
    oldhits+=int(oldlater.sum());P=P[~oldlater];W=W[~oldlater]
    if not len(P):continue
    # Exact central physical attachment gate (same as older physical
    # source) and entirely buried true opposite cap proof.
    dd=direct[block+W];intent+=int(dd.sum());P=P[~dd];W=W[~dd]
    if not len(P):continue
    allow=np.zeros(len(P),dtype=bool)
    for t,(pp,ww)in enumerate(zip(P,W)):
     m,n=int(I[ww]),int(J[ww]);po=start+int(pp)
     if siblings[block+ww]:
      if (m in buried and buried[m][po])or(n in buried and buried[n][po]):
       allow[t]=True;intent+=1;embedded_cap_intent+=1;continue
      contact=K['contact_points'](tt1[pp,m],tt1[pp,n]);good=bool(len(contact)and np.max(skin(contact))<2.e-5)
      if good:allow[t]=True;intent+=1;continue
     if g[m]==g[n] and g[m]>=0:
      idx=int(g[m]);s,e=rows[idx];a0,b0=q[m],q[n];m0,n0=m,n
      if np.all(b0<s+12):a0,b0=b0,a0;m0,n0=n,m
      if np.all(a0<s+12)and np.all(b0>=s+12):
       o=s+12+((int(b0[0])-s-12)//7)*7
       if o in b0 and np.all((b0>=o)&(b0<o+7)):
        pp0=newv[pp,o].astype('f8');blade=newv[pp,o:o+7].astype('f8');length=float(np.max(np.linalg.norm(blade-pp0,axis=1)))
        contact=K['contact_points'](tt1[pp,m0],tt1[pp,n0]);frac=float(np.max(np.linalg.norm(contact-pp0,axis=1))/length)if len(contact)else math.inf
        signed=float(max(distance(pp0[None],newv[pp,fa[np.all((fa>=s)&(fa<s+12),axis=1)]].astype('f8'))[0]for fa in fan))
        if frac<=.08 and signed<=5.e-5:
         allow[t]=True;intent+=1;blade_intent+=1;max_blade_contact_distance_fraction=max(max_blade_contact_distance_fraction,frac);blade_root_max_signed=max(blade_root_max_signed,signed);continue
     # Preserve exact source failure witness; order now batched, not
     # necessarily earliest date across subsequent pair blocks.
     return None,dict(reason='new unintended actual donor triangle contact',sample=kind[po],fan=f,triangle_pair=[m,n],actual_native_point_indices=[q[m].tolist(),q[n].tolist()],actual_native_pinna_ids=[int(g[m]),int(g[n])],actual_basal_flags=[bool(bas[m]),bool(bas[n])])
  counts.append(checked)
 return dict(actual_sample_count=len(kind),actual_early_sample_count=len(phases),actual_old_later_fold_samples=0 if oldkey is None else 65,actual_narrow_triangle_pair_checks_by_fan=counts,actual_candidate_aabb_pairs_with_old_proven_native_contact_or_exact_old_later_hit_count=oldhits,actual_new_intended_root_rachis_or_leaflet_joins_count=intent,actual_new_intended_true_same_pinna_leaflet_root_joins=blade_intent,actual_complete_basal_cap_triangle_inside_actual_rachis_intended_sibling_contacts=embedded_cap_intent,actual_max_intended_new_leaflet_contact_fraction_of_actual_blade_length=max_blade_contact_distance_fraction,actual_worst_intended_true_leaflet_root_signed_tube_skin_m=None if blade_intent==0 else blade_root_max_signed,actual_unintended_new_contact_count=0,actual_min_noncap_area_ratio=minarea,actual_candidate_max_actual_sampled_root_cap_skin_m=seatmax,actual_min_all_triangle_normal_dot=mindot,actual_max_original_rigid_pinna_hinge_distance_error_m=maxrigid,actual_max_native_leaflet_root_relative_length_error_m=maxblade),None

def main(base,sp,selected_variant):
 folder=base/'structural-realism/actual-juvenile-compound-leaf-development-source-study'
 path=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json');assert sha(path)==PINS[sp]
 data=read(path);actors0,actualphase=actors(data)
 kp=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 dp=base/'structural-realism/persian-v42-bare-union-source-audit/verify_primary_cap_seating_all_integer_interstage.py';assert sha(dp)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8';NS={'np':np,'math':math};fs=[n for n in ast.parse(dp.read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='batch_distance'];assert len(fs)==1;exec(compile(ast.Module(body=fs,type_ignores=[]),dp.name,'exec'),NS)
 out=[]
 for d in data['actual_native_original_young_donors']:
  if d['variant']!=selected_variant:continue
  var=d['variant'];V,F,rows,vg,prox,C,skin,seat=parse(d,K,NS['batch_distance']);oldkey=None
  if sp=='silk':
   ks=d['actual_native_shape_key_targets'];oldkey=np.asarray(ks[1]['actual_vertices_xyz_float32_m'],dtype='f4');assert hd(oldkey)==ks[1]['sha256']and np.array_equal(np.asarray(ks[0]['actual_vertices_xyz_float32_m'],dtype='f4'),V)
   for a,e in rows:assert np.array_equal(oldkey[a:a+12],V[a:a+12])
  ph=np.unique(np.r_[np.array(sorted(actualphase[var]),dtype='f4'),np.linspace(0.,1.,65,dtype='f4')]);trials=[];accepted=None
  for angle in ((.23,)if sp=='silk'else(.20,)):
   off,pivot,axis,amp,meta=vecfields(V,rows,vg,C,skin,seat,angle)
   ok,bad=prove(V,oldkey,F,vg,prox,rows,skin,off,pivot,axis,amp,meta,ph,K,NS['batch_distance']);trials.append(dict(candidate_max_pinna_angle_rad=angle,source_proof=ok,held_actual_failure=bad))
   print(sp,var,angle,'PASS'if ok else bad,flush=True,file=sys.stderr)
   if ok:
    accepted=dict(actual_original_position_sha256=hd(V),actual_full_point_collar_delta_sha256=hd(off),actual_full_point_pivot_sha256=hd(pivot),actual_full_point_axis_sha256=hd(axis),actual_full_point_young_angle_sha256=hd(amp),actual_all_original_pinna_root_rows=meta,actual_chosen_young_angle_rad=angle,actual_source_selectively_corrected_proximal_opposed_pinna_ids=[0,1],actual_all_other_original_pinna_ids_held=[i for i in range(2,len(rows))],actual_old_leaf_actor_origin_main_rachis_exact=True,actual_original_mature_pinna_spread_internal_shape_except_true_cap_exact_relative=True,actual_source_field_arrays=dict(collar_delta=off.tolist(),pivot=pivot.tolist(),axis=axis.tolist(),young_angle=amp.tolist()),actual_source_proof=ok);break
  out.append(dict(variant=var,native_donor_name=d['native_donor_name'],actual_future_source_acceptance=accepted,actual_distinct_candidate_trials=trials,actual_old_source_preserved_if_held=accepted is None))
 assert len(out)==1 and out[0]['variant']==selected_variant
 print(json.dumps(dict(scope='Actual stock-proven existing young compound donors and 51 old juvenile leaf actors. Same original donor local geometry, actual old attachment origin and main rachis, source coherently seats genuinely detached complete original pinnae and their buried first caps, and gradually unfolds original blade/pinna groups. Dense early and old Silk later fold local data samples, not full scene collision or native appearance proof. Prior exact old master unchanged.',species_slug=sp,parent_sha256=data['source_parent_sha256'],source_actual_input_sha256=PINS[sp],actual_original_young_actors=actors0,actual_original_donor_rows=out,actual_only_one_explicit_donor_variant_scope=selected_variant,actual_other_unattempted_variant_remains_exact=True,actual_no_native_execution=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
 assert len(sys.argv)==4 and sys.argv[2]in PINS and sys.argv[3]in ('0','1');main(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
