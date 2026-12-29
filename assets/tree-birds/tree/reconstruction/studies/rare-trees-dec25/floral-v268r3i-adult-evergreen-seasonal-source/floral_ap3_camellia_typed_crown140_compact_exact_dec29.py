"""Lossless ordinary reconstruction of exact qualified 28/140 f188.
Original source qualification receipts retain actual material ring seats
and unchanged donor geometry. Do not recompute nested donor/ring all-stage
contexts. Every original source donor's actual geometry hash and faces
checked after exact rigid mount. No native process or visual claim."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import make_context,donor
from floral_ap3_camellia_typed_rooted_crown_dec29 import source as rooted
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(n,h):
 p=D/n;assert sha(p)==h;return json.load(open(p))
def add_actors(context):
 cfg,axes,sites,skin,M,org,rotation=context
 old=load('floral-ap3-camellia-typed-main-leader-original-foliage-dec29-proof.json','0dc17598c62635956a0139e085e85999bbdb5640089c940f3ce0678a3095d83c')
 latest=load('floral-ap3-camellia-typed-main-leader-pioneer-foliage-dec29-proof.json','55387b949c15a250ef7ec394c61ccd66321e8d27e0ee8c94f941ad7dd821266f')
 groups={};proofrows={}
 for key,p in (('upper_main_leader',old),('pioneer_main_leader',latest)):
  assert p['pass_local'];x={}
  for r in p['actual_actors']:
   n=r['name'];m=p['actual_new_mounts'][n];i=m['original_site'];site=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert site['axis']==m['original_axis']and site['station']==m['original_station']and site['birth']==m['original_birth']and w==m['original_scale'];a=m['actual_material_mount'];pivot=L[:6].mean(0);owner=np.asarray(a['actual_center'])+np.asarray(a['radial'])*(a['radius_m']-a['inset_m'])-pivot;Q=L+owner
   assert phash(Q)==r['world_sha256']and fhash(g.f)==r['faces_sha256'],n
   x[n]=dict(points=Q,faces=g.f);proofrows[n]=r
  groups[key]=dict(actors=x)
 assert len(proofrows)==26
 return groups,proofrows
def source():
 V,F,groups,meta,base=rooted();new,proof=add_actors(make_context());assert set(groups).isdisjoint(new);groups.update(new);assert sum(len(g['actors'])for g in groups.values())==140
 return V,F,groups,meta,base
if __name__=='__main__':
 V,F,groups,meta,base=source()
 p=dict(scope='Independent compact original donor reconstruction 28/140 from exact qualified physical mount receipts and original source geometry; no native/lifecycle acceptance',actual_actor_count=sum(len(g['actors'])for g in groups.values()),actual_source_world_sha256=phash(V),actual_source_faces_sha256=fhash(F),actual_actors=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for g in groups.values()for n,x in g['actors'].items()],native_acceptance=False)
 q=D/'floral-ap3-camellia-typed-crown140-compact-exact-dec29-proof.json';assert not q.exists();q.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(q))
