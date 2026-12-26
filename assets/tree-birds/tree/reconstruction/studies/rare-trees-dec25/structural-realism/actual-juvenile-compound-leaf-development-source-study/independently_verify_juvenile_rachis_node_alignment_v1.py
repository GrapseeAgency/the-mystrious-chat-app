"""Independent actual original donor and physical insertion witness.
Rebuild exact middle-ring offsets from source receipt, independent closed
surface winding verifies all old outside vs new inside true nodes in both
native fans. Entire old lamina, pinna tubes, first/last rings, Silk actual
old fold deformation and existing actor/owner input+gate identity retained.
No Blender/native launch or original scene write.
"""
from pathlib import Path
import hashlib,json,sys,math,collections
import numpy as np
PINS={'jac':('5ad26d2abcbb6b21e3e202803c1e45d590c9f158e1ba83a948dd498ffee259bf','26342d524c06d9cf2c435b4ead13e4a32786f04e43399d6bf0dc286bd2e15f14'),'silk':('fdc8830b7262833dbf7f34763dfa2663256f5947b524ec9ddbe791b62e336109','9a4b26a3f6c930efdb5b195d80903bcf4a93300a1b89a285c1af431e7361d165')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def faces(L,F,fan):
 a=[]
 for j in range(len(F)-1):
  q=L[F[j]:F[j+1]].tolist()
  if not all(i<20 for i in q):continue
  q=q if fan==0 else q[1:]+q[:1];a.extend((q[0],q[i],q[i+1])for i in range(1,len(q)-1))
 return np.asarray(a,dtype='i4')
def wind(p,s):
 # Independent solid-angle total: actual closed signed triangle fan.
 x=s[None]-p[:,None,None,:];a,b,c=x[:,:,0],x[:,:,1],x[:,:,2]
 A=np.linalg.norm(a,axis=2);B=np.linalg.norm(b,axis=2);C=np.linalg.norm(c,axis=2)
 det=np.einsum('...i,...i->...',a,np.cross(b,c));den=A*B*C+np.sum(a*b,axis=2)*C+np.sum(b*c,axis=2)*A+np.sum(c*a,axis=2)*B
 return np.abs(np.arctan2(det,den).sum(1)/(2*math.pi))
def scale(a,t,gate=False):
 x=np.asarray(a,dtype='f8');assert np.all(np.diff(x[:,0])>0.)
 if gate:return x[np.clip(np.searchsorted(x[:,0],t,side='right')-1,0,len(x)-1),1]<.5
 return np.interp(t,x[:,0],x[:,1])
def main(folder,sp):
 inp=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json');p=folder/'actual-young-central-rachis-living-node-alignment-attempt1'/(sp+'.json');assert sha(inp)==PINS[sp][0]and sha(p)==PINS[sp][1]
 x=read(inp);r=read(p);assert r['exact_old_juvenile_source_input_sha256']==sha(inp)and x['source_parent_sha256']==r['source_master_sha256']
 out=[];allroots=0
 for d,z in zip(x['actual_native_original_young_donors'],r['actual_source_donor_rows']):
  assert d['variant']==z['variant'] and z['actual_source_candidate_pass'] and not z['actual_unintended_new_contacts']
  v=np.asarray(d['actual_vertices_xyz_float32_m'],dtype='f4');assert hd(v)==d['actual_position_sha256']==z['actual_original_position_sha256']
  L=np.asarray(d['actual_native_corner_vertices'],dtype='i4');F=np.asarray(d['actual_native_face_offsets'],dtype='i4');assert hd(L)==d['actual_corners_sha256']and hd(F)==d['actual_face_offsets_sha256']
  delta=np.zeros_like(v);delta[5:15]=np.asarray(z['actual_candidate_exact_middle_ring_offset_float32_m'],dtype='f4');new=v+delta;assert hd(delta)==z['actual_candidate_full_point_offset_sha256']and hd(new)==z['actual_candidate_new_position_sha256']
  assert np.count_nonzero(np.any(delta!=0,axis=1))==10 and np.array_equal(v[:5],new[:5])and np.array_equal(v[15:],new[15:])
  N=d['actual_original_leaflet_pairs_per_pinna'];P=d['actual_original_pinna_pairs'];S=12+14*N;roots=np.array([v[20+i*S:24+i*S].astype('f8').mean(0)for i in range(2*P)])
  oldwind=[];newwind=[]
  for fan in (0,1):
   f=faces(L,F,fan);w0=wind(roots,v[f].astype('f8'));w1=wind(roots,new[f].astype('f8'));assert np.max(abs(w0))<2.e-7 and np.max(abs(w1-1.))<2.e-7
   oldwind.append(w0.tolist());newwind.append(w1.tolist())
  oldkeyrows=[]
  for k in d['actual_native_shape_key_targets']:
   old=np.asarray(k['actual_vertices_xyz_float32_m'],dtype='f4');assert hd(old)==k['sha256']and np.array_equal(old[:20],v[:20])
   candidate=old+delta;assert np.array_equal(old[:5],candidate[:5])and np.array_equal(old[15:],candidate[15:])
   # Original full relative daily fold displacement is IDENTICAL,
   # because all original shape-key central coordinates were identical
   # and both old key targets receive the same ten float32 offsets.
   assert np.array_equal(candidate.astype('f8')-new.astype('f8'),old.astype('f8')-v.astype('f8'))
   oldkeyrows.append(dict(name=k['name'],actual_old_position_sha256=hd(old),actual_new_position_sha256=hd(candidate),all_existing_relative_fold_vectors_byte_equivalent=True))
  allroots+=len(roots);out.append(dict(variant=d['variant'],actual_root_count=len(roots),actual_original_root_winding_both_fans=oldwind,actual_new_root_winding_both_fans=newwind,actual_original_new_local_position_sha256=[hd(v),hd(new)],actual_exact_middle_ring_delta_sha256=hd(delta),actual_original_untouched_first_tip_all_pinna_vertices=len(v)-10,actual_existing_native_shape_key_target_rows=oldkeyrows))
 H=np.arange(1.,840.01,.5);owners={a['axis']:a for a in x['actual_exact_original_young_leaf_owner_inputs']};count=collections.Counter();actorhash={}
 for a in x['actual_exact_original_young_leaf_actor_inputs']:
  o=owners[a['axis']];assert a['actual_original_owner_action_sha256']==o['action_sha256']
  g=scale(a['actual_native_gate_keys'],H,True)&scale(o['gate_keys'],H,True)&(scale(o['scale_keys'],H)>0.)&(np.array([scale(v,H)for v in a['actual_native_scale_xyz_keys']]).max(0)>0)
  count[a['variant']]+=int(g.sum());actorhash[a['name']]=dict(original_action_sha256=a['actual_original_actor_action_sha256'],original_owner_action_sha256=a['actual_original_owner_action_sha256'],actual_old_visible_gate_halfdate_sha256=hd(g))
 assert len(actorhash)==x['actual_original_juvenile_actors']==51
 print(json.dumps(dict(scope='Independent actual native original juvenile donor position/pinna root closed winding, old actor/owner gate source and original Silk relative fold geometry exact. No native execute/visual acceptance.',species_slug=sp,actual_exact_previous_source_master_sha256=x['source_parent_sha256'],exact_original_source_input_sha256=sha(inp),exact_positive_candidate_source_sha256=sha(p),actual_original_all_juvenile_actor_count=len(actorhash),actual_original_actor_halfdate_replay_count=len(actorhash)*len(H),actual_original_visible_actor_halfposes_by_variant=dict(count),actual_original_action_gate_rows=actorhash,actual_old_outside_new_inside_real_pinna_root_centers=allroots,actual_native_local_field_independent_rows=out,actual_no_native_launch=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':assert len(sys.argv)==3 and sys.argv[2]in PINS;main(Path(sys.argv[1]),sys.argv[2])
