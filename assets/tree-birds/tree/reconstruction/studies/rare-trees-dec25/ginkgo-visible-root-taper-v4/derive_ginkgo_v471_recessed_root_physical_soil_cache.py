"""Pure replay of actual V471 source terrain under exact V47 geometry.
All actual prior shape, source root and newly raised variable soil station
bytes checked. Native source may read this exact derived small cache."""
import argparse,json
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform,digest,sha,need
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_v47_gradual_root_grade_recession_source import recess
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,gradegrid
from ginkgo_v471_recessed_root_variable_contact_soil_source import actual_bank,V41,V47
AGE='anuxeve_actual_ground_growth_age'
ORIGINAL='4c9ae827affb6054442a1b6626462917890a527244bbaa5467080ae95ce97fdd'
def generate(cache,oldroot,root,soil):
 roots,ages,keys,used,tri,role,fids,rings=setup(cache);need(roots==oldroot['root_plan']and not root['held_new_root_crossings_or_floating']and not soil['held_new_possible_floating_or_unburied_tips'] and soil['actual_source_v47_recessed_root_proof_sha256']==V47,'actual V47 root and true V471 soil source')
 tr,trids,_=domains(cache,roots,used);u=makegrid();X,Y,z=gradegrid(u);base=np.stack((X,Y,z),-1).astype(np.float32);out=[]
 for i,(age,V,row)in enumerate(zip(ages,keys,soil['actual_new_soil_shape_keys'])):
  W=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(W)==row['actual_new_rounded_wood_source_sha256']==root['source_key_rows'][i]['source_v47_full_sha256'],'exact actual V47 recessed root source shape');h,_,_=actual_bank(u,roots,rings,W[used],age);q=base.copy();q[:,:,2]=(z+h).astype(np.float32);need(digest(q)==row['actual_new_soil_xyz_sha256'],'exact actual new soil source shape');out.append(q.reshape(-1,3))
 n=len(u);f=np.asarray([(y*n+x,y*n+x+1,(y+1)*n+x+1,(y+1)*n+x)for y in range(n-1)for x in range(n-1)],np.int32);return ages,out,f
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','oldroot','root','soil','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--soil-sha',required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.oldroot)==V41 and sha(a.root)==V47 and sha(a.soil)==a.soil_sha,'actual exact V471 source proof and fresh derived cache')
 ages,keys,faces=generate(a.cache,json.loads(a.oldroot.read_text()),json.loads(a.root.read_text()),json.loads(a.soil.read_text()));a.out.mkdir();members={}
 for i,(t,V) in enumerate(zip(ages,keys)):
  n=f'Actual-Soil-Key-{i:02d}.f32le';p0=a.out/n;V.astype('<f4',copy=False).tofile(p0);members[n]={'sha256':sha(p0),'bytes':p0.stat().st_size,'shape':list(V.shape),'age':t}
 p0=a.out/'Actual-Soil-Faces.i32le';faces.astype('<i4',copy=False).tofile(p0);members[p0.name]={'sha256':sha(p0),'bytes':p0.stat().st_size,'shape':list(faces.shape)}
 f=a.out/'Ginkgo-V471-Actual-Soil-Derived-Cache.json';f.write_text(json.dumps({'schema':'anuxeve.ginkgo.v471-exact-derived-physical-soil-cache','actual_root_source_sha256':V47,'actual_soil_source_sha256':a.soil_sha,'actual_key_ages':ages,'members':members},indent=2,sort_keys=True)+'\n');print(sha(f),len(members),flush=True)
if __name__=='__main__':main()
