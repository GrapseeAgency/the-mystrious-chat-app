"""Actual V7 terminal meristem/closed apex candidate, exact existing cap aperture.
Current growing tip and distinct dormant winter bud envelope (not a season claim).
Do not mutate original source topology or replace held stage source.
"""
import argparse,json,hashlib,sys
from pathlib import Path
from collections import Counter
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(P))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh exact V7 terminal cap')
 gm=D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json';need(sha(gm)=='a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d','exact V7 source')
 man=json.loads(gm.read_bytes());g=W/'ginkgo-dec28-v3-cache-cold';j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());need(sha(g/'Reconstructed-Cambial-Source-Cache.json')=='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a','original exact topology')
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'original source file');return np.fromfile(p,t)
 dense=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');ring=dense[:87*42].reshape(87,42);r=ring[-1];basecap=3336
 need(np.array_equal(f[o[basecap]:o[basecap+1]],r) and len(r)==42 and np.all(r>=0),'actual existing original terminal cap and ordered ring')
 results=[]
 for age in (.345,.404):
  stage=next(q for q in man['actual_source_mother_rows']if q['age']==age);need(stage['actual_relative_reversed_triangle_count']==0 and stage['actual_new_degenerate_triangle_count']==0,'only no new relative V7 source holds at these ages')
  key=W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d'/('Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le');need(sha(key)==stage['actual_candidate_geometry_sha256'],'actual V7 stage')
  V=np.fromfile(key,'<f4').reshape(-1,3).astype(float);base=V[r];C=base.mean(0);prev=V[ring[-2]].mean(0);t=C-prev;t/=np.linalg.norm(t);rv=base-C;normal=np.cross(rv,np.roll(rv,-1,axis=0)).sum(0);normal/=np.linalg.norm(normal);need(np.dot(normal,t)>.98,'actual anatomical source cap normal and growth tangent')
  radius=float(np.median(np.linalg.norm(rv,axis=1)))
  # Active shape length determined by actual source diameter only (design
  # candidate, not empirical terminal size). Winter bud 3–4.5 mm measured in
  # Critchfield USDA PSW Ginkgo shoot-growth study; no season switching.
  for state,factors,length in [('living_meristem',[(.16,1.045),(.40,.92),(.67,.65),(.88,.33),(.975,.13)],3.*radius),('winter_bud_envelope',[(.12,1.21),(.30,1.45),(.56,1.18),(.78,.74),(.94,.31),(.985,.12)],.00375)]:
   v=[base.copy()];N=len(base);faces=[]
   for s,k in factors:
    v.append(C+t*length*s+rv*k)
   vv=np.vstack(v+[np.asarray([C+t*length])]);tip=len(vv)-1
   for k in range(len(v)-1):
    for i in range(N):
     a0=k*N+i;b0=k*N+(i+1)%N;faces.append((a0,b0,b0+N,a0+N))
   for i in range(N):faces.append(((len(v)-1)*N+i,(len(v)-1)*N+(i+1)%N,tip))
   # Weld by exact existing material ring; only old flat cap is replaced.
   edge=Counter(tuple(sorted((x,y)))for face in faces for x,y in zip(face,face[1:]+face[:1]))
   need({e for e,c in edge.items()if c==1}=={tuple(sorted((i,(i+1)%N)))for i in range(N)} and all(c in (1,2)for c in edge.values()),'actual open graft with one exact source boundary')
   need(np.array_equal(vv[:N],base),'every source cap ring position preserved')
   lo=np.min(vv,axis=0);hi=np.max(vv,axis=0);wl=np.minimum.reduceat(V[f],o[:-1],axis=0);wh=np.maximum.reduceat(V[f],o[:-1],axis=0);fi=np.flatnonzero(np.all((wl<=hi+1e-9)&(wh>=lo-1e-9),axis=1)&(np.arange(len(o)-1)!=basecap));need(len(fi)<40000,'actual old source face cap')
   reports=[]
   for dia in (0,1):
    ss,id1=triangulate(faces,range(len(faces)),dia);ss,id1,T=valid(vv,ss,id1);need(len(ss)>0,'actual graft surface')
    q=broad(T,T,idx(T));i,k=q.T;mask=(i<k)&~np.any(ss[i,:,None]==ss[k,None,:],axis=(1,2));q=q[mask];selfh,_=hit_pairs(T,T,q,faceA=id1,faceB=id1)
    old=[f[o[i]:o[i+1]]for i in fi];st,it=triangulate(old,fi,dia);st,it,U=valid(V,st,it);worldh=set();count=0
    if len(U):
     qq=broad(T,U,idx(U));u,z=qq.T
     # exact source incidence exempt only if a triangle contains a shared base ring vertex
     # and old triangle shares that very original vertex.
     mapping=np.full(len(vv),-1,np.int32);mapping[:N]=r
     keep=~np.any((mapping[ss[u,:,None]]==st[z,None,:])&(mapping[ss[u,:,None]]>=0),axis=(1,2));qq=qq[keep];count=len(qq);worldh,_=hit_pairs(T,U,qq,faceA=id1,faceB=it)
    reports.append({'diag':dia,'actual_new_surface_triangle_count':len(T),'actual_old_geometry_local_source_face_count':len(fi),'actual_nonincident_self_candidate_count':len(q),'actual_nonincident_old_source_candidate_count':count,'actual_strict_self_hits':sorted(selfh),'actual_strict_nonincident_original_wood_hits':sorted(worldh)})
   results.append({'actual_age':age,'actual_source_key_sha256':sha(key),'actual_candidate_state':state,'actual_source_unchanged_terminal_ring_vertex_ids':r.tolist(),'actual_source_cap_face_id_held_for_replacement':basecap,'actual_source_median_terminal_radius_m':radius,'actual_growth_tangent':t.tolist(),'actual_candidate_length_m':length,'actual_new_vertices_m':vv[N:].tolist(),'actual_candidate_patch_sha256':dig(vv),'actual_candidate_faces_local':faces,'actual_source_collar_checks':reports})
 r={'schema':'anuxeve.ginkgo.dec29.actual_v7_living_terminal_cap','actual_v7_source_sha256':sha(gm),'actual_botanical_reference':'https://research.fs.usda.gov/download/treesearch/32795.pdf','actual_winter_bud_species_mm_range':[3.,4.5],'actual_candidate_state_rows':results,'actual_held_candidates':[{'age':q['actual_age'],'state':q['actual_candidate_state']}for q in results if any(r['actual_strict_self_hits']or r['actual_strict_nonincident_original_wood_hits']for r in q['actual_source_collar_checks'])],'scope':'Actual original terminal cap candidate only for V7 .345/.404; original ring coordinates exact, no other wood change. Distinct living meristem geometry and dormant winter bud envelope; winter envelope scale layers and real phenology unmodeled. No V7 whole-contact, actual source scene integration, native, or artistic acceptance.'}
 a.out.open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out),r['actual_held_candidates'],flush=True)
if __name__=='__main__':main()
