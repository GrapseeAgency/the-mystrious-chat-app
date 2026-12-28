"""Actual old residual Sweetgum source two nonplanar adjacent quad pairs
have crossings only in source diagonal0. Explicitly choose already
physically checked source alternate diagonal for exactly four original
quad faces, not geometry deletion or hidden residual: test both mixed
neighbor triangulations against all actual active source wood.
Original material vertices, boundaries, clock and roles remain exact."""
import argparse,json
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs
KEY='f1b083e445dbf60ec65c7b9a740658471c257583311165ee2c9174e11942c54d'
HELD='13a4e5bebd98a5d72f9c89cf93896772367faadd512aa59faa00ffa6388440c1'
SLIDE='4ade500efd5fca7f2ef139b1cc020bd956d9d083fb2d27ed9307f2b4485fdd3b'
TARGET=(7858,7859,9043,9044)
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;g=a.cold/'geometry';mf=g/'Reconstructed-Cambial-Source-Cache.json';hp=D/'Sweetgum-Dec28-Actual-V4-Lower-Established-Leader-And-All30-Source-Clearance.json';sp=D/'Sweetgum-Dec28-Actual-V4-Lower-Leader-Collar12-14-Source-Repair.json';need(not a.out.exists()and sha(mf)==BASE and sha(a.key)==KEY and sha(hp)==HELD and sha(sp)==SLIDE,'actual specific source residual and held physical axial slide')
 h=json.loads(hp.read_bytes());s=json.loads(sp.read_bytes());need(s['held'] and h['rows'][0]['actual_new_changed_local_wood_face_pairs']==[[7858,7859],[9043,9044]]and not h['rows'][1]['actual_new_changed_local_wood_face_pairs']and all(not r['actual_held_leaf_wood_actors']and not r['actual_held_leaf_peer_pairs']for r in h['rows']),'actual two source quad ambiguity residuals and all30 source leaf clearance')
 j=json.loads(mf.read_bytes())
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual exact cache member');return np.fromfile(p,t)
 V=np.fromfile(a.key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');role=read('Face-Material-Roles.i32le','<i4')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};overrides=[]
 for i in TARGET:
  q=faces[i];need(len(q)==4,'exact original source quad topology');T,_=triangulate([q],[i],1)
  edges={}
  for t in T:
   for x,y in zip(t,np.roll(t,-1)):
    k=tuple(sorted((int(x),int(y))));edges[k]=edges.get(k,0)+1
  outer={tuple(sorted((int(x),int(y))))for x,y in zip(q,np.roll(q,-1))}
  need({k for k,v in edges.items()if v==1}==outer and len([k for k,v in edges.items()if v==2])==1,'exact original quad boundary retained in triangle override')
  overrides.append({'actual_original_source_face_id':i,'actual_original_source_vertices':q.tolist(),'actual_material_role':int(role[i]),'actual_explicit_native_triangles':T.tolist(),'actual_original_boundary_edges_exact':True})
 checks=[]
 for diag in (0,1):
  S=[];F=[]
  for i in ids:
   T0,F0=triangulate([faces[i]],[i],1 if i in TARGET else diag);S.extend(T0);F.extend(F0)
  S,F,T=valid(V,np.asarray(S,np.int32),np.asarray(F,np.int32));ix=np.flatnonzero(np.isin(F,TARGET));P=broad(T[ix],T,idx(T));x,y=ix[P[:,0]],P[:,1];keep=(x!=y)&(F[x]!=F[y])&~np.any(S[x,:,None]==S[y,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((x[keep],y[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,pp,faceA=F,faceB=F)
  checks.append({'other_source_diag':diag,'actual_explicit_override_triangles':len(ix),'actual_all_active_wood_triangles':len(T),'actual_override_wood_strict_pairs':sorted({tuple(sorted(x))for x in hh})})
 held=any(r['actual_override_wood_strict_pairs']for r in checks)
 out={'schema':'anuxeve.sweetgum.dec28.actual_v4_lower_leader_collar_explicit_source_triangles','actual_source_geometry_key_sha256':KEY,'actual_original_residual_clearance_sha256':HELD,'actual_failed_axial_slide_sha256':SLIDE,'actual_exact_four_source_quad_overrides':overrides,'actual_mixed_neighbor_diagonal_source_checks':checks,'actual_original_source_vertices_unchanged':True,'actual_original_all30_leaf_clearance_includes_original_diag1_triangles':True,'held':held,'scope':'Actual explicit triangle choice fixes original nonplanar quad ambiguity, preserving original material boundary/coordinates and source face role. Other source triangles remain as previous; all actual active wood checked for mixed neighbor triangulations. Original source both-diagonal all30 leaf wood clearance covers exact override triangles. Native edit integration/optic remain pending.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,checks,flush=True)
if __name__=='__main__':main()
