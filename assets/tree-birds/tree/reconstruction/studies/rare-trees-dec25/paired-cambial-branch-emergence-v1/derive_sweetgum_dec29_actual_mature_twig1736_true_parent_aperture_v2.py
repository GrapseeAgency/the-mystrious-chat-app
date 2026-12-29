"""Actual parent branch128 material socket reconstruction for twig1736.
Original parent skin opening spans 100.6mm axially but only 1.0mm across,
with a folded collar. Rebuild a small true aperture across three actual
parent sectors and short material longitudinal interval, preserve entire
outer welded parent patch boundary and all other original wood. New
eight real material aperture vertices; original child collar and first
shoot ring retain identities and calibrated source radius. Source only."""
import argparse,json,hashlib,math
from pathlib import Path
from collections import Counter
import numpy as np
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact '+p.name);return json.loads(p.read_bytes())
def unit(x):return x/np.linalg.norm(x)
def zipper(H,C):
 m,n=len(H),len(C);i=j=0;F=[]
 while i<m or j<n:
  u=(i+1)/m if i<m else 2.;v=(j+1)/n if j<n else 2.
  if u<=v:F.append([H[i%m],H[(i+1)%m],C[j%n]]);i+=1
  else:F.append([H[i%m],C[(j+1)%n],C[j%n]]);j+=1
 return F
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual socket source')
 prior=pin(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-True-Parent-Aperture-Source.json','3ebd6577822e4568e83e6cfd41fc0e2c43aacfa2f218c8ef207ec61e26300816');need(prior['actual_held'],'actual prior new small parent aperture held on one margin fan and old child direct collar diagonal')
 src=pin(D/'Sweetgum-Dec29-Actual-Mature-Terminal-Yard-Native-Source.json','53f13c086ba7474be47ab7d9d89497be83390912edc7bfb4b8a6b1bfa4b24c5f');cur=pin(D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Actors-Hull-Source.json','764c24e90f2e5395c038db5b56ac5d9d88070110cd0970c33f9caee39fccb0ee');key=W/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Curve-Float-Material-Repair-Two.f32le';need(sha(key)==cur['actual_repaired_wood_source_sha256'],'actual current mature wood');V=np.fromfile(key,'<f4').reshape(-1,3)
 def rd(p,j,n,t):q=p/n;need(sha(q)==j['members'][n]['sha256'],'exact '+n);return np.fromfile(q,t)
 r=W/'sweetgum-dec29-actual-mature-terminal-yard-native-source';o=rd(r,src,'WoodOffsets.i32le','<i4');f=rd(r,src,'WoodFaceIndices.i32le','<i4');role=rd(r,src,'WoodRoles.i32le','<i4');g=W/'sweetgum-dec28-cold-source/geometry';gc=pin(g/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');m=pin(g/'Source-Geometry-Metadata.json',gc['members']['Source-Geometry-Metadata.json']['sha256']);D0=rd(g,gc,'Dense-Vertex-Map.i32le','<i4')
 def ring(i):q=m['axes'][i];return D0[m['offset'][i]:m['offset'][i]+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 R=ring(1736);P=ring(128);q=m['axes'][1736];c=D0[m['collar_offsets'][1736][0]:m['collar_offsets'][1736][0]+5];C=V[R].astype(float).mean(1);axis=unit(C[1]-C[0]);rad=float(np.median(np.linalg.norm(V[R[0]].astype(float)-C[0],axis=1)));P0=P[3];P1=P[4];PC0=V[P0].astype(float).mean(0);PC1=V[P1].astype(float).mean(0);du=PC1-PC0;L=float(np.linalg.norm(du));ap0=(V[P0[1]].astype(float)+V[P0[2]])*.5;ap1=(V[P1[1]].astype(float)+V[P1[2]])*.5;pc=(ap0+ap1)*.5;need(L>.09 and rad<.002,'actual measured narrow source material socket dimensions')
 # Four ordinary adjacent parent sectors plus original old 8-face annulus.
 # Preserve outer source boundary exactly, not the defective original hole.
 removed=[71754,71755,71756,71766,*range(200959,200967),317689,317658];need(len(removed)==14,'actual original parent source replacements plus explicit child junction diagonals')
 for j,k in ((71754,0),(71755,2),(71756,3),(71766,13)):
  need(f[o[j]:o[j+1]].tolist()==[int(P0[k]),int(P0[(k+1)%14]),int(P1[(k+1)%14]),int(P1[k])],'actual exact original adjacent parent skin')
 # New patch boundary matches old entire local parent-plus-annulus area,
 # including the true original collar ring boundary.
 def edges(F):
  E=Counter(tuple(sorted((int(x),int(y))))for q in F for x,y in zip(q,q[1:]+q[:1]));return {e for e,n in E.items()if n==1},E
 need(f[o[317689]:o[317690]].tolist()==[136170,136165,237839,237838] and f[o[317658]:o[317659]].tolist()==[237837,237838,237843,237842],'actual exact prior source child direct collar and shaft faces');old=[f[o[j]:o[j+1]].tolist()for j in removed];oldbound,_=edges(old);baseN=len(V);allkeys=np.arange(len(o)-1);fi=np.repeat(allkeys,np.diff(o));move=np.r_[c,R[0]];changed=np.unique(fi[np.isin(f,move)]);changed=np.setdiff1d(changed,removed);oldchecks=[];trials=[];accepted=[]
 for size in (1.9,2.4,3.0):
  span=2*rad*size/L;t0=.5-span/2;t1=.5+span/2;need(0<t0<t1<1,'actual inner aperture inside original parent axial interval')
  H0=(1-t0)*V[P0[:4]].astype(float)+t0*V[P1[:4]].astype(float);H1=(1-t1)*V[P0[:4]].astype(float)+t1*V[P1[:4]].astype(float);Hxyz=np.vstack((H0,H1)).astype('<f4');Hlo=np.arange(baseN,baseN+4);Hhi=np.arange(baseN+4,baseN+8);H=np.r_[Hlo,Hhi[::-1]].tolist();Hvec=np.vstack((H0,H1[::-1]));hc=Hvec.mean(0)
  for scale in (1.25,1.6,2.0):
   # Measured child tube radius; collar sits physically beyond the
   # actual curved parent aperture crest, first emitted ring follows.
   r0=rad*scale;Ccollar=hc+axis*(max((Hvec-hc)@axis)+rad*1.2);Cfirst=Ccollar+axis*(rad*2.0);ringvec=V[R[0]].astype(float)-C[0];newc=Ccollar+ringvec*scale;newfirst=Cfirst+ringvec
   B=V.copy();B[c]=newc.astype('<f4');B[R[0]]=newfirst.astype('<f4');X=np.vstack((B,Hxyz))
   parentFaces=[]
   for j in range(3):
    parentFaces.extend([[int(P0[j]),int(P0[j+1]),int(Hlo[j+1]),int(Hlo[j])],[int(Hhi[j]),int(Hhi[j+1]),int(P1[j+1]),int(P1[j])]])
   # Margin fan strips retain exact outside original vertical edges,
   # no T-junction at adjacent untouched parent source skin.
   left=[int(P0[13]),int(P0[0]),int(Hlo[0]),int(Hhi[0]),int(P1[0]),int(P1[13])];right=[int(P0[4]),int(P1[4]),int(P1[3]),int(Hhi[3]),int(Hlo[3]),int(P0[3])] # same boundary, fan anchored opposite near-collinear skin edge
   parentFaces.extend([left,right])
   # Hole order matches parent face winding. Choose actual closest radial
   # child collar vertex for cyclic zipper phase; no arbitrary twist.
   direction=Hvec[0]-hc;direction=unit(direction-axis*np.dot(direction,axis));rv=newc-Ccollar;score=(rv@direction)/np.linalg.norm(rv,axis=1);start=int(np.argmax(score));Cids=np.roll(c,-start).tolist();ann=zipper(H,Cids)
   # Exact existing source child direct-collar and shaft quads use their
   # independently clearer alternate canonical fan as explicit triangles.
   child,_=triangulate([f[o[j]:o[j+1]]for j in (317689,317658)],[317689,317658],1);child=child.tolist();patch=parentFaces+ann+child;boundary,E=edges(patch);need(boundary==oldbound and all(n in (1,2)for n in E.values()),'actual source outer parent skin boundary and child collar boundary exact manifold')
   newids=np.arange(len(role),len(role)+len(patch));changedF={int(j):f[o[j]:o[j+1]].tolist()for j in changed};changedF.update({int(j):z for j,z in zip(newids,patch)});pids=list(changedF);faces=list(changedF.values());pflat=np.asarray([i for z in faces for i in z]);lo=X[pflat].min(0);hi=X[pflat].max(0);flo=np.minimum.reduceat(V[f],o[:-1],axis=0);fhi=np.maximum.reduceat(V[f],o[:-1],axis=0);near=np.flatnonzero(np.all((flo<=hi+1e-9)&(fhi>=lo-1e-9),axis=1)&~np.isin(allkeys,np.r_[removed,changed]));need(len(near)<40000,'actual local source cap');report=[]
   # New parent skin triangles need outward local parent radial normal.
   # New throat triangles need outward radial relative measured child axis.
   for d in (0,1):
    S,Fid=triangulate(faces,pids,d);S,Fid,T=valid(X,S,Fid);U,F0=triangulate([f[o[j]:o[j+1]]for j in near],near,d);U,F0,Q=valid(X,U,F0);pair=broad(T,Q,idx(Q));i,j=pair.T;pair=pair[~np.any(S[i,:,None]==U[j,None,:],axis=(1,2))];H0,_=hit_pairs(T,Q,pair,faceA=Fid,faceB=F0);pair0=broad(T,T,idx(T));i,j=pair0.T;pair0=pair0[(i<j)&~np.any(S[i,:,None]==S[j,None,:],axis=(1,2))];H1,_=hit_pairs(T,T,pair0,faceA=Fid,faceB=Fid)
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);mid=T.mean(1);paxis=unit(du);projection=PC0+((mid-PC0)@paxis)[:,None]*paxis;parentRadial=mid-projection;parent_sel=np.isin(Fid,newids[:len(parentFaces)]);parentBad=np.unique(Fid[parent_sel&(np.sum(N*parentRadial,axis=1)<=0)]).tolist()
    t=(mid-hc)@axis;childrad=mid-(hc+t[:,None]*axis);annsel=np.isin(Fid,newids[len(parentFaces):len(parentFaces)+len(ann)]);annBad=np.unique(Fid[annsel&(np.sum(N*childrad,axis=1)<=0)]).tolist()
    # Existing original source faces touched by revised collar/body
    # retain original unrelated normals. Previously folded collar faces
    # have new independently checked outward actual material skin.
    throat=np.arange(200967,200972);th=np.isin(Fid,throat);thBad=np.unique(Fid[th&(np.sum(N*childrad,axis=1)<=0)]).tolist();origSel=np.isin(Fid,changed)&~th;A0=V[S[origSel]].astype(float);N0=np.cross(A0[:,1]-A0[:,0],A0[:,2]-A0[:,0]);oldarea=np.linalg.norm(N0,axis=1);newarea=np.linalg.norm(N[origSel],axis=1);badrel=np.unique(Fid[origSel][(oldarea>1e-11)&((newarea<=1e-11)|(np.sum(N0*N[origSel],axis=1)<0))]).tolist();originalT,_=triangulate([f[o[j]:o[j+1]]for j in changed if j not in throat],[j for j in changed if j not in throat],d);allNewT,_=triangulate(faces,pids,d);need(len(S)==len(allNewT),'actual all changed source skin triangles nonzero')
    report.append({'diag':d,'actual_current_nonincident_old_wood_hits':sorted(H0),'actual_current_patch_self_hits':sorted(H1),'actual_new_outward_parent_skin_holds':parentBad,'actual_new_outward_annulus_holds':annBad,'actual_new_outward_throat_holds':thBad,'actual_unrelated_original_relative_normal_holds':badrel,'actual_min_triangle_double_area_m2':float(np.linalg.norm(N,axis=1).min())})
   trials.append({'actual_axial_aperture_span_m':span*L,'actual_child_collar_radius_m':r0,'actual_checks':report,'actual_parent_aperture_vertex_ids':H,'actual_parent_skin_replacement_faces':parentFaces,'actual_new_small_annulus_faces':ann,'actual_child_original_explicit_diagonal1_faces':child,'actual_new_collar_source_rows':B[np.r_[c,R[0]]].tolist(),'actual_new_parent_skin_vertices_m':Hxyz.tolist()})
   if all(not any(q[k]for k in ('actual_current_nonincident_old_wood_hits','actual_current_patch_self_hits','actual_new_outward_parent_skin_holds','actual_new_outward_annulus_holds','actual_new_outward_throat_holds','actual_unrelated_original_relative_normal_holds'))for q in report):
    accepted=[{'actual_removed_original_faces':removed,'actual_new_explicit_faces':patch,'actual_new_parent_skin_vertex_start':baseN,'actual_new_parent_skin_vertices_m':Hxyz.tolist(),'actual_original_moved_collar_and_ring0_ids':np.r_[c,R[0]].tolist(),'actual_current_child_collar_ring0_coords_m':B[np.r_[c,R[0]]].tolist(),'actual_current_source_geometry_sha256':dig(X)}];break
  if accepted:break
 out={'schema':'anuxeve.sweetgum.actual.mature.twig1736.true.parent.aperture.explicit_child_diagonal_v2','actual_original_wood_key_sha256':sha(key),'actual_prior_held_throat_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Twig1736-True-Parent-Aperture-Source.json'),'actual_original_parent_interval_length_m':L,'actual_original_child_shoot_radius_m':rad,'actual_original_parent_outer_boundary_preserved':sorted(oldbound),'actual_candidate_trials':trials,'actual_accepted_source_patch':accepted,'actual_held':not accepted,'scope':'Actual parent true small branch aperture reconstruction across original five material sectors, preserving old outer boundary, all other wood, and child identities. Existing malformed original large slit and collar replaced explicitly by measured small-source opening. Strict both diagonal local nonincident contact, new outward parent/annulus/throat winding and unrelated original relative normal checks. No full wood/canopy/actor/native claim.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),not out['actual_held'],len(trials))
if __name__=='__main__':main()
