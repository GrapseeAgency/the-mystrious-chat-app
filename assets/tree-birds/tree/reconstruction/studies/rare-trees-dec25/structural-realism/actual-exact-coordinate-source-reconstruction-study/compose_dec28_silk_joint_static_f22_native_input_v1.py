"""Exact source f22 static specimen, bound to six-date joint actual pass.
No interpolation or old native binary recovery; full original carrier keys
and camera retained for custody, only f22 physical pose is represented.
"""
from pathlib import Path
import json,sys
import numpy as np
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import D,S,load_inputs,candidate,need,sha,hd
from compose_dec28_silk_true_root_and_four_juvenile_leaves_source_v1 import first_world,other_local
from verify_dec28_silk_juvenile_third_fourth_actual_source_v3 import build_world
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import faces
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import faces2tris
def main(out):
 assert not out.exists();E=load_inputs()
 p=need(S/'early-specimen-green-one-pair-source-input.npz','94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a')
 r=need(S/'early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d')
 j=need(D/'dec28-silk-joint-true-root-four-juvenile-selected-v1/joint-source-receipt.json','134cf82cbcd6e7de5cb99de0f12bb1d65abbe55d9238079f4a589488bd6e3fdd')
 fpr=need(D/'DEC28-SILK-BELOWGRADE-COLLAR-FIRST-PINNATE-DIRECT-SOCKET-v1.json','255900bc556c7dffac4e111ae793de88be9eaad13e6a62938c6d8b11751a7061')
 lpr=need(D/'DEC28-SILK-JUVENILE-THIRD-FOURTH-ACTUAL-SOURCE-v3.json','cb484aadf6b47b0a33ecb728d8c4cc989015ac8dcf8ff70630e452da21383da1')
 proof=json.loads(j.read_bytes());assert proof['actual_joint_source_pass'];w=next(x for x in proof['rows']if x['frame']==22.);assert not w['held']
 J=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);arrays={k:Z[k]for k in Z.files};f=22.;i=list(Z['sample_frames']).index(f)
 old=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);F=faces(Z['root_faces_flat'],Z['root_face_offsets']);tf=[faces2tris(F,k)for k in(0,1)];G=faces(Z['ground_faces_flat'],Z['ground_face_offsets']);gt=[faces2tris(G,k)for k in(0,1)]
 n,metrics=candidate(E,f,old,ground,gt);n=n.astype('f4').astype('f8');assert hd(n.astype('f4'))==w['root_pose_sha256']
 first=first_world(E,Z,J,n,tf,f,i);assert first is not None and 'held'not in first
 fr=next(x for x in json.loads(fpr.read_bytes())['rows']if x['frame']==f);assert not fr['held']and hd(first['local'].astype('f4'))==fr['actual_candidate_local_sha256']
 actors=[first,build_world(Z,J,2,f,n,tf),build_world(Z,J,3,f,n,tf)]
 expected=next(x for x in json.loads(lpr.read_bytes())['rows']if x['frame']==f)['actors']
 mask=Z['living_cortex_weights'][i].copy();mask[132:4092]=0;assert hd(mask)==w['actual_living_cortex_mask_sha256']
 for k in ['sample_frames','growth_samples','ground_pressure_samples','first_local_positions','first_world_positions','second_local_positions','second_world_positions','root_world_positions','living_cortex_weights']:arrays[k]=arrays[k][i:i+1].copy()
 arrays['root_world_positions']=n.astype('f4')[None];arrays['living_cortex_weights']=mask[None]
 for ix,tag,C in zip((0,2,3),('first','third','fourth'),actors):
  assert C is not None and 'held'not in C
  if ix==0:local=C['local']
  else:
   e=next(x for x in expected if x['actor']==ix);assert not e['held'] and np.max(abs(np.ptp(C['P'],axis=0)-e['candidate_world_extent_m']))<1e-10 and np.max(abs(C['pivot']-e['source_socket_m']))<1e-10
   local=other_local(Z,J,ix,f,C)
  arrays[tag+'_local_positions']=local.astype('f4')[None];arrays[tag+'_world_positions']=C['P'].astype('f4')[None];arrays[tag+'_triangles']=C['t']
  if ix in (2,3):
   # Source old exact material family: living rachis, juvenile lamina.
   mats=np.empty(len(C['t']),dtype='i4')
   for name,_,_,a,b in C['M'].groups:mats[a:b]=2 if name.endswith('_lamina')else 3
   arrays[tag+'_material_indices']=mats
 # Old second, fifth and their original source actions remain exact.
 out.mkdir();arp=out/'joint-static-f22-native-source-input.npz';np.savez_compressed(arp,**arrays)
 J.update(scope='Distinct exact jointly screened f22 static specimen only, not full 13-pose or lifecycle. Original root and prior green native scene remain untouched. All original actor actions/camera retained as custody, physical geometry only f22.',frames=[22.],source_static_f22=True,selected_joint_source_receipt_sha256=sha(j),array_archive_sha256=sha(arp),array_archive_bytes=arp.stat().st_size,source_arrays={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arrays.items()},candidate_proofs={str(x.relative_to(D)):sha(x)for x in(p,r,j,fpr,lpr)},joint_selected_frame_row=w)
 rec=out/'joint-static-f22-native-source-receipt.json';rec.write_text(json.dumps(J,indent=2)+'\n');print(sha(rec),sha(arp),arp.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
