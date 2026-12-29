"""Exact root28/185 source candidate, same-date corrected leaf2397
plus preserved source leaf2186 hold. Earlier184 immutable, no original
donor deleted or retired, no native/whole canopy claim."""
import math
import numpy as np
from floral_ap3_camellia_core46_exact_source_dec29 import source as prior
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
def source():
 V,F,groups,first,second,p1,p2,ctx,base=prior();r=load('floral-ap3-camellia-core46-leaf2397-living-hinge-dec29-proof.json','25ae2099d8cd4c3eb54e339aa0c71a317cfc148edf35df88bd8044c70063423d');assert r['pass_local'] and r['world_sha256']==phash(V) and r['faces_sha256']==fhash(F)
 by={x['name']:x for x in r['actual_actors']};assert len(by)==len(second)==23 and all(phash(x['points'])==by[n]['previous_world']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in second.items())
 n='leaf-2397';P=second[n]['points'];m=r['actual_correction'];root=P[:6].mean(0);assert np.array_equal(root,m['original_root_center']);axis=np.asarray(m['actual_hinge_axis']);a=m['selected_angle_rad'];K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));U=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K;second[n]['points']=(P-root)@U.T+root
 assert all(phash(x['points'])==by[n]['world_sha256']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in second.items())
 return V,F,groups,first,second,p1,p2,ctx,base
def qualified_diagnostic():
 V,F,groups,first,second,p1,p2,ctx,base=source();good={n for n in first if all(c['actual_actor_rows'][n]['pass_local']for c in p1['checks'])};assert len(good)==22 and set(first)-good=={'leaf-2186'}
 held={'leaf-2186':first['leaf-2186']};groups['core_group1']=dict(actors={n:first[n]for n in good});groups['core_group2']=dict(actors=second);assert sum(len(g['actors'])for g in groups.values())==185
 return V,F,groups,held,ctx,base
