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

 # Current original bark/tissue field base, then exact prior local twig1736
 # source overlay. Preserve all original clocks/pigment and source roles.
 prior=pin(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-Living-Shaft-Patch-Material-Fields-Source.json','b2ff37d3b2674be1e7c5b6d844ee08a6e7aac918250e564c611054114d73d0b8');need(prior['actual_complete_current_wood_geometry_sha256']==dig(V),'actual prior compact source material geometry')
 dims={'GrainProjectorDiagonal':3,'GrainProjectorOffDiagonal':3,'PigmentLinear':3};fields={}
 for n in ('Birth','Order','Radius','PhysicalRootSite','GroundContact','MatureFactor','GrainProjectorDiagonal','GrainProjectorOffDiagonal','PigmentLinear','Roughness','FineMicrograinDistance'):
  nn=n+'.f32le';q=W/('sweetgum-dec29-actual-mature-living-leader-actors-hull' if n.startswith('Grain')else 'sweetgum-dec29-actual-mature-terminal-yard-native-source');A=rd(q,cur if n.startswith('Grain')else src,nn,'<f4');fields[n]=A.reshape(-1,3)if n in dims else A
 for q in prior['actual_existing_material_source_patch_rows']:
  for n,x in q['actual_new_material_fields'].items():fields[n][q['source_vertex_id']]=x
 baseN=len(fields['Radius']);pr=prior['actual_new_material_source_rows'];need([q['actual_new_material_vertex_id']for q in pr]==list(range(baseN,len(V))),'actual exact prior39 new material source rows')
 for n,A in list(fields.items()):fields[n]=np.concatenate((A,np.asarray([q['fields'][n]for q in pr],dtype='<f4')))
 need(all(len(A)==len(V)for A in fields.values()),'actual previous all original source material rows')
 def grain(t):
  t=t/np.linalg.norm(t);G=np.outer(t,t);return np.diag(G),np.asarray([G[0,1],G[0,2],G[1,2]])
 movedRows=[];movedset=set(moved.tolist())
 for i in axes:
  for k,rr in enumerate(R[i]):
   if not any(int(z)in movedset for z in rr):continue
   P=X[rr].astype(float);rad=float(np.median(np.linalg.norm(P-P.mean(0),axis=1)));gd,go=grain(C[i][min(k+1,len(C[i])-1)]-C[i][max(0,k-1)])
   for v in rr:
    need(int(v)in movedset,'actual full moved source ring')
    z={'source_vertex_id':int(v),'actual_original_source_birth':float(fields['Birth'][v]),'actual_original_source_order':float(fields['Order'][v]),'actual_new_material_fields':{'Radius':rad,'GrainProjectorDiagonal':gd.tolist(),'GrainProjectorOffDiagonal':go.tolist()}};movedRows.append(z)
    for n,x in z['actual_new_material_fields'].items():fields[n][v]=x
 need(set(q['source_vertex_id']for q in movedRows)==movedset,'actual all156 measured source radius/material rows')
 rows=[]
 for q in patch['actual_compact_child_aperture_rows']:
  k=q['actual_original_axial_interval'];j=q['actual_original_sector'];p0,p1=R[640][k:k+2];sid=np.array([(j-1+t)%len(p0)for t in range(4)]);L=np.linalg.norm(C[640][k+1]-C[640][k]);span=q['actual_new_3_sector_aperture_length_m']/L
  for t in (.5-span/2,.5+span/2):
   for u,v in zip(p0[sid],p1[sid]):
    h0=len(V)+len(rows);pos=((1-t)*X[u].astype(float)+t*X[v].astype(float)).astype('<f4');need(np.array_equal(pos,X[h0]),'actual interpolated compact skin source position')
    z={n:np.asarray((1-t)*A[u].astype(float)+t*A[v].astype(float)).tolist()for n,A in fields.items()};gd,go=grain(X[v].astype(float)-X[u].astype(float));z.update(GrainProjectorDiagonal=gd.tolist(),GrainProjectorOffDiagonal=go.tolist());rows.append({'actual_new_material_vertex_id':h0,'actual_original_parent_material_bracket':[int(u),int(v)],'actual_material_fraction':float(t),'fields':z})
 for q in patch['actual_new_source_cap_rows']:
  i=q['source_axis'];rr=R[i][-1];n=len(rr);start=len(V)+len(rows);gd,go=grain(C[i][-1]-C[i][-2])
  for k in range(q['actual_new_source_cap_vertex_count']):
   h0=start+k;z={n0:np.asarray(A[rr].astype(float).mean(0)).tolist()for n0,A in fields.items()};z.update(GrainProjectorDiagonal=gd.tolist(),GrainProjectorOffDiagonal=go.tolist())
   if k<4*n:
    P=X[start+(k//n)*n:start+(k//n+1)*n].astype(float);z['Radius']=float(np.median(np.linalg.norm(P-P.mean(0),axis=1)))
   else:z['Radius']=0.
   rows.append({'actual_new_material_vertex_id':h0,'actual_original_tip_material_ring':rr.tolist(),'fields':z})
 need(len(rows)==165 and [q['actual_new_material_vertex_id']for q in rows]==list(range(len(V),len(X))),'actual all local fresh tissue material rows')
 trace=max(abs(sum(z['fields']['GrainProjectorDiagonal'])-1.)for z in rows);need(trace<1e-12,'actual rank1 material grain normalized')
 out={'schema':'anuxeve.sweetgum.actual.parent640_compact_aperture_mature_tissue_material_binding','actual_current_geometry_sha256':dig(X),'actual_exact_parent640_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Parent640-Four-Terminal-Shoot-Calibre-Compact-Aperture-V2-Source.json'),'actual_prior_twig_material_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-Living-Shaft-Patch-Material-Fields-Source.json'),'actual_original_source_rows_unchanged_except_radius_grain':len(V)-len(movedRows),'actual_existing_source_radius_grain_patch_rows':movedRows,'actual_new_source_tissue_material_rows':rows,'actual_new_rank1_grain_trace_max_error':trace,'scope':'Actual original wood material timing, pigment, order retained; compact true parent skin interpolation and new living tip tissue radius/grain bound to exact new source positions. No native or overall appearance claim.'};a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(movedRows),len(rows),trace)
if __name__=='__main__':main()
