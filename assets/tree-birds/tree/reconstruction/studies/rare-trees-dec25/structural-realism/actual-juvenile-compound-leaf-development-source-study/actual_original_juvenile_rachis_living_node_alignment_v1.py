"""Different physical solution for BOTH actual juvenile compound donors:
the old independent pinna roots already lie on one coherent centerline,
while the main rachis was mistakenly modeled below them. Align ONLY the
two actual interior main-rachis rings to the true existing pinna node
line, growing a continuously supported central compound frond. First
and last central rings and EVERY old pinna tube and leaflet vertex stay
byte-identical; Silk's real old fold shape targets and original actions
are not reauthored. Actual original native source, not a new mesh recipe.
No Blender, no source mutation.
"""
from pathlib import Path
import ast,hashlib,json,sys,math
import numpy as np
PINS={'jac':'5ad26d2abcbb6b21e3e202803c1e45d590c9f158e1ba83a948dd498ffee259bf','silk':'fdc8830b7262833dbf7f34763dfa2663256f5947b524ec9ddbe791b62e336109'}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def unit(p):
 n=np.linalg.norm(p);assert n>1.e-9;return p/n
def rotate(x,a,b):
 a=unit(a);b=unit(b);c=float(np.dot(a,b));v=np.cross(a,b);s=float(np.linalg.norm(v))
 if s<1.e-12:assert c>0.;return x.copy()
 v/=s;return x*c+np.cross(v,x)*s+v[None]*np.sum(x*v,axis=1)[:,None]*(1.-c)
def tri(L,F,fan):
 out=[]
 for i in range(len(F)-1):
  q=L[F[i]:F[i+1]].tolist();q=q if fan==0 else q[1:]+q[:1];out.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
 return np.asarray(out,dtype='i4')
def tube(s,k,n):
 return [(s+i*k+j,s+i*k+(j+1)%k,s+(i+1)*k+(j+1)%k,s+(i+1)*k+j)for i in range(n-1)for j in range(k)]+[tuple(s+j for j in range(k-1,-1,-1)),tuple(s+(n-1)*k+j for j in range(k))]
def main(base,sp):
 root=base/'structural-realism';folder=root/'actual-juvenile-compound-leaf-development-source-study';inp=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json');assert sha(inp)==PINS[sp];data=read(inp)
 kp=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 dp=root/'persian-v42-bare-union-source-audit/verify_primary_cap_seating_all_integer_interstage.py';assert sha(dp)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8';NS={'np':np,'math':math};ff=[n for n in ast.parse(dp.read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='batch_distance'];assert len(ff)==1;exec(compile(ast.Module(body=ff,type_ignores=[]),dp.name,'exec'),NS);dist=NS['batch_distance']
 out=[]
 for d in data['actual_native_original_young_donors']:
  V=np.asarray(d['actual_vertices_xyz_float32_m'],dtype='f4');L=np.asarray(d['actual_native_corner_vertices'],dtype='i4');F=np.asarray(d['actual_native_face_offsets'],dtype='i4');assert hd(V)==d['actual_position_sha256']and hd(L)==d['actual_corners_sha256']and hd(F)==d['actual_face_offsets_sha256']
  P=d['actual_original_pinna_pairs'];N=d['actual_original_leaflet_pairs_per_pinna'];stride=12+14*N;G=tube(0,5,4);pairs=[]
  for i in range(2*P):
   s=20+i*stride;G.extend(tube(s,4,3));pairs.append(s)
   for j in range(2*N):
    k=s+12+7*j;G.extend((k+t,k+(t+1)%6,k+6)for t in range(6))
  assert G==[tuple(L[F[j]:F[j+1]])for j in range(len(F)-1)]
  fans=[tri(L,F,j)for j in (0,1)]
  C=V[:20].astype('f8').reshape(4,5,3).mean(1);B=np.array([V[s:s+4].astype('f8').mean(0)for s in pairs]);assert np.max(abs(B[::2]-B[1::2]))<1.e-8
  b=B[::2];# Actual data indicates geometric line of old source true insertion nodes.
  coef=np.linalg.lstsq(np.c_[np.ones(len(b)),b[:,1]],b[:,2],rcond=None)[0];res=float(np.max(abs(b[:,2]-(coef[0]+coef[1]*b[:,1]))));assert res<1.e-8 and np.max(abs(B[:,0]-C[0,0]))<1.e-8 and abs(C[-1,2]-(coef[0]+coef[1]*C[-1,1]))<1.e-8 and b[0,1]>C[1,1] and b[-1,1]<C[-1,1]
  T=C.copy()
  for i in (1,2):T[i,2]=coef[0]+coef[1]*C[i,1]
  new=V.copy()
  for i in (1,2):
   p=V[5*i:5*(i+1)].astype('f8')-C[i];a=C[i+1]-C[i-1];b0=T[i+1]-T[i-1];w=rotate(p,a,b0)+T[i];new[5*i:5*(i+1)]=w.astype('f4')
  assert np.array_equal(V[:5],new[:5])and np.array_equal(V[15:],new[15:]);assert np.linalg.norm(new[:5].astype('f8').mean(0))<1.e-8
  # Actual ring radii and native vertex ordering retained, real smoother
  # rooted continuous rachis now tracks existing paired pinna nodes.
  cc=new[:20].astype('f8').reshape(4,5,3).mean(1);rr=np.linalg.norm(V[:20].astype('f8').reshape(4,5,3)-C[:,None],axis=2);r1=np.linalg.norm(new[:20].astype('f8').reshape(4,5,3)-cc[:,None],axis=2);raderr=float(np.max(abs(rr-r1)));assert raderr<1.e-8
  oldskin=[];newskin=[];capcounts=[]
  for s,pt in zip(pairs,B):
   cap=V[s:s+4].astype('f8');old=[];candidate=[];cross=0
   for fan in fans:
    k=fan[np.all(fan<20,axis=1)];old.append(float(dist(pt[None],V[k].astype('f8'))[0]));candidate.append(float(dist(pt[None],new[k].astype('f8'))[0]))
    # Actual native pinna cap triangulation physically intersects
    # real source central skin or has its true center strictly inside.
    cidx=fan[np.all((fan>=s)&(fan<s+4),axis=1)];assert len(cidx)==2
    c0=np.repeat(new[cidx].astype('f8'),len(k),axis=0);c1=np.tile(new[k].astype('f8'),(len(cidx),1,1));cross+=int(K['sat'](c0,c1).sum())
   oldskin.append(max(old));newskin.append(max(candidate));capcounts.append(cross)
  assert min(oldskin)>0. and max(newskin)<-1.e-5
  # Local central geometry physically valid.
  minarea=1.;mindot=1.
  for k in fans:
   c=k[np.all(k<20,axis=1)];a=V[c].astype('f8');b0=new[c].astype('f8');u=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);v0=np.cross(b0[:,1]-b0[:,0],b0[:,2]-b0[:,0]);aa=np.linalg.norm(u,axis=1);bb=np.linalg.norm(v0,axis=1);assert min(aa)>1.e-15 and min(bb)>1.e-15
   minarea=min(minarea,float(np.min(bb/aa)));mindot=min(mindot,float(np.min(np.sum(u*v0,axis=1)/(aa*bb))))
  assert minarea>.65 and mindot>.80
  delta=np.zeros_like(V);delta[5:15]=new[5:15]-V[5:15];assert np.array_equal(V+delta,new)
  oldkey=None
  if sp=='silk':
   kk=d['actual_native_shape_key_targets'];oldkey=np.asarray(kk[1]['actual_vertices_xyz_float32_m'],dtype='f4');assert hd(oldkey)==kk[1]['sha256']and np.array_equal(np.array(kk[0]['actual_vertices_xyz_float32_m'],dtype='f4'),V) and np.array_equal(oldkey[:20],V[:20])
  # Check all original old Silk fold donor geometry from actual old
  # endpoint payloads (dense on full 0..1, more than actual old .82
  # animation maximum). For Jac original native local donor is static;
  # all actual 51 old juvenile scale/owner/gate trajectories unchanged.
  fvals=[0.]if oldkey is None else np.linspace(0.,1.,129);bad=[];narrow=0;intent=0;previous=0
  for t in fvals:
   old=V if oldkey is None else (V.astype('f8')*(1-t)+oldkey.astype('f8')*t).astype('f4');n=old+delta;assert np.array_equal(n[:5],old[:5])and np.array_equal(n[15:],old[15:])
   for fan,k in enumerate(fans):
    ci=np.flatnonzero(np.any((k>=5)&(k<15),axis=1));ai=k[ci];bi=k;aa=n[ai].astype('f8');bb=n[bi].astype('f8');i,j=np.nonzero(np.all((aa.min(1)[:,None]<=bb.max(1)[None]+K['TOL'])&(bb.min(1)[None]<=aa.max(1)[:,None]+K['TOL']),axis=2));narrow+=len(i);keep=~np.any(ai[i,:,None]==bi[j,None,:],axis=(1,2));i=i[keep];j=j[keep]
    h=K['sat'](aa[i],bb[j]);i=i[h];j=j[h]
    if not len(i):continue
    h0=K['sat'](old[ai[i]].astype('f8'),old[bi[j]].astype('f8'));previous+=int(h0.sum());i=i[~h0];j=j[~h0]
    for a0,b0 in zip(i,j):
     face=bi[b0];is_pinna_proximal=any(np.all((face>=s)&(face<s+8))and np.any(face<s+4)for s in pairs)
     if not is_pinna_proximal:bad.append(dict(actual_old_fold_weight=float(t),fan=fan,actual_new_collision_face_pair=[int(ci[a0]),int(b0)],actual_triangle_native_points=[ai[a0].tolist(),face.tolist()]))
     else:intent+=1
   if bad:break
  # No hidden geometry or invented closure. Existing source old pinna
  # base center physically embedded, every old lamina fixed. Any
  # other newly introduced contact remains an explicit held donor.
  accepted=not bad
  out.append(dict(variant=d['variant'],native_mesh_name=d['native_donor_name'],actual_original_position_sha256=hd(V),actual_source_candidate_pass=accepted,actual_original_pair_nodes_count=P,actual_original_exact_pinna_root_count=len(pairs),actual_original_centerline_node_fit_max_error_m=res,actual_old_root_center_signed_skin_m=oldskin,actual_candidate_root_center_signed_skin_m=newskin,actual_candidate_real_old_pinna_cap_central_shell_contact_pair_counts=capcounts,actual_candidate_max_root_center_signed_skin_m=float(max(newskin)),actual_old_main_rachis_centers_m=C.tolist(),actual_adjusted_main_rachis_centers_m=cc.tolist(),actual_exact_middle_ring_original_point_range=[5,15],actual_original_root_ring_tip_ring_and_all_original_pinna_leaflets_byte_exact=True,actual_unchanged_true_ring_radii_max_error_m=raderr,actual_min_central_triangle_area_ratio=minarea,actual_min_central_triangle_normal_dot=mindot,actual_native_local_old_fold_samples=len(fvals)if accepted else int(np.searchsorted(fvals,t)+1),actual_local_affected_triangle_narrow_candidates=narrow,actual_prior_old_contacts=previous,actual_new_intentional_real_pinna_rachis_contacts=intent,actual_unintended_new_contacts=bad,actual_candidate_full_point_offset_sha256=hd(delta)if accepted else None,actual_candidate_new_position_sha256=hd(new)if accepted else None,actual_candidate_exact_middle_ring_offset_float32_m=delta[5:15].tolist()if accepted else None))
  print(sp,d['variant'],'PASS'if accepted else bad[:1],file=sys.stderr,flush=True)
 print(json.dumps(dict(scope='Actual juvenile central living rachis alignment to existing original paired pinna nodes, physically rooted continuous source tube. No displacement of old pinna tubes/leaflets, first/last main rings or old fold targets/actions. All genuine old candidate donor contacts preserved/reduced; new intentional true rachis pinna-root contacts explicitly classified. Not full canopy/native visual proof.',species_slug=sp,source_master_sha256=data['source_parent_sha256'],source_author_sha256=data['source_author_sha256'],exact_old_juvenile_source_input_sha256=PINS[sp],actual_original_young_actor_count=data['actual_original_juvenile_actors'],actual_original_young_actors_by_variant=data['actual_original_juvenile_actors_by_variant'],actual_source_donor_rows=out,actual_no_native_execution=True),ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':assert len(sys.argv)==3 and sys.argv[2]in PINS;main(Path(sys.argv[1]),sys.argv[2])
