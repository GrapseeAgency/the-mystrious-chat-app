"""Separate actual-source single-shell pod/capsule ripening correction.
Preserve each existing green/dry actor and exact identical donor shape,
parent, native root location, old green rise, old fully dry plateau and
subsequent old source clock. Between those real landmarks only one
existing peer is visible, carrying a smooth scale/orientation/material
maturity transition. This is pure source, not biomechanics/optics.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np,collections
assert len(sys.argv)==4
B=Path(sys.argv[1]);slug=sys.argv[2];assert slug=='silk'
root=B/'structural-realism';folder=root/'actual-seasonal-organ-continuity-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def hs(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
src=folder/'audit_actual_seasonal_organ_continuity_v2.py';assert sha(src)=='14e9b9dd091cd207c50400ba3993054d4364b24373b4310988262f9928a2a622'
cens=folder/'actual-seasonal-census-v2-attempt1'/(slug+'.json');assert sha(cens)=={'jac':'30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890','silk':'64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d'}[slug]
ce=json.loads(cens.read_text());assert ce['actual_double_nontrivial_visible_fruit_pair_sites']==ce['actual_paired_existing_fruit_sites']==(160 if slug=='jac'else 118)
export=Path(__file__).resolve().parent/'actual-silk-native-fruit-pair-actions-v1';receipt=export/'actual-silk-fruit-pair-source-actions-receipt.json';assert sha(receipt)==sys.argv[3]
ex=json.loads(receipt.read_bytes());assert ex['species']=='silk'and ex['actual_native_pair_sites']==118 and ex['actual_historical_original_same_site_census_sha256']==sha(cens)
archive=export/'actual-silk-fruit-pair-source-actions.npz';assert sha(archive)==ex['actual_source_archive_sha256'];Z=np.load(archive,allow_pickle=False);F=np.arange(1.,841.)
def smooth(t):
 u=np.clip(t,0.,1.);return u*u*(3-2*u)
def matrot(x):
 a,b,c=np.moveaxis(x,-1,0);sa,ca=np.sin(a),np.cos(a);sb,cb=np.sin(b),np.cos(b);sc,cc=np.sin(c),np.cos(c)
 return np.stack([cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa,sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa,-sb,cb*sa,cb*ca],axis=-1).reshape(len(x),3,3)
def eval_linear(k,f):
 a=np.asarray(k,dtype='f4').astype('f8');return np.interp(f,a[:,0],a[:,1])
def eval_const(k,f):
 a=np.asarray(k,dtype='f4').astype('f8');return a[np.clip(np.searchsorted(a[:,0],f,side='right')-1,0,len(a)-1),1]
def channel_knots(old,full,lo,hi):
 # Retain every original outside-interval actual knot and original
 # exact f32 values, add only actual integer transition knots.
 x=np.asarray(old,dtype='f4');ds=sorted(set(x[:,0].astype('i4').tolist())|set(range(lo,hi+1)))
 z=np.array([[d,full[d-1]]for d in ds],dtype='f4')
 for j,(d,v)in enumerate(x):
  if d<lo or d>hi:
   k=ds.index(int(d));z[k,1]=v
 assert np.all(np.diff(z[:,0])>0)and np.isfinite(z).all()
 return z
def gate_points(flags):
 x=np.asarray(flags,dtype=bool);i=np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1]
 return np.column_stack([i+1,x[i].astype('f4')]).astype('f4')
def points_comps(d):
 return np.column_stack([eval_linear(k,F)for k in d])
def payload(k):
 return {p+':'+str(i):dict(original_key_coordinates=np.asarray(x,dtype='f4').tolist(),original_interpolation_codes=z.tolist())for (p,i),(x,z)in k.items()}
def pose(v,sc,rot,loc):
 return np.einsum('fij,fvj->fvi',matrot(rot),v[None,:,:]*sc[:,None,:])+loc[:,None,:]
def check_gate_source(c,k):
 for p in ('hide_render','hide_viewport'):
  assert np.all(k[p,0][1]==0)and np.array_equal(c[p,0],eval_const(k[p,0][0],F))
pairs=collections.defaultdict(dict)
def comps(c,p,n=3):return np.stack([c[p,j]for j in range(n)],axis=1)
def vis(c):
 v=c['hide_render',0]<.5;assert np.array_equal(v,c['hide_viewport',0]<.5);return v
for row in ex['rows']:
 for kind in ('green','dry'):
  w=row[kind];k={};c={};pieces=[]
  for name,v0 in w['actual_native_curves'].items():
   path,index=name.rsplit(':',1);index=int(index);x=Z[v0['array']]
   assert hd(x)==v0['sha256']and len(x)==v0['n']
   ipo=np.full(len(x),0 if path.startswith('hide')else 1,dtype='u1')
   k[path,index]=[x.astype('f8'),ipo];c[path,index]=(eval_const(x,F)if path.startswith('hide')else eval_linear(x,F));pieces.append([path,index,len(x),hd(x),hd(ipo)])
  h=hs(sorted(pieces));d=ex['donors'][w['donor']];tag=d['tag'];v=Z[tag+'_v'];face=Z[tag+'_mat'];assert hd(v)==d['positions_sha256']and hd(face)==d['actual_face_material_index_sha256']
  pairs[w['axis'],w['station']][kind=='dry']=dict(w={'name':w['actor']},c=c,k=k,h=h,d=d,v=v,matindex=hd(face),sc=comps(c,'scale'),rot=comps(c,'rotation_euler'),loc=comps(c,'location'),vis=vis(c))
rows=[];pinned_old=ce['actual_old_pair_sites'];outheld=[]
for pair,p in sorted(pairs.items()):
 assert set(p)=={False,True};g,d=p[False],p[True];old=next(x for x in pinned_old if (x['axis'],x['station'])==pair)
 assert old['actual_green_owner_channel_sha256']==g['h']and old['actual_dry_owner_channel_sha256']==d['h']
 assert np.array_equal(g['v'],d['v'])and g['matindex']==d['matindex'] and old['same_actual_native_mesh_position_topology']
 assert g['d']['native_material_names'][1:]==d['d']['native_material_names'][1:]and g['d']['native_material_names'][0]!=d['d']['native_material_names'][0]
 gv=np.where(g['vis'],g['sc'].max(1),0.);dv=np.where(d['vis'],d['sc'].max(1),0.);over=(gv>.06)&(dv>.06);non=np.flatnonzero(over);assert len(non)==old['actual_double_visible_dates']
 # Choose the last real previous green plateau before overlapping
 # visible drying, and the first real fully-dry plateau thereafter.
 gpeak=float(gv.max());dpeak=float(dv.max())
 i0=np.flatnonzero((F<=non[0]+1)&(abs(gv-gpeak)<1.e-6));i1=np.flatnonzero((F>=non[-1]+1)&(abs(dv-dpeak)<1.e-6))
 if not len(i0)or not len(i1):
  outheld.append(dict(axis=pair[0],station=pair[1],reason='actual source green/dry full-scale plateau not proven'));continue
 lo=int(i0[-1]+1);hi=int(i1[0]+1);assert hi>lo+12 and hi<840
 ix=np.arange(lo-1,hi);u=smooth((F[ix]-lo)/(hi-lo));gst=g['sc'][lo-1];dst=d['sc'][hi-1]
 assert np.all(gst>0.)and np.all(dst>0.) and np.max(np.abs(g['loc'][ix]-d['loc'][ix]))<1.e-7
 assert np.max(abs(g['rot'][ix]-d['rot'][ix]))<np.pi
 # Both source peers retain separate native IDs. The new common pose is
 # exact green at lo and exact original dry at hi, anchored at its original
 # material station, with nonuniform source axes retained independently.
 common_sc=(1-u[:,None])*gst+u[:,None]*dst
 common_rot=(1-u[:,None])*g['rot'][ix]+u[:,None]*d['rot'][ix]
 common_sc[0]=g['sc'][lo-1];common_sc[-1]=d['sc'][hi-1]
 common_rot[0]=g['rot'][lo-1];common_rot[-1]=d['rot'][hi-1]
 gs=g['sc'].copy();ds=d['sc'].copy();gr=g['rot'].copy()
 gs[ix]=common_sc;gs[hi:]=0.;ds[:hi-1]=0.;gr[ix]=common_rot
 gh=~g['vis'].copy();dh=~d['vis'].copy();gh[lo-1:hi-1]=False;gh[hi-1:]=True;dh[:hi-1]=True
 assert gh[hi-2]==False and gh[hi-1]==True and dh[hi-2]==True and dh[hi-1]==False
 # Green hidden scale shrinks to zero only from hi to hi+1, with no
 # visual shrink. Dry hidden scale grows only in the immediately prior
 # hidden source interval. At hi both peers have exact common pose.
 # The FCurve gate is constant, never exposing both.
 gscale=[];dscale=[];grot=[]
 for j in range(3):
  gs0=channel_knots(g['k']['scale',j][0],gs[:,j],lo,840)
  ds0=channel_knots(d['k']['scale',j][0],ds[:,j],1,hi)
  gr0=channel_knots(g['k']['rotation_euler',j][0],gr[:,j],lo,hi+1)
  gscale.append(gs0);dscale.append(ds0);grot.append(gr0)
 # Preserve exact old outside source region. Explicit sparse hidden zeros
 # replace dense all-frame zeros but never interpolate across the handoff.
 def compact(k,lo0,hi0):
  v=np.asarray(k,dtype='f4');keep=np.ones(len(v),dtype=bool)
  for j in range(1,len(v)-1):
   if lo0<v[j,0]<hi0 and v[j-1,1]==v[j,1]==v[j+1,1]:keep[j]=False
  return v[keep]
 gscale=[compact(k,hi,840)for k in gscale];dscale=[compact(k,1,hi-1)for k in dscale]
 gk=gate_points(gh);dk=gate_points(dh);mx=np.array([[1,0.]]+[[int(f),float(v)]for f,v in zip(F[ix],u)]+[[840,1.]],dtype='f4')
 assert np.all(np.diff(mx[:,0])>0.)
 time=np.arange(1.,840.00001,.5)
 gc=np.stack([eval_linear(x,time)for x in gscale],axis=1);dc=np.stack([eval_linear(x,time)for x in dscale],axis=1)
 gg=eval_const(gk,time)<.5;dd=eval_const(dk,time)<.5
 assert not np.any(gg&dd)
 assert np.all(gc>=0.)and np.all(dc>=0.)and (gc[2*(hi-1)]==dc[2*(hi-1)]).all()
 r1=np.stack([eval_linear(x,time)for x in grot],axis=1);r2=np.stack([eval_linear(d['k']['rotation_euler',j][0],time)for j in range(3)],axis=1)
 l1=np.stack([eval_linear(g['k']['location',j][0],time)for j in range(3)],axis=1);l2=np.stack([eval_linear(d['k']['location',j][0],time)for j in range(3)],axis=1)
 h=2*(hi-1);assert np.array_equal(r1[h],r2[h])and np.array_equal(l1[h],l2[h])and eval_linear(mx,time)[h]==1.
 assert np.array_equal(gc[time<=lo],np.stack([eval_linear(g['k']['scale',j][0],time[time<=lo])for j in range(3)],axis=1))
 assert np.array_equal(dc[time>=hi],np.stack([eval_linear(d['k']['scale',j][0],time[time>=hi])for j in range(3)],axis=1))
 assert np.array_equal(r1[time<=lo],np.stack([eval_linear(g['k']['rotation_euler',j][0],time[time<=lo])for j in range(3)],axis=1))
 assert np.array_equal(gg[time<lo],eval_const(g['k']['hide_render',0][0],time[time<lo])<.5)and np.array_equal(dd[time>=hi],eval_const(d['k']['hide_render',0][0],time[time>=hi])<.5)
 # Handoff geometry exact; all subframe candidate visible time positions
 # within interval measured, without inventing a collision-free statement.
 a0=pose(g['v'].astype('f8'),gc[h:h+1],r1[h:h+1],l1[h:h+1]);a1=pose(d['v'].astype('f8'),dc[h:h+1],r2[h:h+1],l2[h:h+1])
 assert np.array_equal(a0,a1)
 win=(time>=lo)&(time<=hi);ix2=np.flatnonzero(win)
 sp=np.where(gg[win,None],gc[win],dc[win]);rr=np.where(gg[win,None],r1[win],r2[win]);ll=np.where(gg[win,None],l1[win],l2[win]);verts=pose(g['v'].astype('f8'),sp,rr,ll);motion=np.linalg.norm(np.diff(verts,axis=0),axis=2).max(1)
 # No whole-fruit shrinking and re-growing through material transition.
 # Scale per component always within the two original full-size plateaus.
 assert np.all(sp>=np.minimum(gst,dst)-1.e-7)and np.all(sp<=np.maximum(gst,dst)+1.e-7)
 old0=np.maximum(gv[lo-1:hi],dv[lo-1:hi]);old_mid=float(old0.min());new_mid=float(sp.max(1).min())
 row=dict(axis=int(pair[0]),station=float(pair[1]),green_actor=g['w']['name'],dry_actor=d['w']['name'],exact_native_green_actor_source_action_sha256=g['h'],exact_native_dry_actor_source_action_sha256=d['h'],exact_original_green_donor=g['d']['name'],exact_original_dry_donor=d['d']['name'],exact_native_shared_vertex_sha256=g['d']['positions_sha256'],exact_native_shared_face_material_index_sha256=g['matindex'],actual_existing_green_dry_original_material_slots=[g['d']['native_material_names'],d['d']['native_material_names']],actual_original_double_visible_site_dates=int(non.size),actual_source_original_green_full_size_frame=lo,actual_source_original_dry_full_size_handoff_frame=hi,actual_new_single_shell_at_half_source_dates=True,actual_original_green_and_dry_material_station_location_exact=True,actual_original_green_rise_through_start_and_dry_plateau_through_last_source_exact=True,actual_original_green_rise_scale_components=gst.tolist(),actual_original_dry_peak_scale_components=dst.tolist(),actual_old_overlap_min_of_larger_single_peer_scale=old_mid,actual_new_single_shell_min_peak_scale=new_mid,actual_visible_transition_max_half_frame_vertex_motion_m=float(np.max(motion)),actual_identical_handoff_vertices_m_sha256=hd(a0.astype('f4')),actual_exact_shared_handoff_nonzero_scale_and_rotation_and_location=True,actual_hidden_other_peer_at_handoff_continuity=True,new_green_scale_xyz_knots=[k.tolist()for k in gscale],new_green_rotation_xyz_knots=[k.tolist()for k in grot],new_dry_scale_xyz_knots=[k.tolist()for k in dscale],new_green_hide_render_viewport_constant_knots=gk.tolist(),new_dry_hide_render_viewport_constant_knots=dk.tolist(),new_green_continuous_material_maturity_linear_knots=mx.tolist(),actual_native_green_old_unedited_paths=['location'],actual_native_dry_old_unedited_paths=['location','rotation_euler'])
 rows.append(row)
assert len(rows)>0
result=dict(scope='Separate candidate source-only single actual same-site shell instead of two visible paired fruit meshes. Exact shapes/owner/anchor, old green rise, existing fully dry plateau, old later fruit withdrawal and leaf/flower/wood all kept. Both existing peer IDs persist; hidden counterpart has nonzero endpoint only when hidden so exact equal handoff. No actual material blend rendering, seed release, pollination, independent collision or native acceptance.',species_slug=slug,source_master_sha256=ce['source_master_sha256'],source_author_sha256=ce['source_author_sha256'],exact_native_old_fruit_census_sha256=sha(cens),actual_selected_paired_sites=len(rows),actual_native_old_visible_double_site_dates_removed=sum(r['actual_original_double_visible_site_dates']for r in rows),actual_old_overlapping_source_sites_held=outheld,actual_candidate_same_site_shell_double_visible_integer_or_half_frame_count=0,actual_every_handoff_source_mesh_pose_exact=True,actual_all_old_late_dry_release_preserved_not_physically_solved=True,actual_native_seam_material_same=True,actual_native_candidate_all_exact_pair_rows=rows,actual_reconstructed_native_numeric_export_receipt_sha256=sha(receipt),actual_reconstructed_native_parent_sha256=ex['actual_native_parent_sha256'],actual_original_historical_source_plan_existence_not_claimed=True)
print(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':')))
