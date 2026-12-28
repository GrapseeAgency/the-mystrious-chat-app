"""Actual old residual Sweetgum juvenile collars12/14, source faces
7858/7859 and9043/9044. C1 middle seam vertex is exactly on original
C0→child ring0 longitudinal material path; slide only along that existing
physical source line by smallest qualifying amount. Parent/root/shaft/
leaf seats remain unchanged. Both source diagonals, no native."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs
KEY='f1b083e445dbf60ec65c7b9a740658471c257583311165ee2c9174e11942c54d'
HELD='13a4e5bebd98a5d72f9c89cf93896772367faadd512aa59faa00ffa6388440c1'
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;g=a.cold/'geometry';mf=g/'Reconstructed-Cambial-Source-Cache.json';hp=D/'Sweetgum-Dec28-Actual-V4-Lower-Established-Leader-And-All30-Source-Clearance.json';need(not a.out.exists()and not a.out_key.exists()and sha(mf)==BASE and sha(a.key)==KEY and sha(hp)==HELD,'actual source residual proof')
 h=json.loads(hp.read_bytes());need(h['rows'][0]['actual_new_changed_local_wood_face_pairs']==[[7858,7859],[9043,9044]]and not h['rows'][1]['actual_new_changed_local_wood_face_pairs'],'actual two old residual source collar faces')
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual source cache member');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 V=np.fromfile(a.key,'<f4').reshape(-1,3);W=V.copy();m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,repro=read('Original-Organ-Rows.json');F=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));hosts={r['host']for r in L+repro}
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};grids=[]
 for diag in (0,1):
  S,FF=triangulate([faces[i]for i in ids],ids,diag);S,FF,T=valid(V,S,FF);grids.append((S,FF,T))
 def map_edge(c,a):
  A=set(map(int,c));B=set(map(int,a));M={x:set()for x in A};ff=np.unique(F[np.isin(f,np.asarray(sorted(A),np.int32))])
  for z in ff:
   q=f[o[z]:o[z+1]]
   for x,y in zip(q,np.roll(q,-1)):
    x=int(x);y=int(y)
    if x in A and y in B:M[x].add(y)
    if y in A and x in B:M[y].add(x)
  need(all(len(v)==1 for v in M.values()),'actual source longitudinal C1 edge correspondence');return {k:next(iter(v))for k,v in M.items()}
 def strict(S,FF,T,changed):
  ii=np.flatnonzero(np.any(np.isin(S,changed),axis=1));P=broad(T[ii],T,idx(T));x,y=ii[P[:,0]],P[:,1];keep=(x!=y)&(FF[x]!=FF[y])&~np.any(S[x,:,None]==S[y,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((x[keep],y[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,pp,faceA=FF,faceB=FF);return {tuple(sorted(q))for q in hh}
 results=[];target=[]
 for aid in (12,14):
  q=m['axes'][aid];s=q['sides'];c0,c1=[d[k:k+s]for k in m['collar_offsets'][aid]];r0=d[m['offset'][aid]:m['offset'][aid]+s];i=int(c1[18]);need(i not in hosts,'actual original source seam material not an organ host');target.append(i);u=map_edge(c1,c0)[i];v=map_edge(c1,r0)[i]
  A=V[u].astype(float);B=V[v].astype(float);z=V[i].astype(float);edge=B-A;t=float((z-A)@edge/(edge@edge));need(abs(t-4/7)<1e-4 and np.linalg.norm(z-(A+t*edge))<2e-7,'actual old C1 seam lies on existing physical longitudinal line')
  opts=[]
  for dt in (0.,-.025,.025,-.05,.05,-.075,.075,-.10,.10,-.15,.15,-.20,.20):
   X=W.copy();X[i]=(A+(t+dt)*edge).astype(np.float32);checks=[]
   for S,FF,T0 in grids:
    T=X[S].astype(float);hh=strict(S,FF,T,[i]);checks.append(sorted(hh))
   opts.append({'actual_candidate_t':t+dt,'actual_along_path_displacement_m':float(np.linalg.norm(X[i].astype(float)-z)),'actual_strict_pairs_by_diagonal':checks,'candidate_coord_m':X[i].tolist()})
  selected=min(opts,key=lambda x:(sum(len(v)for v in x['actual_strict_pairs_by_diagonal']),x['actual_along_path_displacement_m']))
  W[i]=selected['candidate_coord_m'];results.append({'axis':aid,'source_collar1_material_id':i,'source_collar0_material_id':u,'source_child_ring0_material_id':v,'actual_original_axial_parameter':t,'actual_old_strict_pairs_by_diagonal':opts[0]['actual_strict_pairs_by_diagonal'],'actual_selected':selected})
 # Final changed-only exact strict screen versus all actual active wood.
 final=[]
 for S,FF,T0 in grids:
  X=W[S].astype(float);hh=strict(S,FF,X,target);final.append(sorted(hh))
 changed=np.any(W!=V,axis=1);need(set(map(int,np.flatnonzero(changed)))<=set(target)and not set(target)&hosts,'actual all other geometry and stable organ source seats exact')
 held=any(final)
 r={'schema':'anuxeve.sweetgum.dec28.actual_v4_lower_leader_collar12_14_axial_source_repair','actual_prior_key_sha256':KEY,'actual_prior_clearance_sha256':HELD,'actual_candidate_key_sha256':hashlib.sha256(np.ascontiguousarray(W,dtype='<f4').tobytes()).hexdigest(),'actual_source_rows':results,'actual_final_changed_only_wood_strict_pairs_by_diagonal':final,'actual_changed_source_coordinates':int(changed.sum()),'held':held,'scope':'Actual two original small juvenile collar seam residuals, minimal slide along exact existing physical C0→ring0 material line; final tested against all active actual source wood on both diagonals. No leaf-vs-changed-wood native or optical proof yet.'}
 with a.out.open('x')as fp:json.dump(r,fp,indent=2,sort_keys=True);fp.write('\n')
 if not held:
  with a.out_key.open('xb')as fp:fp.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
 print(sha(a.out),r['actual_candidate_key_sha256'],held,results,flush=True)
if __name__=='__main__':main()
