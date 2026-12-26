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
 U=source_module(root/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py','1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798');K=source_module(folder/'welded_existing_root_lateral_geometry_kernel_v1.py','9156c7b5409bbaa27582c5dab82d7dfc916aaf872f66b1654c64a5009c772475');SAT=source_module(root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8');soil=Soil(G,U,K);C=read(crest);T=read(top);assert C['source_exact_original_ring_archive_sha256']==T['source_exact_ring_archive_sha256']==PIN[sp][1]
 f=K['oldfaces']();l=np.asarray([j for q in f for j in q],dtype='i4');o=np.r_[np.int32(0),np.cumsum([len(q)for q in f],dtype='i4')].astype('i4');t=T['actual_native_topology_shape_groups']['13x11'];assert hd(l)==t['actual_corner_sha256'] and hd(o)==t['actual_offsets_sha256']
 roots=np.load(rk);D=roots['axis_0001_dates'];original={i:roots['axis_%04d_rings'%i]for i in range(7)};cr={i:v.copy()for i,v in original.items()};
 for row in C['actual_root_source_patch_axes']:
  i=row['axis'];v=cr[i];assert hd(v)==row['actual_original_root_stored_payload_sha256'];
  for x in row['actual_changed_root_keys']:
   j=x['source_stored_native_key_index'];assert int(D[j])==x['source_stored_frame']and hd(v[j])==x['old_native_full_key_sha256'];v[j,np.asarray(x['actual_changed_ring_ids']),:,2]=np.asarray(x['exact_target_Z_m'],dtype='f4');assert hd(v[j])==x['target_native_full_key_sha256']
  assert hd(v)==row['actual_target_root_stored_payload_sha256']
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
 if tip>-.004 or floating>.001:return None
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

def main(base,sp):
 folder,G,rk,K,SAT,soil,D,old,crest,C=bind(base,sp);mature=474 if sp=='jac'else 738;birth_dates=[175,198,220];out=[];reject={};passed=[]
 tr=K['oldfaces']()
 for i in range(1,7):
  candidates=[]
  # Both lateral faces of each original root near its visible middle,
  # never original cap seam or distal tips. Actual reference tissue.
  a=interp(D,crest[i],[mature])[0];cc=a.mean(1)
  for j in (2,3,4,5,6):
   for k in range(11):
    face=j*11+k;p=a.reshape(-1,3)[list(tr[face])];n=np.cross(p[1]-p[0],p[2]-p[0])+np.cross(p[2]-p[0],p[3]-p[0]);n=K['unit'](n)
    if not (.18<=n[2]<=.83):continue
    for start in birth_dates:
     aa=interp(D,old[i],[start])[0];pp=aa.reshape(-1,3)[list(tr[face])];b0,b1=soil.at(pp,start)
     if np.max(pp[:,2]-b0)>-.0003:continue
     # Actual face entirely below authentic source ground at birth.
     for width,lratio,down in ((.245,5.5,.29),(.225,5.,.25),(.26,6.,.31),(.24,4.7,.30)):
      finish=451 if start<220 else 474;args=dict(width=width,length_ratio=lratio,down=down)
      try:
       v,g=K['geometry'](a,face,mature,start,finish,**args)
       ccg=geometry_metrics(a,v,face,K,SAT,soil,mature,[interp(D,crest[z],[mature])[0]for z in range(7)if z!=i]);
      except AssertionError:continue
      if not ccg or ccg['actual_source_exposed_new_ring_count']<2:continue
      # Source original and existing crest both hold same physical
      # socket, and mid-development geometry also need real contacts.
      checks=[];ok=True
      for nm,data in (('original',old),('separate_crest_source',crest)):
       for f in (315,401,mature,840):
        a0=interp(D,data[i],[f])[0];v0,g0=K['geometry'](a0,face,f,start,finish,**args);s0=geometry_metrics(a0,v0,face,K,SAT,soil,f,[interp(D,data[z],[f])[0]for z in range(7)if z!=i]);
        if not s0:ok=False;break
        checks.append(dict(source_root_case=nm,source_frame=f,**s0))
       if not ok:break
      if not ok:continue
      score=ccg['actual_source_exposed_new_ring_count']+.06*1000*ccg['actual_source_max_confirmed_new_top_clearance_m']+g['length'];candidates.append((score,dict(actual_original_root_owner=i,actual_original_socket_face_index=face,actual_original_socket_old_vertex_indices=list(tr[face]),actual_buried_birth_source_frame=start,actual_source_mature_branch_growth_frame=finish,source_geometry_parameters=args,source_mature_crest_focal_geometry=ccg,source_mature_new_root_length_m=g['length'],source_mature_new_branch_initial_radius_m=g['radius'],source_original_and_crest_developmental_landmark_checks=checks)))
     if candidates:break
   # all genuine site candidates considered; keep best below.
  if candidates:
   candidates.sort(key=lambda z:-z[0]);row=candidates[0][1];out.append(row);passed.append([i,len(candidates)])
  else:reject[str(i)]='No physically source-seated, visibly exposed and nonintersecting candidate in both exact old and separate proposed crest source landmarks. Preserve original root.'
 print(json.dumps(dict(scope='Focal physical source welded lateral root candidates on actual six existing native root toes. Source exact original current bed, old source ring/face payload and separate future crest patch, new root is real added closed cambial surface. Actual all-age/interstage source topology, soil and complete other-axis contact proof still separately required; future native input/reopen & optics needed.',species_slug=sp,source_exact_native_master_sha256=G['source_current_native_master_sha256'],source_native_author_sha256=G['source_current_native_author_sha256'],exact_ground_payload_sha256=PIN[sp][0],exact_actual_original_ring_archive_sha256=PIN[sp][1],exact_separate_root_crest_source_plan_sha256=PIN[sp][2],exact_old_native_root_topology_sha256=PIN[sp][3],actual_source_focal_candidates=out,actual_source_focal_passing_candidate_counts_by_old_root=passed,actual_source_original_root_toes_held=reject,actual_native_no_launch_or_save=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PIN;main(Path(sys.argv[1]),sys.argv[2])
