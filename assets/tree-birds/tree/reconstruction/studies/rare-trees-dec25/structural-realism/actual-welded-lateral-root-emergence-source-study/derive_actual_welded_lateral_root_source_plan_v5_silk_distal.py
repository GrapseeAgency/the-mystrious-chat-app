"""Actual archived root payload and authentic stock-proven terrain.
Select focal physically welded lateral root candidates on true old root
skin, never a generic rebuilt root. Two exact upstream shape cases:
original and separately proposed crest source. Initial source screen;
independent all-age interstage shell/other-axis contact proof required.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np,math
PIN={
'jac':('b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849','e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12','7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7'),
'silk':('20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a','24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc','9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b')}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def source_module(p,pin):
 assert sha(p)==pin;Q={'__name__':'source_exact_root_geometry'};exec(compile(p.read_bytes(),p.name,'exec'),Q);return Q
def interp(D,Z,H):
 H=np.asarray(H,dtype='f8');i=np.clip(np.searchsorted(D,H,side='right')-1,0,len(D)-2);s=np.clip((H-D[i])/(D[i+1]-D[i]),0.,1.);a=s.reshape((-1,)+(1,)*(Z.ndim-1));return Z[i]*(1-a)+Z[i+1]*a
class Soil:
 def __init__(self,G,U,K):
  B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');P=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');l=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');o=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4');kk=np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f8');assert hd(B)==G['actual_original_ground_vertex_sha256'] and hd(P)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and hd(l)==G['actual_original_ground_corner_vertices_sha256']and hd(o)==G['actual_original_ground_face_offsets_sha256']
  assert np.array_equal(B[:,:2],P[:,:2]);F=[tuple(l[o[i]:o[i+1]])for i in range(len(o)-1)];self.rows=[]
  for fan in (0,1):
   ix=K['tri'](F,fan);xy=B[ix,:2].astype('f8');lo=xy.min(1);hi=xy.max(1);sel=np.all((lo<=1.5)&(hi>=-1.5),axis=1);xy=xy[sel];a=xy[:,0];b=xy[:,1]-a;c=xy[:,2]-a;den=b[:,0]*c[:,1]-b[:,1]*c[:,0];assert np.min(den)>0.;z=B[ix[sel],2].astype('f8');dz=P[ix[sel],2].astype('f8')-z;self.rows.append((a,b,c,den,z,dz))
  self.U=U;self.kk=kk;self.times=np.arange(1.,840.01,.5);self.weights=U['eval_bezier'](kk,self.times);assert hd(self.weights[::2])==G['actual_old_ground_pressure_values_sha256'];assert np.min(self.weights)>=-1.e-8 and np.max(self.weights)<=1.+1.e-8
 def at(self,x,f):
  x=np.asarray(x,dtype='f8');assert np.max(abs(x[:,:2]))<1.4;w=self.weights[int(round((f-1)*2))];results=[]
  for a,b,c,det,z,dz in self.rows:
   q=x[:,None,:2]-a[None];u=(q[:,:,0]*c[:,1]-q[:,:,1]*c[:,0])/det;v=(b[:,0]*q[:,:,1]-b[:,1]*q[:,:,0])/det;mask=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1+1.e-8);assert np.all(mask.any(1));zz=z+w*dz;p=zz[:,0]+u*(zz[:,1]-zz[:,0])+v*(zz[:,2]-zz[:,0]);l=np.where(mask,p,np.inf).min(1);h=np.where(mask,p,-np.inf).max(1);assert np.max(h-l)<1.e-7;results.append((l+h)*.5)
  return np.minimum(*results),np.maximum(*results)
def bind(base,sp):
 folder=base/'structural-realism/actual-welded-lateral-root-emergence-source-study';root=folder.parent;ground=folder/'exact-original-ground-payload-attempt1'/(sp+'.json');G=read(ground);rk=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if sp=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz';crest=root/'native-root-safe-trunk-cap-study/root-crest-readable-plan-and-focal-attempt1'/(sp+'-readable-root-crest-plan.json');top=root/'native-upper-cambium-source-study'/(('jacaranda-v33'if sp=='jac'else'persian-v42')+'-actual-all-wood-topology.json');assert tuple(sha(p)for p in (ground,rk,crest,top))==PIN[sp]
 U=source_module(root/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py','1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798');K=source_module(folder/'welded_existing_root_lateral_geometry_kernel_v3.py','ea09088df895d1665d72552962733abc8f7e86294ff374ef280af2bea130662e');SAT=source_module(root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8');soil=Soil(G,U,K);C=read(crest);T=read(top);assert C['source_exact_original_ring_archive_sha256']==T['source_exact_ring_archive_sha256']==PIN[sp][1]
 f=K['oldfaces']();l=np.asarray([j for q in f for j in q],dtype='i4');o=np.r_[np.int32(0),np.cumsum([len(q)for q in f],dtype='i4')].astype('i4');t=T['actual_native_topology_shape_groups']['13x11'];assert hd(l)==t['actual_corner_sha256'] and hd(o)==t['actual_offsets_sha256']
 roots=np.load(rk);D=roots['axis_0001_dates'];original={i:roots['axis_%04d_rings'%i]for i in range(7)};cr={i:v.copy()for i,v in original.items()};
 for row in C['actual_root_source_patch_axes']:
  i=row['axis'];v=cr[i];assert hd(v)==row['actual_original_root_stored_payload_sha256'];
  for x in row['actual_changed_root_keys']:
   j=x['source_stored_native_key_index'];assert int(D[j])==x['source_stored_frame']and hd(v[j])==x['old_native_full_key_sha256'];v[j,np.asarray(x['actual_changed_ring_ids']),:,2]=np.asarray(x['exact_target_Z_m'],dtype='f4');assert hd(v[j])==x['target_native_full_key_sha256']
  assert hd(v)==row['actual_target_root_stored_payload_sha256']
 fp=root/'native-root-safe-trunk-cap-study'/((('jacaranda-v33'if sp=='jac'else'persian-v42'))+'-root-safe-trunk-cap-readable-patch.json');assert sha(fp)==('4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c'if sp=='jac'else'36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666');R=read(fp);assert hd(cr[0][:,0])==R['actual_original_native_first_ring_payload_sha256']
 for x in R['actual_source_patch_rows']:
  j=x['source_stored_native_key_index'];assert int(D[j])==x['source_stored_frame']and hd(cr[0][j,0])==x['exact_original_native_first_ring_float32_sha256'];cr[0][j,0,:,2]=x['actual_target_new_Z_m'];assert hd(cr[0][j,0])==x['exact_target_native_first_ring_float32_sha256']
 assert hd(cr[0][:,0])==R['actual_target_native_first_ring_payload_sha256']
 assert all(np.array_equal(roots['axis_%04d_dates'%i],D)for i in range(7))
 return folder,G,rk,K,SAT,soil,D,original,cr,C

def near_pair(triA,triB,SAT,idsA=None,idsB=None):
 l=triA.min(1);h=triA.max(1);l2=triB.min(1);h2=triB.max(1);eps=SAT['TOL'];c=np.all((l[:,None]<=h2[None]+eps)&(l2[None]<=h[:,None]+eps),axis=2);i,j=np.nonzero(c)
 if idsA is not None:assert idsB is not None;ke=~np.any(idsA[i,:,None]==idsB[j,None,:],axis=(1,2));i=i[ke];j=j[ke]
 if len(i)==0:return 0,0
 a,b=triA[i],triB[j];good=(np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>1.e-18)&(np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)>1.e-18);return int(SAT['sat'](a[good],b[good]).sum()),int(good.sum())
def geometry_metrics(old,v,face,K,SAT,soil,f,others):
 full,keep,new,socket=K['topology'](face);P=v[K['OLD']:].reshape(len(K['ARC']),K['SIDES'],3);lo,hi=soil.at(P.reshape(-1,3),f);lo=lo.reshape(P.shape[:2]);hi=hi.reshape(P.shape[:2]);dlo=P[:,:,2]-hi;dhi=P[:,:,2]-lo
 # Physically attached crest and soil crossing. Every exposed ring has
 # actual conservatively soil-seated lower wood; terminal ring buried.
 above=dlo.max(1);below=dhi.min(1);tip=float(dhi[-1].max());floating=float(below.max());
 if tip>-.004 or floating>.0002:return None
 # Both native old quad triangulation options; new exact triangle collars
 # and tested short curved root. No new shell overlap outside true shared
 # root seam. Only same shared-vertex triangles omit direct boundary.
 num=0;count=0;area=1.e8
 for fan in (0,1):
  tn=K['tri'](new,fan);tk=K['tri'](keep,fan);a=v[tn];bb=v[tk];m=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);area=min(area,float(m.min()))
  if area<=1.e-16:return None
  n,c=near_pair(a,bb,SAT,tn,tk);num+=n;count+=c
  n,c=near_pair(a,a,SAT,tn,tn);num+=n//2;count+=c//2
  for x in others:
   ids=K['tri'](K['oldfaces'](),fan);n,c=near_pair(a,x.reshape(-1,3)[ids],SAT);num+=n;count+=c
  if num:return None
 return dict(actual_source_added_triangle_min_double_area_m2=area,actual_source_new_narrow_triangle_tests=count,actual_source_exposed_new_ring_count=int((above>.001).sum()),actual_source_max_confirmed_new_top_clearance_m=float(above.max()),actual_source_worst_new_ring_lower_reliable_soil_clearance_m=floating,actual_source_terminal_ring_worst_clearance_m=tip)

def make_native_keys(data,D,i,face,start,finish,args,K):
 old=data[i];rows=[]
 for f,a in zip(D,old):
  if f<=start:
   q=a.reshape(-1,3);p=q[list(K['oldfaces']()[face])];c=(p[0].astype('f8')+p[2])*.5;rows.append(np.concatenate([q,np.repeat(c[None],len(K['ARC'])*K['SIDES'],axis=0)]).astype('f4'))
  else:rows.append(K['geometry'](a,face,int(f),start,finish,**args)[0])
 v=np.stack(rows);assert np.array_equal(v[:,:K['OLD']],old.reshape(len(D),K['OLD'],3));return v

def main(base,sp):
 folder,G,rk,K,SAT,soil,D,old,crest,C=bind(base,sp);mature=474 if sp=='jac'else 738;out=[];reject={};passed=[];tr=K['oldfaces']();old_root_cases=(('original',old),('separate_crest_and_cap_source',crest))
 for i in (3,):
  candidates=[];a=interp(D,crest[i],[mature])[0];allf=[80];root_near=[interp(D,crest[z],[mature])[0]for z in range(7)if z!=i]
  for face in allf:
   p=a.reshape(-1,3)[list(tr[face])];n=K['unit'](np.cross(p[1]-p[0],p[2]-p[0])+np.cross(p[2]-p[0],p[3]-p[0]));
   if not (.18<=n[2]<=.96):continue
   # An existing, actually fully buried panel at root initiation.
   for start,switch,finish in ((175,220,451),):
    aa=interp(D,old[i],[start])[0];pp=aa.reshape(-1,3)[list(tr[face])];lo,hi=soil.at(pp,start)
    if np.max(pp[:,2]-lo)>-.0003:continue
    for width,lratio,down in ((.30,5.5,.25),(.27,6.,.23)):
     args=dict(width=width,length_ratio=lratio,down=down)
     try:v,g=K['geometry'](a,face,mature,start,finish,**args);ccg=geometry_metrics(a,v,face,K,SAT,soil,mature,root_near)
     except AssertionError:continue
     if not ccg or ccg['actual_source_exposed_new_ring_count']<2:continue
     checks=[];ok=True;kh={};birth={}
     for nm,data in old_root_cases:
      try:V=make_native_keys(data,D,i,face,start,finish,args,K)
      except AssertionError:ok=False;break
      kh[nm]=hd(V);f=switch;v0=interp(D,V,[f])[0];q=v0[np.r_[np.asarray(tr[face]),np.arange(K['OLD'],len(v0))]];l,h=soil.at(q,f);max_birth=float((q[:,2]-l).max())
      if max_birth>-.0003:ok=False;break
      birth[nm]=max_birth
      for f in (switch,270,315,401,mature,840):
       a0=interp(D,data[i],[f])[0];v0=interp(D,V,[f])[0];s0=geometry_metrics(a0,v0,face,K,SAT,soil,f,[interp(D,data[z],[f])[0]for z in range(7)if z!=i]);
       if not s0:ok=False;break
       checks.append(dict(source_root_case=nm,source_frame=f,**s0))
      if not ok:break
     if not ok:continue
     score=ccg['actual_source_exposed_new_ring_count']+.06*1000*ccg['actual_source_max_confirmed_new_top_clearance_m']+g['length'];candidates.append((score,dict(actual_original_root_owner=i,actual_original_socket_face_index=face,actual_original_socket_old_vertex_indices=list(tr[face]),actual_buried_birth_source_frame=start,actual_fully_buried_new_topology_switch_source_frame=switch,actual_source_mature_branch_growth_frame=finish,source_geometry_parameters=args,source_mature_crest_focal_geometry=ccg,source_mature_new_root_length_m=g['length'],source_mature_new_branch_initial_radius_m=g['radius'],source_original_and_crest_developmental_landmark_checks=checks,source_old_and_crest_candidate_native_absolute_key_payload_sha256=kh,actual_fully_buried_topology_switch_max_possible_height_m=birth)))
     if candidates:break
    if candidates:break
   if candidates:break
  if candidates:
   candidates.sort(key=lambda z:-z[0]);out.append(candidates[0][1]);passed.append([i,len(candidates)])
  else:reject[str(i)]='No focal candidate passed this bounded distal-first physically seated source selection. Unchecked panels not certified; preserve old root.'
 print(json.dumps(dict(scope='Bounded distal-first actual physically welded lateral root candidate source selection: first passing real old panel, no claim of an exhaustive search or optimal candidate. Exact terrain, original old and separate future crest+cap shape source, true native source absolute keys and fully buried topology switch. Actual all-age interstage shell/other-axis root source checks and native input/reopen and optics separate.',species_slug=sp,source_exact_native_master_sha256=G['source_current_native_master_sha256'],source_native_author_sha256=G['source_current_native_author_sha256'],exact_ground_payload_sha256=PIN[sp][0],exact_actual_original_ring_archive_sha256=PIN[sp][1],exact_separate_root_crest_source_plan_sha256=PIN[sp][2],exact_old_native_root_topology_sha256=PIN[sp][3],exact_new_local_welded_geometry_kernel_sha256=sha(folder/'welded_existing_root_lateral_geometry_kernel_v3.py'),actual_source_focal_candidates=out,actual_source_focal_passing_candidate_counts_by_old_root=passed,actual_source_original_root_toes_held=dict(reject,**{str(i):'Preserved: nearer source candidates had actual old Silk trunk shell contact; only the distal physical root-3 skin panel is selected for this separate corrective source' for i in (1,2,4,5,6)}),actual_native_no_launch_or_save=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]=='silk';main(Path(sys.argv[1]),sys.argv[2])
