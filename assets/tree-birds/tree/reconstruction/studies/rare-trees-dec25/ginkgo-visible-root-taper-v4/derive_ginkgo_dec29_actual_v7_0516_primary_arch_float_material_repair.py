"""Two actual archived primary-arch face holds are not orientation reversal:
float32 rounding of rigidly transported almost-dormant source triangles
crosses the unchanged 1e-11m² validity predicate by <3%. Test nearest
representable float32 coordinate choices only; preserve source material
movement and predicate, no growing geometry/area inflation tolerance.
"""
import argparse,json,hashlib,sys,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--out-key',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.out_key.exists(),'fresh distinct float material candidate')
 old=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Primary-Material-Arch-Source.json','9dc45034439db6078d14c8bdce8b46f69cbc99ed43ba0c64c855de5268ffc5f7');need(old['actual_held'],'actual exact prior relative face holds');heldFaces=sorted({i for q in old['actual_relative_geometry_checks']for i in q['actual_new_relative_normal_holds']});need(len(heldFaces)==12,'actual twelve distinct near threshold source faces')
 ref=W/'ginkgo-dec29-actual-v7-0516-root-flare-recession/Ginkgo-Dec29-Actual-V7-Root-Flare-Recession-Age-0p516.f32le';key=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Material-Arch.f32le';need(sha(ref)==old['actual_previous_geometry_sha256']and sha(key)==old['actual_current_geometry_sha256'],'actual original source geometry keys');V=np.fromfile(ref,'<f4').reshape(-1,3);Q=np.fromfile(key,'<f4').reshape(-1,3);P=Q.copy()
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original topology');return np.fromfile(p,t)
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o))
 def checks(ids,world):
  fs=[f[o[k]:o[k+1]]for k in ids];rows=[]
  for d in (0,1):
   T,F=triangulate(fs,ids,d);X=V[T].astype(float);Y=world[T].astype(float);N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);M=np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]);a0=np.linalg.norm(N,axis=1);a1=np.linalg.norm(M,axis=1);bad=(a0>1e-11)&((a1<=1e-11)|(np.sum(N*M,axis=1)<0));rows.append({'diag':d,'actual_relative_holds':np.unique(F[bad]).tolist(),'actual_new_relative_reversed_count':int(np.count_nonzero((a0>1e-11)&(np.sum(N*M,axis=1)<0)))})
  return rows
 allchanges=[]
 for face in heldFaces:
  ids=f[o[face]:o[face+1]];local=np.unique(fi[np.isin(f,ids)]);baseline=checks(local,P);need(not any(x['actual_new_relative_reversed_count']for x in baseline),'actual threshold-only rigid representation issue');basehold={i for q in baseline for i in q['actual_relative_holds']};
  if face not in basehold:continue
  oldp=P[ids].copy();solutions=[]
  # Choose closest representable coordinate movement on actual face only.
  for i in ids:
   for d in range(3):
    orig=P[i,d]
    for sg in (-1,1):
     val=np.nextafter(orig,np.float32(-np.inf if sg<0 else np.inf),dtype=np.float32);P[i,d]=val;Q0=checks(local,P)
     if face not in {j for x in Q0 for j in x['actual_relative_holds']}and {j for x in Q0 for j in x['actual_relative_holds']}<basehold and not any(x['actual_new_relative_reversed_count']for x in Q0):solutions.append((abs(float(val)-float(orig)),int(i),d,float(orig),float(val),Q0))
     P[i,d]=orig
  if solutions:
   q=min(solutions,key=lambda x:(x[0],x[1],x[2],x[4]));P[q[1],q[2]]=q[4];allchanges.append({'source_held_face':face,'actual_source_vertex':q[1],'actual_source_coordinate_axis':q[2],'actual_original_transport_coordinate':q[3],'actual_nearest_representable_coordinate':q[4],'actual_one_ulp_delta_m':q[0],'actual_local_relative_checks':q[5]})
  else:
   # Preserve original hold instead of relaxing threshold.
   allchanges.append({'source_held_face':face,'actual_held_no_single_coordinate_ulp_pass':True,'actual_local_relative_checks':baseline})
 # Recheck all actual arch changed faces and exact original thresholds.
 mask=np.any(P!=V,axis=1);ids=np.unique(fi[mask[f]]);rows=checks(ids,P);held=any(x['actual_relative_holds']for x in rows)
 P.tofile(a.out_key);result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0516_primary_arch_float_material_repair','actual_prior_arch_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Primary-Material-Arch-Source.json'),'actual_prior_geometry_sha256':sha(key),'actual_representable_source_geometry_sha256':sha(a.out_key),'actual_local_nearest_representation_candidates':allchanges,'actual_full_changed_source_relative_checks':rows,'actual_full_changed_source_face_count':len(ids),'actual_held':held,'scope':'Actual nearest representable float32 transport choice for twelve exact tiny original source face holds. Original 1e−11 area/orientation predicate unchanged and full affected source normal rows rechecked both diagonals. No artificial material dimensional adjustment or full contact/leaf/native/artistic claim.'};a.out.open('x').write(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.out_key),held,allchanges,flush=True)
if __name__=='__main__':main()
