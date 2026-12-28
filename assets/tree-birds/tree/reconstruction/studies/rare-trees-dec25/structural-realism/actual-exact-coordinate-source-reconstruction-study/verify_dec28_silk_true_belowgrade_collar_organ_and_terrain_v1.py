"""Actual selected new belowgrade Silk root origin geometry, old verified
first and second donor world coordinates and original terrain. Only existing
physical root/cambium seating allowed. No native or full lifecycle proof.
"""
from pathlib import Path
import json,sys
import numpy as np
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import candidate,load_inputs,sha,hd,need,K,D,S
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import actual_pose,faces,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs,faces2tris
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate
from derive_dec28_silk_early_one_pair_bipinnate_donor_v4 import build_early_one_pair
def main(out):
 assert not out.exists();E=load_inputs();p=need(S/'early-specimen-green-one-pair-source-input.npz','94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a');r=need(S/'early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d');pr=need(D/'DEC28-SILK-TRUE-BELOWGRADE-ROOT-ORIGIN-COLLAR-v1.json','159e408e7af1c431fea5f492f9a40cbbca3c34ce59833774e308f21723c5b82b')
 J=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);P=json.loads(pr.read_bytes());assert P['actual_selected_source_pass']
 F=faces(Z['root_faces_flat'],Z['root_face_offsets']);tf=[faces2tris(F,k)for k in (0,1)];G=faces(Z['ground_faces_flat'],Z['ground_face_offsets']);gt=[faces2tris(G,k)for k in (0,1)]
 q={};exec(compile(K.read_bytes(),K.name,'exec'),q);rows=[]
 for f in (1.,2.,15.,22.):
  i=list(Z['sample_frames']).index(f);old=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);new,metrics=candidate(E,f,old,ground,gt);w=next(x for x in P['rows']if x['frame']==f);assert hd(new)==w['candidate_sha'];new=new.astype('f4').astype('f8');changed=np.any(new!=old,1)
  # New complete roof is buried by physical old soil. Only actual
  # hypocotyl/fan may cross soil, as a physically rooted living stem.
  grade=[];organ=[]
  for k,t in enumerate(tf):
   roof=t[np.all((t>=132)&(t<4092),axis=1)];n,h=pairs(new[roof],ground[gt[k]],q);grade.append(dict(fan=k,actual_roof_ground_narrow_pairs=n,actual_roof_ground_contacts=len(h),witness=h[:5].tolist()))
  A,_,_,_,_=actual_pose(Z,J,f)
  for a in A:
   idx=int(a['name'][5:9]);tag=f'actor_{idx:04d}';sc=at(Z['action_frames'],Z[tag+'_scale'],f);u=float(sc[1]/Z[tag+'_scale'][:,1].max())
   if idx==0:
    M=build_epigeal_candidate('first_pinnate',min(1.,u));P0=Z['first_world_positions'][i];tt=Z['first_triangles']
   elif idx==1:
    M=build_early_one_pair(min(1.,u));P0=Z['second_world_positions'][i];tt=Z['second_triangles']
   else:
    # Original uncorrected later donor is NOT newly accepted. Compare
    # only new root-face contact identities against exact old geometry.
    M=None;P0=a['vertices'];tt=a['triangles']
   for k,t in enumerate(tf):
    n,newh=pairs(P0[tt],new[t],q);_,oldh=pairs(P0[tt],old[t],q);olds={tuple(x)for x in oldh.tolist()}
    newonly=[x for x in newh.tolist()if tuple(x)not in olds]
    if M is not None:
     pet=M.groups[0];allowed=(newh[:,0]>=pet[3])&(newh[:,0]<pet[4]);bad=newh[~allowed];ok=bool(allowed.any())and not len(bad);seated=int(allowed.sum())
    else:bad=newonly;ok=not newonly;seated=None
    organ.append(dict(actor=idx,fan=k,actual_narrow_pairs=n,actual_finite_petiole_contacts=seated,actual_held_contacts=len(bad),actual_new_root_contact_pairs=len(newonly),witness=bad[:5] if M is None else bad[:5].tolist(),actual_pass=ok))
  held=any(x['actual_roof_ground_contacts']for x in grade)or any(not x['actual_pass']for x in organ)
  rows.append(dict(frame=f,root_candidate_f4_sha256=hd(new.astype('f4')),actual_changed_vertex_count=int(changed.sum()),roof_ground=grade,organ_contacts=organ,held=held));print(f,held,[(x['actor'],x['fan'],x['actual_finite_petiole_contacts'],x['actual_held_contacts'])for x in organ],grade,flush=True)
 out.write_text(json.dumps(dict(scope='Actual four prior strict source dates, f32 new roof and unchanged qualified first/second owners, old uncorrected neighboring donors checked only for new root contacts. Exact actual original ground both fans, original clock. No native, full shape-key or full lifecycle claim.',source_archive_sha256=sha(p),root_source_receipt_sha256=sha(pr),actual_selected_root_organ_ground_pass=not any(x['held']for x in rows),rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
