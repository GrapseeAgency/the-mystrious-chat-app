"""Distinct physical mature Ginkgo cortex relief on exact V46 rounded
root/low bole. Real irregular chipped longitudinal cork scales, thicker
raised center with tapered attached edges; not a material-only tweak.
Each original face host/UV domain retains actual topology. Source strict
interior re-audit required.
"""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need,geometry,normal,surfaces
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_root_taper_v41_monotone import setup,transform
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
V41='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
V46='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'
P52='40c867694c13ec535d9806a6182a23673226c82c21e5e75388064516628260a4'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old-root-proof','new-root-proof','old-plan','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.old_root_proof)==V41 and sha(a.new_root_proof)==V46 and sha(a.old_plan)==P52,'exact original actual root sources and prior filtered physical cortex plan')
 old=json.loads(a.old_plan.read_text());rp=json.loads(a.new_root_proof.read_text());need(not rp['held_new_root_crossings_or_floating'],'actual rounded physical root source')
 roots,ages,keys,used,*_=setup(a.cache);tr,trids,rootids=domains(a.cache,roots,used);plates=old['source_plates'];rng=np.random.default_rng(160427);changes=[]
 for r in plates:
  uv=np.asarray(r['normalized_uv'],float);h=np.asarray(r['mature_height_m'],float);center=uv[0].copy();axis=r['source_axis'];outer=uv[11:21]-center
  # Chipped tapered cork perimeter irregular, never extend outside real
  # quad. Existing elongated source face physical chart gives grain direction.
  factor=np.clip(.91+.11*np.sin(np.arange(10)*2.1+rng.uniform(0,6.28))+rng.uniform(-.08,.08,10),.69,1.03);uv[11:21]=center+outer*factor[:,None];uv=np.clip(uv,.018,.982)
  # Material V43 broad soft bumps alone looked like cloth. Raised true
  # geometry now makes individual actual lamellar relief with chipped edges.
  h[0]*=rng.uniform(1.95,2.35)if axis==0 else rng.uniform(1.55,1.9)
  h[1:11]*=rng.uniform(1.7,2.15,10)if axis==0 else rng.uniform(1.35,1.75,10)
  h[11:21]=rng.uniform(.00003,.00032,10)*(rng.random(10)<.48)
  r['normalized_uv']=uv.tolist();r['mature_height_m']=h.tolist();r['actual_v53_physical_irregularity_factor']=factor.tolist();changes.append(float(h.max()))
 sourcekeys=[];host=np.asarray(old['host_vertices_sorted'],np.int32)
 for i,(age,V)in enumerate(zip(ages,keys)):
  B=transform(V,age,roots);W=correct(B,age,roots,tr,trids);need(digest(W)==rp['source_key_rows'][i]['source_v46_full_sha256'],'exact actual new rounded mother geometry');parts=[];minclear=math.inf;maxclear=0.
  for r in plates:
   q=W[np.asarray(r['host_vertices'])].astype(float);v=geometry(q,r['normalized_uv'],r['mature_height_m'],age,r['local_birth_age']);parts.append(v);n=normal(q)
   for z,(u,w)in zip(v,r['normalized_uv']):
    bil,p0,p1=surfaces(q,u,w);d=min(float(np.dot(z-p0,n)),float(np.dot(z-p1,n)));minclear=min(minclear,d);maxclear=max(maxclear,d)
   if age==1.:r['adult_face_center_m']=q.mean(0).tolist()
  # Original V52 native cortex alpha is exactly zero through age .30;
  # collapsed seed host faces can have zero normal. Retain exact dormant
  # geometry evidence, enforce full exposed support on actual live dates.
  if age>.30:need(minclear>=.000074,'actual visible source support behind mother wood surface')
  print(age,minclear,flush=True)
  sourcekeys.append({'age':age,'source_host_vertices_sha256':digest(W[host]),'physical_plate_positions_sha256':digest(np.concatenate(parts,0)),'minimum_both_diagonal_support_clearance_m':minclear,'source_plate_alpha_zero_prebirth':age<=.30,'maximum_physical_plate_relief_m':maxclear})
 old['schema']='anuxeve.ginkgo.v531-rounded-root-physical-cortex-plan';old['source_previous_v52_plan_sha256']=P52;old['prospective_root_source_audit_sha256']=V46;old['source_key_positions']=sourcekeys;old['scope']='Actual physical irregular longitudinal cork lamellae on exact new rounded V46 trunk/root source. Whole shape key geometry and actual attached plate pointer support only, strict interior check separate.'
 a.out_plan.write_text(json.dumps(old,sort_keys=True,separators=(',',':'))+'\n');j={'schema':'anuxeve.ginkgo.v531-rounded-root-thicker-physical-cortex-point-support-source','source_new_root_geometry_sha256':V46,'source_original_cortex_v52_plan_sha256':P52,'new_plan_sha256':sha(a.out_plan),'actual_plate_count':len(plates),'actual_max_mature_physical_center_height_m':max(changes),'actual_mature_source_maximum_physical_relief_m':sourcekeys[-1]['maximum_physical_plate_relief_m'],'actual_minimum_visible_both_diagonal_point_support_clearance_m':min(x['minimum_both_diagonal_support_clearance_m']for x in sourcekeys if not x['source_plate_alpha_zero_prebirth']),'scope':'New actual physical irregular mature plate geometry attached to exact new rounded root/mother wood source, all20 actual source keys point support. Interior surface and native/optics separate.'};a.out_proof.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),j['actual_max_mature_physical_center_height_m'])
if __name__=='__main__':main()
