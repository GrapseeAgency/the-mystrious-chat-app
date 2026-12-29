"""Actual all46 additional f188 core actor source: root28/140 unchanged,
exact previous23 plus actual second23 reconstructed from qualified
original donor and ring receipts. Keep both held originals, no silent
retirement. Compact diagnostic selection only is separate."""
import numpy as np
from floral_ap3_camellia_core23_leaf2292_exact_dec29 import source as prior
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,donor,phash,fhash
def source():
 V,F,groups,first,p1,ctx,base=prior();cfg,axes,sites,skin,M,org,rotation=ctx
 p2=load('floral-ap3-camellia-typed-core-pioneer-group2-compact-dec29-proof.json','c81e547d4b89475ae7f4a53a0e6e2e3a3c6910897fbeba4c5c4f0466d1cef3fa');assert phash(V)==p2['world_sha256']==p1['world_sha256'] and fhash(F)==p2['faces_sha256']==p1['faces_sha256'];second={}
 for row in p2['actual_actors']:
  n=row['name'];x=p2['actual_new_mounts'][n];i=x['original_site'];s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='pioneer' and w==x['original_scale'] and s['axis']==x['original_axis'] and s['station']==x['original_station'] and s['birth']==x['original_birth'];m=x['actual_material_mount'];pivot=L[:6].mean(0);Q=L+(np.asarray(m['actual_center'])+np.asarray(m['radial'])*(m['radius_m']-m['inset_m'])-pivot);assert phash(Q)==row['world_sha256'] and fhash(g.f)==row['faces_sha256'];second[n]=dict(points=Q,faces=g.f,neck_roles=list(range(18)))
 assert len(first)==len(second)==23 and set(first).isdisjoint(second)
 return V,F,groups,first,second,p1,p2,ctx,base
def qualified_diagnostic():
 V,F,groups,first,second,p1,p2,ctx,base=source();held={}
 for label,p,x in (('core_group1',p1,first),('core_group2',p2,second)):
  ok={n for n in x if all(c['actual_actor_rows'][n]['pass_local']for c in p['checks'])};assert len(ok)==22
  groups[label]=dict(actors={n:x[n]for n in ok});held.update({n:x[n]for n in set(x)-ok})
 assert set(held)=={'leaf-2186','leaf-2397'} and sum(len(g['actors'])for g in groups.values())==184
 return V,F,groups,held,ctx,base
