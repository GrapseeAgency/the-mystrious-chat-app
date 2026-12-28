"""Recompose all 13 actual source pose rows only after exact selected and
seven individual proof receipts. No duplicate narrow checks, no native
launch. Same verified assembly logic, exact root/mask per-date digests,
original carriers and source camera intact.
"""
from pathlib import Path
import json,sys
import numpy as np
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import D,S,load_inputs,candidate,need,sha,hd
from compose_dec28_silk_true_root_and_four_juvenile_leaves_source_v1 import first_world,other_local
from verify_dec28_silk_juvenile_third_fourth_actual_source_v3 import build_world
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import faces,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import faces2tris
def main(out):
 assert not out.exists();E=load_inputs()
 p=need(S/'early-specimen-green-one-pair-source-input.npz','94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a')
 r=need(S/'early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d')
 j=need(D/'dec28-silk-joint-true-root-four-juvenile-selected-v1/joint-source-receipt.json','134cf82cbcd6e7de5cb99de0f12bb1d65abbe55d9238079f4a589488bd6e3fdd')
 proof=json.loads(j.read_bytes());assert proof['mode']=='selected'and proof['actual_joint_source_pass'];rows={x['frame']:x for x in proof['rows']};proofs={str(j.relative_to(D)):sha(j)}
 q=D/'dec28-silk-joint-remaining-source-v1'
 for f in ('2.5','3','4','6','8','10','12'):
  k=q/f'f{f}'/'joint-source-receipt.json';assert (q/f'f{f}.exit').read_text().strip()=='0';assert k.is_file()and not k.is_symlink()
  z=json.loads(k.read_bytes());assert z['mode']==f and z['actual_joint_source_pass']and len(z['rows'])==1 and z['rows'][0]['frame']==float(f)and not z['rows'][0]['held']
  assert z['source_inputs'][str(j.relative_to(D))]==sha(j);assert all(z['source_inputs'][x]==h for x,h in proof['source_inputs'].items());rows[float(f)]=z['rows'][0];proofs[str(k.relative_to(D))]=sha(k)
 J=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);arrays={k:Z[k]for k in Z.files};fs=Z['sample_frames'].tolist();assert set(fs)==set(rows)and len(fs)==13
 F=faces(Z['root_faces_flat'],Z['root_face_offsets']);tf=[faces2tris(F,k)for k in (0,1)];G=faces(Z['ground_faces_flat'],Z['ground_face_offsets']);gt=[faces2tris(G,k)for k in (0,1)]
 rootposes=[];maskposes=[];loc={j:[]for j in(0,2,3)};world={j:[]for j in(0,2,3)};tri={};mats={}
 for i,f in enumerate(fs):
  old=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);n,metrics=candidate(E,f,old,ground,gt);n=n.astype('f4').astype('f8');w=rows[f];assert hd(n.astype('f4'))==w['root_pose_sha256'];rootposes.append(n.astype('f4'))
  mask=Z['living_cortex_weights'][i].copy();mask[132:4092]=0;assert hd(mask)==w['actual_living_cortex_mask_sha256'];maskposes.append(mask)
  actors={0:first_world(E,Z,J,n,tf,f,i),2:build_world(Z,J,2,f,n,tf),3:build_world(Z,J,3,f,n,tf)}
  for j,C in actors.items():
   if C is None:loc[j].append(None);world[j].append(None);continue
   assert 'held' not in C;t=C['t'];tri.setdefault(j,t);assert np.array_equal(t,tri[j]);ll=C['local']if j==0 else other_local(Z,J,j,f,C);loc[j].append(ll.astype('f4'));world[j].append(C['P'].astype('f4'))
   if j in (2,3):
    m=np.empty(len(t),dtype='i4')
    for name,_,_,a,b in C['M'].groups:m[a:b]=2 if name.endswith('_lamina')else 3
    mats.setdefault(j,m);assert np.array_equal(mats[j],m)
  print(f,'exact root/mask source replay',flush=True)
 arrays['root_world_positions']=np.asarray(rootposes,dtype='f4');arrays['living_cortex_weights']=np.asarray(maskposes,dtype='f4')
 for j,tag in ((0,'first'),(2,'third'),(3,'fourth')):
  first=next(x for x in loc[j]if x is not None)
  for i,v in enumerate(loc[j]):
   if v is not None:continue
   f=fs[i];p0=at(Z['action_frames'],Z[f'actor_{j:04d}_location'],f);g=float(Z['growth_samples'][i]);plane=J['fixed_ground_plane_m'];p0[2]=plane+(p0[2]-plane)*g;loc[j][i]=first.copy();world[j][i]=np.repeat(p0[None],len(first),axis=0).astype('f4')
  arrays[tag+'_local_positions']=np.asarray(loc[j],dtype='f4');arrays[tag+'_world_positions']=np.asarray(world[j],dtype='f4');arrays[tag+'_triangles']=tri[j]
  if j in mats:arrays[tag+'_material_indices']=mats[j]
 out.mkdir();arc=out/'joint-all13-native-source-input.npz';np.savez_compressed(arc,**arrays)
 J.update(scope='Distinct all13 selected physical source poses after exact six-date joint and seven independent source receipts. All root and organ source checks passed at sampled dates only; original owner carrier actions/camera unchanged, old source fifth donor intact. No continuous full lifecycle, motion between sampled dates or native/visual acceptance.',source_joint_all13_selected_pass=True,source_joint_proofs=proofs,source_arrays={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arrays.items()},array_archive_sha256=sha(arc),array_archive_bytes=arc.stat().st_size,source_joint_rows=[rows[f]for f in fs])
 rec=out/'joint-all13-native-source-receipt.json';rec.write_text(json.dumps(J,indent=2)+'\n');print(sha(rec),sha(arc),arc.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
