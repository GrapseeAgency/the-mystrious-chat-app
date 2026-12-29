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
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--group',type=int,choices=range(20),required=True);p.add_argument('--candidate',type=Path);p.add_argument('--outward',type=Path);p.add_argument('--sample',type=Path);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual source contact')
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
 # Genuine proximal root collar: retain donor blade and entire distal stalk;
 # raise the original open basal rim onto its new short organic tissue neck,
 # add a narrower basal rim entering the actual local host by 0.045 mm, matched actual cortical material cell.
 changed={}
 for i in sorted(targets):
  k=L[i];P,F,R,*_=donors[int(v[k])];orig=P.copy();P=P.copy();F=[list(x) for x in F];R=R.copy()
  ring=np.where(P[:,1]==0)[0];need(len(ring)==5,'actual original proximal ring')
  P[ring,1]=.0007
  n=len(P);ring2=orig[ring].copy();# Match the actual triangulated cortical material cell, rather than a circular
  # rim that cuts through adjacent physical faces. Retain a broad visible rim.
  tri=V[targets[i]['actual_source_base_triangle']].astype(float)
  xy=((tri-seat[k])@M[k]/w[k])[:,[0,2]]
  # Ordered triangle constraints, all rays from actual anchor interior.
  for j in range(5):
   u=ring2[j,[0,2]];limits=[]
   for a0,b0 in zip(xy,np.roll(xy,-1,axis=0)):
    e=b0-a0;sg=np.sign((e[0]*(-a0[1])-e[1]*(-a0[0])));d0=sg*(e[0]*(-a0[1])-e[1]*(-a0[0]));slope=sg*(e[0]*u[1]-e[1]*u[0])
    need(d0>0,'actual anchor inside parent material triangle')
    if slope<0:limits.append(d0/-slope)
   ring2[j,[0,2]]*=min([.72]+[.68*x for x in limits])
  ring2[:,1]=-.000045
  if i in (10410,10411,10412):
   # Actual adjoining independent lateral skin face crosses below at this
   # material station. Permit physical proximal membrane to lie over it
   # and connect on the other tissue sectors, rather than intersect it.
   fi={10410:200946,10411:317665,10412:341435}[i];obs=(V[f[o[fi]:o[fi+1]]].astype(float)-seat[k])@M[k]/w[k]
   tris=[obs] if len(obs)==3 else [obs[z] for z in ([0,1,2],[0,2,3],[1,2,3],[1,3,0])];planes=[]
   for tri in tris:
    uv=tri[:,[0,2]];A=np.vstack((uv.T,np.ones(3)));planes.append((A,tri[:,1]))
   for j in ((0,1,3,4)if i==10410 else ((0,1,2,3)if i==10412 else (0,1,2))):
    # Preserve broad rim and cortical footprint; only raise this local thin
    # cuticle over the measured neighboring sheet (no blade scale change).
    heights=[float(np.linalg.solve(A,np.r_[ring2[j,[0,2]],1.])@yy) for A,yy in planes if abs(np.linalg.det(A))>1e-14];need(heights,'actual nondegenerate adjacent material chart');ring2[j,1]=max([.000025]+[h0+.000025 for h0 in heights])
  P=np.vstack((P,ring2))
  F += [[n+j,n+(j+1)%5,int(ring[(j+1)%5]),int(ring[j])] for j in range(5)]
  R=np.r_[R,np.ones(5,dtype=R.dtype)];H=ConvexHull(P);donors[i+100000]=(P,F,R,P[H.vertices],H.equations);v[k]=i+100000
  Q=P*w[k]@M[k].T+seat[k];lo[k]=Q.min(0);hi[k]=Q.max(0)
  changed[str(i)]={'actual_donor_variant_original':targets[i]['actual_unchanged_donor_variant'],'actual_replaced_base_rim_vertices':ring.tolist(),'actual_replaced_base_rim_coordinates':P[ring].tolist(),'actual_added_basal_rim_vertices':ring2.tolist(),'actual_added_face_indices':F[-5:],'actual_all_other_original_donor_vertices_unchanged':bool(np.array_equal(np.delete(P[:len(orig)],ring,0),np.delete(orig,ring,0))),'actual_all_original_donor_faces_retained':True,'actual_new_root_body_sha256':dig(Q)}
 # Source-specific petioles arc through actual tissue rings rather than
 # spinning the entire attached blade. Root collar and root-facing rim
 # remain exact. Preserve all original centreline segment lengths and ring
 # radii, and carry the full blade/veins rigidly after terminal ring.
 from scipy.spatial.transform import Rotation
 for target in (10410,10412):
  k=L[target];P,F,R,*_=donors[int(v[k])];P0=P.copy()
  stem=sorted({j for z,fl in enumerate(F[:-5])if R[z]==1 for j in fl});rootextra=np.arange(len(P)-5,len(P));base=np.asarray(stem);leaf=np.setdiff1d(np.arange(len(P)),np.r_[base,rootextra]);y=P0[base,1];yy=np.unique(y);rr=[base[y==q0]for q0 in yy];C=np.asarray([P0[jj].mean(0)for jj in rr]);length=np.linalg.norm(np.diff(C,axis=0),axis=1);u=np.r_[0.,np.cumsum(length)]/length.sum();need(len(rr)==4,'actual four unique stalk stations')
  # Distinct original material neighbors; envelope culling is conservative
  # and only ranks candidates (acceptance remains exact strict checks).
  def env(j):
   _,_,_,hv,E=donors[int(v[j])];world=hv*w[j]@M[j].T+seat[j];N=E[:,:3]@M[j].T;dd=E[:,3]*w[j]-N@seat[j];return world,N,dd
  sphere=np.linalg.norm(P0,axis=1).max()*w[k]+float(length.sum()*w[k]);near=np.flatnonzero(np.all((lo<=seat[k]+sphere)&(hi>=seat[k]-sphere),axis=1));peer_map={int(j):env(j)for j in near if j!=k}
  choices=[]
  for angle,az,roll in ([(28,180,0)] if target==10410 else [(64,45,-70)]):
   for _one in (0,):
    ax=np.array([np.cos(np.deg2rad(az)),0,np.sin(np.deg2rad(az))]);rad=np.deg2rad(angle)
    ro=[Rotation.from_rotvec(ax*(rad*(x*x*(3-2*x)))).as_matrix()for x in u]
    D1=np.vstack([C[0],C[0]+np.cumsum([Rotation.from_rotvec(ax*(rad*(.5*(u[j]+u[j+1]))**2*(3-2*.5*(u[j]+u[j+1])))).as_matrix()@(C[j+1]-C[j]) for j in range(len(C)-1)],axis=0)])
    A=P0.copy()
    for jj,cc,cc1,r0,u0 in zip(rr,C,D1,ro,u):
     torsion=Rotation.from_rotvec(np.array([0,1,0])*np.deg2rad(roll*u0*u0*(3-2*u0))).as_matrix();A[jj]=(P0[jj]-cc)@torsion.T@r0.T+cc1
    torsion=Rotation.from_rotvec(np.array([0,1,0])*np.deg2rad(roll)).as_matrix();A[leaf]=(P0[leaf]-C[-1])@torsion.T@ro[-1].T+D1[-1]
    need(np.max(np.abs(np.linalg.norm(np.diff(D1,axis=0),axis=1)-length))<1e-12,'true source stalk arc invariant')
    Q=A*w[k]@M[k].T+seat[k];HH=ConvexHull(Q);E=HH.equations;hv=Q[HH.vertices];l=Q.min(0);h1=Q.max(0);gaps=[]
    for j in near:
     if j==k or np.any(lo[j]>h1+1e-9)or np.any(hi[j]<l-1e-9):continue
     Pp,N,dd=peer_map[int(j)];gap=max(float(np.max(np.min(hv@N.T+dd,axis=0))),float(np.max(np.min(Pp@E[:,:3].T+E[:,3],axis=0))));gaps.append((gap,int(ids[j])))
    bad=[z for z in gaps if z[0]<=1e-8];choices.append((len(bad),sum(-x[0]for x in bad),angle,az,A,Q,D1,bad,roll))
  opt=min(choices,key=lambda x:(x[0],x[1],x[2],x[3]));nn,gap,angle,az,A,Q,D1,bad,roll=opt;H=ConvexHull(A);donors[int(v[k])]=(A,F,R,A[H.vertices],H.equations);lo[k]=Q.min(0);hi[k]=Q.max(0)
  z=changed[str(target)];z['actual_physical_stalk_bend_degrees']=angle;z['actual_physical_stalk_bend_azimuth']=az;z['actual_actual_distal_physical_torsion_degrees']=roll;z['actual_old_stalk_centerline_m']=C.tolist();z['actual_new_stalk_centerline_m']=D1.tolist();z['actual_root_rim_geometry_preserved']=bool(np.array_equal(A[rootextra],P0[rootextra])and np.array_equal(A[rr[0]],P0[rr[0]]));z['actual_bend_options_ranked']=[(q[0],q[1],q[2],q[3],q[7],q[8])for q in choices];z['actual_new_root_body_sha256']=dig(Q)
  if target==10410:need(dig(Q)=='affb4d9fe6133055348598f0a7811a996a372a95ca0570f706d7c2c1316963a9','exact qualified prior 10410 arc restored before final candidate')
 # Preserve all five already qualified and exact held original 10412
 # before evaluating independent real neighboring petioles on different
 # original shoots. Joint candidate never changes their leaf dimensions,
 # original seats, growth / annual clocks or owner material.
 need(changed['10412']['actual_new_root_body_sha256']=='355a11d67cdc9696f061d4e8a90454b237c0a0354b9309a1ca5fbaedd24cd832','exact last held 10412 physical pose')
 prior=pin(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-Five-Physical-Leaf-Lineage-Source.json','b916defced0eaae7c8ec78418d49a66b070409746418fe0d9a3f6944da6385cf')
 for z in prior['actual_five_qualified_source_rows']:
  need(changed[str(z['source_id'])]['actual_new_root_body_sha256']==z['actual_exact_contact_row']['actual_source_world_sha256'],'actual five qualified invariant')
 J=(22780,22794);Jk={L[i]for i in J};G={};birth=rd(W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances',inst,'SourceBirth.f64le','<f8');phase=rd(W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances',inst,'SourceAnnualPhase.f64le','<f8')
 def make(i,angle,az,roll):
  k=L[i];P,F,R,*_=donors[int(v[k])];stem=np.asarray(sorted({j for z,fl in enumerate(F)if R[z]==1 for j in fl}));leaf=np.setdiff1d(np.arange(len(P)),stem);rr=[stem[P[stem,1]==q]for q in np.unique(P[stem,1])];C=np.asarray([P[x].mean(0)for x in rr]);L0=np.linalg.norm(np.diff(C,axis=0),axis=1);u=np.r_[0.,np.cumsum(L0)]/L0.sum();need(len(rr)==4,'actual original four stalk material stations')
  ax=np.array([np.cos(np.deg2rad(az)),0,np.sin(np.deg2rad(az))]);rad=np.deg2rad(angle);smooth=lambda x:x*x*(3-2*x)
  ro=[Rotation.from_rotvec(ax*(rad*smooth(x))).as_matrix()for x in u]
  D1=np.vstack([C[0],C[0]+np.cumsum([Rotation.from_rotvec(ax*(rad*smooth(.5*(u[j]+u[j+1])))).as_matrix()@(C[j+1]-C[j])for j in range(len(C)-1)],axis=0)])
  A=P.copy()
  for jj,cc,cc1,r0,u0 in zip(rr,C,D1,ro,u):
   torsion=Rotation.from_rotvec(np.array([0,1,0])*np.deg2rad(roll*smooth(u0))).as_matrix();A[jj]=(P[jj]-cc)@torsion.T@r0.T+cc1
  torsion=Rotation.from_rotvec(np.array([0,1,0])*np.deg2rad(roll)).as_matrix();A[leaf]=(P[leaf]-C[-1])@torsion.T@ro[-1].T+D1[-1]
  A[rr[0]]=P[rr[0]]
  if angle==0 and roll==0:A=P.copy()
  need(np.max(np.abs(np.linalg.norm(np.diff(D1,axis=0),axis=1)-L0))<1e-12 and np.array_equal(A[rr[0]],P[rr[0]]),'actual donor root exact and all original arc intervals preserved')
  Q=A*w[k]@M[k].T+seat[k];HH=ConvexHull(Q);E=HH.equations;hv=Q[HH.vertices]
  return (A,Q,hv,E,C,D1,angle,az,roll,F,R)
 def gap(z,other):P,N,dd=other;hv=z[2];E=z[3];return max(float(np.max(np.min(hv@N.T+dd,axis=0))),float(np.max(np.min(P@E[:,:3].T+E[:,3],axis=0))))
 def env(j):
  _,_,_,hv,E=donors[int(v[j])];world=hv*w[j]@M[j].T+seat[j];N=E[:,:3]@M[j].T;dd=E[:,3]*w[j]-N@seat[j];return world,N,dd
 if a.candidate is None:
  for i in J:
   k=L[i];P=donors[int(v[k])][0];radius=np.linalg.norm(P,axis=1).max()*w[k]+.12;near=np.flatnonzero(np.all((lo<=seat[k]+radius)&(hi>=seat[k]-radius),axis=1));envs={int(j):env(j)for j in near if j not in Jk};options=[]
   for angle,az,roll in [(0,0,0)]+[(aa,zz,rr0)for aa in (24,44,64)for zz in (0,45,90,135,180,225,270,315)for rr0 in (-35,35)]:
    z=make(i,angle,az,roll);l=z[1].min(0);u0=z[1].max(0);bad=[]
    for j,ee in envs.items():
     if np.any(lo[j]>u0+1e-9)or np.any(hi[j]<l-1e-9):continue
     gg=gap(z,ee)
     if gg<=1e-8:bad.append((int(ids[j]),gg))
    targetgap=gap(z,env(L[10412]));score=(targetgap<=1e-8,len(bad),sum(-y for _,y in bad),angle,abs(roll),az)
    options.append((score,z,bad,targetgap))
   G[i]=sorted(options,key=lambda x:x[0])[:6]
  opts=[]
  for a0 in G[J[0]]:
   for b0 in G[J[1]]:
    z0=a0[1];z1=b0[1];E=z1[3];gg=gap(z0,(z1[2],E[:,:3],E[:,3]));score=(int(a0[0][0])+int(b0[0][0]),int(gg<=1e-8),a0[0][1]+b0[0][1],a0[0][2]+b0[0][2]+max(0.,-gg),z0[6]+z1[6])
    opts.append((score,z0,z1,a0,b0,gg))
  best=min(opts,key=lambda x:x[0]);rows=[]
  for i,z,option in zip(J,best[1:3],best[3:5]):
   k=L[i];rows.append({'source_id':i,'actual_source_original_host':int(h[k]),'actual_source_branch':int(br[k]),'actual_source_original_donor_variant':int(v[k]),'actual_source_weight':float(w[k]),'actual_source_birth':float(birth[k]),'actual_source_annual_phase':float(phase[k]),'actual_bend_degrees':z[6],'actual_bend_azimuth':z[7],'actual_distal_torsion_degrees':z[8],'actual_original_root_and_arc_invariant':True,'actual_old_centerline_m':z[4].tolist(),'actual_new_centerline_m':z[5].tolist(),'actual_world_sha256':dig(z[1]),'actual_hull_possible_peers':option[2],'actual_10412_hull_gap_m':option[3]})
  out={'schema':'anuxeve.sweetgum.actual.twig1736.joint_neighbor_physical_candidate','actual_original_49k_actor_count':len(ids),'actual_current_wood_sha256':dig(V),'actual_exact_five_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-Five-Physical-Leaf-Lineage-Source.json'),'actual_exact_current_10412_world_sha256':changed['10412']['actual_new_root_body_sha256'],'actual_joint_neighbor_rows':rows,'actual_joint_neighbor_hull_gap_m':best[-1],'actual_joint_ranked_pair_options':len(opts),'scope':'Actual joint source-specific original adjacent leaf petiole geometry candidates; no strict wood or peer acceptance yet, original clocks/seat/branch unchanged, no actor removed.'};a.out.open('x').write(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),[(z['source_id'],z['actual_bend_degrees'],z['actual_bend_azimuth'],z['actual_distal_torsion_degrees'],z['actual_10412_hull_gap_m'])for z in rows],best[-1]);return
 else:
  z0=pin(a.candidate,'7da34436bdf5f0824622d9936acaf686010bcc64ceca787c8215c89e54f75184');need(z0['actual_current_wood_sha256']==dig(V)and z0['actual_exact_current_10412_world_sha256']==changed['10412']['actual_new_root_body_sha256'],'exact selected joint source')
  for q in z0['actual_joint_neighbor_rows']:
   i=q['source_id'];k=L[i];need(q['actual_source_original_host']==h[k]and q['actual_source_branch']==br[k]and q['actual_source_original_donor_variant']==v[k]and q['actual_source_weight']==w[k]and q['actual_source_birth']==birth[k]and q['actual_source_annual_phase']==phase[k],'original source identity')
   z=make(i,q['actual_bend_degrees'],q['actual_bend_azimuth'],q['actual_distal_torsion_degrees']);need(dig(z[1])==q['actual_world_sha256'],'exact target physical geometry replay');H=ConvexHull(z[0]);donors[i+200000]=(z[0],z[9],z[10],z[0][H.vertices],H.equations);v[k]=i+200000;lo[k]=z[1].min(0);hi[k]=z[1].max(0)
 # Exact current local woody branch architecture, then transport all
 # forty-one original leaf material actors (not only the two now moved).
 # Retain exact joint donor geometry on two original neighboring shoots,
 # but current rigid material rest/host follows the newly living twig.
 parent640=pin(D/'Sweetgum-Dec29-Actual-Mature-Parent640-Four-Terminal-Shoot-Calibre-Compact-Aperture-V2-Source.json','d29ffdd0d549025d8b1c33bdd1597a75887254ccd540d82da16784eed9579d56')
 bind=pin(D/'Sweetgum-Dec29-Actual-Mature-Parent640-Compact-Aperture-Skin-And-Actor-Clock-Source.json','21f9d81ae6f802e3b33b749b49492063c8395a646d2293e8db0562adfdce7801');need(not parent640['actual_held'] and not bind['actual_held_new_skin_orientation'] and dig(V)==parent640['actual_original_current_wood_sha256'],'actual exact independently qualified new skin')
 V[parent640['actual_original_source_moved_vertex_ids']]=np.array(parent640['actual_candidate_moved_position_m'],'<f4');V=np.vstack((V,np.array(parent640['actual_new_source_cap_vertices_m'],'<f4')));need(dig(V)==parent640['actual_new_source_geometry_sha256']==bind['actual_source_geometry_sha256'],'actual exact reconstructed parent640 geometry')
 o,f=replace(o,f,parent640['actual_original_removed_flat_cap_face_ids'],parent640['actual_new_source_explicit_faces'])
 # Check all original actor clocks and body hashes on actual physical
 # new material. Only two previously proposed explicit joint donors are
 # replayed, source original donor geometry remains available.
 source41=[]
 for q in bind['actual_source_41_material_actor_rows']:
  i=q['source_id'];k=L[i];need(h[k]==q['actual_original_material_host'] and br[k]==q['actual_original_branch'] and w[k]==q['actual_original_weight'],'actual original leaf material identity')
  sourceP=donors[q['actual_original_donor_variant']][0]*w[k]@np.asarray(q['actual_current_source_material_rest']).T+V[h[k]];need(dig(sourceP)==q['actual_current_source_world_sha256'],'actual original body on new material source exact')
  M[k]=q['actual_current_source_material_rest'];seat[k]=V[h[k]];P=donors[int(v[k])][0]*w[k]@M[k].T+seat[k];lo[k]=P.min(0);hi[k]=P.max(0)
  source41.append({'source_id':i,'actual_original_material_host':int(h[k]),'actual_original_birth':q['actual_original_birth'],'actual_original_annual_phase':q['actual_original_annual_phase'],'actual_actual_joint_donor_world_sha256':dig(P)})
 need(len(source41)==41,'actual all new local original material actor bodies')
 # The actual original 41 local material actors include 27 inward stems.
 # Restore a real source-host outward axis, preserving current material
 # clock, true stem station, original petiole/leaf donor and independent
 # source leaf shapes. Give each a short physical vascular root throat
 # with radius derived from its actual recipient twig, not cosmetic scale.
 from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import rotate_between
 from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import broad,idx,hit_pairs
 g=W/'sweetgum-dec28-cold-source/geometry';gc=pin(g/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');meta=pin(g/'Source-Geometry-Metadata.json',gc['members']['Source-Geometry-Metadata.json']['sha256']);DD=rd(g,gc,'Dense-Vertex-Map.i32le','<i4')
 def norm(x):return x/np.linalg.norm(x)
 def build(q):
  i=q['source_id'];k=L[i];var=q['actual_original_donor_variant'];P,F,R,*_=donors[var];P=P.copy();F=[list(x)for x in F];R=R.copy();axis0=meta['axes'][int(br[k])];RR=DD[meta['offset'][int(br[k])]:meta['offset'][int(br[k])]+axis0['rings']*axis0['sides']].reshape(axis0['rings'],axis0['sides']);kk,j=np.argwhere(RR==h[k])[0];C=V[RR].astype(float).mean(1);t=norm(C[min(kk+1,len(C)-1)]-C[max(kk-1,0)]);rad=V[h[k]].astype(float)-C[kk];rad-=t*(rad@t);radius=float(np.linalg.norm(rad));rad/=radius
  old=np.asarray(q['actual_current_source_material_rest']);dot=float(old[:,1]@rad);slope=float(np.clip(old[:,1]@t,-.45,.45));d=rad*np.sqrt(1-slope*slope)+t*slope
  B=old if dot>=.55 else rotate_between(old[:,1],d)@old;need(np.linalg.det(B)>.999999 and B[:,1]@rad>=.55-1e-12,'actual true outward live source material rest')
  rr=np.flatnonzero(P[:,1]==0);need(len(rr)==5,'actual source original five petiole basal stations');local=rad@B;rot=rotate_between(np.array([0.,1.,0.]),local);orig=P[rr].copy();r0=np.median(np.linalg.norm(orig,axis=1));throat=.42*radius/w[k];depth=(radius-np.sqrt(radius**2-(.42*radius)**2)+.000018)/w[k]
  P[rr]=orig@rot.T+local*(.0010/w[k]);rim=(orig*(throat/r0))@rot.T-local*depth;n=len(P);P=np.vstack((P,rim));F += [[n+j,n+(j+1)%5,int(rr[(j+1)%5]),int(rr[j])]for j in range(5)];R=np.r_[R,np.ones(5,dtype=R.dtype)]
  world=P*w[k]@B.T+V[h[k]]
  data={'source_id':i,'actual_original_branch':int(br[k]),'actual_original_source_host':int(h[k]),'actual_original_birth':q['actual_original_birth'],'actual_original_annual_phase':q['actual_original_annual_phase'],'actual_original_weight':float(w[k]),'actual_original_donor_variant':var,'actual_prior_rest_world_sha256':q['actual_current_source_world_sha256'],'actual_original_inward_or_outward_dot':dot,'actual_corrected_outward_dot':float(B[:,1]@rad),'actual_current_axial_radial_direction':rad.tolist(),'actual_live_recipient_radius_m':radius,'actual_new_material_rest':B.tolist(),'actual_basal_throat_radius_m':float(throat*w[k]),'actual_basal_insertion_depth_m':float(depth*w[k]),'actual_original_root_rim_ids':rr.tolist(),'actual_new_broad_proximal_rim_m':P[rr].tolist(),'actual_added_vascular_root_rim_m':rim.tolist(),'actual_added_source_root_faces':F[-5:],'actual_source_world_sha256':dig(world)}
  return P,F,R,B,world,data
 if a.outward is None:
  rows=[]
  for q in bind['actual_source_41_material_actor_rows']:
   P,F,R,B,world,z=build(q);ids0=[j for j,ff in enumerate(F)if R[j]==1 and (j>=len(F)-5 or any(v0 in z['actual_original_root_rim_ids']for v0 in ff))];contact=[]
   for d0 in (0,1):
    ss,ff=triangulate(F,range(len(F)),d0);ss,ff,T=valid(P,ss,ff);ix=np.flatnonzero(np.isin(ff,ids0));pa=broad(T[ix],T,idx(T));a0,b0=pa.T;keep=~np.any(ss[ix[a0],:,None]==ss[b0,None,:],axis=(1,2));keep&=ix[a0]!=b0;H,e=hit_pairs(T[ix],T,pa[keep],faceA=ff[ix],faceB=ff);contact.append({'diag':d0,'actual_new_local_root_self_holds':sorted(H),'actual_local_root_triangles':len(ix)})
   z['actual_local_root_geometry_checks']=contact;rows.append(z)
  result={'schema':'anuxeve.sweetgum.actual.parent640_41_outward_material_crown_candidate','actual_current_source_wood_sha256':dig(V),'actual_original_material_clock_binding_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Parent640-Compact-Aperture-Skin-And-Actor-Clock-Source.json'),'actual_base_source_41_count':len(rows),'actual_prior_inward_source_count':sum(q['actual_original_inward_or_outward_dot']<=0 for q in rows),'actual_current_source_below_outward55_count':sum(q['actual_corrected_outward_dot']<.55-1e-12 for q in rows),'actual_current_source_root_self_held_ids':[q['source_id']for q in rows if any(x['actual_new_local_root_self_holds']for x in q['actual_local_root_geometry_checks'])],'actual_current_source_actor_rows':rows,'scope':'Actual living local crown body candidates: true outward same material source seats, original donor blade size, original weight/birth/annual phase, root vascular neck matched to actual branch radius. Original 41 intact; whole body contacts/native/source aesthetic not qualified.'}
  a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),result['actual_prior_inward_source_count'],result['actual_current_source_below_outward55_count'],result['actual_current_source_root_self_held_ids']);return
 else:
  z0=pin(a.outward,'3fcc4ebf644c2abd9bd0e6e2314e299c9b7177d475c099a6bfd4e75bb9128722');need(z0['actual_current_source_wood_sha256']==dig(V),'actual same current woody source');qmap={q['source_id']:q for q in z0['actual_current_source_actor_rows']}
  for q in bind['actual_source_41_material_actor_rows']:
   P,F,R,B,world,z=build(q);old=qmap[z['source_id']];need(z['actual_source_world_sha256']==old['actual_source_world_sha256']and z['actual_original_birth']==old['actual_original_birth']and z['actual_original_annual_phase']==old['actual_original_annual_phase'],'actual exact outward body geometry/clock replay')
   i=z['source_id'];k=L[i];H=ConvexHull(P);donors[i+500000]=(P,F,R,P[H.vertices],H.equations);v[k]=i+500000;M[k]=B;lo[k]=world.min(0);hi[k]=world.max(0)
 def root_neck(i,z):
  k=L[i];A=z[0].copy();F=[list(x)for x in z[9]];roles=z[10].copy();base=np.flatnonzero(A[:,1]==0);need(len(base)==5,'actual original petiole basal rim')
  q=meta['axes'][int(br[k])];RR=DD[meta['offset'][int(br[k])]:meta['offset'][int(br[k])]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);kk,j=np.argwhere(RR==h[k])[0];CC=V[RR].astype(float).mean(1);ax=CC[min(kk+1,len(CC)-1)]-CC[max(kk-1,0)];ax/=np.linalg.norm(ax);rad=V[h[k]].astype(float)-CC[kk];rad-=ax*(rad@ax);radius=float(np.linalg.norm(rad));rad/=radius;local=rad@M[k];rot=rotate_between(np.array([0.,1.,0.]),local);old=A[base].copy();throat_r=.40*radius/w[k];r0=np.median(np.linalg.norm(old,axis=1));depth=(radius-np.sqrt(radius**2-(.40*radius)**2)+.000018)/w[k]
  # A small inward vascular throat and short expanding collar, physically
  # matched to actual wood ring radius. Full visible stalk dimensions beyond
  # this collar and entire original lamina/veins remain exact.
  A[base]=old@rot.T+local*(.0011/w[k]);rim=(old*(throat_r/r0))@rot.T-local*depth;n=len(A);A=np.vstack((A,rim));F += [[n+j,n+(j+1)%5,int(base[(j+1)%5]),int(base[j])]for j in range(5)];roles=np.r_[roles,np.ones(5,dtype=roles.dtype)]
  Q=A*w[k]@M[k].T+seat[k];H=ConvexHull(Q);E=H.equations
  return (A,Q,Q[H.vertices],E,z[4],z[5],z[6],z[7],z[8],F,roles,{'actual_host_radius_m':radius,'actual_new_root_basal_throat_radius_m':float(throat_r*w[k]),'actual_source_true_outward_material_axis':rad.tolist(),'actual_root_insertion_depth_m':float(depth*w[k]),'actual_new_basal_rim_vertices':rim.tolist(),'actual_replaced_original_root_rim_ids':base.tolist(),'actual_replaced_original_root_rim_vertices':A[base].tolist(),'actual_new_source_root_faces':F[-5:]})
 # Actual current wood witness faces, not old stage face IDs. Conservative
 # ranking from exact existing proven intersection pairs and all body
 # envelopes; strict acceptance in separately replayed current audit.
 # The source-wide outward material correction cleared actor22780.
 # Actual original 22794 was already outward; use its independently
 # wood-cleared root-neck curved donor from V19 at same material rest.
 i=22794;k=L[i];q=next(x for x in bind['actual_source_41_material_actor_rows']if x['source_id']==i);need(np.array_equal(M[k],np.asarray(q['actual_current_source_material_rest'])),'actual same already outward source rest');v[k]=q['actual_original_donor_variant']
 z=root_neck(i,make(i,44,0,60));need(dig(z[1])=='28c2d86bdfa938b19c9f646a6ab25a94442ac162e024ce93b8edd29f0d8b73ec','actual already wood-cleared prior physical root body exact')
 H=ConvexHull(z[0]);donors[i+600000]=(z[0],z[9],z[10],z[0][H.vertices],H.equations);v[k]=i+600000;lo[k]=z[1].min(0);hi[k]=z[1].max(0)
 # Exact whole current source material rest field and body hull bounds.
 # Deterministic spatially stratified source targets selected before any
 # contact test, so no cherry-picking of clear actors.
 G0=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Current-Radial-Material-Crown-Source.json','dd2cf37265ae867f2b179497e2d6cee29da9cfe8aa84ae6bd43453e835b24e66');need(dig(V)==G0['actual_current_exact_wood_sha256'],'actual exact whole living current wood source')
 G=W/'sweetgum-dec29-actual-mature-whole-current-radial-material-crown';M0=rd(G,G0,'ActualSourceRest.f64le','<f8').reshape(-1,3,3);h0=rd(G,G0,'ActualSourceHostId.i32le','<i4');ids0=rd(G,G0,'SourceActorId.i32le','<i4');B0=rd(G,G0,'ActualSourceWorldHullBounds.f32le','<f4').reshape(-1,2,3);before=rd(G,G0,'ActualOriginalCurrentRadialDot.f64le','<f8');after=rd(G,G0,'ActualCandidateCurrentRadialDot.f64le','<f8')
 need(np.array_equal(ids,ids0)and np.array_equal(h,h0)and len(ids)==49035,'all actual original source material identity')
 M[:]=M0;lo[:]=np.nextafter(B0[:,0],np.float32(-np.inf)).astype(float);hi[:]=np.nextafter(B0[:,1],np.float32(np.inf)).astype(float)
 for q in G0['actual_exact_local_47_source_rows']:
  k=L[q['source_id']];P=donors[int(v[k])][0]*w[k]@M[k].T+seat[k];need(dig(P)==q['actual_source_world_sha256'],'actual protected local source body unchanged')
 if a.sample is None:
  samplevalid=np.isfinite(before);center=(lo+hi)*.5;z=center[:,2];xy=center[:,:2];height=np.quantile(z[samplevalid],[0,.25,.5,.75,1]);az=np.mod(np.arctan2(xy[:,1],xy[:,0])+2*np.pi,2*np.pi);sector=np.minimum(3,(az/(np.pi/2)).astype(int));hb=np.minimum(3,np.searchsorted(height[1:],z,side='right'));chosen=[];rows=[]
  for q0 in range(4):
   for a0 in range(4):
    kk=np.flatnonzero(samplevalid&(hb==q0)&(sector==a0)&(before<=0.))
    need(len(kk)>0,'actual inward source present each crown spatial stratum');med=np.median(center[kk],axis=0);k=int(kk[np.argmin(np.linalg.norm(center[kk]-med,axis=1))]);chosen.append(int(ids[k]));rows.append({'source_id':int(ids[k]),'height_quartile':q0,'azimuth_quadrant':a0,'source_type':'original inward→corrected outward','actual_spatial_stratum_population':len(kk),'actual_original_current_radial_dot':float(before[k]),'actual_candidate_radial_dot':float(after[k]),'actual_material_branch':int(br[k]),'actual_source_body_center_m':center[k].tolist()})
  for q0 in range(4):
   kk=np.flatnonzero(samplevalid&(hb==q0)&(before>=.75));need(len(kk)>0,'actual already-outward control in stratum');med=np.median(center[kk],axis=0);k=int(kk[np.argmin(np.linalg.norm(center[kk]-med,axis=1))]);chosen.append(int(ids[k]));rows.append({'source_id':int(ids[k]),'height_quartile':q0,'source_type':'original already-outward control','actual_spatial_stratum_population':len(kk),'actual_original_current_radial_dot':float(before[k]),'actual_candidate_radial_dot':float(after[k]),'actual_material_branch':int(br[k]),'actual_source_body_center_m':center[k].tolist()})
  need(len(set(chosen))==20,'actual 20 distinct representative source actors')
  out={'schema':'anuxeve.sweetgum.actual_whole_current_spatial_material_contact_sampling','actual_source_radial_crown_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Whole-Current-Radial-Material-Crown-Source.json'),'actual_source_current_wood_sha256':dig(V),'actual_original_full_actor_count':len(ids),'actual_height_quartiles_m':height.tolist(),'actual_selected_source_ids':chosen,'actual_target_rows':rows,'scope':'Predeclared deterministic full-crown actual material target strata: 16 previously inward across all4 elevation quartiles x4 azimuth quadrants plus4 original already-outward controls. Exact full roster peer/wood audits pending; not a global pass or statistical extrapolation.'};a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),chosen);return
 else:
  sample=pin(a.sample,'457e1c697752bf4139f40f992acb6f7dba35c02bbb132dfb6c5ddfcf5ed0d40d');need(sample['actual_source_radial_crown_sha256']==sha(D/'Sweetgum-Dec29-Actual-Mature-Whole-Current-Radial-Material-Crown-Source.json')and sample['actual_source_current_wood_sha256']==dig(V),'exact predeclared spatial source audit')

 # Exact earlier 15 physically qualified terminal source patches replayed,
 # residual original branch4680 had only one microscopic terminal cap
 # area/outward hold on both diagonals. Distinct broader living terminal
 # meristem profile (not relaxed area predicate), preserve actual radius.
 from collections import Counter
 from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import broad,idx,hit_pairs
 old=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Representative-Terminal-Living-Calibre-Source.json','efcf64511b975dc52ff91008a2e5d49913b37807eebfe7ef8c5a228fa20cc29e');need(dig(V)==old['actual_original_whole_current_source_sha256'] and len(old['actual_accepted_terminal_geometry_rows'])==15 and len(old['actual_held_terminal_geometry_rows'])==1,'actual original current source and accepted 15')
 for q in old['actual_accepted_terminal_geometry_rows']:
  need(len(V)==q['actual_new_vertex_start'],'exact old source append boundary');V[q['actual_original_moved_ring_vertex_ids']]=np.array(q['actual_new_moved_ring_vertices_m'],'<f4');V=np.vstack((V,np.array(q['actual_new_cap_vertices_m'],'<f4')));need(dig(V)==q['actual_candidate_source_geometry_sha256'],'actual prior accepted current vertex body');o,f=replace(o,f,[q['actual_old_flat_terminal_face_id']],q['actual_new_cap_faces'])
 need(dig(V)==old['actual_current_source_geometry_sha256_after_accepted_patches'],'all actual15 earlier terminal source patches exact')

 repair=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Representative-Terminal4680-Meristem-Repair-Source.json','4e71131895a3a495f271745d1045c07f970fa17e2d775980e68d5779b50ab12c');need(not repair['actual_held'] and dig(V)==repair['actual_original_source_geometry_sha256_after15'],'actual remaining16 source exact')
 z0=repair['actual_accepted_source_patch'][0];need(len(V)==z0['actual_new_vertex_start'],'actual final source append');V[z0['actual_original_moved_ring_vertex_ids']]=np.array(z0['actual_new_moved_ring_vertices_m'],'<f4');V=np.vstack((V,np.array(z0['actual_new_cap_vertices_m'],'<f4')));need(dig(V)==z0['actual_source_geometry_sha256'],'actual exact final16 current material source');o,f=replace(o,f,[z0['actual_old_flat_terminal_face_id']],z0['actual_new_cap_faces'])
 GG=W/'sweetgum-dec28-cold-source/geometry';gc=pin(GG/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');meta=pin(GG/'Source-Geometry-Metadata.json',gc['members']['Source-Geometry-Metadata.json']['sha256']);DD=rd(GG,gc,'Dense-Vertex-Map.i32le','<i4')
 # Actual representative16 material source and original158 leaf clocks.
 # Real root vascular neck only if actual recipient twig can support it.
 from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import broad,idx,hit_pairs
 binding=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Representative-Terminal16-Tissue-Material-And-Actor-Clock-V4-Source.json','b0278f64fa4f5613cf604984ef9ce1c3269002acf2a29a39deaef297d1ee9959');need(dig(V)==binding['actual_current_16_geometry_source_sha256'],'actual current exact16 source wood')
 GG=W/'sweetgum-dec28-cold-source/geometry';gc=pin(GG/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');meta=pin(GG/'Source-Geometry-Metadata.json',gc['members']['Source-Geometry-Metadata.json']['sha256']);DD=rd(GG,gc,'Dense-Vertex-Map.i32le','<i4')
 def norm(x):return x/np.linalg.norm(x)
 bounds=B0.copy();rows=[];held=[];source_rows=binding['actual_original_158_material_actor_clock_rows'];need(len(source_rows)==158,'actual retained original158 actors')
 for q in source_rows:
  i=q['source_id'];k=L[i];host=int(h[k]);need(host==q['actual_original_source_material_host']and w[k]==q['actual_original_source_weight'],'actual same original actor host/weight clock')
  P0,F,R,*_=donors[int(v[k])];F=[list(x)for x in F];R=R.copy();seat[k]=V[host];oldworld=P0*w[k]@M[k].T+seat[k];need(dig(oldworld)==q['actual_current_source_world_sha256'],'actual latest original donor body exact');bounds[k]=[oldworld.min(0),oldworld.max(0)]
  ax=meta['axes'][int(br[k])];RR=DD[meta['offset'][int(br[k])]:meta['offset'][int(br[k])]+ax['rings']*ax['sides']].reshape(ax['rings'],ax['sides']);kk,j=np.argwhere(RR==host)[0];C=V[RR].astype(float).mean(1);t=norm(C[min(kk+1,len(C)-1)]-C[max(kk-1,0)]);rad=V[host].astype(float)-C[kk];rad-=t*(rad@t);radius=float(np.linalg.norm(rad));rad/=radius;dot=float(M[k][:,1]@rad)
  rr=np.flatnonzero(P0[:,1]==0);need(len(rr)==5,'actual original petiole basal ring');orig=P0[rr].copy();r0=np.median(np.linalg.norm(orig,axis=1));ratio=radius/(r0*w[k]);base={'source_id':i,'actual_original_branch':int(br[k]),'actual_original_source_host':host,'actual_original_birth':q['actual_original_source_birth'],'actual_original_annual_phase':q['actual_original_source_annual_phase'],'actual_original_weight':float(w[k]),'actual_original_donor_variant':int(v[k]),'actual_original_current_world_sha256':dig(oldworld),'actual_current_true_recipient_radius_m':radius,'actual_original_current_weighted_root_rim_radius_m':float(r0*w[k]),'actual_recipient_to_petiole_radius_ratio':ratio,'actual_current_outward_dot':dot}
  if ratio<.25 or dot<.52:
   base['actual_held_reason']='actual recipient tissue too small for credible original donor petiole root'if ratio<.25 else 'actual current radial orientation needs material rebind';held.append(base);continue
  P=P0.copy();local=rad@M[k];rot=rotate_between(np.array([0.,1.,0.]),local);throat=.42*radius/w[k];depth=(radius-np.sqrt(radius**2-(.42*radius)**2)+.000018)/w[k];P[rr]=orig@rot.T+local*(.001/w[k]);rim=(orig*(throat/r0))@rot.T-local*depth;n=len(P);P=np.vstack((P,rim));F += [[n+j,n+(j+1)%5,int(rr[(j+1)%5]),int(rr[j])]for j in range(5)];R=np.r_[R,np.ones(5,dtype=R.dtype)]
  checks=[];affected=[j for j,ff in enumerate(F)if R[j]==1 and (j>=len(F)-5 or any(z in rr for z in ff))]
  for d in (0,1):
   ss,ff=triangulate(F,range(len(F)),d);ss,ff,T=valid(P,ss,ff);ix=np.flatnonzero(np.isin(ff,affected));pp=broad(T[ix],T,idx(T));aa,bb=pp.T;keep=~np.any(ss[ix[aa],:,None]==ss[bb,None,:],axis=(1,2));keep&=ix[aa]!=bb;H,e=hit_pairs(T[ix],T,pp[keep],faceA=ff[ix],faceB=ff);checks.append({'diag':d,'actual_changed_root_self_held_pairs':sorted(H),'actual_local_root_triangle_count':len(ix)})
  body=P*w[k]@M[k].T+seat[k];base.update(actual_new_root_Throat_radius_m=float(throat*w[k]),actual_root_insertion_depth_m=float(depth*w[k]),actual_original_basal_rim_vertex_ids=rr.tolist(),actual_new_proximal_rim_m=P[rr].tolist(),actual_new_root_vascular_rim_m=rim.tolist(),actual_new_root_vascular_faces=F[-5:],actual_source_donor_root_self_checks=checks,actual_current_source_world_sha256=dig(body))
  if any(z['actual_changed_root_self_held_pairs']for z in checks):base['actual_held_reason']='actual donor self geometry held';held.append(base);continue
  rows.append(base);bounds[k]=[body.min(0),body.max(0)]
 need(len(rows)+len(held)==158 and len({q['source_id']for q in rows+held})==158,'actual all original actors preserved')
 need(not a.outdir.exists(),'fresh actual compact current merged full source bounds');a.outdir.mkdir();members={}
 for n,X,t in [('ActualSourceActorId.i32le',ids,'<i4'),('ActualCurrentMergedBodyBounds.f32le',bounds,'<f4')]:
  f0=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(f0);members[n]={'sha256':sha(f0),'bytes':f0.stat().st_size}
 out={'schema':'anuxeve.sweetgum.actual_whole_current_representative_terminal16_vascular_source_merge','actual_complete_current_wood_sha256':dig(V),'actual_original_49035_actor_count':len(ids),'actual_source_terminal16_material_binding_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Whole-Representative-Terminal16-Tissue-Material-And-Actor-Clock-V4-Source.json'),'actual_whole_original_radial_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Whole-Current-Radial-Material-Crown-Source.json'),'actual_current_158_source_root_donor_material_rows':rows,'actual_current_158_source_root_held_rows':held,'members':members,'scope':'Actual 158 original attached material actors on 16 physically qualified terminal shafts. Local donor vascular roots matched to actual recipient twig radius only where credible; all intrinsic recipient tissue and donor self holds retained, no removed actor. Full current source 49035 actual donor body bounds merged. Body wood/peer contact and native/visual not yet qualified.'};a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),len(held))
if __name__=='__main__':main()
