"""Exact actual V7 .516 developmental leader vs earlier .516 source wood.
All changed original source faces across both canonical diagonals; no
native run/full branch collision claim."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual full orientation')
 v7=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d');row=next(q for q in v7['actual_source_mother_rows']if q['age']==.516)
 A=W/'ginkgo-dec28-mature-material-candidate/Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-0p516.f32le';B=W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p516.f32le';need(sha(A)==row['actual_old_source_sha256']and sha(B)==row['actual_candidate_geometry_sha256'],'actual exact current expanded leader development source')
 V=np.fromfile(A,'<f4').reshape(-1,3);X=np.fromfile(B,'<f4').reshape(-1,3);g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original source topology');return np.fromfile(p,t)
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));changed=np.any(V!=X,axis=1);F0=np.unique(fi[changed[f]]);faces=[f[o[i]:o[i+1]]for i in F0];rows=[]
 for d in (0,1):
  T,F=triangulate(faces,F0,d);P=V[T].astype(float);Q=X[T].astype(float);u=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);v=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);old=np.linalg.norm(u,axis=1);new=np.linalg.norm(v,axis=1);bad=(old>1e-11)&((new<=1e-11)|(np.sum(u*v,axis=1)<0));rows.append({'diag':d,'actual_changed_triangles':len(T),'actual_new_relative_normal_held_face_ids':np.unique(F[bad]).tolist(),'actual_held_triangle_count':int(bad.sum())})
 out={'schema':'anuxeve.ginkgo.actual.0516.v7.full.material.orientation','actual_previous_original_source_sha256':sha(A),'actual_current_candidate_source_sha256':sha(B),'actual_current_source_wood_vertices':len(X),'actual_changed_wood_vertices':int(changed.sum()),'actual_current_source_top_m':float(X[:,2].max()),'actual_old_source_top_m':float(V[:,2].max()),'actual_full_changed_face_count':len(F0),'actual_full_orientation_rows':rows,'actual_held':any(q['actual_held_triangle_count']for q in rows),'scope':'Actual V7 chronological material leader development at next true age .516; exact all original wood source coordinates reviewed both source diagonals, old dormancy area predicate unchanged. Prior .460 source and untouched old .516 separately retained. No full strict collision/native or visual acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),out['actual_held'],len(F0),rows[0]['actual_held_triangle_count'],rows[1]['actual_held_triangle_count'])
if __name__=='__main__':main()
