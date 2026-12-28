"""Distinct actual Silk f22 five juvenile leaf/rounded apex source, preserving
all original source clock roles, old negative and accepted previous static.
No native or full lifecycle claim."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from derive_dec28_silk_f22_apex_preserved_192_material_split_v2 import D,need,sha,hd,build,faces,at,faces2tris,pairs,K,build_fifth
def main(out):
 p=need(D/'dec28-silk-joint-all13-native-input-v1/joint-all13-native-source-input.npz','aedfb6702b7539fee6c2d83dc662d2946224ca56c1f2f09ac92b70cffcf46be8')
 j=need(D/'dec28-silk-early-green-one-pair-source-input-v1/early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d')
 a=need(D/'DEC28-SILK-f22-APEX-PRESERVED-192-MATERIAL-SPLIT-v2.json','5dd2f09cb3d470546ea80cd312502eb35d1cc02e59b0b2a7fd0752c94384b3a4')
 b=need(D/'DEC28-SILK-FIFTH-ORIGINAL-MATERIAL-PARENT-MOTION-PATH-v2.json','b24b1fbae74cd7dc523239ef92426ec948b10d24579186ea61bf396b63d1fdd9')
 h=need(D/'DEC28-SILK-FIFTH-JUVENILE-HETEROBLASTY-f22-v1.json','e342618b8f2557f3f462e2aabde10b185920c06ac5f0d6bec2372a5ffcd17020')
 prior=need(D/'dec28-silk-f22-apex-five-juvenile-native-source-v1/silk-f22-apex-five-juvenile-native-source-receipt.json','4237e8e8b199f6f4f4d8d91843646f85ef8608702155c170c6e6fd961d2fbddb');assert not json.loads(prior.read_bytes())['actual_new_source_pass'];A=json.loads(a.read_bytes());H=json.loads(h.read_bytes());J=json.loads(j.read_bytes());assert A['actual_new_source_pass']and H['actual_midpoint_source_pass'];Z=np.load(p,allow_pickle=False);f=22.;i=int(np.flatnonzero(Z['sample_frames']==f)[0]);v=Z['root_world_positions'][i].astype('f8');F=faces(Z['root_faces_flat'],Z['root_face_offsets']);C=Z['action_frames'];g=float(Z['growth_samples'][i]);plane=J['fixed_ground_plane_m']
 sc=at(C,Z['actor_0004_scale'],f);rot=at(C,Z['actor_0004_rotation'],f);q=float(sc[1]/Z['actor_0004_scale'][:,1].max());M=build_fifth(q,Z['legacy_donor_0_positions'],faces(Z['legacy_donor_0_faces_flat'],Z['legacy_donor_0_face_offsets']),0);local=np.asarray(M.vertices,dtype='f4');assert hd(local)==H['actual_fifth_source_rigid_seat']['source_candidate_local_pose_sha256']
 fifthT=np.asarray(M.triangles,dtype='i4');pp=next(x for x in json.loads(b.read_bytes())['proposed_keys']if x['frame']==f);delta=np.asarray(pp['pre_growth_parent_translation_xyz_m']);loc=at(C,Z['actor_0004_location'],f)+delta
 P=(local.astype('f8')*sc)@Rotation.from_euler('xyz',rot).as_matrix().T+loc;P[:,2]=plane+(P[:,2]-plane)*g
 P=P.astype('f4');actors=[(Z[tag+'_world_positions'][i],Z[tag+'_triangles'])for tag in('first','second','third','fourth')]+[(P,fifthT)]
 arr={'fifth_local_positions':local,'fifth_world_positions':P,'fifth_triangles':fifthT,'fifth_fresh_carrier_location_xyz':loc.astype('f4'),'fifth_source_scale_xyz':sc.astype('f4'),'fifth_source_rotation_xyz':rot.astype('f4')}
 mat=np.empty(len(fifthT),dtype='i4')
 for name,_,_,aa,bb in M.groups:mat[aa:bb]=2 if name.endswith('_lamina')else 3
 arr['fifth_material_indices']=mat
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);rows=[];held=[]
 # Exact unchanged source proof handles pre-existing host and first-four
 # geometry; check changed upper surface independently after Blender f32.
 for fan,r in enumerate(A['actual_fan_rows']):
  n,t,new,_=build(v,F,fan,A['actual_derived_cut_material_fraction'],r['actual_historical_bud_radius_bound_m']);assert hd(n)==r['actual_candidate_vertex_sha256']and hd(t)==r['actual_candidate_triangle_sha256']
  n32=n.astype('f4');tt=n32.astype('f8')[t];count,hit=pairs(tt[new],tt,Q);ii=new[hit[:,0]];jj=hit[:,1];ok=(ii!=jj)&~np.any(t[ii,:,None]==t[jj,None,:],axis=(1,2));hh=np.unique(np.sort(np.column_stack((ii[ok],jj[ok])),axis=1),axis=0)
  if len(hh):held.append([fan,'new float32 host self'])
  leafrows=[]
  for k,(V,T) in enumerate(actors):
   count1,hh1=pairs(V.astype('f8')[T],tt[new],Q)
   actualids=new[hh1[:,1]];splitend=r['actual_source_old_lower_triangles_retained']+r['actual_source_clipped_triangles']
   # The original fifth exact finite petiole socket intentionally touches the
   # clipped original host material surface. Never count it as a new upper
   # intrusion: verify original first10 proximal source IDs and host split
   # triangle IDs only; preserve all other contacts as held.
   valid=np.all(T[hh1[:,0]]<10,axis=1)&(actualids<splitend) if k==4 else np.zeros(len(hh1),dtype=bool)
   bad=hh1[~valid]
   if len(bad)or (k==4 and int(valid.sum())!=r['actual_all_five_source_contacts'][4]['actual_finite_petiole_contacts']):held.append([fan,k,'unexpected new upper contact or lost prior seat'])
   leafrows.append(dict(actor=k,new_upper_narrow_pairs=count1,actual_new_upper_contacts=len(hh1),actual_fifth_original_finite_seat_contacts=int(valid.sum()),actual_new_distal_contacts=len(bad),actual_source_contact_triangles=[[int(x),int(y)]for x,y in zip(hh1[:,0],actualids)]))
  used=np.unique(t);mapping=np.full(len(n32),-1,dtype='i4');mapping[used]=np.arange(len(used),dtype='i4');cv=n32[used];ct=mapping[t];assert np.array_equal(cv[ct],tt.astype('f4'))
  rows.append(dict(fan=fan,actual_new_upper_self_narrow_pairs=count,actual_new_self_pairs=len(hh),actual_five_new_upper_source_contacts=leafrows,actual_compact_host_vertex_sha256=hd(cv),actual_compact_host_faces_sha256=hd(ct),actual_compact_host_vertices=len(cv),actual_compact_host_triangles=len(ct)))
  if fan==0:
   weights=np.concatenate((Z['living_cortex_weights'][i],np.ones(len(n32)-len(v),dtype='f4')))[used];arr.update(compact_apex_root_world=cv,compact_apex_root_triangles=ct,compact_apex_source_row_map=used,compact_living_cortex_mask=weights)
 result=dict(scope='Distinct static actual Silk f22 five juvenile with rounded living apex. Exact prior all13 four-leaf source, new qualified fifth original clock/parent path and apex. Strict changed upper float32 checked both fans, previous four and fifth existing seats independently witnessed. Not native, full lifecycle or historical restoration.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,j,a,b,h,prior)},frame=22,actual_original_growth=g,actual_fixed_ground_plane_m=plane,actual_new_source_pass=not held,actual_new_held=held,actual_source_rows=rows)
 assert not out.exists();out.mkdir()
 if not held:
  # Preserve all current source world/rest/clock custody as a compact f22
  # specimen rather than copy the full history to a second archive.
  for k in Z.files:
   if k.startswith(('actor_','ground_','first_','second_','third_','fourth_'))or k=='action_frames':
    x=Z[k]
    if k.endswith(('_local_positions','_world_positions','_pressure_samples')):x=x[i]
    arr[k]=x
  arc=out/'silk-f22-apex-five-juvenile-native-source.npz';np.savez_compressed(arc,**arr);result.update(actual_source_array_sha256=sha(arc),actual_source_array_bytes=arc.stat().st_size,actual_source_array_members={k:dict(shape=list(w.shape),sha256=hd(w))for k,w in arr.items()})
 rec=out/'silk-f22-apex-five-juvenile-native-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
