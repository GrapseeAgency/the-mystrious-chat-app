"""Exact V6 .404 source actors for bounded standalone Blender module.
Derive from fully reproduced actual source composition, so Blender need not
import scientific replay dependencies inside native authorization lane.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from compose_ginkgo_dec29_actual_v6_0404_native_subset_source import source,dig,sha,need
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh standalone native actor source')
 x,r,c=source(W/'ginkgo-dec28-v3-cache-cold',W/'ginkgo-dec28-actual-leader-material-internode-development-v6/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p404.f32le',W/'ginkgo-dec29-actual-v6-0404-bark-binding');p0=D/'Ginkgo-Dec29-Actual-V6-0404-Native-Subset-Source-Composition.json';need(sha(p0)=='944540dc966e130831b962d83ecf6e8c285d123e988c01fbf90a169ada05e199' and r==json.loads(p0.read_bytes()),'actual full source composition reproduction')
 V,_,_,_,_,_,_,actors=x;rows=[];special={}
 from botanical_geometry import lamina
 for q,w,M,v,ff,rm,scoped in actors:
  old,oldf,oldr=lamina('ginkgo',q['variant']);old=np.asarray(old,float);need(ff==oldf and rm==oldr,'exact original donor faces and roles')
  if q['index']==59662:
   ix=np.flatnonzero(np.any(old!=v,axis=1));need(len(ix)==5,'actual five unchanged identity correction source rows');special[str(q['index'])]={'source_rows':ix.tolist(),'actual_original_donor_vertices':v[ix].tolist()}
  else:need(np.array_equal(old,v),'exact original donor body')
  rows.append({'actual_original_source_actor':q,'actual_source_display_weight':w,'actual_source_rest_matrix':M.tolist(),'actual_source_donor_sha256':dig(v,'<f8'),'actual_world_sha256':dig(v*w@M.T+V[q['host']]),'actual_scoped_physical_target':scoped,'actual_source_pigment':c.get(q['index'])})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v6_0404_standalone_native_actors','actual_full_source_composition_sha256':sha(p0),'actual_source_actor_rows':rows,'actual_only_special_corrected_donor_rows':special,'scope':'Exact actual .404 actor row source only; independent Blender recipe can replay original donor shape and the five proven growth-bound foot rows without scientific library imports. Existing 41 scoped/265 global held and all native acceptance limitations retained.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(rows),flush=True)
if __name__=='__main__':main()
