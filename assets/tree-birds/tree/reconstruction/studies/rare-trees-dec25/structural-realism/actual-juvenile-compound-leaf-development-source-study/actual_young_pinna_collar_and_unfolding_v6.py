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
  old=V[s:s+4].astype('f8');root=old.mean(0);a,u,c,d=nearest(root,C);R=old-root;radius=float(np.max(np.linalg.norm(R,axis=1)));signed=oldseat(old)
  # Seat physically detected previously floating basal caps. Both native
  # fans required to bury EVERY corrected first cap point; this is a
  # narrow collar change, not a broad resizing of neighboring rachis.
  delta=np.zeros_like(old);factor=1.;target=root
  detached=bool(np.all(signed>1.e-4));poorly_seated=bool(signed[-1]>1.e-4)
  if poorly_seated:
   # Real opposed pinna insertions originate on OPPOSITE true rachis
   # shoulders, including terminal caps whose edges previously touched
   # but whose centers floated outside old living skin. Determine each
   # individual outward radial direction from the actual pinna axis,
   # solve the actual closed rachis skin radius, and inset its own cap
   # to a separate internal seat rather than collocating sibling caps.
   tangent=unit(C[a+1]-C[a]);far0=V[s+8:s+12].astype('f8').mean(0)-root;radial=unit(far0-tangent*np.dot(far0,tangent))
   assert skin(c[None])[0]<0.
   lo=0.;hi=.005;assert skin((c+radial*hi)[None])[0]>0.
   for step in range(24):
    mid=(lo+hi)*.5
    if skin((c+radial*mid)[None])[0]<0.:lo=mid
    else:hi=mid
   target=c+radial*(lo*.47)
   for fac in (.70,.55,.40,.28,.18,.12,.06):
    q=target+R*fac
    if float(skin(q).max())< -2.e-5:
     factor=fac;delta=q-old;break
   assert factor<1.
   # True insertion correction: move the complete actual pinna coherently,
   # so its dependent true leaflets and intermediate tube preserve their
   # pre-existing internal supporting relationships. Only the deeply
   # buried first cap is narrowed to fit living rachis tissue.
   off[s:e]=(target-root).astype('f4')
   off[s:s+4]=delta.astype('f4')
   root1=V[s:s+4]+off[s:s+4];assert np.max(skin(root1.astype('f8')))<-1.9e-5
  else:root1=old
  # Actual main rachis tangent, and actual transverse pinna sign, not a
  # guessed Euler object pose. Keep corrected first cap in place. All
  # distal vertices move rigidly together around the same basal hinge.
  ax=unit(C[a+1]-C[a]);p0=root1.astype('f8').mean(0);far=(V[s+8:s+12]+off[s+8:s+12]).astype('f8').mean(0);sign=np.sign(np.cross(ax,far-p0)[2]);assert abs(sign)==1
  theta=float(angle*sign*(.90+.10*(j//2)/(len(rows)//2-1)))
  pivot[s+4:e]=p0;axis[s+4:e]=ax;amp[s+4:e]=theta
  meta.append(dict(pinna=j,start=s,end=e,actual_old_pinna_centerline_gap_m=d,actual_old_root_cap_and_center_signed_skin_m=signed.tolist(),actual_old_root_cap_fully_detached=detached,actual_old_root_cap_center_outside_true_rachis_skin=poorly_seated,actual_candidate_cap_radius_ratio=factor,actual_candidate_separate_opposed_shoulder_center_m=target.tolist(),actual_candidate_complete_pinna_translation_m=off[s+4].tolist(),actual_candidate_root_cap_signed_skin_m=skin(root1.astype('f8')).tolist(),actual_candidate_actual_rachis_centerline_pivot_m=p0.tolist(),actual_true_rachis_tangent=ax.tolist(),actual_candidate_young_elevated_angle_rad=theta))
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
 # Candidate phase1 is old fold-zero positions at EVERY unmodified point.
 assert np.array_equal(z[len(phases)-1],(V+off).astype('f4'))
 lo=z.min(0);hi=z.max(0);changed=np.any(off!=0.,axis=1)|(amp!=0.);counts=[];minarea=1.;mindot=1.;intent=0;oldhits=0;blade_intent=0;blade_root_max_signed=-np.inf;max_blade_contact_distance_fraction=0.
 for f,q in enumerate(fan):
  i,j,g,bas=pairs_swept(q,lo,hi,vg,prox,changed,K);checked=0
  for po,(old,new)in enumerate(zip(v,z)):
   tt0=old[q].astype('f8');tt1=new[q].astype('f8')
   n0=np.cross(tt0[:,1]-tt0[:,0],tt0[:,2]-tt0[:,0]);n1=np.cross(tt1[:,1]-tt1[:,0],tt1[:,2]-tt1[:,0]);a=np.linalg.norm(n0,axis=1);b=np.linalg.norm(n1,axis=1)
   assert np.min(a)>1.e-15 and np.min(b)>1.e-15
   # Deliberately narrowed buried cap can be smaller; true exposed tube
   # side area and normals remain physical, not hidden by global shrink.
   cap=np.all(prox[q],axis=1);mr=float(np.min((b/a)[~cap]));dt=float(np.min(np.sum(n0*n1,axis=1)/(a*b)))
   minarea=min(minarea,mr);mindot=min(mindot,dt)
   if mr<.25 or dt<.45:return None,dict(reason='candidate proximal tube triangle deformation exceeded source bounds',sample=kind[po],fan=f,actual_min_noncap_area_ratio=mr,actual_min_normal_dot=dt)
   aa=tt1[i];bb=tt1[j];ok=np.all((aa.min(1)<=bb.max(1)+K['TOL'])&(bb.min(1)<=aa.max(1)+K['TOL']),axis=1);ii=i[ok];jj=j[ok];checked+=len(ii)
   if not len(ii):continue
   h=K['sat'](tt1[ii],tt1[jj]);ii=ii[h];jj=jj[h]
   if not len(ii):continue
   h0=K['sat'](tt0[ii],tt0[jj]);oldhits+=int(h0.sum());ii=ii[~h0];jj=jj[~h0]
   if not len(ii):continue
   # Intentional root junction only at true central rachis + actual
   # narrowed first cap/side triangle, or two paired proximal tube roots
   # whose NEW intersection is wholly embedded in actual rachis skin.
   root_skin_cache={}
   for m,n in zip(ii,jj):
    central=(g[m]==-1 and bas[n])or(g[n]==-1 and bas[m]);siblings=(g[m]>=0 and g[n]>=0 and g[m]//2==g[n]//2 and g[m]!=g[n]and bas[m]and bas[n])
    allow=central
    if siblings:
     contact=K['contact_points'](tt1[m],tt1[n]);allow=bool(len(contact)and np.max(skin(contact))<2.e-5)
    # Real leaflet root insertion is an anatomical junction, not a
    # collision. V1/V2 demonstrated actual tube-to-native-leaflet near
    # basal-anchor contacts (2–6% blade length in measured source).
    # Accept ONLY same exact pinna, its actual tube, an actual leaflet
    # root triangle, all new contact points at the blade insertion, and
    # an independently signed root anchor seat in both genuine tube
    # surface fans. Any new blade-area/other-pinna contact remains held.
    if not allow and g[m]==g[n] and g[m]>=0:
     idx=int(g[m]);s,e=rows[idx];a,b=q[m],q[n]
     if np.all(b<s+12):a,b=b,a;m0,n0=n,m
     else:m0,n0=m,n
     if np.all(a<s+12) and np.all(b>=s+12):
      o=s+12+((int(b[0])-s-12)//7)*7
      if o in b and np.all((b>=o)&(b<o+7)):
       p=new[o].astype('f8');blade=new[o:o+7].astype('f8');length=float(np.max(np.linalg.norm(blade-p,axis=1)))
       contact=K['contact_points'](tt1[m0],tt1[n0]);fraction=float(np.max(np.linalg.norm(contact-p,axis=1))/length) if len(contact) else math.inf
       if (idx,o) not in root_skin_cache:
        root_skin_cache[idx,o]=float(max(distance(p[None],new[fa[np.all((fa>=s)&(fa<s+12),axis=1)]].astype('f8'))[0]for fa in fan))
       signed=root_skin_cache[idx,o]
       if fraction<=.08 and signed<=5.e-5:
        allow=True;blade_intent+=1;max_blade_contact_distance_fraction=max(max_blade_contact_distance_fraction,fraction);blade_root_max_signed=max(blade_root_max_signed,signed)
    if not allow:return None,dict(reason='new unintended actual donor triangle contact',sample=kind[po],fan=f,triangle_pair=[int(m),int(n)],actual_native_point_indices=[q[m].tolist(),q[n].tolist()],actual_native_pinna_ids=[int(g[m]),int(g[n])],actual_basal_flags=[bool(bas[m]),bool(bas[n])])
    intent+=1
  counts.append(checked)
 return dict(actual_sample_count=len(kind),actual_early_sample_count=len(phases),actual_old_later_fold_samples=0 if oldkey is None else 65,actual_narrow_triangle_pair_checks_by_fan=counts,actual_old_contact_retained_or_reduced_pair_count=oldhits,actual_new_intended_root_rachis_or_leaflet_joins_count=intent,actual_new_intended_true_same_pinna_leaflet_root_joins=blade_intent,actual_max_intended_new_leaflet_contact_fraction_of_actual_blade_length=max_blade_contact_distance_fraction,actual_worst_intended_true_leaflet_root_signed_tube_skin_m=None if blade_intent==0 else blade_root_max_signed,actual_unintended_new_contact_count=0,actual_min_noncap_area_ratio=minarea,actual_min_all_triangle_normal_dot=mindot,actual_max_original_rigid_pinna_hinge_distance_error_m=maxrigid,actual_max_native_leaflet_root_relative_length_error_m=maxblade),None

def main(base,sp):
 folder=base/'structural-realism/actual-juvenile-compound-leaf-development-source-study'
 path=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json');assert sha(path)==PINS[sp]
 data=read(path);actors0,actualphase=actors(data)
 kp=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 dp=base/'structural-realism/persian-v42-bare-union-source-audit/verify_primary_cap_seating_all_integer_interstage.py';assert sha(dp)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8';NS={'np':np,'math':math};fs=[n for n in ast.parse(dp.read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='batch_distance'];assert len(fs)==1;exec(compile(ast.Module(body=fs,type_ignores=[]),dp.name,'exec'),NS)
 out=[]
 for d in data['actual_native_original_young_donors']:
  var=d['variant'];V,F,rows,vg,prox,C,skin,seat=parse(d,K,NS['batch_distance']);oldkey=None
  if sp=='silk':
   ks=d['actual_native_shape_key_targets'];oldkey=np.asarray(ks[1]['actual_vertices_xyz_float32_m'],dtype='f4');assert hd(oldkey)==ks[1]['sha256']and np.array_equal(np.asarray(ks[0]['actual_vertices_xyz_float32_m'],dtype='f4'),V)
   for a,e in rows:assert np.array_equal(oldkey[a:a+12],V[a:a+12])
  ph=np.unique(np.r_[np.array(sorted(actualphase[var]),dtype='f4'),np.linspace(0.,1.,65,dtype='f4')]);trials=[];accepted=None
  for angle in ((.26,)if sp=='silk'else(.22,)):
   off,pivot,axis,amp,meta=vecfields(V,rows,vg,C,skin,seat,angle)
   # V5 physically rooted separate opposed seats, but its terminal
   # pair actual side triangles fell below unchanged .25 area gate.
   # Selectively preserve the complete original terminal opposed pair
   # (all cap, tube and blade vertices, old seasonal/scale/shape key).
   # The remaining independently viable true correction is evaluated
   # by the full original local contact and area proof, never accepted
   # merely on the measured endpoint.
   held=set()
   for j in range(0,len(rows),2):
    if min(meta[j]['actual_candidate_cap_radius_ratio'],meta[j+1]['actual_candidate_cap_radius_ratio'])<.25:
     for i in (j,j+1):
      a,b=rows[i];off[a:b]=0.;amp[a:b]=0.;pivot[a:b]=0.;axis[a:b]=[0.,1.,0.];held.add(i)
      meta[i]['actual_source_preserved_entire_old_pinna_due_to_paired_area_gate']=True
      meta[i]['actual_effective_candidate_cap_signed_skin_m']=meta[i]['actual_old_root_cap_and_center_signed_skin_m'][:4]
    else:
     for i in (j,j+1):meta[i]['actual_source_preserved_entire_old_pinna_due_to_paired_area_gate']=False
   assert held and held==set(range(len(rows)-2,len(rows)))
   ok,bad=prove(V,oldkey,F,vg,prox,rows,skin,off,pivot,axis,amp,meta,ph,K,NS['batch_distance']);trials.append(dict(candidate_max_pinna_angle_rad=angle,source_proof=ok,held_actual_failure=bad))
   print(sp,var,angle,'PASS'if ok else bad,flush=True,file=sys.stderr)
   if ok:
    accepted=dict(actual_original_position_sha256=hd(V),actual_full_point_collar_delta_sha256=hd(off),actual_full_point_pivot_sha256=hd(pivot),actual_full_point_axis_sha256=hd(axis),actual_full_point_young_angle_sha256=hd(amp),actual_all_original_pinna_root_rows=meta,actual_chosen_young_angle_rad=angle,actual_entire_old_terminal_pinna_ids_held=sorted(held),actual_independently_corrected_proximal_pinna_ids=[i for i in range(len(rows))if i not in held],actual_old_leaf_actor_origin_main_rachis_exact=True,actual_original_mature_pinna_spread_internal_shape_except_true_cap_exact_relative=True,actual_source_field_arrays=dict(collar_delta=off.tolist(),pivot=pivot.tolist(),axis=axis.tolist(),young_angle=amp.tolist()),actual_source_proof=ok);break
  out.append(dict(variant=var,native_donor_name=d['native_donor_name'],actual_future_source_acceptance=accepted,actual_distinct_candidate_trials=trials,actual_old_source_preserved_if_held=accepted is None))
 print(json.dumps(dict(scope='Actual stock-proven existing young compound donors and 51 old juvenile leaf actors. Same original donor local geometry, actual old attachment origin and main rachis, source coherently seats genuinely detached complete original pinnae and their buried first caps, and gradually unfolds original blade/pinna groups. Dense early and old Silk later fold local data samples, not full scene collision or native appearance proof. Prior exact old master unchanged.',species_slug=sp,parent_sha256=data['source_parent_sha256'],source_actual_input_sha256=PINS[sp],actual_original_young_actors=actors0,actual_original_donor_rows=out,actual_no_native_execution=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PINS;main(Path(sys.argv[1]),sys.argv[2])
