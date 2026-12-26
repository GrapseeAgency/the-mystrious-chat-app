"""Independent source-interface replay of positive juvenile donor fields.
No exact native master claim; original source data from prior actual SDNA
read and current candidate field/actor/owner identities, mature phases,
actual rigid individual leaflet lengths, old later-fold overlap exclusion.
No Blender, no shared render lane, no source overwrite or native save.
"""
from pathlib import Path
import hashlib,json,sys,collections,ast
import numpy as np
PINS={'jac':'5ad26d2abcbb6b21e3e202803c1e45d590c9f158e1ba83a948dd498ffee259bf','silk':'fdc8830b7262833dbf7f34763dfa2663256f5947b524ec9ddbe791b62e336109'}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def scalar(a,t,g=False):
 x=np.array(a,dtype='f8')
 if g:return x[np.clip(np.searchsorted(x[:,0],t,side='right')-1,0,len(x)-1),1]<.5
 return np.interp(t,x[:,0],x[:,1])
def apply(v,d,p,ax,ang,T):
 q=(v+d).astype('f4');o=q.copy();u=np.clip(float(T),0.,1.);w=1-u*u*(3-2*u);theta=ang.astype('f8')*w;i=np.flatnonzero(theta)
 if len(i):
  x=q[i].astype('f8')-p[i].astype('f8');a=ax[i].astype('f8');t=theta[i,None];o[i]=(p[i]+x*np.cos(t)+np.cross(a,x)*np.sin(t)+a*np.sum(a*x,axis=1,keepdims=True)*(1-np.cos(t))).astype('f4')
 return o
def main(folder,sp,var):
 inp=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json')
 assert sha(inp)==PINS[sp];s=read(inp);p=folder/'actual-young-pinna-single-variant-v10-attempt1'/('%s-%02d.json'%(sp,var));r=read(p);assert r['actual_only_one_explicit_donor_variant_scope']==var;assert r['source_actual_input_sha256']==PINS[sp]and r['parent_sha256']==s['source_parent_sha256']
 actors={w['name']:w for w in s['actual_exact_original_young_leaf_actor_inputs']};owners={w['axis']:w for w in s['actual_exact_original_young_leaf_owner_inputs']}
 date=np.arange(1.,840.01,.5,dtype='f8');phases=collections.defaultdict(set);nold=0;early=collections.Counter();visible=collections.Counter();row=[];seen=set()
 for w in r['actual_original_young_actors']:
  a=actors[w['actor']];assert w['actor'] not in seen;seen.add(w['actor']);o=owners[a['axis']]
  assert w['variant']==a['variant']and w['axis']==a['axis']and w['original_actor_action_sha256']==a['actual_original_actor_action_sha256']and w['original_owner_action_sha256']==a['actual_original_owner_action_sha256']==o['action_sha256']
  sxyz=np.array([scalar(c,date)for c in a['actual_native_scale_xyz_keys']]);g=scalar(a['actual_native_gate_keys'],date,True)&scalar(o['gate_keys'],date,True)&(scalar(o['scale_keys'],date)>0.)&(sxyz.max(0)>0.)
  first=float(date[np.flatnonzero(g)[0]]);end=max(first+24.,a['source_nominal_first']+31.);t=np.clip((date-first)/(end-first),0,1).astype('f4')
  assert first==w['source_actual_first_visible_pose']and end==w['source_local_unfold_end']and hd(t)==w['actual_source_phase_sha256']and hd(g)==w['actual_old_visible_gate_sha256']
  assert int((g&(t<1)).sum())==w['source_real_visible_early_half_pose_count']and int(g.sum())==w['source_actual_all_actor_old_visible_half_pose_count']
  assert np.all(t[date>=451.]==1.);assert end<451. 
  nold+=len(date);early[a['variant']]+=int((g&(t<1)).sum());visible[a['variant']]+=int(g.sum());phases[a['variant']].update(t[g].tolist())
 assert len(seen)==len(actors)
 for w in r['actual_original_donor_rows']:
  d=s['actual_native_original_young_donors'][w['variant']]
  assert w['variant']==d['variant'];k=w['variant'];v=np.array(d['actual_vertices_xyz_float32_m'],dtype='f4');assert hd(v)==d['actual_position_sha256']
  z=w['actual_future_source_acceptance']
  if z is None:
   row.append(dict(variant=k,source_candidate_pass=False,original_donor_remains_exact=True));continue
  f=z['actual_source_field_arrays'];delta=np.array(f['collar_delta'],dtype='f4');pivot=np.array(f['pivot'],dtype='f4');ax=np.array(f['axis'],dtype='f4');ang=np.array(f['young_angle'],dtype='f4')
  assert hd(delta)==z['actual_full_point_collar_delta_sha256']and hd(pivot)==z['actual_full_point_pivot_sha256']and hd(ax)==z['actual_full_point_axis_sha256']and hd(ang)==z['actual_full_point_young_angle_sha256']
  N=d['actual_original_leaflet_pairs_per_pinna'];S=12+14*N;end=20+2*S;assert not np.any(delta[:20])and not np.any(ang[:20])and not np.any(delta[end:])and not np.any(ang[end:])
  # Entire remainder of all other pinnae and central original rachis
  # exact at all phases, only two old proximal original pair groups.
  old=v+delta;mx=0.;magn=0.;pp=np.unique(np.r_[list(phases[k]),np.linspace(0,1,65,dtype='f4')]).astype('f4')
  origdist=[]
  for i in range(2):
   s0=20+i*S;bb=np.arange(s0+12,s0+S,7)
   ix=bb[:,None]+np.arange(7)[None,:]
   origdist.append(np.linalg.norm(v[ix].astype('f8')-v[bb,None].astype('f8'),axis=2))
  for t in pp:
   out=apply(v,delta,pivot,ax,ang,t);assert np.array_equal(out[:20],v[:20])and np.array_equal(out[end:],v[end:])
   for i in range(2):
    s0=20+i*S;bb=np.arange(s0+12,s0+S,7);ix=bb[:,None]+np.arange(7)[None,:];e=np.linalg.norm(out[ix].astype('f8')-out[bb,None].astype('f8'),axis=2)
    mx=max(mx,float(np.max(abs(e-origdist[i]))))
   magn=max(magn,float(np.max(np.linalg.norm(out.astype('f8')-old.astype('f8'),axis=1))))
  assert mx<9.e-8 and np.array_equal(apply(v,delta,pivot,ax,ang,1.),old)
  if sp=='silk':
   for w0 in d['actual_native_shape_key_targets']:assert hd(np.asarray(w0['actual_vertices_xyz_float32_m'],dtype='f4'))==w0['sha256']
   # Prior true original daily fold is zero at the first two native
   # controls (1 through 553), and every new actor phase is done <451.
   for c in d['actual_existing_native_fold_controls']:
    q=np.array(c['actual_xy_controls'],dtype='f4');assert hd(q)==c['actual_native_control_sha256']and q[1,1,0]==553 and np.all(q[:2,:,1]==0.)
  row.append(dict(variant=k,source_candidate_pass=True,actual_exact_old_donor_sha256=hd(v),actual_full_source_phase_sample_count=len(pp),actual_source_original_same_leaflet_root_relative_lengths_max_error_m=mx,actual_max_local_pinna_unfolding_motion_m=magn,actual_mature_source_other_original_pinna_coords_exact=True,actual_mature_selected_existing_pinna_pose_retains_authentic_static_root_seat=True))
 print(json.dumps(dict(scope='Independent original juvenile actor phase/gate/owner and donor field interface replay. No native execute or actual visual/full-tree collision claim. Raw native source inputs exact previous stock-proven extracted payloads, held original donors remain unchanged.',species_slug=sp,parent_sha256=s['source_parent_sha256'],exact_original_juvenile_donor_actor_input_sha256=PINS[sp],exact_new_candidate_receipt_sha256=sha(p),actual_old_actor_halfdate_replay_count=nold,actual_old_early_visible_halfposes_by_variant=dict(early),actual_all_old_visible_halfposes_by_variant=dict(visible),actual_independent_donor_field_rows=row,actual_only_one_explicit_donor_variant_scope=var,actual_no_native_launch=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':assert len(sys.argv)==4 and sys.argv[2]in PINS and sys.argv[3]in ('0','1');main(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
