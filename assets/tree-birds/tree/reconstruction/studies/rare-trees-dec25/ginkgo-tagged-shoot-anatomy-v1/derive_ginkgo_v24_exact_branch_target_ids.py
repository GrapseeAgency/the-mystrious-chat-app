"""Light actual index-only derivation of previously proven Ginkgo V24 branch
source target domain. Exact source geometry metadata and dense map, original
first-order collars and six repaired proximal first-three ring sets. No
global crown scan; hash must match the actual previous independent domain
composition proof before use in local tagged annual source clearance."""
import json,hashlib
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import CACHE,sha,digest,need
DOMAIN='2ce1394dc571fdbac3dc925e8bebf88fa0f9ee34f531799616450001c04f7cdf'
TARGETS='7cfea318647508fb243c3edf4924580121d056a3fc93230003f7f38ddf4d0f21'
PARAM={16,27,28,29,30,31}
def targets(cache,domainproof):
 need(sha(domainproof)==DOMAIN,'actual original Ginkgo V24 root/branch/cortex independent domain receipt')
 c=cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(c)==CACHE,'actual original immutable source geometry cache');j=json.loads(c.read_text());m=cache/'Source-Geometry-Metadata.json';d=cache/'Dense-Vertex-Map.i32le';need(sha(m)==j['members'][m.name]['sha256']and sha(d)==j['members'][d.name]['sha256'],'actual exact original source index metadata')
 meta=json.loads(m.read_text());dense=np.fromfile(d,dtype='<i4');ids=[]
 for r in meta['axes']:
  if r['order']!=1:continue
  a=r['id'];s=r['sides'];lo=meta['collar_offsets'][a];need(len(lo)==2,'actual original two cambial collar lofts')
  for o in lo:ids.extend(dense[o:o+s])
  if a in PARAM:ids.extend(dense[meta['offset'][a]:meta['offset'][a]+3*s])
 ids=np.unique(np.asarray(ids,np.int32));q=json.loads(domainproof.read_text());need(len(ids)==1320 and np.all(ids>=0)and digest(ids)==q['actual_branch_source_ids_sha256']==TARGETS,'actual exact V24 changed source targets independently hash matched')
 return ids
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--domain-proof',type=Path,required=True);a=p.parse_args();x=targets(a.cache,a.domain_proof);print(len(x),digest(x))
