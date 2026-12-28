"""New rooted collar actual first true leaf attachment ray follows the
actual old carrier's finite petiole direction, not its planar projection.
Preserve original .070 material center, old carrier clock and donor shape.
No native; actual source contact and seat function only.
"""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import candidate,load_inputs,sha,hd,need,K,D,S
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import actual_pose,faces,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs,faces2tris,unit,hits,sample
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate,smooth
def main(out):
 assert not out.exists();E=load_inputs();p=need(S/'early-specimen-green-one-pair-source-input.npz','94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a');r=need(S/'early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d');prior=need(D/'DEC28-SILK-TRUE-BELOWGRADE-COLLAR-ORGAN-AND-TERRAIN-v1.json','342e1232366a1348c0f4f956262dd485b677c9a5bd5a0caf9952b21d1e1d53c0')
 J=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);F=faces(Z['root_faces_flat'],Z['root_face_offsets']);tf=[faces2tris(F,k)for k in (0,1)];G=faces(Z['ground_faces_flat'],Z['ground_face_offsets']);gt=[faces2tris(G,k)for k in (0,1)];qk={};exec(compile(K.read_bytes(),K.name,'exec'),qk);rows=[]
 for f in (1.5,2.,5.,15.,22.):
  i=list(Z['sample_frames']).index(f);old=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);new,metrics=candidate(E,f,old,ground,gt);new=new.astype('f4').astype('f8');g=float(Z['growth_samples'][i]);plane=J['fixed_ground_plane_m'];F0=Z['action_frames'];sc=at(F0,Z['actor_0000_scale'],f);rt=at(F0,Z['actor_0000_rotation'],f);q=float(sc[1]/Z['actor_0000_scale'][:,1].max());M=build_epigeal_candidate('first_pinnate',q);vv=np.asarray(M.vertices)/smooth(q);t=np.asarray(M.triangles,dtype='i4')
  hinge=-float(rt[0])*(1.-smooth(min(q/.30,1.)));vv=vv@Rotation.from_euler('x',hinge).as_matrix().T;Q=Rotation.from_euler('xyz',rt).as_matrix();P=(vv*sc)@Q.T;P[:,2]*=g
  raw=sample(E.dr,E.raw,f).astype('f8');raw[:,2]=plane+np.minimum(raw[:,2]-plane,0.)+g*np.maximum(raw[:,2]-plane,0.);top=new[:11];c=((1-.84)*raw+.84*top).mean(0);ax=unit(top.mean(0)-raw.mean(0))
  pet=M.groups[0];dr=unit(P[pet[1]+19]-P[pet[1]+18]);radial=unit(dr-ax*(dr@ax));radius=.00072*float(max(sc));rays=[];checks=[];held=[]
  for ft in tf:
   h=hits(new[ft],c,dr);rays.append(h.tolist())
  if not all(len(x)%2 and x[0]>1.8*radius for x in rays):held.append('true directed petiole ray center not inside or insufficient finite radius');pivot=None
  else:
   ex=min(x[0]for x in rays);pivot=c+dr*(ex-.72*radius);P+=pivot
   axial_move=abs(float((pivot-c)@ax));radial_move=float(np.linalg.norm((pivot-c)-ax*((pivot-c)@ax)))
   if axial_move>radial_move:held.append('direct ray shifts material exit axially more than radial emergence')
   for fan,ft in enumerate(tf):
    n,h=pairs(P[t],new[ft],qk);seat=(h[:,0]>=pet[3])&(h[:,0]<pet[4]);bad=h[~seat];checks.append(dict(fan=fan,narrow_pairs=n,finite_petiole_contact_pairs=int(seat.sum()),distal_contact_pairs=len(bad),witness=bad[:5].tolist()))
    if not seat.any()or len(bad):held.append('direct actual rooted contact held')
   A,_,_,_,_=actual_pose(Z,J,f)
   for a in A:
    j=int(a['name'][5:9])
    if j==0:continue
    pv=Z['second_world_positions'][i]if j==1 else a['vertices'];tt=Z['second_triangles']if j==1 else a['triangles'];n,h=pairs(P[t],pv[tt],qk);checks.append(dict(actor=j,narrow_pairs=n,neighbor_contact_pairs=len(h),witness=h[:5].tolist()))
    if len(h):held.append('new donor overlaps actual adjacent old source')
   loc=at(F0,Z['actor_0000_location'],f);pre=pivot.copy();pre[2]=plane+(pre[2]-plane)/g;local=vv+((pre-loc)@Q)/sc
   restored=(local*sc)@Q.T+loc;restored[:,2]=plane+(restored[:,2]-plane)*g;assert np.max(abs(restored-P))<1e-10
  rows.append(dict(frame=f,actual_material_center_m=c.tolist(),actual_original_carrier_scale=sc.tolist(),actual_original_carrier_rotation=rt.tolist(),actual_source_direct_petiole_ray_hits_m=rays,actual_original_pivot_axis_dot=float(dr@ax),actual_candidate_socket_m=pivot.tolist()if pivot is not None else None,actual_candidate_local_sha256=hd(local.astype('f4'))if pivot is not None else None,checks=checks,held=held));print(f,held,checks[:2],flush=True)
 out.write_text(json.dumps(dict(scope='Distinct actual directed .070 first-pinnate socket against new belowgrade root geometry. No new carrier pose, anatomy or clock. Selected source dates only; native/full lifecycle held.',actual_prior_held_root_organ_source_sha256=sha(prior),actual_selected_source_pass=not any(x['held']for x in rows),rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
