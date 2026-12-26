"""Read-only exact mature terminal organ support/donor census. Use true
native local rachis/peduncle first-ring geometry and local visible scale
and location actions from actual stock-proven source. Compare to actual
parent branch material-station cross-section in exact native wood ring
archive. Not an image, biological species certification, or complete
organ blade collision test. No source changes/Blender.
"""
from pathlib import Path
import hashlib,json,sys,struct,math,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'jacaranda-v33-opaque-continued-bed-study';src=folder/'audit_actual_bed_and_camera_rays.py';kernel=folder/'opaque_continued_bed_kernel.py'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
assert sha(src)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'
s=src.read_text();split="\nauth=json.loads(ap.read_text());g=objs[ground]";assert s.count(split)==1
sys.argv=[str(src),str(base),slug,str(kernel)];G={};exec(compile(s.split(split)[0],src.name,'exec'),G)
raw=G['raw'];by=G['by'];val=G['val'];iv=G['ints'];seq=G['seq'];txt=G['txt'];objs=G['objs']
O,AD,AC,FC,ME,ID,CD,CL,KEY,KB=(G['T'][k]for k in ('Object','AnimData','bAction','FCurve','Mesh','ID','CustomData','CustomDataLayer','Key','KeyBlock'))
au=json.loads(G['ap'].read_text());W=au['stable_axis_history'];assert len(W)==(802 if slug=='jac'else 576)
archive=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
assert sha(archive)==('1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'if slug=='jac'else'2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
dates=np.array([451,474,510,534,558,594,630,666,702,738,774,810,840],dtype='f8')
def layer(m,dom,name,kind,dt,n):
 off=ME['fields'][dom]['offset'];q=by[val(m,CD,'*layers',shift=off)];rows=[]
 for j in range(iv(m,CD,'totlayer',off)):
  k=j*CL['sdna_size']
  if txt(q,CL,'name[68]',k)!=name:continue
  assert iv(q,CL,'type',k)==kind;b=by[val(q,CL,'*data',shift=k)];assert b['length']==(n*np.dtype(dt).itemsize+3)//4*4
  rows.append(np.frombuffer(raw,dtype=dt,count=n,offset=b['off']))
 assert len(rows)==1;return rows[0]
donors={};bad_donors={}
def donor(o):
 m=by[val(o,O,'*data')];n=txt(m,ID,'name[66]')[2:]
 if n in donors:return n,donors[n]
 if n in bad_donors:return n,None
 nv,nf,nl=[iv(m,ME,k)for k in ('totvert','totpoly','totloop')]
 v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);l=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4;off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off'])
 # Verify actual donor starts with a proper connected tube root, not
 # invent a ring from nearest arbitrary vertices or a petal mesh.
 first=l[off[0]:off[1]].tolist()
 if len(first)!=4 or first[:2]!=[0,1]or first[2]!=first[3]+1 or first[3]<3:
  bad_donors[n]=dict(reason='first native donor face not a verified basal tube',first_face=first);return n,None
 k=first[3]
 expected=[(j,(j+1)%k,k+(j+1)%k,k+j)for j in range(k)]
 actual=[tuple(l[off[j]:off[j+1]].tolist())for j in range(k)]
 if expected!=actual:
  bad_donors[n]=dict(reason='first donor side faces do not connect true ring order',actual_first_faces=actual);return n,None
 x=v[:k].astype('f8');c=x.mean(0);r=np.linalg.norm(x-c,axis=1)
 if np.linalg.norm(c)>1.e-6 or min(r)<=0:
  bad_donors[n]=dict(reason='verified tube ring not anchored at local donor origin',actual_first_ring_center_m=c.tolist());return n,None
 kp=val(m,ME,'*key');same=True;proof=[]
 if kp:
  key=by[kp]
  for block in seq(val(key,KEY,'block'),KB):
   b=by[val(block,KB,'*data')];assert b['length']==nv*12
   q=np.frombuffer(raw,dtype='<f4',count=k*3,offset=b['off']).reshape(-1,3);proof.append(hd(q));same&=np.array_equal(q,v[:k])
 if not same:
  bad_donors[n]=dict(reason='actual donor animated shape changes basal root ring, static radius not claimed',actual_key_ring_sha256=proof);return n,None
 q=dict(donor_name=n,actual_native_root_ring_vertices=k,actual_root_ring_xyz_m=x.tolist(),actual_local_base_center_m=c.tolist(),actual_local_base_min_max_radial_m=[float(min(r)),float(max(r))],actual_mesh_vertex_sha256=hd(v),actual_root_ring_sha256=hd(v[:k]),actual_all_native_shape_key_root_rings_unchanged=True,actual_root_shape_key_ring_sha256=proof)
 donors[n]=q;return n,q
def curves(o):
 ac=by[val(by[val(o,O,'*adt')],AD,'*action')];out={}
 for fc in seq(val(ac,AC,'curves'),FC):
  b=by[val(fc,FC,'*rna_path')];path=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode()
  if path not in ('scale','location','hide_render','hide_viewport'):continue
  k=iv(fc,FC,'array_index');n=iv(fc,FC,'totvert');a=by[val(fc,FC,'*bezt')];assert a['length']==n*72
  # Read exact FCurve key coords via strided SDNA buffer view.
  xy=np.ndarray((n,2),dtype='<f4',buffer=raw,offset=a['off']+12,strides=(72,4)).astype('f8')
  ipo=np.ndarray((n,),dtype='u1',buffer=raw,offset=a['off']+48,strides=(72,))
  assert np.all(np.diff(xy[:,0])>0)and np.isfinite(xy).all()
  if np.all(ipo==0):v=xy[np.clip(np.searchsorted(xy[:,0],dates,side='right')-1,0,n-1),1]
  else:assert np.all(ipo==1),(o['addr'],path,k,ipo.tolist());v=np.interp(dates,xy[:,0],xy[:,1])
  out[path,k]=v
 return out
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/float(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
children=collections.Counter(w['parent']for w in W);depth={}
for w in W:depth[w['id']]=0 if w['id']==0 else depth[w['parent']]+1
term={i for i in range(7,len(W))if not children[i]and depth[i]>=3}
wood={};owner={};radiusrows=[];visible_counts=collections.Counter();ratios=[];stationrows=collections.defaultdict(list);allkind=collections.defaultdict(list);missing=collections.Counter()
with np.load(archive,allow_pickle=False)as z:
 for i in sorted(term):
  d=z['axis_%04d_dates'%i];r=z['axis_%04d_rings'%i];v=np.stack([sample(d,r,f)for f in dates]);c=v.mean(2);rad=np.linalg.norm(v-c[:,:,None,:],axis=3);wood[i]=v
  oc=curves(objs[W[i]['native_object']]);g=oc['scale',0];assert all(np.array_equal(g,oc['scale',j])for j in(1,2))
  gate=oc['hide_render',0]<.5;assert np.array_equal(gate,oc['hide_viewport',0]<.5)
  handoff=474 if slug=='jac'else 451;phase=dates>=handoff
  assert np.all(g[phase]==1.) and np.all(gate[phase])and all(np.all(oc['location',j][phase]==0.)for j in range(3))
  owner[i]=(g,gate)
  radiusrows.append(dict(axis=i,actual_tip_radius_m_by_date=(np.sqrt(np.mean(rad[:,-1,:]**2,axis=1))*g).tolist(),actual_penultimate_radius_m_by_date=(np.sqrt(np.mean(rad[:,-2,:]**2,axis=1))*g).tolist(),actual_source_terminal_arc_m_by_date=(np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)*g).tolist(),actual_native_owner_size_by_date=g.tolist(),actual_native_owner_render_gate_by_date=gate.tolist()))
 for key,kind in [('leaf_anchor_witnesses','leaf'),('flower_anchor_witnesses','flower')]:
  for w in au[key]:
   i=w['axis']
   if i not in term or w['station']<.80:continue
   o=objs[w['name']];assert val(o,O,'*parent')==objs[W[i]['native_object']]['addr']
   n,p=donor(o)
   if p is None:missing[kind]+=1;continue
   c=curves(o);v=c['hide_render',0]<.5;assert np.array_equal(v,c['hide_viewport',0]<.5)
   sc=np.column_stack([c['scale',j]for j in range(3)]);loc=np.column_stack([c['location',j]for j in range(3)]);assert np.min(sc)>=0.
   # Actual owner gates and scale read from exact old native channels.
   # Jac f451 is a late juvenile control before actual mature f474.
   ownscale,owngate=owner[i];g=sc.max(1)*ownscale;live=v&owngate&(g>.06)
   if not live.any():continue
   vv=wood[i];x=w['station']*(vv.shape[1]-1);j=min(vv.shape[1]-2,int(x));u=x-j
   ring=vv[:,j]*(1-u)+vv[:,j+1]*u;ctr=ring.mean(1);rmax=np.linalg.norm(ring-ctr[:,None,:],axis=2).max(1)
   donorvec=np.asarray(p['actual_root_ring_xyz_m'])-np.asarray(p['actual_local_base_center_m'])
   actual_base=np.linalg.norm(donorvec[None,:,:]*sc[:,None,:],axis=2).max(1)*ownscale
   offset=np.linalg.norm(loc-ctr,axis=1)*ownscale
   rmax=rmax*ownscale
   assert np.min(rmax[live])>0.
   for kk in np.flatnonzero(live):
    ratio=float(actual_base[kk]/rmax[kk]);visible_counts[(kind,int(dates[kk]))]+=1
    allkind[kind].append(ratio)
    info=dict(axis=i,actor=w['name'],kind=kind,station=w['station'],frame=int(dates[kk]),actual_donor_name=n,actual_base_root_radial_extent_m=float(actual_base[kk]),actual_wood_station_max_radial_extent_m=float(rmax[kk]),actual_donor_to_wood_radial_extent_ratio=ratio,actual_native_local_actor_centerline_station_residual_m=float(offset[kk]))
    if ratio>1.5:ratios.append(info)
    if ratio>2. and w['station']>=.9:stationrows[i].append(info)
def quant(a):return np.quantile(a,[0,.1,.5,.9,.99,1]).tolist()if len(a)else None
radius=np.array([x['actual_tip_radius_m_by_date']for x in radiusrows])
# Keep per-axis real worst support witnesses and exact donor base dimensions
# rather than every repeated organ frame. Complete totals retained.
worst=[max(v,key=lambda x:x['actual_donor_to_wood_radial_extent_ratio'])for v in stationrows.values()]
out=dict(scope='Actual native source terminal donor basal-ring radius/wood station radius census of existing visible leaves and flowers at 13 real mature/seasonal dates. Physically measured model support ratio and centerline offset, not proof of actual biomechanical load or full plant photo realism. A donor larger than twig radius is an observed model mismatch to investigate, not itself a universal botanical law.',source_master_sha256=G['M'],source_author_sha256=G['A'],source_native_ring_archive_sha256=sha(archive),species=au['species'],actual_source_mature_and_late_juvenile_dates=dates.astype('i4').tolist(),actual_exact_existing_source_mature_owner_handoff_frame=474 if slug=='jac'else 451,actual_already_mature_owner_wood_visible_identity_all_terminal_axes_at_every_sample=True,actual_native_terminal_nonroot_axis_count=len(term),actual_native_terminal_tip_radius_quantiles_m_by_date=[quant(radius[:,j])for j in range(len(dates))],actual_terminal_axis_tip_below_0p1mm_counts_by_date=np.sum(radius<.0001,axis=0).tolist(),actual_terminal_axis_tip_below_0p25mm_counts_by_date=np.sum(radius<.00025,axis=0).tolist(),actual_native_rooted_leaf_flower_donor_rows=donors,actual_donor_source_not_verifiable=bad_donors,actual_unmeasured_eligible_organ_actor_counts=dict(missing),actual_mature_selected_nonzero_organ_actor_pose_count_by_kind_and_date={str(k[0])+':'+str(k[1]):v for k,v in sorted(visible_counts.items())},actual_root_donor_to_local_wood_radius_ratio_quantiles={k:quant(v)for k,v in allkind.items()},actual_observed_terminal_organ_pose_radial_ratio_over1p5_count=len(ratios),actual_distinct_terminal_axes_station_at_least0p9_ratio_over2=len(worst),actual_terminal_axis_worst_near_tip_support_rows=sorted(worst,key=lambda x:x['axis']),actual_worst_overall_support_rows=sorted(ratios,key=lambda x:-x['actual_donor_to_wood_radial_extent_ratio'])[:16],actual_all_existing_wood_source_terminal_summary_rows=radiusrows,actual_no_native_execution=True)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
