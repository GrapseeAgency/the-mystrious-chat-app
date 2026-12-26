"""Future ONE focal source-linked real stock Blender pilot. No file save,
render or full author. Root must separately authorize exact current
native parent and existing resource guard, with a positive single-variant V10 donor source
and independent source field receipt. No changes to old actor channels,
same native camera, owner transforms and mesh lineage. No global visual
approval or unrelated organ collision claim.
"""
import bpy,numpy as np,hashlib,json,sys,math
from pathlib import Path
PARENT={'jac':'8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','silk':'032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'}
INPUT={'jac':'5ad26d2abcbb6b21e3e202803c1e45d590c9f158e1ba83a948dd498ffee259bf','silk':'fdc8830b7262833dbf7f34763dfa2663256f5947b524ec9ddbe791b62e336109'}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(p.read_text())
def actual_action(o,N,ignore=None):
 a=o.animation_data.action;out=[];mp={'CONSTANT':0,'LINEAR':1,'BEZIER':2}
 for f in a.fcurves:
  if f.data_path==ignore:continue
  n=len(f.keyframe_points);xy=N['cols'](f.keyframe_points,'co',2);interp=np.array([mp[y.interpolation]for y in f.keyframe_points],dtype='u1');out.append([f.data_path,f.array_index,n,hd(xy),hd(interp)])
 return hs(sorted(out))
def update(s,t):
 k=int(t);s.frame_set(k,subframe=t-k);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def native_local(o,dg,N):
 e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
 try:
  v=N['cols'](m.vertices,'co',3);l=N['cols'](m.loops,'vertex_index',1,'i4').ravel();f=np.r_[N['cols'](m.polygons,'loop_start',1,'i4').ravel(),np.int32(len(l))].astype('i4');return v,l,f,np.asarray(e.matrix_world,dtype='f8')
 finally:e.to_mesh_clear()
def face_tri(L,F,fan):
 out=[]
 for j in range(len(F)-1):
  q=L[F[j]:F[j+1]].tolist();q=q if fan==0 else q[1:]+q[:1];out.extend((q[0],q[i],q[i+1])for i in range(1,len(q)-1))
 return np.asarray(out,dtype='i4')
def bearing_proof(old,new,L,F,world,host,dg,N,K):
 p,pl,pf,w=native_local(host,dg,N);p=p.astype('f8')@w[:3,:3].T+w[:3,3];x=old.astype('f8')@world[:3,:3].T+world[:3,3];y=new.astype('f8')@world[:3,:3].T+world[:3,3]
 d=np.any(old!=new,axis=1);narrow=0;prior=0;bad=[]
 for fan in (0,1):
  a=face_tri(L,F,fan);b=face_tri(pl,pf,fan);ii=np.flatnonzero(np.any(d[a],axis=1));a0=a[ii];aa=y[a0];bb=p[b]
  i,j=np.nonzero(np.all((aa.min(1)[:,None]<=bb.max(1)[None]+K['TOL'])&(bb.min(1)[None]<=aa.max(1)[:,None]+K['TOL']),axis=2));narrow+=len(i)
  if not len(i):continue
  good=(np.linalg.norm(np.cross(aa[i,1]-aa[i,0],aa[i,2]-aa[i,0]),axis=1)>1.e-18)&(np.linalg.norm(np.cross(bb[j,1]-bb[j,0],bb[j,2]-bb[j,0]),axis=1)>1.e-18);i=i[good];j=j[good]
  h=K['sat'](aa[i],bb[j]);i=i[h];j=j[h]
  if not len(i):continue
  o=K['sat'](x[a0[i]],bb[j]);prior+=int(o.sum())
  bad.extend((fan,int(ii[ib]),int(jb))for ib,jb in zip(i[~o],j[~o]))
 assert not bad,(host.name,'new actual bearing wood intersections',bad[:12])
 return dict(actual_native_bearing_axis=host.name,actual_changed_donor_bearing_narrow_checks=narrow,actual_prior_old_bearing_contact_pairs=prior,actual_new_bearing_axis_contacts=0)
def scalar(a,t,g=False):
 q=np.asarray(a,dtype='f8')
 if g:return q[np.clip(np.searchsorted(q[:,0],t,side='right')-1,0,len(q)-1),1]<.5
 return np.interp(t,q[:,0],q[:,1])
def main():
 assert '--' in sys.argv;q=sys.argv[sys.argv.index('--')+1:];assert len(q)==6
 base=Path(q[0]);sp=q[1];assert sp in PARENT;folder=base/'structural-realism/actual-juvenile-compound-leaf-development-source-study';assert sha(bpy.data.filepath)==PARENT[sp]
 variant=int(q[5]);assert variant in (0,1);pp=folder/'actual-young-pinna-single-variant-v10-attempt1'/('%s-%02d.json'%(sp,variant));ip=folder/'independent-juvenile-field-interface-v2-attempt1'/('%s-%02d.json'%(sp,variant));assert sha(pp)==q[2]and sha(ip)==q[3];proof=read(pp);ind=read(ip);assert ind['exact_new_candidate_receipt_sha256']==q[2]and ind['exact_original_juvenile_donor_actor_input_sha256']==INPUT[sp]
 rawp=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json');assert sha(rawp)==INPUT[sp];raw=read(rawp);assert proof['source_actual_input_sha256']==INPUT[sp]
 nr=folder/'native_actual_young_leaf_development_field_v1.py';assert sha(nr)=='3ff558af35fc52a45ddf14589196ecf49d5e5feb49d63c92bf98abed51fedc92';N={};exec(compile(nr.read_bytes(),nr.name,'exec'),N)
 kp=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 passed={a['variant']for a in proof['actual_original_donor_rows']if a['actual_future_source_acceptance'] is not None};assert passed
 old={a['name']:a for a in raw['actual_exact_original_young_leaf_actor_inputs']};owner={a['axis']:a for a in raw['actual_exact_original_young_leaf_owner_inputs']};S=bpy.context.scene;camera=S.camera.name
 requested=q[4];rows=[r for r in proof['actual_original_young_actors']if r['variant']in passed and r['actor']==requested];assert len(rows)==1
 r=rows[0];w=old[requested];ow=owner[w['axis']];o=bpy.data.objects[requested];assert o.parent.name==ow['native_actor']and actual_action(o,N)==r['original_actor_action_sha256']and actual_action(o.parent,N)==r['original_owner_action_sha256']
 var=r['variant'];donor=raw['actual_native_original_young_donors'][var];assert var==variant;d=proof['actual_original_donor_rows'][0];assert d['variant']==var;V=N['check_old'](o.data,donor)
 t0=r['source_actual_first_visible_pose'];t1=r['source_local_unfold_end'];dates=np.unique(np.array([t0,round((t0+t1)*1.0)/2.,t1],dtype='f8'));assert len(dates)==3 and np.all((dates>=1)&(dates<451))
 vis=scalar(w['actual_native_gate_keys'],dates,True)&scalar(ow['gate_keys'],dates,True)&(scalar(ow['scale_keys'],dates)>0.)&(np.max([scalar(k,dates)for k in w['actual_native_scale_xyz_keys']],axis=0)>0.);assert vis.all(),'requested native actor not truly visible at all intended dates'
 oldposes=[]
 for t in dates:
  dg=update(S,float(t));v,l,f,mw=native_local(o,dg,N);assert hd(l)==donor['actual_corners_sha256']and hd(f)==donor['actual_face_offsets_sha256'];assert np.array_equal(v,V),'old local stock donor shape must be exact unfolded during early source phase'
  oldposes.append((v,l,f,mw))
 fields=N['fields'](o.data,donor,d,True);group,sock=N['make_group']();mod,path=N['bind_actor'](o,r,ow['native_actor'],donor['native_donor_name'],group,sock)
 result=[]
 for t,(oldv,l,f,mw)in zip(dates,oldposes):
  dg=update(S,float(t));v,l2,f2,w2=native_local(o,dg,N);assert np.array_equal(l,l2)and np.array_equal(f,f2)and np.array_equal(mw,w2) and S.camera.name==camera
  phase=float(np.clip((t-t0)/(t1-t0),0.,1.));expected=N['local_expected'](oldv,fields,phase);err=float(np.max(abs(v-expected)));assert err<3.e-7 and np.array_equal(v[:20],oldv[:20]) 
  p=bearing_proof(oldv,v,l,f,mw,o.parent,dg,N,K);result.append(dict(actual_source_frame=float(t),actual_phase=phase,actual_native_target_local_error_m=err,actual_old_local_position_sha256=hd(oldv),actual_new_native_local_position_sha256=hd(v),actual_old_native_actor_matrix_preserved=True,actual_main_rachis_preserved=True,actual_native_bearing_clearance=p))
 assert actual_action(o,N,path)==r['original_actor_action_sha256']and actual_action(o.parent,N)==r['original_owner_action_sha256']and N['check_old'](o.data,donor).shape==V.shape and sha(bpy.data.filepath)==PARENT[sp]
 print(json.dumps(dict(scope='One actual source-linked focal young compound leaf in-memory stock native local deformation and own original bearing-wood comparison. No file saved, no render, no full neighboring organ scene claim. Root guard required.',species_slug=sp,actual_original_native_parent_sha256=PARENT[sp],exact_source_candidate_sha256=q[2],exact_independent_source_receipt_sha256=q[3],actual_original_actor=requested,actual_donor=donor['native_donor_name'],source_original_actor_gate_channels_exact=True,source_scene_original_camera_exact=True,actual_native_focal_pose_rows=result),ensure_ascii=False,separators=(',',':')),flush=True)
main()
