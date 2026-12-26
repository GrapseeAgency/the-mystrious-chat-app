"""Independent all-half-date actual native source pair replay and root seat.
Verify each proposed native curve payload, original source channels, same
donor geometry/material index, exactly one live shell, exact handoff
geometry, original unmodified local station root positions, old visible
green rise and dry later source. Local donor root seat only; no whole
fruit/other-branch collision claim or actual render.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3
B=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=B/'structural-realism';folder=root/'actual-seasonal-organ-continuity-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
src=folder/'derive_actual_same_site_fruit_single_shell_v1.py';assert sha(src)=='16d96ef28c33a0a8303e4beeefb61fe8b3f1aa65e7d3bd120fdfefa3b56cb77f'
qfile=folder/'actual-single-shell-v1-attempt1'/(slug+'.json');assert sha(qfile)=={'jac':'e1d27c254b5051f24a52d4d6c8e200d0bcd1be691333184b3cddcd17e1aa1f75','silk':'c48afc6dec4c25ac8a3fa974039c00fbfff3ebc7c748cb77e36be84960d629dd'}[slug]
q=json.loads(qfile.read_text());assert q['actual_selected_paired_sites']==(160 if slug=='jac'else 118)and not q['actual_old_overlapping_source_sites_held']
t=src.read_text();mark='\nrows=[];pinned_old=';assert t.count(mark)==1
N={'__name__':'exact_native_existing_fruit_inputs_only'};sys.argv=[str(src),str(B),slug];exec(compile(t.split(mark)[0],src.name,'exec'),N)
pairs=N['pairs'];assert len(pairs)==len(q['actual_native_candidate_all_exact_pair_rows'])
W=N['W'];rootn=N['N'];O=N['O'];ME=rootn['ME'];AD=rootn['AD'];AC=rootn['AC'];FC=rootn['FC'];raw=N['raw'];by=N['by'];val=N['val'];iv=N['iv'];seq=rootn['seq'];objs=N['objs'];F=np.arange(1.,840.01,.5);stats=[];total=0;old_overlap=0
def lin(k,f):
 x=np.asarray(k,dtype='f4').astype('f8');assert x.ndim==2 and np.all(np.diff(x[:,0])>0.)
 return np.interp(f,x[:,0],x[:,1])
def gate(k,f):
 x=np.asarray(k,dtype='f4').astype('f8');assert x[0,0]==1. and np.all(np.diff(x[:,0])>0)and np.all(np.isin(x[:,1],[0.,1.]))
 return x[np.clip(np.searchsorted(x[:,0],f,side='right')-1,0,len(x)-1),1]<.5
def multi(k,f):return np.column_stack([lin(x,f)for x in k])
def vector(p,k,f):return multi([p['k'][k,j][0]for j in range(3)],f)
def rot(x):
 a,b,c=np.moveaxis(x,-1,0);sa,ca=np.sin(a),np.cos(a);sb,cb=np.sin(b),np.cos(b);sc,cc=np.sin(c),np.cos(c)
 return np.stack([cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa,sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa,-sb,cb*sa,cb*ca],axis=-1).reshape(len(x),3,3)
def world(v,sc,r,l):
 return np.einsum('fij,fvj->fvi',rot(r),v[None,:,:]*sc[:,None,:])+l[:,None,:]
def owner_identity_at(w,time):
 o=objs[w['native_object']];_,p,h=rootn['action'](o,('location','rotation_euler','scale','hide_render','hide_viewport'))
 for name,want in [('location',0.),('rotation_euler',0.),('scale',1.)]:
  for j in range(3):
   if (name,j)in p:assert np.all(lin(p[name,j][0],time)==want)
   else:assert want==1. if name=='scale'else True
 assert np.all(gate(p['hide_render',0][0],time))and np.all(gate(p['hide_viewport',0][0],time))
def sample(d,v,f):
 j=np.clip(np.searchsorted(d,f,side='right'),1,len(d)-1);t=np.clip((f-d[j-1])/(d[j]-d[j-1]),0.,1.);return v[j-1].astype('f8')*(1-t[:,None,None,None])+v[j].astype('f8')*t[:,None,None,None]
# Actual original ring archive already pinned by periderm/source preflight.
archive=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
assert sha(archive)==('1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'if slug=='jac'else'2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
with np.load(archive,allow_pickle=False)as z:
 for r in q['actual_native_candidate_all_exact_pair_rows']:
  i=r['axis'];station=r['station'];g,d=[pairs[i,station][x]for x in (False,True)]
  assert g['h']==r['exact_native_green_actor_source_action_sha256']and d['h']==r['exact_native_dry_actor_source_action_sha256']
  assert g['matindex']==d['matindex']==r['exact_native_shared_face_material_index_sha256']and np.array_equal(g['v'],d['v'])and hd(g['v'])==r['exact_native_shared_vertex_sha256']
  lo=r['actual_source_original_green_full_size_frame'];hi=r['actual_source_original_dry_full_size_handoff_frame']
  gs=multi(r['new_green_scale_xyz_knots'],F);ds=multi(r['new_dry_scale_xyz_knots'],F);gr=multi(r['new_green_rotation_xyz_knots'],F);dr=vector(d,'rotation_euler',F)
  gg=gate(r['new_green_hide_render_viewport_constant_knots'],F);dd=gate(r['new_dry_hide_render_viewport_constant_knots'],F)
  oldgs=vector(g,'scale',F);oldds=vector(d,'scale',F);oldgr=vector(g,'rotation_euler',F);oldgg=gate(g['k']['hide_render',0][0],F);olddd=gate(d['k']['hide_render',0][0],F)
  old_overlap+=int(np.sum((oldgs.max(1)>.06)&oldgg&(oldds.max(1)>.06)&olddd&(F%1==0)))
  assert not np.any(gg&dd) and np.array_equal(gs[F<=lo],oldgs[F<=lo])and np.array_equal(ds[F>=hi],oldds[F>=hi]) and np.array_equal(gr[F<=lo],oldgr[F<=lo]) and np.array_equal(gg[F<lo],oldgg[F<lo])and np.array_equal(dd[F>=hi],olddd[F>=hi])
  mix=lin(r['new_green_continuous_material_maturity_linear_knots'],F);assert np.all(np.diff(mix)>=0)and mix[0]==0. and mix[-1]==1.
  h=np.flatnonzero(F==hi)[0];assert mix[h]==1. and np.array_equal(gs[h],ds[h])and np.array_equal(gr[h],dr[h])
  l1=vector(g,'location',F);l2=vector(d,'location',F);assert np.array_equal(l1[h],l2[h])
  one=world(g['v'].astype('f8'),gs[h:h+1],gr[h:h+1],l1[h:h+1]);two=world(d['v'].astype('f8'),ds[h:h+1],dr[h:h+1],l2[h:h+1]);assert np.array_equal(one,two)and hd(one.astype('f4'))==r['actual_identical_handoff_vertices_m_sha256']
  win=(F>=lo)&(F<=hi);time=F[win];owner_identity_at(W[i],time)
  sc=np.where(gg[win,None],gs[win],ds[win]);rr=np.where(gg[win,None],gr[win],dr[win]);ll=np.where(gg[win,None],l1[win],l2[win])
  old=k=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];R=sample(old,v,time);u=station*(R.shape[1]-1);j=min(int(u),R.shape[1]-2);ring=R[:,j]*(1-u+j)+R[:,j+1]*(u-j);ctr=ring.mean(1)
  error=np.linalg.norm(ll-ctr,axis=1);assert float(error.max())<5.e-6
  # Real original donor root ring is first 14 vertices, verified original
  # first face loop topology and local near-zero origin; pod shell is
  # only superficially connected in old geometry, no false solid claim.
  m=by[val(objs[g['w']['name']],O,'*data')];nv,nf,nl=g['d']['counts']
  l=N['layer'](m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off'])
  assert [tuple(l[off[k]:off[k+1]])for k in range(14)]==[(k,(k+1)%14,14+(k+1)%14,14+k)for k in range(14)]
  dv=g['v'][:14].astype('f8');center=dv.mean(0);assert np.linalg.norm(center)<2.e-6
  x=world(dv,sc,rr,ll);bc=x.mean(1);rrr=np.linalg.norm(x-bc[:,None,:],axis=2).max(1);oldr=np.linalg.norm(ring-ctr[:,None,:],axis=2).max(1)
  assert np.min(oldr)>0.
  seat=float(np.max(np.linalg.norm(bc-ctr,axis=1)));assert seat<7.e-6
  # New radial width never exceeds largest full-size peer's local native
  # cap envelope. Same seat location does not imply all actual plant
  # geometry physically intersects; retain explicit ratio/residual.
  mg=np.asarray(r['actual_original_green_rise_scale_components']);md=np.asarray(r['actual_original_dry_peak_scale_components'])
  base=r['actual_source_original_green_full_size_frame'];tip=r['actual_source_original_dry_full_size_handoff_frame'];newcap=rrr.max();bound=max(np.linalg.norm((dv-center)*s,axis=1).max()for s in (mg,md))
  assert newcap<=bound+1.e-8
  total+=len(time);stats.append(dict(axis=i,station=station,actual_parent_source_centerline_position_residual_m=float(error.max()),actual_candidate_pod_root_center_residual_m=seat,actual_candidate_max_root_to_parent_radius_ratio=float((rrr/oldr).max()),actual_candidate_max_root_radial_m=float(newcap),actual_larger_existing_full_size_peer_root_radial_m=float(bound),actual_material_station_root_unchanged=True,actual_candidate_source_root_center_both_peers_exact_at_handoff=True))
assert old_overlap==q['actual_native_old_visible_double_site_dates_removed']
out=dict(scope='Actual independent source all-half-date single-shell same site fruit ripening verification. Original exact donor geometry, root origin/branch owner material station, native original current green rise and later dry plateau/rotation/scale/gate trajectories preserved. No actual native author/material result or entire fruit-neighbor shell contact, landing, seed dehiscence, visual or biological reproduction claim.',species_slug=slug,exact_source_candidate_sha256=sha(qfile),actual_exact_original_source_wood_archive_sha256=sha(archive),actual_old_same_site_overlap_integer_dates_removed=old_overlap,actual_all_candidate_half_source_dates_exclusive_shell_and_root_seated=total,actual_candidate_pairs=len(stats),actual_candidate_max_existing_material_station_centerline_error_m=max(x['actual_parent_source_centerline_position_residual_m']for x in stats),actual_candidate_max_donor_basal_root_center_to_existing_owner_station_error_m=max(x['actual_candidate_pod_root_center_residual_m']for x in stats),actual_local_unchanged_root_support_source_ratio_quantiles=np.quantile([x['actual_candidate_max_root_to_parent_radius_ratio']for x in stats],[0,.5,.9,1]).tolist(),actual_all_root_radial_envelope_bounded_by_original_full_size_peers=True,actual_all_handoff_source_vertex_payloads_identical=True,actual_all_real_green_and_dry_unchanged_ends_subframe_exact=True,actual_replayed_source_root_rows=stats,actual_no_new_native_source_or_render=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
