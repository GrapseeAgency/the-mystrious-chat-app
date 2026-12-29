"""Actual six alternate same source twig actors after qualified true
parent aperture and alternate material skin patches. Reconstruct exact
current wood, full all49035 current actor bounds. Conservative envelope
separation before exact narrow both diagonals; possible peer cap stays held."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'ginkgo-visible-root-taper-v4'))
from screen_ginkgo_dec29_actual_v7_0460_layered_crown_contacts import narrow
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--group',type=int,choices=(0,1,2),required=True);p.add_argument('--candidate',type=Path);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual source contact')
 src=pin(D/'Sweetgum-Dec29-Actual-Mature-Terminal-Yard-Native-Source.json','53f13c086ba7474be47ab7d9d89497be83390912edc7bfb4b8a6b1bfa4b24c5f');cur=pin(D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Actors-Hull-Source.json','764c24e90f2e5395c038db5b56ac5d9d88070110cd0970c33f9caee39fccb0ee');inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 parent=pin(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-True-Parent-Aperture-V2-Source.json','b9474d347b69245327d7b82b973d9499ae00014d65b195b47a04801216e0168c');nodes=pin(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-Alternate-Material-Nodes-V5-Source.json','2da163dbd4d0a09675a2c6e2ef0a05c114971bdfd8e7410ef9100c82fa7c416c');need(not parent['actual_held']and not nodes['actual_held'],'actual both reconstructible skin patches independently passed')
 key=W/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Curve-Float-Material-Repair-Two.f32le';need(sha(key)==cur['actual_repaired_wood_source_sha256'],'actual current original geometry')
 def rd(root,m,n,t):p=root/n;need(sha(p)==m['members'][n]['sha256'],'exact '+n);return np.fromfile(p,t)
 root=W/'sweetgum-dec29-actual-mature-terminal-yard-native-source';A=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances';C=W/'sweetgum-dec29-actual-mature-living-leader-actors-hull';V=np.fromfile(key,'<f4').reshape(-1,3);o=rd(root,src,'WoodOffsets.i32le','<i4');f=rd(root,src,'WoodFaceIndices.i32le','<i4')
 def replace(o,f,removed,patch):
  keep=np.ones(len(o)-1,bool);keep[removed]=False;O=np.r_[0,np.cumsum(np.r_[np.diff(o)[keep],[len(x)for x in patch]],dtype=np.int32)];F=np.r_[f[np.repeat(keep,np.diff(o))],np.asarray([j for x in patch for j in x],np.int32)];return O,F
 pc=parent['actual_accepted_source_patch'][0];V[pc['actual_original_moved_collar_and_ring0_ids']]=np.asarray(pc['actual_current_child_collar_ring0_coords_m'],'<f4');V=np.vstack((V,np.asarray(pc['actual_new_parent_skin_vertices_m'],'<f4')));need(dig(V)==pc['actual_current_source_geometry_sha256'],'actual parent reconstructed source exact');o,f=replace(o,f,pc['actual_removed_original_faces'],pc['actual_new_explicit_faces'])
 distal=pin(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-Shaft-And-Distal-Child-Aperture-V3-Source.json','e07f593ca052125bd885ce1caa62511feb05415a27b350ac991a5f48e2b3c0c8');need(not distal['actual_held'],'actual qualified living calibre and small distal child source');dp=distal['actual_accepted_source_patch'][0];V[dp['actual_original_moved_twig_and_child_ring_ids']]=np.asarray(dp['actual_original_moved_ring_new_positions_m'],'<f4');V=np.vstack((V,np.asarray(dp['actual_new_source_vertices_m'],'<f4')));need(dig(V)==dp['actual_candidate_wood_sha256']==nodes['actual_current_reconstructed_wood_sha256'],'actual exact current shaft source');o,f=replace(o,f,dp['actual_removed_source_faces_in_parent_reconstructed_body'],dp['actual_new_explicit_faces']);need(len(o)-1==nodes['actual_current_reconstructed_packed_face_count'],'actual current shaft face roster exact')
 for q in nodes['actual_skin_replacement_rows']:j=q['source_packed_face_id'];need(f[o[j]:o[j+1]].tolist()==q['actual_original_boundary'],'actual alternate original skin boundary exact')
 V=np.vstack((V,np.asarray(nodes['actual_new_material_vertex_rows'],'<f4')));o,f=replace(o,f,[q['source_packed_face_id']for q in nodes['actual_skin_replacement_rows']],[z for q in nodes['actual_skin_replacement_rows']for z in q['actual_new_triangles']])
 ids=rd(A,inst,'SourceActorId.i32le','<i4');h=rd(A,inst,'SourceHostId.i32le','<i4');br=rd(A,inst,'BranchId.i32le','<i4');v=rd(A,inst,'DonorVariant.i32le','<i4');w=rd(A,inst,'SourceMatureSummerWeight.f64le','<f8');M=rd(C,cur,'MatureLeafRest.f64le','<f8').reshape(-1,3,3);B=rd(C,cur,'MatureLeafBounds.f32le','<f4').reshape(-1,2,3);seat=rd(C,cur,'MatureLeafHostPosition.f32le','<f4').reshape(-1,3);targets={q['source_id']:q for q in nodes['actual_new_actor_material_source_rows']};L={int(i):j for j,i in enumerate(ids)};other=np.asarray([i not in targets for i in ids]);need(np.array_equal(seat[other],V[h[other]])and len(ids)==49035,'actual all other original material seats preserved')
 donors={}
 for q in dm['actual_all8_original_source_donors']:
  if q['nursery']:continue
  z=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/q['actual_output_file'],q['actual_output_sha256']);P=np.asarray(z['vertices']);H=ConvexHull(P);need(np.max(P@H.equations[:,:3].T+H.equations[:,3])<1e-12,'actual donor convex enclosure');donors[q['source_variant']]=(P,z['faces'],np.asarray(z['roles']),P[H.vertices],H.equations)
 lo=np.nextafter(B[:,0],np.float32(-np.inf)).astype(float);hi=np.nextafter(B[:,1],np.float32(np.inf)).astype(float)
 for i,q in targets.items():
  k=L[i];need(q['actual_unchanged_donor_variant']==v[k]and q['actual_unchanged_weight']==w[k]and q['actual_original_host']==h[k],'actual original source material donor/weight/identity');h[k]=q['actual_new_material_vertex_id'];M[k]=q['actual_source_new_rest_matrix'];seat[k]=V[h[k]];P=donors[int(v[k])][0]*w[k]@M[k].T+seat[k];lo[k]=P.min(0);hi[k]=P.max(0)


 # Exact independently reconstructed candidate; new physical skin must
 # face outward and cap tissue remain coherent. Original source actor
 # identity, weight and material clock kept with rigid rest rebind.
 from scipy.spatial.transform import Rotation
 patch=pin(D/'Sweetgum-Dec29-Actual-Mature-Parent640-Four-Terminal-Shoot-Calibre-Compact-Aperture-V2-Source.json','d29ffdd0d549025d8b1c33bdd1597a75887254ccd540d82da16784eed9579d56');need(not patch['actual_held'] and dig(V)==patch['actual_original_current_wood_sha256'],'actual exact qualified local source')
 X=V.copy();moved=np.array(patch['actual_original_source_moved_vertex_ids']);X[moved]=np.array(patch['actual_candidate_moved_position_m'],'<f4');X=np.vstack((X,np.array(patch['actual_new_source_cap_vertices_m'],'<f4')));need(dig(X)==patch['actual_new_source_geometry_sha256'],'actual exact reconstructed source physical patch')
 g=W/'sweetgum-dec28-cold-source/geometry';gc=pin(g/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');meta=pin(g/'Source-Geometry-Metadata.json',gc['members']['Source-Geometry-Metadata.json']['sha256']);DD=rd(g,gc,'Dense-Vertex-Map.i32le','<i4');axes=(640,3136,3137,3138,3139);R={};C={};C0={}
 for i in axes:
  q=meta['axes'][i];R[i]=DD[meta['offset'][i]:meta['offset'][i]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);C[i]=X[R[i]].astype(float).mean(1);C0[i]=V[R[i]].astype(float).mean(1)
 faces=patch['actual_new_source_explicit_faces'];reports=[]
 def unit(x):return x/np.linalg.norm(x)
 def outward(F,d,center,axis,cap=False):
  T,Fi=triangulate(F,range(len(F)),d);Y=X[T].astype(float);N=np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]);m=Y.mean(1);r=m-(center+((m-center)@axis)[:,None]*axis)
  if cap:r+=axis[None,:]*.0002
  dot=np.sum(N*r,axis=1);area=np.linalg.norm(N,axis=1);return {'actual_source_triangles':len(T),'actual_outward_held_faces':np.unique(Fi[(dot<=0)|(area<=1e-11)]).tolist(),'actual_min_double_area_m2':float(area.min()),'actual_min_outward_projection':float(dot.min())}
 for q in patch['actual_compact_child_aperture_rows']:
  i=q['source_axis'];k=q['actual_original_axial_interval'];start=q['actual_new_aperture_face_start'];n=q['actual_new_parent_skin_face_count'];m=q['actual_new_annulus_face_count'];center=C[640][k];pa=unit(C[640][k+1]-center);a0=unit(C[i][1]-C0[i][0]);root=np.asarray(q['actual_new_child_root_center_m']);rootaxis=unit(C[i][1]-root)
  for d in (0,1):
   s1=outward(faces[start:start+n],d,center,pa);s2=outward(faces[start+n:start+n+m],d,root,a0);reports.append({'source_axis':i,'diag':d,'actual_parent_skin':s1,'actual_child_annulus':s2})
 start=sum(q['actual_new_parent_skin_face_count']+q['actual_new_annulus_face_count']for q in patch['actual_compact_child_aperture_rows'])
 caps=[]
 for q in patch['actual_new_source_cap_rows']:
  i=q['source_axis'];n=len(q['actual_unchanged_terminal_source_ring_ids'])*5;center=C[i][-1];ax=unit(center-C[i][-2])
  for d in (0,1):caps.append({'source_axis':i,'diag':d,**outward(faces[start:start+n],d,center,ax,True)})
  start+=n
 need(start==len(faces),'actual all new skin and terminal face rows reviewed')
 # Transport original material rest through current radial/tangent frame,
 # same leaf donor and size, real host on new enlarged twig tissue.
 def basis(Q,i,host):
  rr=R[i];k,j=np.argwhere(rr==host)[0];cc=Q[rr].astype(float).mean(1);t=unit(cc[min(k+1,len(cc)-1)]-cc[max(k-1,0)]);n=Q[host].astype(float)-cc[k];n=unit(n-t*(n@t));return np.c_[n,t,np.cross(n,t)]
 birth=rd(W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances',inst,'SourceBirth.f64le','<f8');phase=rd(W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances',inst,'SourceAnnualPhase.f64le','<f8');rows=[]
 for z in patch['actual_current_41_original_material_actors']:
  i=z['source_id'];k=L[i];branch=z['actual_original_branch'];host=int(h[k]);need(host==z['actual_original_host'] and w[k]==z['actual_original_weight'] and int(v[k])==z['actual_original_donor_variant'],'source original actor')
  B0=basis(V,branch,host);B1=basis(X,branch,host);N=B1@B0.T@M[k];need(abs(np.linalg.det(N)-1)<1e-8,'actual rigid radial material basis')
  P=donors[int(v[k])][0]*w[k]@N.T+X[host];rows.append({'source_id':i,'actual_original_branch':branch,'actual_original_material_host':host,'actual_original_donor_variant':int(v[k]),'actual_original_birth':float(birth[k]),'actual_original_annual_phase':float(phase[k]),'actual_original_weight':float(w[k]),'actual_current_source_material_rest':N.tolist(),'actual_current_source_seat_m':X[host].tolist(),'actual_current_source_world_sha256':dig(P)})
 held=any(q['actual_parent_skin']['actual_outward_held_faces']or q['actual_child_annulus']['actual_outward_held_faces']for q in reports)or any(q['actual_outward_held_faces']for q in caps)
 out={'schema':'anuxeve.sweetgum.actual.parent640_compact_aperture_new_skin_orientation_and_actor_clock_binding','actual_exact_source_patch_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Parent640-Four-Terminal-Shoot-Calibre-Compact-Aperture-V2-Source.json'),'actual_source_geometry_sha256':dig(X),'actual_new_aperture_outward_rows':reports,'actual_new_cap_outward_rows':caps,'actual_source_41_material_actor_rows':rows,'actual_held_new_skin_orientation':held,'scope':'Actual new material skin ordinary source orientation and exact original leaf material clock/ID donor weight rebind. Does not prove leaf-body contacts or whole/native acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),held,[(q['source_axis'],q['diag'],len(q['actual_parent_skin']['actual_outward_held_faces']),len(q['actual_child_annulus']['actual_outward_held_faces']))for q in reports])
if __name__=='__main__':main()
