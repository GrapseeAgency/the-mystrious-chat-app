"""Exact held Rhodo root6 exterior sample roles, original wood axis and
ring identities. Do not alter the held geometry or rerun contact tests."""
import sys,json,collections,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_rhodo_root56_combined_active_frontier_v3_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
W,F,V,H,m=source();p=json.load(open(D/'floral-ap3-rhodo-root56-combined-active-frontier-v3-f115-dec29-proof.json'));assert phash(V)==p['actual_world']and fhash(H)==p['actual_faces']
cfg,axes,_=graph('rhododendron-arboreum');s=Skin(cfg,axes,'rhododendron-arboreum')
key=lambda P,f:tuple(tuple(P[j])for j in f);common=collections.Counter(key(W,f)for f in F)&collections.Counter(key(V,f)for f in H);seen=collections.Counter();O=[]
for f in H:
 k=key(V,f);seen[k]+=1
 if seen[k]<=common[k]:O.append(f)
def desc(x):return [s.descriptors[j]if j<len(s.descriptors)else ('material_extension',j)for j in x]
rows=[]
for q in p['checks']:
 r=[dict(patch_triangle=k,outside_face=j,patch_descriptors=desc(vs),outside_descriptors=desc(O[j]),actual_outside_axes=sorted({s.descriptors[i][0]for i in O[j] if i<len(s.descriptors)}))for k,j,vs in q['actual_new_outside_sample']]
 rows.append(dict(diagonal=q['diagonal'],actual_total=q['actual_new_outside_count'],actual_sample_roles=r));print(q['diagonal'],[(x['actual_outside_axes'],x['patch_descriptors'])for x in r],flush=True)
out=dict(actual_prior=hashlib.sha256((D/'floral-ap3-rhodo-root56-combined-active-frontier-v3-f115-dec29-proof.json').read_bytes()).hexdigest(),actual_world=phash(V),actual_faces=fhash(H),rows=rows);o=D/'floral-ap3-rhodo-root56-contact-roles-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest())
