"""Derive a bounded visual lag from the exact held pod hinge motion."""
from pathlib import Path
import json,numpy as np,math,hashlib,statistics,os
P=Path(os.getenv('POD_SURVEY','tmp/pod-survey.json'))
a=json.loads(P.read_text())
assert a['master_sha256']=='828dd4e017e80349c2296a08449b7b04be01a9896b72fa158d7b7a1a97e693b7'
T=np.array(a['range'],dtype=float); assert np.all(np.diff(T)==1)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def filtered(a):
 weights=np.array([1,4,6,4,1],dtype=float)/16.
 return np.stack([np.convolve(np.pad(a[:,j],(2,2),mode='edge'),weights,mode='valid')for j in range(a.shape[1])],axis=1)
def scrub(R):
 q,s,r=np.linalg.svd(R)
 R=q@r
 assert np.linalg.det(R)>.9
 return R
def smooth(u):
 u=np.clip(u,0.,1.);return u*u*(3.-2.*u)
def seed(n):
 return int.from_bytes(hashlib.sha256(n.encode()).digest()[:2],'little')/65535.
selected={}; skipped={}
for n,j in a['pods'].items():
 rec=j['timeline']; assert np.array_equal(T,[q['f']for q in rec])
 safe=j['mature_window_candidate_stop']; first=j['supported_mode_start']
 if safe-first<18 or any(np.linalg.norm([*j['initial_delta_pose'][0],*j['initial_delta_pose'][1]])>1.e-7 for _ in [0]):
  skipped[n]='short eligible developmental interval or original delta transform not neutral';continue
 samples=[q for q in rec if 'native_far_points' in q and first-3<=q['f']<=safe+3]
 if not samples:
  skipped[n]='no evaluated native surface witness in the anchored interval';continue
 f=min(samples,key=lambda q:abs(q['f']-(first+safe)*.5))
 r=np.asarray(f['native_far_points'],dtype=float)
 V=np.mean(r,axis=0)
 L=float(np.linalg.norm(V))
 if not .026<L<.37 or max(np.linalg.norm(r,axis=1))>.38:
  skipped[n]='ambiguous pod body axis/extent';continue
 pd=np.asarray(f['anchor_7']);anchor=float(max(np.linalg.norm(pd,axis=1)))
 if anchor>.02:
  skipped[n]='closest native upper points do not reliably reach the original hinge';continue
 radius=min(max(.0023,anchor+.0006),.018)
 taper=max(.005,min(.035,L*.168))
 R0=scrub(f['world'])
 down=np.asarray(R0@V/L); active=(T>=first)&(T<=safe)
 H=np.array([z['origin']for z in rec]); R=np.asarray([z['world']for z in rec]); 
 local=np.array([scrub(z['parent_relative_orientation'])for z in rec])
 s0=local[np.flatnonzero(active)[0]]
 d=np.arccos(np.clip((np.einsum('ijk,ijk->i',local,np.broadcast_to(s0,local.shape))-1.)/2.,-1.,1.))
 max_local_deg=float(np.degrees(max(d[active])))
 if max_local_deg>.045 or j['old_motion_before_first_kernel']:
  skipped[n]='has native independent attached rotation or unclean inherited transform window';continue
 filt=filtered(H);der=filtered(np.gradient(np.gradient(filt,axis=0),axis=0))*30**2
 max_speed=float(np.max(np.linalg.norm(np.gradient(filt,axis=0)[active]*30.,axis=1)))
 if np.max(np.linalg.norm(der[active],axis=1))<.003:
  skipped[n]='support barely moves in this interval';continue
 # Support acceleration is observed. The damped visual response is authored.
 # It is intentionally not a species-specific or field-measured load curve.
 stationary=np.cross(np.broadcast_to(down,H.shape),-der)/L
 S=seed(n);frequency=math.sqrt(9.81/L)*(.80+.294*S);damping=.37+.16*seed(n+' damp')
 i0=max(1,int(np.searchsorted(T,first))-2);i1=min(len(T)-1,int(np.searchsorted(T,safe))+2)
 q=np.zeros(3);v=np.zeros(3);poses=[]; A=[]; raw=[]
 max_voxel=max(np.max(np.linalg.norm(r,axis=1)),L)
 hard_limit=min(math.radians(3.3),.0087/max_voxel)
 for i in range(i0,i1+1):
  for j0 in range(4):
   dt=1/120.;f0=j0/4.;force=(stationary[i-1]*(1-f0)+stationary[i]*f0)
   acc=force - 2*damping*frequency*v - frequency**2*q
   v+=acc*dt;q+=v*dt
  t=T[i]
  R1=scrub(R[i]);r0=R1.T@q
  raw.append((float(t),r0.copy()))
 for t,r0 in raw:
  phase=float((t-first)/(safe-first));gate=float(smooth(phase/.22)*smooth((1.-phase)/.34))
  norm=float(np.linalg.norm(r0))
  # Below the tissue's original scale the pulse only *can* build from zero.
  # It then fades well before the original seed kernel visibility or opening.
  strength=(.53+.32*S)
  tilt=r0*hard_limit*math.tanh(norm*strength/hard_limit)/norm*gate if norm>1e-12 and gate else np.zeros(3)
  o=round(float(np.linalg.norm(tilt)),8)
  poses.append([int(t),*[round(float(z),9)for z in tilt]])
  A.append(o)
 # Pin literal zero at each raw fractional biological guard. Integer samples
 # alone can otherwise leak a tiny gesture before the first live tissue.
 k={r[0]:r for r in poses if abs(r[0]-first)>=.0625 and abs(r[0]-safe)>=.0625}
 for gate in (first,safe):k[gate]=[gate,0.,0.,0.]
 original=poses;poses=sorted(k.values(),key=lambda x:x[0])
 assert np.diff(np.array([x[0] for x in poses],dtype=np.float32)).min()>=.0624
 if max(A)<0.003:
  skipped[n]='constant or too slight projected response';continue
 assert max(A)<=hard_limit+1e-7 and poses[0][1:]==[0]*3 and poses[-1][1:]==[0]*3
 assert safe<=j['earliest_kernel']-3 and safe<=j['inherited_split']-8
 i=int(np.argmax(A));amp=max(A)
 overlap=[p[0]for p in poses if p[1:]!=[0]*3]
 assert overlap and min(overlap)>first and max(overlap)<safe
 selected[n]=dict(name=n,parent=j['parent'],baseline_max_parent_local_delta_degrees=max_local_deg,shell=j['shell'],seed_names=[x['name'] for x in j['seed_bindings']],
    raw_origin_excursion_max_mm=float(np.max(np.linalg.norm(H[active]-np.mean(H[active],axis=0),axis=1))*1e3),
    raw_hinge_speed_max_mm_per_second=max_speed*1e3,physical_length_proxy_mm=L*1000,pod_upper_radius_mm=radius*1000,pod_hinge_taper_mm=taper*1000,
    body_radius_model_mm=max_voxel*1000,first_developmental_observation=first,terminal_zero_before_kernel=safe,first_seed_visible=j['earliest_kernel'],split=j['inherited_split'],
    first_shell_visible=j['shell_first_visible'],frequency_radians_per_second=frequency,damping_ratio=damping,
    first_nonzero=min(overlap),last_nonzero=max(overlap),frames=poses,largest_tilt_degrees=math.degrees(amp),strongest_frame=original[i][0],
    rotation_body_displacement_proxy_mm=2*max_voxel*math.sin(amp*.5)*1e3)
summary=dict(survey_SHA256=sha(P),parent_sha256=a['master_sha256'],eligible=len(selected),skipped=skipped,
 date_span=[min(v['first_nonzero']for v in selected.values()),max(v['last_nonzero']for v in selected.values())],
 donor_pods=selected,sense='Geometry-only independent visual lag while original support acceleration changes. Not environmental measurement; inactive before seeds become visible, the real native split or attached-to-free shell handoff.')
Path(os.getenv('TARE_PLAN_OUTPUT','tmp/pod-response-plan-v3.json')).write_text(json.dumps(summary,ensure_ascii=False,separators=(',',':'))+'\n')
print('HANGING PODS: actual native constraints and gravity-relative response',len(selected),len(skipped),summary['date_span'],flush=True)
print('median angle',statistics.median(x['largest_tilt_degrees']for x in selected.values()),'peak mm',max(x['rotation_body_displacement_proxy_mm']for x in selected.values()),flush=True)
print('original no-local active ranges',skipped,flush=True)
