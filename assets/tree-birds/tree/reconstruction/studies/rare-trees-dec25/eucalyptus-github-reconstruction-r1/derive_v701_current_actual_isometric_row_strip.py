import json,hashlib,math
from pathlib import Path
import numpy as np
O=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-fresh-source-reconstruction-run1');C=O/'caches';R=json.load(open(O/'fresh-source-reconstruction-complete.json'));E={x['stage']+'/'+x['filename']:x for x in R['actual_outputs_exact']}
def get(n):
 b=(C/n).read_bytes();r=E[n];assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256'];return b
a=get('shell-v61/new-host-bound-cortical-shell-source.json');b=get('shell-v631/actual-refined-real-shell-source.json');rr=get('living-relief/new-cortex-day-relief-poses.f32');olds=json.loads(a);refs={x['patch_id']:x for x in json.loads(b)}
K=np.frombuffer(rr,'<f4').reshape(9,-1,3);u=23/45;bole=K[4].astype('f8')*(1-u)+K[5].astype('f8')*u
N,W,M=17,7,119
ids={1001875,1004161,1002483,1001761,1000884}
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def unit(v):q=np.linalg.norm(v,axis=-1,keepdims=True);assert np.all(q>1e-14);return v/q
def rot(v,k,t):
 return v*math.cos(t)+np.cross(k,v)*math.sin(t)+k*np.dot(v,k)*(1-math.cos(t))
def triang(faces,diag=0):
 out=[]
 for f in faces:
  if len(f)==3:out.append(f)
  elif len(f)==4:
   a,b,c,d=f;out.extend(((a,b,c),(a,c,d))if diag==0 else((a,b,d),(b,c,d)))
  else:out.extend((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
 return np.asarray(out,'i4')
def basis(r,x):
 ph=(r['phase']+203/365)%1;lift=float(sm((ph-.56)/.36))
 w=np.asarray(r['actual_host_bilinear_weights'],'f8');p0=np.einsum('ijk,ij->ik',bole[np.asarray(r['actual_host_four_vertex_indices'])],w);p1=np.einsum('ijk,ij->ik',bole[np.asarray(r['actual_opposite_four_vertex_indices'])],w);n=unit(p0-p1);full=p0+n*np.asarray(r['actual_exterior_offset_m'])[:,None];v=full+n*(np.asarray(r['actual_real_lift_max_m'])*lift)[:,None]
 I=np.asarray(x['actual_original_source_indices'],'i4');weights=np.asarray(x['actual_convex_source_weights'],'f8');cut=np.einsum('ijk,ij->ik',v[I],weights);half=len(cut)//2;assert np.array_equal(I[half:]-M,I[:half])and np.array_equal(weights[half:],weights[:half]);mid=((v[:M]+v[M:])*.5).reshape(N,W,3);pn=unit(v[M:]-v[:M]).reshape(N,W,3);budget=np.linalg.norm(v[:M]-full[:M],axis=1).reshape(N,W)
 return mid,pn,budget,cut,I,weights,lift
def transform(r,x,bb,amplitude):
 mid,pn,budget,cut,I,weights,lift=bb;h=len(cut)//2;side=1 if r['patch_id']%2 else -1;anchor=4 if side>0 else 2;cols=list(range(anchor,W))if side>0 else list(range(anchor,-1,-1));assert len(cols)==3
 cap=[];frames=[]
 for j in range(N):
  Q=mid[j,cols];seg=np.linalg.norm(np.diff(Q,axis=0),axis=1);s=seg.sum();T=unit(Q[1]-Q[0]);normal=unit(pn[j,anchor]-T*np.dot(pn[j,anchor],T));axis=unit(np.cross(T,normal));available=max(0.,float(budget[j].max()-budget[j,anchor]));q=min(math.pi,2*available/s)if s>.0015 and available>.0012 else 0.;gate=float(sm(j/2.5)*sm((N-1-j)/2.5));cap.append(q*gate);frames.append((Q,seg,s,axis))
 cap=np.asarray(cap);theta=cap.copy()
 for _ in range(2):
  conv=np.convolve(np.pad(theta,(1,1),mode='edge'),[.25,.5,.25],mode='valid');theta=np.minimum(cap,conv)
 theta*=amplitude;out=mid.copy();norm=pn.copy();grid_angle=np.zeros((N,W));err=0.
 for j,(Q,seg,s,axis) in enumerate(frames):
  if theta[j]<=1e-12:continue
  cum=0.;out[j,anchor]=Q[0]
  for i in range(len(seg)):
   t=(cum+seg[i]*.5)/s;ang=theta[j]*float(sm(t));d=Q[i+1]-Q[i];d2=rot(d,axis,ang)
   err=max(err,abs(np.linalg.norm(d2)-np.linalg.norm(d)));out[j,cols[i+1]]=out[j,cols[i]]+d2;cum+=seg[i]
   node=theta[j]*float(sm(cum/s));grid_angle[j,cols[i+1]]=node;norm[j,cols[i+1]]=rot(pn[j,cols[i+1]],axis,node)
 assert err<1e-12
 newmid=np.einsum('ijk,ij->ik',out.reshape(M,3)[I[:h]],weights[:h]);newpn=unit(np.einsum('ijk,ij->ik',norm.reshape(M,3)[I[:h]],weights[:h]));thickness=np.linalg.norm(cut[h:]-cut[:h],axis=1);v=np.concatenate((newmid-newpn*thickness[:,None]/2,newmid+newpn*thickness[:,None]/2))
 mov=np.any((grid_angle.reshape(M)[I[:h]]>1e-12)&(weights[:h]>0),axis=1);v[:h][~mov]=cut[:h][~mov];v[h:][~mov]=cut[h:][~mov];assert np.array_equal(v[:h][~mov],cut[:h][~mov])and np.array_equal(v[h:][~mov],cut[h:][~mov])
 thickerr=float(np.max(np.abs(np.linalg.norm(v[h:]-v[:h],axis=1)-thickness)));assert thickerr<1e-11
 surface=[];ratio=[];edge=[];flips=0
 for tri in triang(x['actual_refined_closed_faces']):
  if not(np.all(tri<h)or np.all(tri>=h)):continue
  if not np.any(mov[tri%h]):continue
  a,b,c=tri;u=np.cross(cut[b]-cut[a],cut[c]-cut[a]);w=np.cross(v[b]-v[a],v[c]-v[a]);before=np.mean(cut[tri%h+h]-cut[tri%h],axis=0);after=np.mean(v[tri%h+h]-v[tri%h],axis=0)
  if min(np.linalg.norm(u),np.linalg.norm(w),np.linalg.norm(after))<1e-14:flips+=1;continue
  xdot=float(np.dot(unit(u),unit(before)));ydot=float(np.dot(unit(w),unit(after)));ar=float(np.linalg.norm(w)/np.linalg.norm(u));surface.append(abs(ydot));ratio.append(ar)
  if xdot*ydot<=0 or abs(ydot)<.12 or ar<.15:flips+=1
  for a,b in zip(tri,np.roll(tri,-1)):
   if not mov[a%h] and not mov[b%h]:continue
   l0=np.linalg.norm(cut[a]-cut[b]);l1=np.linalg.norm(v[a]-v[b])
   if l0>1e-8:edge.append(float(l1/l0))
 assert surface and edge;ev=sum(not .65<=q<=1.35 for q in edge)
 return {'amplitude':amplitude,'physical_max_roll_deg':float(np.degrees(theta.max())),'actual_grid_cross_row_segment_length_error_m':err,'actual_refined_changed_pairs':int(sum(mov)),'edge_ratio_min':min(edge),'edge_ratio_max':max(edge),'edge_violations':int(ev),'paired_orientation_failures':flips,'min_projected_pair_dot':min(surface),'min_area_ratio':min(ratio),'max_area_ratio':max(ratio),'thickness_error_m':thickerr,'maximum_displacement_m':float(np.max(np.linalg.norm(v-cut,axis=1))),'candidate_sha256':hashlib.sha256(v.astype('<f8').tobytes()).hexdigest() if not ev and not flips else None,'local_candidate_pass':not ev and not flips}
rows=[]
for r in olds:
 if r['patch_id'] not in ids:continue
 x=refs[r['patch_id']];bb=basis(r,x);attempt=[];chosen=None
 for a in (1.,.85,.70):
  q=transform(r,x,bb,a);attempt.append(q)
  if q['local_candidate_pass']:chosen=q;break
 row={'patch_id':r['patch_id'],'actual_lift_fraction':bb[-1],'attempts':attempt,'selected':chosen};rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
print('FINAL',json.dumps({'scope':'Actual current day203 V701 row-strip exact segment isometric transform; five prior held physical V70 curls. Same local edge/stretch threshold and both surface orientation; no host/self/other/continuous/native acceptance.','candidate_rows':rows,'actual_local_candidate_pass_count':sum(x['selected'] is not None for x in rows),'native_eligible':False},sort_keys=True),flush=True)
