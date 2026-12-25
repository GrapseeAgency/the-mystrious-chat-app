"""Exact V4 native action/array diagnosis and additive early parent-supported growth plan.
Read-only --inspect-only. Optional root-reviewed --materialize writes only small fresh pure data/receipt.
No Blender/native launch. Retained absolute shape-key arrays are never modified.
"""
from pathlib import Path
import ast,hashlib,struct,math,re,json,sys
import zstandard as z
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(a):return hashlib.sha256(a).hexdigest()
assert len(sys.argv) in (5,6) and sys.argv[1]in ('--inspect-only','--materialize')
mode=sys.argv[1];p=Path(sys.argv[2]);helper=Path(sys.argv[3]);archive=Path(sys.argv[4]);out=Path(sys.argv[5])if len(sys.argv)==6 else None
assert (mode=='--inspect-only' and out is None)or(mode=='--materialize'and out is not None and out.parent.is_dir()and not out.exists()and not out.is_symlink())
MASTER='bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28'
AUTHOR='0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe'
ARRAYS='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
assert sha(p)==MASTER and sha(p.with_suffix('.author.json'))==AUTHOR and sha(archive)==ARRAYS
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
A=json.loads(p.with_suffix('.author.json').read_text());W=A['stable_axis_history'];assert len(W)==576
sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ('blocks','dnabytes','sdna','seek_unpack')]
assert len(sel)==4;exec(compile(ast.Module(body=sel,type_ignores=[]),'pure-pinned-sdna-helper','exec'))
raw,_=seek_unpack(p.read_bytes());bs=blocks(raw);T={v['type']:v for v in sdna(dnabytes(raw,bs))}
byaddr={b['addr']:b for b in bs if b['addr']}
def val(b,t,f,fmt='<Q'):return struct.unpack_from(fmt,raw,b['off']+t['fields'][f]['offset'])[0]
def name(b,t,field):
 x=t['fields'][field];return bytes(raw[b['off']+x['offset']:b['off']+x['offset']+x['bytes']]).split(b'\0')[0].decode('utf8')
OB,ID,AD,AC,FC,BZ=(T[k]for k in ('Object','ID','AnimData','bAction','FCurve','BezTriple'))
objs={name(b,ID,'name[66]')[2:]:b for b in bs if b['index']==OB['index']and b['code']==b'OB\0\0'}
assert BZ['sdna_size']==72 and BZ['fields']['vec[3][3]']['offset']==0 and BZ['fields']['ipo']['offset']==48
def allcurves(o):
 assert val(o,OB,'*parent')==0
 ad=byaddr[val(o,OB,'*adt')];act=byaddr[val(ad,AD,'*action')];assert val(act,AC,'layer_array_num','<i')==0
 ptr=val(act,AC,'curves');r={}
 while ptr:
  fc=byaddr[ptr];path=byaddr[val(fc,FC,'*rna_path')];s=bytes(raw[path['off']:path['off']+path['length']]).split(b'\0')[0].decode()
  num=val(fc,FC,'totvert','<i');b=byaddr[val(fc,FC,'*bezt')];assert b['length']==num*BZ['sdna_size']
  ks=np.array([(*struct.unpack_from('<ff',raw,b['off']+j*72+12),float(raw[b['off']+j*72+48]))for j in range(num)],dtype='f8')
  r[(s,val(fc,FC,'array_index','<i'))]=ks;ptr=val(fc,FC,'*next')
 return r
F=np.arange(1,841,dtype='f8');MID=np.arange(1,840.01,.5,dtype='f8')
def cv(c,f=F):
 if np.all(c[:,2]==0):return c[np.clip(np.searchsorted(c[:,0],f,side='right')-1,0,len(c)-1),1]
 assert np.all(c[:,2]==1)
 return np.interp(f,c[:,0],c[:,1])
def lerp(x,t):
 r=t*(x.shape[1]-1);j=min(x.shape[1]-2,int(r));return x[:,j]*(1-(r-j))+x[:,j+1]*(r-j)
def vec_interp(x,y,f):return np.column_stack([np.interp(f,x,y[:,j])for j in range(y.shape[1])])
def ring_interp(keys,f):
 dates,v=keys
 j=np.clip(np.searchsorted(dates,f,side='right')-1,0,len(dates)-2);k=j+1
 t=np.clip((f-dates[j])/(dates[k]-dates[j]),0,1)[:,None,None,None]
 return v[j].astype('f8')*(1-t)+v[k].astype('f8')*t
def ring_metrics(keys,f):
 v=ring_interp(keys,f);c=v.mean(axis=2)
 rr=np.sqrt(np.mean(np.sum((v-c[:,:,None,:])**2,axis=3),axis=2))
 length=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(axis=1)
 return c,rr,length
CUR={i:allcurves(objs[w['native_object']])for i,w in enumerate(W)}
ACT=np.array([cv(c['hide_render',0])<.5 for c in CUR.values()])
assert all(np.array_equal(cv(c['hide_render',0]),cv(c['hide_viewport',0]))for c in CUR.values())
for i,w in enumerate(W):
 assert np.array_equal(ACT[i],F>=w['born'])
 assert set(CUR[i]) in ({('hide_render',0),('hide_viewport',0)},{('hide_render',0),('hide_viewport',0),*((('color',j)for j in range(4)))})
with np.load(archive,allow_pickle=False)as data:
 KEYS={i:(data['axis_%04d_dates'%i],data['axis_%04d_rings'%i])for i in range(576)}
assert sum(len(a)for a,b in KEYS.values())==22731
C={};R={};L={}
for i,k in KEYS.items():C[i],R[i],L[i]=ring_metrics(k,F)
def seat(i):
 w=W[i];q=w['parent'];station=0. if 'root toe'in w['native_object']else w['parent_station']
 return q,station
prior_bad=[];prior_gaps=[];premature_organs=[]
for i in range(1,576):
 q,t=seat(i)
 missing=ACT[i]&~ACT[q]
 gap=np.maximum(0.,np.linalg.norm(C[i][:,0]-lerp(C[q],t),axis=1)-lerp(R[q],t))
 live=ACT[i]&ACT[q]&(L[i]>=.001)
 if np.any(missing):
  at=np.flatnonzero(missing)
  prior_bad.append(dict(axis=i,parent=q,first=int(at[0]+1),last=int(at[-1]+1),count=len(at),max_arc_mm=float(1000*L[i][missing].max()),max_hidden_parent_gap_mm=float(1000*gap[missing].max())))
 if np.any(live&(gap>.002)):
  at=np.flatnonzero(live&(gap>.002))
  prior_gaps.append(dict(axis=i,parent=q,first=int(at[0]+1),last=int(at[-1]+1),count=len(at),max_gap_mm=float(1000*gap[at].max())))
assert [(x['axis'],x['parent'])for x in prior_bad]==[(181,174),(184,174),(299,296),(342,341),(533,257),(555,333),(568,417)]
assert sum(x['count']for x in prior_bad)==407 and len(prior_gaps)==145 and sum(x['count']for x in prior_gaps)==849
# Native world transform correction. All source meshes, vertex data, absolute
# keys and their original eval_time actions remain exactly intact.
G={};T0={};WC={};WR={};WL={};BIRTH={};KNOTS={};rows=[];data_out={}
for i,w in enumerate(W):
 fixed=(i==0 or 'root toe'in w['native_object'])
 if fixed:
  G[i]=np.ones(len(F));T0[i]=np.zeros((len(F),3));BIRTH[i]=w['born']
 else:
  q,t=seat(i);old_seat=lerp(C[q],t);pr=lerp(WR[q],t)
  supported=lerp(WC[q],t)
  meaningful=np.flatnonzero(L[i]>=.001);assert len(meaningful)>0
  # Do not advance the inherited birth. The anomalous fallback birth1 only
  # becomes a real last-order twig when its actual old length first emerges.
  earliest=max(w['born'],BIRTH[q]+1,int(meaningful[0]))
  eligible=np.flatnonzero((F>=earliest)&(F>BIRTH[q])&(WL[q]>=.001)&(pr>=1.e-6))
  assert len(eligible)>0
  born=int(F[eligible[0]]);assert born<=445,(i,born)
  BIRTH[i]=born
  span=min(12,451-born);assert span>=6
  u=np.clip((F-born)/span,0.,1.);g=u*u*(3.-2.*u)
  d=C[i][:,0]-old_seat;norm=np.linalg.norm(d,axis=1)
  # Retain each old collar offset if safely inside actual parent; trim only
  # its unsupported component. Relax interior safety factor to 1 by mature
  # handoff, where exact original structural wood is restored.
  relax=np.clip((F-435)/16.,0.,1.)
  cap=pr*(.82+.18*relax);off=d*np.minimum(1.,cap/np.maximum(1.e-12,norm))[:,None]
  loc=supported+off-g[:,None]*C[i][:,0]
  g[F>=451]=1.;loc[F>=451]=0.
  # Actual stored Blender action knots are float32. Sparse hidden history:
  # one zero-size seed, exact integer visible-growth keys to f451, then hold.
  idx=np.r_[0,np.arange(born-1,451,dtype='i4'),839];assert len(np.unique(idx))==len(idx)
  dates=F[idx].astype('<i4');sc=g[idx].astype('<f4');lo=loc[idx].astype('<f4')
  assert np.array_equal(sc[[0,1,-2,-1]],[0.,0.,1.,1.])
  assert np.all(lo[-2:]==0.)
  g=np.interp(F,dates,sc);loc=vec_interp(dates,lo,F)
  G[i]=g;T0[i]=loc;KNOTS[i]=(dates,sc,lo)
  key='axis_%04d'%i
  data_out[key+'_dates']=dates;data_out[key+'_uniform_scale']=sc;data_out[key+'_location']=lo
  rows.append(dict(axis=i,parent=q,prior_born_frame=w['born'],supported_zero_size_birth_frame=born,opening_span_frames=span,
   retained_shape_key_count=len(KEYS[i][0]),dates=dates.tolist(),actual_float32_scales_sha256=h(sc.tobytes()),actual_float32_locations_sha256=h(lo.tobytes())))
 WC[i]=G[i][:,None,None]*C[i]+T0[i][:,None,:];WR[i]=G[i][:,None]*R[i];WL[i]=G[i]*L[i]
assert len(rows)==569
assert all(BIRTH[i]>=W[i]['born']for i in range(576))
def check_attachment(f,C0,R0,L0,worldC,worldR,worldL):
 max_gap=0.;bad=[];count=0;max_f=0;max_axis=0
 for i in range(1,576):
  q,t=seat(i);live=f>=BIRTH[i]
  # All newly visible child geometry is genuinely zero at hinge, never
  # hidden finite geometry. A visible nonzero branch must have live parent.
  visible_geom=live&(worldL[i]>1.e-8)
  if np.any(visible_geom&(f<BIRTH[q])):bad.append(i)
  gap=np.maximum(0.,np.linalg.norm(worldC[i][:,0]-lerp(worldC[q],t),axis=1)-lerp(worldR[q],t))
  v=np.where(visible_geom,gap,0.);k=int(np.argmax(v))
  if float(v[k])>max_gap:max_gap=float(v[k]);max_axis=i;max_f=float(f[k])
  count+=int(np.count_nonzero(visible_geom))
 return dict(max_native_axis_seat_gap_m=max_gap,worst_axis=max_axis,worst_frame=max_f,visible_axis_frame_pairs=count,unsupported_parent_axes=bad)
integer=check_attachment(F,C,R,L,WC,WR,WL)
assert not integer['unsupported_parent_axes'] and integer['max_native_axis_seat_gap_m']<.001,integer
# All original mature geometry remains bit-identical as an input and same
# world transform identity; early actions are new, never replace a KeyBlock.
assert all(np.array_equal(G[i][450:],np.ones(390))and np.all(T0[i][450:]==0.)for i in range(576))
# Subframe midpoint check with actual linearly interpolated native shape and
# independently linearly interpolated planned native float32 object curves.
MC={};MR={};ML={};MWC={};MWR={};MWL={}
for i,k in KEYS.items():
 c,r,l=ring_metrics(k,MID)
 MC[i]=c;MR[i]=r;ML[i]=l
 if i in KNOTS:
  dates,sc,lo=KNOTS[i];g=np.interp(MID,dates,sc);loc=vec_interp(dates,lo,MID)
 else:g=np.ones(len(MID));loc=np.zeros((len(MID),3))
 MWC[i]=g[:,None,None]*c+loc[:,None,:];MWR[i]=g[:,None]*r;MWL[i]=g*l
half=check_attachment(MID,MC,MR,ML,MWC,MWR,MWL);assert not half['unsupported_parent_axes'] and half['max_native_axis_seat_gap_m']<.004,half
# Existing real organ local action curves retain exact geometry and all adult
# dates. In the native derivative, bind each actor to its actual wood
# object with identity parent-inverse so the new world transform carries both
# location and growth. Gate only old premature hide_render/viewport runs.
organs=[];org_max=0.;org_count=0;new_gate_count=0
for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 for w in A[key]:
  i=w['axis'];c=allcurves(objs[w['name']]);visibility=cv(c['hide_render',0])<.5
  assert np.array_equal(cv(c['hide_render',0]),cv(c['hide_viewport',0]))
  oldscale=np.column_stack([cv(c['scale',j])for j in range(3)])
  oldloc=np.column_stack([cv(c['location',j])for j in range(3)])
  old_bad=visibility&(np.max(oldscale,axis=1)>0.)&~ACT[i]
  if np.any(old_bad):
   q=np.flatnonzero(old_bad);premature_organs.append(dict(name=w['name'],kind=kind,axis=i,count=len(q),max_scale=float(np.max(oldscale[old_bad]))))
  new_vis=visibility&(F>=BIRTH[i]);new_world_scale=oldscale*G[i][:,None]
  effective=new_vis&(np.max(new_world_scale,axis=1)>0.)
  assert not np.any(effective&(F<BIRTH[i]))
  target=lerp(WC[i],w['station']);actual=oldloc*G[i][:,None]+T0[i]
  err=np.linalg.norm(target-actual,axis=1)
  if np.any(effective):
   org_max=max(org_max,float(err[effective].max()));org_count+=int(np.count_nonzero(effective))
  changed=not np.array_equal(new_vis,visibility)
  if changed:
   fi=[0]+[j for j in range(1,len(F))if new_vis[j]!=new_vis[j-1]]
   # Every changed visibility key must represent true zero-world-scale
   # (including original organ zero-size hinges retained after maturation).
   for j in fi[1:]:
    assert np.max(new_world_scale[j])==0.,(w['name'],int(F[j]))
   new_gate_count+=1
  else:fi=[]
  gate=[[int(F[j]),float(not new_vis[j])]for j in fi]
  organisms=dict(name=w['name'],axis=i,kind=kind,old_render_visibility_key_sha256=h(c['hide_render',0][:,:2].astype('<f4').tobytes()),replacement_constant_hide_knots=gate)
  organs.append(organisms)
assert len(organs)==4607 and len(premature_organs)==483 and sum(x['count']for x in premature_organs)==3439
assert org_max<5.e-5,org_max
proof=dict(scope='Actual compressed native V4 object action SDNA and exact 22731 corrected KeyBlock arrays. Pure candidate native world transform actions; no Blender save, visual or independent native acceptance. Exact V4 stored geometry and f451+ mature world poses remain unchanged. Source author must preserve native object/mesh/key identity and verify actual world pose after parenting.',
 prior_master_sha256=MASTER,prior_author_sha256=AUTHOR,prior_exact_corrected_key_archive_sha256=ARRAYS,
 prior_hidden_parent_axisframes=sum(x['count']for x in prior_bad),prior_hidden_parent_axes=prior_bad,
 prior_visible_parent_gap_axes_over_2mm=len(prior_gaps),prior_visible_parent_gap_axisframes_over_2mm=sum(x['count']for x in prior_gaps),
 prior_largest_visible_parent_gap_mm=max(x['max_gap_mm']for x in prior_gaps),
 prior_premature_nonzero_organ_actors=len(premature_organs),prior_premature_nonzero_organ_axisframes=sum(x['count']for x in premature_organs),
 corrected_native_object_transform_axes=len(rows),actual_float32_transform_knots=sum(len(x[0])for x in KNOTS.values()),
 zero_size_opening_hinge_count=len(rows),max_new_birth_frame=max(BIRTH.values()),age_delay_axis_count=sum(BIRTH[i]>W[i]['born']for i in BIRTH),
 max_age_delay_frames=max(BIRTH[i]-W[i]['born']for i in BIRTH),integer_frame_check=integer,midpoint_frame_check=half,
 all_prior_native_shape_keys_retained=22731,all_mature_integer_transforms_identity=True,organ_actors_to_bind_to_actual_wood=4607,
 organs_needing_premature_visibility_gate_change=new_gate_count,all_native_local_organ_meshes_and_action_location_scale_retained=True,
 pure_visible_nonzero_organ_world_seat_checks=org_count,maximum_pure_organ_world_seat_residual_m=org_max)
print(json.dumps(proof,ensure_ascii=False,indent=2),flush=True)
if mode=='--materialize':
 out.mkdir(mode=0o700)
 target=out/'persian-v41-actual-emergence-transform-curves.npz'
 with target.open('xb')as f:np.savez(f,**data_out)
 with np.load(target,allow_pickle=False)as check:
  assert set(check.files)==set(data_out) and all(np.array_equal(check[n],x)for n,x in data_out.items())
 receipt=dict(proof,actual_transform_archive_sha256=sha(target),actual_transform_archive_bytes=target.stat().st_size,
   source_script_sha256=sha(Path(__file__)),axis_curves=rows,organ_parent_and_gate_plan=organs)
 with (out/'persian-v41-actual-emergence-receipt.json').open('x')as f:f.write(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print('EXACT PURE ADDITIVE TRANSFORM DATA',sha(target),target.stat().st_size,sha(out/'persian-v41-actual-emergence-receipt.json'),flush=True)
assert sha(p)==MASTER and sha(p.with_suffix('.author.json'))==AUTHOR and sha(archive)==ARRAYS
