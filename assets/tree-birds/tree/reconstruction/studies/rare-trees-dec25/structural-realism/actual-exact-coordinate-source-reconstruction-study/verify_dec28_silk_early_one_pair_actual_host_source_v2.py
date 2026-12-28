"""Selected actual source Leaf0001 host/neighbor/own lamina gate.
No actor, clock, cotyledon or native change. New donor held on any intrusion.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import actual_pose,D,S,N,need,sha,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs,faces2tris,unit,hits,smooth
from derive_dec28_silk_early_one_pair_bipinnate_donor_v2 import build_early_one_pair
def main(out):
 assert not out.exists()
 p=need(S/'early-specimen-native-source-input.npz','8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4')
 r=need(S/'early-specimen-source-composition-receipt.json','15ac5c40482aeb2c34614cac9d7569d6f89cac73618141dda3946e70cc4200d0')
 prior=need(D/'DEC28-SILK-EARLY-ONE-PAIR-ACTUAL-HOST-SOURCE-v1.json','d6b99d03daea89d53ec6756e7dcb0ca1a72d57eb33c44af2f5e6bb009ae8d47c')
 ref=need(D/'DEC28-SILK-SEEDLING-OPTIC-AND-CLOSE-CAMERA-v1.json','b8aea900bf34e740a586ed714e7c7c7c77e44eb55f72356f62d9b8f2a0b08d38')
 k=need(D.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8');K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
 J=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);F=Z['action_frames'];a=J['actual_root0_actors'][1]['actor'];assert a['station']==.094 and a['first']==1
 peak=float(Z['actor_0001_scale'][:,1].max());rows=[]
 for f in(1.5,2.,2.5,3.,4.,5.,6.,8.,10.,12.,15.,22.):
  A,host,ht,ground,gt=actual_pose(Z,J,f);i=int(np.flatnonzero(Z['sample_frames']==f)[0]);g=float(Z['growth_samples'][i]);old=next(x for x in A if x['name']==a['name'])
  sc=at(F,Z['actor_0001_scale'],f);rt=at(F,Z['actor_0001_rotation'],f);q=min(1.,float(sc[1])/peak);M=build_early_one_pair(q)
  v=np.asarray(M.vertices,dtype='f8')/smooth(q);t=np.asarray(M.triangles,dtype='i4')
  # Original positive compact actor pitch is not duplicated in local
  # morphology; inherited negative pitch stays exactly as authored.
  hinge=-max(0.,float(rt[0]))*(1.-smooth(min(q/.30,1.)))
  v=v@Rotation.from_euler('x',hinge).as_matrix().T;P=(v*sc)@Rotation.from_euler('xyz',rt).as_matrix().T;P[:,2]*=g
  c0=host[:11].mean(0);c1=host[11:22].mean(0);u=.094*12-1;c=(1-u)*c0+u*c1;ax=unit(c1-c0)
  root=M.groups[0];dr=unit(P[root[1]+19]-P[root[1]+18]);radial=unit(dr-ax*(dr@ax));radius=.00076*float(max(sc));ex=[];host_f=[]
  flat=Z['root_faces_flat'];off=Z['root_face_offsets'];fs=[flat[x:y].tolist()for x,y in zip(off[:-1],off[1:])]
  for fan in(0,1):
   ft=faces2tris(fs,fan);host_f.append(ft);tri=host[ft];dd=(tri-c)@ax;tri=tri[(dd.min(1)<=1e-10)&(dd.max(1)>=-1e-10)];rr=hits(tri,c,radial);ex.append(rr)
  if not all(len(x)%2 and x[0]>1.8*radius for x in ex):
   rows.append(dict(frame=f,held='actual finite root support insufficient',source_q=q,actual_radial_requirement=1.8*radius));continue
  pivot=c+radial*(min(x[0]for x in ex)-.72*radius);P+=pivot
  hrows=[]
  for fan,ft in enumerate(host_f):
   n,h=pairs(P[t],host[ft],K);seat=(h[:,0]>=root[3])&(h[:,0]<root[4])if len(h)else np.zeros(0,bool)
   hrows.append(dict(fan=fan,narrow_pairs=n,finite_petiole_contact_pairs=int(seat.sum()),distal_contact_pairs=int((~seat).sum()),distal_witnesses=h[~seat][:5].tolist()))
  other=[]
  for x in A:
   if x['name']==a['name']:continue
   n,h=pairs(P[t],x['vertices'][x['triangles']],K);other.append(dict(actor=x['name'],narrow_pairs=n,contact_pairs=len(h),witnesses=h[:5].tolist()))
  lam=[x for x in M.groups if x[0].endswith('_lamina')];assert len(lam)==24
  own=[];total=0
  for j,u in enumerate(lam):
   for w in lam[j+1:]:
    n,h=pairs(P[t[u[3]:u[4]]],P[t[w[3]:w[4]]],K);total+=n
    if len(h):own.append(dict(a=u[0],b=w[0],contact_pairs=len(h),witnesses=h[:2].tolist()))
  held=any(x['distal_contact_pairs']for x in hrows)or any(x['contact_pairs']for x in other)or bool(own)
  rows.append(dict(frame=f,source_q=q,old_actor_world_extent_m=np.ptp(old['vertices'],axis=0).tolist(),candidate_world_extent_m=np.ptp(P,axis=0).tolist(),candidate_actual_skin_socket_m=pivot.tolist(),candidate_actual_min_radial_exit_m=float(min(x[0]for x in ex)),original_scale_xyz=sc.tolist(),original_euler_rad=rt.tolist(),local_positive_duplicate_pitch_relief_rad=hinge,host=hrows,other_foliage=other,own_lamina_narrow_pairs=total,own_lamina_contacts=own,held=held))
  print(f,held,[x['distal_contact_pairs']for x in hrows],sum(x['contact_pairs']for x in other),len(own),flush=True)
 out.write_text(json.dumps(dict(scope='Actual original Leaf0001 .094 material seat; distinct source candidate juvenile one-pair bipinnate morphology from primary species photograph. No actor replacement, clock or cotyledon change. Twelve selected source pose gates only; any additional old/own/host contact held, old native bytes unclaimed.',source_input_sha256=sha(p),source_actor=a,source_reference='Kanagawa printed p31 Albizia julibrissin photographed juvenile forms, https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=34',source_morphology='One pair pinnae for early subsequent leaf; six broad paired leaflet groups on each provisional, not calibrated node count. Existing V3 donor anatomy and lengths; retains original actor transform/development keys.',prior_held_v1_sha256=sha(prior),actual_selected_source_pass=not any(x['held']for x in rows),rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
