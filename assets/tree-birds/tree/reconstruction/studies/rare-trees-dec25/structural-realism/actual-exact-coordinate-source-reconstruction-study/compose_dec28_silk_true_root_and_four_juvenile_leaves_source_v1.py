"""Joint source composition of genuine belowgrade root, first true leaf
direct finite petiole, previous V4 second, new third/fourth juvenile
morphologies; old fifth source actor retained. No donor clock changed.
Source selected joint checks, no native author.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import candidate,load_inputs,sha,hd,need,K,D,S,screen_chunked
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import actual_pose,faces,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs,faces2tris,unit,hits,sample
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate,smooth
from derive_dec28_silk_early_one_pair_bipinnate_donor_v4 import build_early_one_pair
from verify_dec28_silk_juvenile_third_fourth_actual_source_v3 import build_world
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain
def first_world(E,Z,J,host,tf,f,i):
 g=float(Z['growth_samples'][i]);plane=J['fixed_ground_plane_m'];F=Z['action_frames'];sc=at(F,Z['actor_0000_scale'],f);rt=at(F,Z['actor_0000_rotation'],f);q=float(sc[1]/Z['actor_0000_scale'][:,1].max())
 if q<=0:return None
 M=build_epigeal_candidate('first_pinnate',q);v=np.asarray(M.vertices)/smooth(q);t=np.asarray(M.triangles,dtype='i4');hinge=-float(rt[0])*(1.-smooth(min(q/.30,1.)));v=v@Rotation.from_euler('x',hinge).as_matrix().T;Q=Rotation.from_euler('xyz',rt).as_matrix();P=(v*sc)@Q.T;P[:,2]*=g
 raw=sample(E.dr,E.raw,f).astype('f8');raw[:,2]=plane+np.minimum(raw[:,2]-plane,0.)+g*np.maximum(raw[:,2]-plane,0.);top=host[:11];c=((1-.84)*raw+.84*top).mean(0);ax=unit(top.mean(0)-raw.mean(0));pet=M.groups[0];dr=unit(P[pet[1]+19]-P[pet[1]+18]);rad=.00072*float(max(sc));rays=[hits(host[ft],c,dr)for ft in tf]
 if not all(len(x)%2 and x[0]>1.8*rad for x in rays):return dict(held='actual first directed material support absent')
 ex=min(x[0]for x in rays);pivot=c+dr*(ex-.72*rad);d=pivot-c
 if abs(float(d@ax))>np.linalg.norm(d-ax*(d@ax)):return dict(held='direct exit axial greater than radial')
 P+=pivot;loc=at(F,Z['actor_0000_location'],f);pre=pivot.copy();pre[2]=plane+(pre[2]-plane)/g;local=v+((pre-loc)@Q)/sc
 replay=(local*sc)@Q.T+loc;replay[:,2]=plane+(replay[:,2]-plane)*g;assert np.max(abs(replay-P))<1e-10
 return dict(M=M,t=t,P=P,local=local,root=pet,pivot=pivot,q=q)
def other_local(Z,J,i,f,C):
 g=float(Z['growth_samples'][int(np.flatnonzero(Z['sample_frames']==f)[0])]);plane=J['fixed_ground_plane_m'];F=Z['action_frames'];sc=C['sc'];rt=C['rt'];Q=Rotation.from_euler('xyz',rt).as_matrix();loc=at(F,Z[f'actor_{i:04d}_location'],f)
 # Exact inverse of old carrier and common affine, after actual finite
 # radial root socket. Source local shape only, no action change.
 p=C['P'].copy();p[:,2]=plane+(p[:,2]-plane)/g;local=((p-loc)@Q)/sc;world=(local*sc)@Q.T+loc;world[:,2]=plane+(world[:,2]-plane)*g;assert np.max(abs(world-C['P']))<1e-10;return local
def main(mode,out):
 assert not out.exists();assert mode in ('selected','all');E=load_inputs();p=need(S/'early-specimen-green-one-pair-source-input.npz','94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a');r=need(S/'early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d')
 pr=need(D/'DEC28-SILK-TRUE-BELOWGRADE-ROOT-ORIGIN-COLLAR-v1.json','159e408e7af1c431fea5f492f9a40cbbca3c34ce59833774e308f21723c5b82b');fr=need(D/'DEC28-SILK-BELOWGRADE-COLLAR-FIRST-PINNATE-DIRECT-SOCKET-v1.json','255900bc556c7dffac4e111ae793de88be9eaad13e6a62938c6d8b11751a7061');lr=need(D/'DEC28-SILK-JUVENILE-THIRD-FOURTH-ACTUAL-SOURCE-v3.json','cb484aadf6b47b0a33ecb728d8c4cc989015ac8dcf8ff70630e452da21383da1')
 J=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);F=faces(Z['root_faces_flat'],Z['root_face_offsets']);tf=[faces2tris(F,k)for k in (0,1)];G=faces(Z['ground_faces_flat'],Z['ground_face_offsets']);gt=[faces2tris(G,k)for k in (0,1)];Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q)
 with np.load(p,allow_pickle=False)as zz:arrays={k:zz[k]for k in zz.files}
 rows=[];poses=[];maskposes=[];local={j:[]for j in(0,2,3)};world={j:[]for j in(0,2,3)};tri={}
 fs=(1.,1.5,2.,5.,15.,22.)if mode=='selected' else Z['sample_frames'].tolist()
 for f in fs:
  i=list(Z['sample_frames']).index(f);old=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);n,metrics=candidate(E,f,old,ground,gt);n=n.astype('f4').astype('f8');changed=np.any(n!=old,1);poses.append(n.astype('f4'));held=[];root_checks=[]
  for k,ft in enumerate(tf):
   a=n[ft];c=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);roof=np.all((ft>=132)&(ft<4092),1)
   scr=screen_chunked(old,n,ft,changed,Q);scr['actual_min_roof_xy_signed_double_area_m2']=float(c[roof,2].min());root_checks.append(scr)
   if scr['actual_new_pairs']or scr['actual_min_roof_xy_signed_double_area_m2']<=0:held.append('actual root self/contact')
   n0,h0=pairs(n[ft[roof]],ground[gt[k]],Q)
   if len(h0):held.append('actual roof-ground triangle contact')
   root_checks[-1].update(actual_roof_ground_narrow_pairs=n0,actual_roof_ground_contacts=len(h0))
  A,_,_,_,_=actual_pose(Z,J,f);cand={0:first_world(E,Z,J,n,tf,f,i),2:build_world(Z,J,2,f,n,tf),3:build_world(Z,J,3,f,n,tf)};actors={}
  for j,C in cand.items():
   if C is None:local[j].append(None);world[j].append(None);continue
   if 'held'in C:held.append(f'actor{j}: {C["held"]}');local[j].append(None);world[j].append(None);continue
   t=C['t'];tri.setdefault(j,t);assert np.array_equal(tri[j],t);local[j].append((C['local']if j==0 else other_local(Z,J,j,f,C)).astype('f4'));world[j].append(C['P'].astype('f4'));actors[j]=dict(v=world[j][-1].astype('f8'),t=t,M=C['M'],pet=C['root'])
  for a in A:
   j=int(a['name'][5:9])
   if j in cand:continue
   if j==1:
    sc=at(Z['action_frames'],Z['actor_0001_scale'],f);qq=float(sc[1]/Z['actor_0001_scale'][:,1].max());M=build_early_one_pair(qq);actors[1]=dict(v=Z['second_world_positions'][i].astype('f8'),t=Z['second_triangles'],M=M,pet=M.groups[0])
   else:actors[j]=dict(v=a['vertices'],t=a['triangles'],M=None,pet=None)
  checks=[]
  for j,A0 in actors.items():
   pet=A0['pet'];tt=A0['v'][A0['t']]
   for k,ft in enumerate(tf):
    count,h=pairs(tt,n[ft],Q)
    if pet is not None:
     seated=(h[:,0]>=pet[3])&(h[:,0]<pet[4]);bad=h[~seated];ok=bool(seated.any())and not len(bad);seat=int(seated.sum())
    else:
     _,oldh=pairs(tt,old[ft],Q);oldset={tuple(x)for x in oldh.tolist()};bad=[x for x in h.tolist()if tuple(x)not in oldset];ok=not bad;seat=None
    if not ok:held.append(f'actor{j} root host contact')
    checks.append(dict(actor=j,fan=k,actual_narrow_pairs=count,finite_petiole_contacts=seat,held_root_contacts=len(bad)))
   if j in (2,3):
    lam=[x for x in A0['M'].groups if x[0].endswith('_lamina')];total=0;own=[]
    for k,u in enumerate(lam):
     for v in lam[k+1:]:
      c,h=pairs(tt[u[3]:u[4]],tt[v[3]:v[4]],Q);total+=c
      if len(h):own.append(dict(a=u[0],b=v[0],contacts=len(h)))
    if own:held.append(f'actor{j} own leaflets contact')
    checks.append(dict(actor=j,actual_own_lamina_narrow_pairs=total,actual_own_lamina_contact_rows=own))
   for l,B0 in actors.items():
    if l<=j:continue
    count,h=pairs(tt,B0['v'][B0['t']],Q);checks.append(dict(actor=j,adjacent_actor=l,actual_narrow_pairs=count,actual_contacts=len(h)))
    if len(h):held.append(f'actors{j}/{l} adjacent leaf contact')
  # New root living cortex field. Keep old source green upper/fan mask
  # exactly where source geometry unchanged; new roof entirely below both
  # real terrain fans -> zero living green root surface weight by anatomy.
  mask=Z['living_cortex_weights'][i].copy();mask[132:4092]=0;maskposes.append(mask)
  rows.append(dict(frame=f,root_pose_sha256=hd(n.astype('f4')),actual_root_checks=root_checks,actual_organ_checks=checks,actual_living_cortex_mask_sha256=hd(mask),held=held));print(f,held,flush=True)
 out.mkdir();rec=out/'joint-source-receipt.json';result=dict(scope='Joint actual selected belowgrade root and four juvenile leaf source candidates, all original source transform/visibility clocks. Fifth unchanged and screened. No native/full-lifecycle art acceptance.',source_inputs={str(x.relative_to(D)):sha(x)for x in(p,r,pr,fr,lr)},mode=mode,actual_joint_source_pass=not any(x['held']for x in rows),rows=rows)
 if result['actual_joint_source_pass'] and mode=='all':
  assert fs==Z['sample_frames'].tolist()
  # f1 hidden source actor scale exact zero; local shape held from first
  # active date, world collapse to exact old carrier location and original g.
  arrays['root_world_positions']=np.asarray(poses,dtype='f4');arrays['living_cortex_weights']=np.asarray(maskposes,dtype='f4')
  for j,tag in ((0,'first'),(2,'third'),(3,'fourth')):
   first=next(v for v in local[j]if v is not None)
   for i,v in enumerate(local[j]):
    if v is not None:continue
    f=fs[i];loc=at(Z['action_frames'],Z[f'actor_{j:04d}_location'],f);plane=J['fixed_ground_plane_m'];loc[2]=plane+(loc[2]-plane)*float(Z['growth_samples'][i]);local[j][i]=first.copy();world[j][i]=np.repeat(loc[None],len(first),axis=0).astype('f4')
   arrays[tag+'_local_positions']=np.asarray(local[j],dtype='f4');arrays[tag+'_world_positions']=np.asarray(world[j],dtype='f4');arrays[tag+'_triangles']=tri[j]
  arc=out/'joint-native-source-input.npz';np.savez_compressed(arc,**arrays);result.update(source_array_archive_sha256=sha(arc),source_array_archive_bytes=arc.stat().st_size,source_arrays={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arrays.items()},source_binding=J)
 rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec))
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]))
