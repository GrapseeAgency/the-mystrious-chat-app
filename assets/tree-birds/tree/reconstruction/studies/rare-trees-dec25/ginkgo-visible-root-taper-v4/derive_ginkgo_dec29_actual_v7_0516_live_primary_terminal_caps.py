"""Actual later .460 living terminal architecture: closed organic tapered
meristem caps on exact original main and established primary tips, source
material ring preserved, original flat cap held for replacement only.
Both local nonincident original wood and self checks, all current leaf
bounds checked conservatively. No native or full continuous claim.
"""
import argparse,json,hashlib,sys
from pathlib import Path
from collections import Counter
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def unit(x):return x/np.linalg.norm(x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual later cap source')
 crown=pin(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json','81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09');need(crown['actual_all_original_actor_count']==1628,'actual full alive later crown');key=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair.f32le';need(sha(key)==crown['actual_current_corrected_wood_key_sha256'],'actual exact later living wood');V=np.fromfile(key,'<f4').reshape(-1,3).astype(float)
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original topology');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 m=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');lens=np.diff(o);ids0=np.arange(len(lens));lo0=np.minimum.reduceat(V[f],o[:-1],axis=0);hi0=np.maximum.reduceat(V[f],o[:-1],axis=0)
 r=W/'ginkgo-dec29-actual-0516-v7-living-anatomical-crown';p=r/'ActualMaterialBodyBounds.f32le';need(sha(p)==crown['members'][p.name]['sha256'],'actual all source body bounds');LB=np.fromfile(p,'<f4').reshape(-1,2,3);p=r/'ActualId.i32le';need(sha(p)==crown['members'][p.name]['sha256'],'actual all original source identity');actorIds=np.fromfile(p,'<i4');need(len(LB)==len(actorIds)==1628,'actual full later source body bounds');rows=[]
 for aid in [0,*range(8,24)]:
  q=m['axes'][aid];k=m['offset'][aid];R=dense[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);r=R[-1];need(np.all(r>=0),'actual complete existing source tip ring');caps=[int(i)for i in ids0[lens==len(r)]if set(f[o[i]:o[i+1]])==set(r)];need(len(caps)==1,'actual unique existing source terminal cap face');basecap=caps[0];r=f[o[basecap]:o[basecap+1]];base=V[r];center=base.mean(0);prev=V[R[-2][R[-2]>=0]].mean(0);direction=unit(center-prev);rv=base-center;normal=unit(np.cross(rv,np.roll(rv,-1,axis=0)).sum(0));need(np.dot(normal,direction)>.90,'actual existing terminal ring growth tangent');radius=float(np.median(np.linalg.norm(rv,axis=1)));length=2.7*radius
  # Actual source terminal cap pointed but organic with smooth tissue
  # outer volume. Not empirical bud size or actual new shoot growth clock.
  factors=[(.13,1.015),(.35,.92),(.60,.72),(.81,.45),(.94,.20)];v=[base.copy()];N=len(r);faces=[]
  for x,rho in factors:v.append(center+direction*length*x+rv*rho)
  vv=np.vstack(v+[np.asarray([center+direction*length])]);tip=len(vv)-1
  for k in range(len(v)-1):
   for i in range(N):
    h=k*N+i;b=k*N+(i+1)%N;faces.append((h,b,b+N,h+N))
  for i in range(N):faces.append(((len(v)-1)*N+i,(len(v)-1)*N+(i+1)%N,tip))
  edge=Counter(tuple(sorted((x,y)))for face in faces for x,y in zip(face,face[1:]+face[:1]));need({e for e,c in edge.items()if c==1}=={tuple(sorted((i,(i+1)%N)))for i in range(N)}and all(c in (1,2)for c in edge.values()),'actual exact original source graft boundary')
  lo=vv.min(0);hi=vv.max(0);I=np.flatnonzero(np.all((lo0<=hi+1e-9)&(hi0>=lo-1e-9),axis=1)&(ids0!=basecap));need(len(I)<40000,'actual old wood local cap face cap');near=np.flatnonzero(np.all((LB[:,0]<=hi+1e-9)&(LB[:,1]>=lo-1e-9),axis=1));reports=[]
  for dia in (0,1):
   ss,id1=triangulate(faces,range(len(faces)),dia);ss,id1,T=valid(vv,ss,id1);P=broad(T,T,idx(T));i,k=P.T;keep=(i<k)&~np.any(ss[i,:,None]==ss[k,None,:],axis=(1,2));P=P[keep];H,_=hit_pairs(T,T,P,faceA=id1,faceB=id1)
   st,it=triangulate([f[o[i]:o[i+1]]for i in I],I,dia);st,it,U=valid(V,st,it);hh=set();n=0
   if len(U):
    qq=broad(T,U,idx(U));u,z=qq.T;mapping=np.full(len(vv),-1,np.int32);mapping[:N]=r;keep=~np.any((mapping[ss[u,:,None]]==st[z,None,:])&(mapping[ss[u,:,None]]>=0),axis=(1,2));qq=qq[keep];n=len(qq);hh,_=hit_pairs(T,U,qq,faceA=id1,faceB=it)
   reports.append({'diag':dia,'actual_new_cap_triangles':len(T),'actual_source_self_narrow_candidate_count':len(P),'actual_source_old_wood_narrow_candidate_count':n,'actual_strict_self_hits':sorted(H),'actual_strict_nonincident_original_wood_hits':sorted(hh)})
  rows.append({'source_axis':aid,'actual_original_source_birth_clock':q['start'],'actual_source_unchanged_tip_ring_ids':r.tolist(),'actual_old_flat_terminal_face_id':basecap,'actual_source_median_tip_radius_m':radius,'actual_candidate_cap_length_m':length,'actual_source_cap_vertices_m':vv[N:].tolist(),'actual_source_cap_patch_sha256':dig(vv),'actual_candidate_faces_local':faces,'actual_source_overlapping_leaf_bounds_held_ids':[int(actorIds[i])for i in near],'actual_local_wood_checks':reports})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0516_live_primary_terminal_caps','actual_current_crown_source_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json'),'actual_source_geometry_sha256':sha(key),'actual_current_living_cap_rows':rows,'actual_held_cap_axis_ids':[q['source_axis']for q in rows if q['actual_source_overlapping_leaf_bounds_held_ids']or any(x['actual_strict_self_hits']or x['actual_strict_nonincident_original_wood_hits']for x in q['actual_local_wood_checks'])],'scope':'Original real terminal material rings and source clocks unchanged. True current organic tapered source cap patch for .516 main and16 actually born primary tips; strict local wood/self on both diagonals and conservative actual all1628 current source leaf bounds. Held axes remain unpromoted; not native/full crown contact/lifecycle/artist acceptance.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),result['actual_held_cap_axis_ids'],flush=True)
if __name__=='__main__':main()
