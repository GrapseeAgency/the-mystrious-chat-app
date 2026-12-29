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

 # True local material tree of parent640 and its four existing terminal
 # shoots, never arbitrarily inflate above the original parent root radius.
 # Current parent and child root rings are genuine welded source boundaries;
 # every other original wood coordinate and all material timing retained.
 from collections import Counter
 from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import broad,idx,hit_pairs
 g=W/'sweetgum-dec28-cold-source/geometry';gc=pin(g/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');meta=pin(g/'Source-Geometry-Metadata.json',gc['members']['Source-Geometry-Metadata.json']['sha256']);DD=rd(g,gc,'Dense-Vertex-Map.i32le','<i4')
 axes=(640,3136,3137,3138,3139);R={};C={};radius={};candidate={}
 for i in axes:
  q=meta['axes'][i];R[i]=DD[meta['offset'][i]:meta['offset'][i]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(R[i]>=0),'actual complete material rings')
  C[i]=V[R[i]].astype(float).mean(1);radius[i]=np.median(np.linalg.norm(V[R[i]].astype(float)-C[i][:,None],axis=2),axis=1)
 p0=radius[640][0];candidate[640]=np.asarray([p0,radius[640][1],.78*p0*.80,.64*p0*.80,.49*p0*.80]);need(np.all(candidate[640]>=radius[640]-1e-8),'actual monotonic calibre restoration')
 for i in axes[1:]:
  q=meta['axes'][i];parent_r=np.interp(q['t'],np.linspace(0,1,len(candidate[640])),candidate[640]);r0=max(radius[i][0],.64*parent_r);need(r0<parent_r+1e-9,'actual child across-section no greater than material parent')
  candidate[i]=r0*np.linspace(1.,.56,len(radius[i]));need(np.all(candidate[i]>=radius[i]-1e-8),'actual supported child radial material')
 X=V.copy();moved=[]
 for i in axes:
  for k in range(len(R[i])):
   if i==640 and k in (0,1):continue
   rr=R[i][k];X[rr]=(C[i][k]+(V[rr].astype(float)-C[i][k])*(candidate[i][k]/radius[i][k])).astype('<f4');moved.extend(rr.tolist())
 need(np.array_equal(X[R[640][0]],V[R[640][0]]),'actual root parent socket exact')
 fi=np.repeat(np.arange(len(o)-1),np.diff(o));oldids=np.arange(len(o)-1);removed=[];newfaces=[];added=[];caprows=[];apertures=[]
 def edge_boundary(F):
  E=Counter(tuple(sorted((int(a0),int(b0))))for q in F for a0,b0 in zip(q,q[1:]+q[:1]));return {e for e,z in E.items()if z==1},E
 def zipper(H,Q):
  mm,nn=len(H),len(Q);i=j=0;F=[]
  while i<mm or j<nn:
   u=(i+1)/mm if i<mm else 2.;v=(j+1)/nn if j<nn else 2.
   if u<=v:F.append([H[i%mm],H[(i+1)%mm],Q[j%nn]]);i+=1
   else:F.append([H[i%mm],Q[(j+1)%nn],Q[j%nn]]);j+=1
  return F
 # Four actual old broad slit apertures. Restore three-sector root openings
 # (real circumferential width relative to child tissue radius) and replace
 # neighboring source skin with true compact axial aperture cuts.
 specs={3136:(1,0),3137:(1,5),3138:(2,11),3139:(3,5)}
 for i,(k,j) in specs.items():
  rr=R[i][0];p0,p1=R[640][k:k+2];N=len(p0);q=meta['axes'][i];axis=C[i][1]-C[i][0];axis/=np.linalg.norm(axis);r0=candidate[i][0]
  collar=[int(z)for z in np.unique(fi[np.isin(f,rr)])if np.any(np.isin(f[o[z]:o[z+1]],np.r_[p0,p1]))];need(len(collar)==8,'actual original 8-face direct child aperture')
  sectors={};near0=np.unique(fi[np.isin(f,np.r_[p0,p1])])
  for t in ((j-2)%N,(j-1)%N,(j+1)%N,(j+2)%N):
   want={int(p0[t]),int(p0[(t+1)%N]),int(p1[t]),int(p1[(t+1)%N])};zz=[int(z)for z in near0 if set(f[o[z]:o[z+1]])==want];need(len(zz)==1,'actual adjacent original source skin sector');sectors[t]=zz[0]
  rem=collar+list(sectors.values());need(not set(rem)&set(removed),'disjoint true parent material aperture regions');oldbound,_=edge_boundary([f[o[z]:o[z+1]].tolist()for z in rem]);removed+=rem
  L=float(np.linalg.norm(C[640][k+1]-C[640][k]));span=2*r0*2.5/L;lo=.5-span/2;hi=.5+span/2;need(.05<lo<hi<.95,'actual compact axial aperture')
  sid=np.asarray([(j-1+t)%N for t in range(4)]);low=(1-lo)*X[p0[sid]].astype(float)+lo*X[p1[sid]].astype(float);high=(1-hi)*X[p0[sid]].astype(float)+hi*X[p1[sid]].astype(float);Hvec=np.vstack((low,high[::-1]));hc=Hvec.mean(0);Hxyz=np.vstack((low,high)).astype('<f4');n0=len(V)+sum(len(z)for z in added);Hl=np.arange(n0,n0+4);Hu=np.arange(n0+4,n0+8);H=np.r_[Hl,Hu[::-1]].tolist()
  # Root emerges directly from smaller true source parent aperture; exact
  # rest of original child centreline retained. Real ring width preserved.
  root=hc+axis*(float(np.max((Hvec-hc)@axis))+r0*2.35);old=C[i][0];X[rr]=(X[rr].astype(float)-old+root).astype('<f4')
  outer=[]
  for t in range(3):
   a0,b0=sid[t:t+2];outer.extend([[int(p0[a0]),int(p0[b0]),int(Hl[t+1]),int(Hl[t])],[int(Hu[t]),int(Hu[t+1]),int(p1[b0]),int(p1[a0])]])
  a0=(j-2)%N;b0=sid[0];c0=sid[-1];d0=(j+3)%N
  outer.extend([[int(p0[a0]),int(p0[b0]),int(Hl[0]),int(Hu[0]),int(p1[b0]),int(p1[a0])],[int(p0[d0]),int(p1[d0]),int(p1[c0]),int(Hu[-1]),int(Hl[-1]),int(p0[c0])]])
  d0=Hvec[0]-hc;d0-=axis*(d0@axis);d0/=np.linalg.norm(d0);vec=X[rr].astype(float)-root;idx0=int(np.argmax(vec@d0/np.linalg.norm(vec,axis=1)));ann=zipper(H,np.roll(rr,-idx0).tolist());patch=outer+ann
  bound,E=edge_boundary(patch);need(bound==oldbound and all(z in (1,2)for z in E.values()),'actual compact aperture exact original outer topology')
  startnew=len(newfaces);newfaces+=patch;added.append(Hxyz);apertures.append({'source_axis':i,'actual_original_axial_interval':k,'actual_original_sector':j,'actual_new_3_sector_aperture_length_m':span*L,'actual_new_child_root_center_m':root.tolist(),'actual_old_child_root_center_m':old.tolist(),'actual_new_child_root_radius_m':float(r0),'actual_new_aperture_face_start':startnew,'actual_new_parent_skin_face_count':len(outer),'actual_new_annulus_face_count':len(ann),'actual_removed_old_faces':rem})
 for i in axes:
  rr=R[i][-1];near=np.unique(fi[np.isin(f,rr)]);caps=[j for j in near if set(f[o[j]:o[j+1]])==set(rr)];need(len(caps)==1,'actual unique terminal cap exact')
  j=caps[0];base=f[o[j]:o[j+1]];removed.append(int(j));P=X[base].astype(float);cc=P.mean(0);d=cc-C[i][-2];d/=np.linalg.norm(d);rv=P-cc;rad=np.median(np.linalg.norm(rv,axis=1));len0=2.7*rad
  capv=np.vstack([*[cc+d*len0*t+rv*r for t,r in ((.22,.96),(.52,.69),(.78,.39),(.94,.13))],cc+d*len0]).astype('<f4');idx0=len(V)+sum(len(q)for q in added);capid=np.r_[base,np.arange(idx0,idx0+len(capv))];n=len(base);faces=[]
  for k in range(4):
   for l in range(n):faces.append(capid[np.array([k*n+l,k*n+(l+1)%n,(k+1)*n+(l+1)%n,(k+1)*n+l])].tolist())
  for l in range(n):faces.append(capid[np.array([4*n+l,4*n+(l+1)%n,5*n])].tolist())
  E=Counter(tuple(sorted((a0,b0)))for q in faces for a0,b0 in zip(q,q[1:]+q[:1]));need({q for q,z in E.items()if z==1}=={tuple(sorted((int(base[k]),int(base[(k+1)%n]))))for k in range(n)}and all(z in (1,2)for z in E.values()),'actual source organ cap topological boundary')
  newfaces+=faces;added.append(capv);caprows.append({'source_axis':i,'actual_original_flat_face_id':int(j),'actual_unchanged_terminal_source_ring_ids':base.tolist(),'actual_new_source_cap_vertex_count':len(capv),'actual_new_source_cap_length_m':float(len0)})
 X=np.vstack((X,*added));moved=sorted(set(moved));changed=np.setdiff1d(np.unique(fi[np.isin(f,moved)]),removed);pfaces=[f[o[j]:o[j+1]].tolist()for j in changed]+newfaces;Fid=np.r_[changed,np.arange(len(o)-1,len(o)-1+len(newfaces))]
 flo=np.minimum.reduceat(V[f],o[:-1],axis=0);fhi=np.maximum.reduceat(V[f],o[:-1],axis=0);pf=np.array([i for q in pfaces for i in q]);l=X[pf].min(0);u=X[pf].max(0);near=np.flatnonzero(np.all((flo<=u+1e-9)&(fhi>=l-1e-9),axis=1)&~np.isin(oldids,np.r_[changed,removed]));need(len(near)<40000,'actual local source cap')
 checks=[]
 for d in (0,1):
  ss,F=triangulate(pfaces,Fid,d);ss,F,T=valid(X,ss,F);s0,F0=triangulate([f[o[j]:o[j+1]]for j in near],near,d);s0,F0,Q=valid(X,s0,F0);pp=broad(T,Q,idx(Q));i,j=pp.T;pp=pp[~np.any(ss[i,:,None]==s0[j,None,:],axis=(1,2))];hits,_=hit_pairs(T,Q,pp,faceA=F,faceB=F0);p2=broad(T,T,idx(T));i,j=p2.T;p2=p2[(i<j)&~np.any(ss[i,:,None]==ss[j,None,:],axis=(1,2))];selfhits,_=hit_pairs(T,T,p2,faceA=F,faceB=F)
  TT,FF=triangulate([f[o[j]:o[j+1]]for j in changed],changed,d);A=V[TT].astype(float);B2=X[TT].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N2=np.cross(B2[:,1]-B2[:,0],B2[:,2]-B2[:,0]);n0=np.linalg.norm(N,axis=1);n1=np.linalg.norm(N2,axis=1);bad=(n0>1e-11)&((n1<=1e-11)|(np.sum(N*N2,axis=1)<0));checks.append({'diag':d,'actual_new_nonincident_wood_contact_pairs':sorted(hits),'actual_local_changed_self_contact_pairs':sorted(selfhits),'actual_source_relative_normal_or_area_holds':np.unique(FF[bad]).tolist(),'actual_local_changed_triangle_count':len(T)})
 actorrows=[]
 for k in np.flatnonzero(np.isin(br,axes)):
  i=int(ids[k]);need(i not in targets,'actual separate source cohort');actorrows.append({'source_id':i,'actual_original_branch':int(br[k]),'actual_original_host':int(h[k]),'actual_original_donor_variant':int(v[k]),'actual_original_weight':float(w[k]),'actual_original_seat_m':V[h[k]].tolist(),'actual_current_material_seat_m':X[h[k]].tolist(),'actual_original_rest_matrix':M[k].tolist()})
 need(len(actorrows)==41 and not set(moved)&set(int(q['actual_new_material_vertex_id'])for q in targets.values()),'all actual adjacent original actors preserved and five exact target material seats not touched')
 out={'schema':'anuxeve.sweetgum.actual.parent640_four_terminal_shoot_organic_calibre_compact_aperture_v2','actual_original_current_wood_sha256':dig(V),'actual_new_source_geometry_sha256':dig(X),'actual_source_original_parent640_root_ring_unchanged':True,'actual_original_source_radii_m':{str(i):radius[i].tolist()for i in axes},'actual_candidate_root_preserving_radii_m':{str(i):candidate[i].tolist()for i in axes},'actual_original_source_moved_vertex_ids':moved,'actual_candidate_moved_position_m':X[moved].tolist(),'actual_original_removed_flat_cap_face_ids':removed,'actual_new_source_cap_vertex_start':len(V),'actual_new_source_cap_vertices_m':np.vstack(added).tolist(),'actual_new_source_explicit_faces':newfaces,'actual_new_source_cap_rows':caprows,'actual_compact_child_aperture_rows':apertures,'actual_current_41_original_material_actors':actorrows,'actual_local_source_checks':checks,'actual_held':any(q['actual_new_nonincident_wood_contact_pairs']or q['actual_local_changed_self_contact_pairs']or q['actual_source_relative_normal_or_area_holds']for q in checks),'scope':'Actual adjacent parent640 and original child terminal shoots3136–3139. Real monotonic body calibre, living tips, root socket and all original nonlocal geometry retained. Original material leaf identities/hosts/weights preserved; all leaf body contacts need exact current recheck. Source candidate only; no native, global botanical or visual acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),out['actual_held'],[(len(q['actual_new_nonincident_wood_contact_pairs']),len(q['actual_local_changed_self_contact_pairs']),len(q['actual_source_relative_normal_or_area_holds']))for q in checks])
if __name__=='__main__':main()
