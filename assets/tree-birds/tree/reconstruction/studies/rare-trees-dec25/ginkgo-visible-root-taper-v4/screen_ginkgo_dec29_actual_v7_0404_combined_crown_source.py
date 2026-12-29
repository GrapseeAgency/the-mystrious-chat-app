"""Actual V7 root/taper combined .404 source crown: preserve exact 306 V6
original source identity/body/clock/rest, transport only true material world
seats. Check all prior 41 scoped targets against local wood+all peers.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from compose_ginkgo_dec28_actual_0404_0460_later_fan_source import compose,exact,sha,need,dig
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual V7 combined source')
 p0=exact(D/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Source.json','ba638465827ea635fed29309747de117c50023308b31bd1cf5f9bbeab44f7ffc');old=exact(D/'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json','ca6adff6c5e344c87dd6f5a56c5aa76083c7e32b29b760fb901d126bc13b3eb1')
 _,o,f,A,_,_=compose(W/'ginkgo-dec28-v3-cache-cold',W/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound.f32le',.404)
 oldkey=W/'ginkgo-dec28-actual-leader-material-internode-development-v6/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p404.f32le';need(sha(oldkey)=='1c11f9a945fbc89ebc31aee4b1b170fb7045cdce0fef0cfba3982a814ff92d4a','exact prior source key');V0=np.fromfile(oldkey,'<f4').reshape(-1,3)
 key=W/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le';need(sha(key)==p0['actual_combined_geometry_sha256'],'exact current source key');V=np.fromfile(key,'<f4').reshape(-1,3)
 rows={x['actual_original_source_actor']['index']:x for x in old['actual_source_actor_rows']};target=[i for i,r in rows.items()if r['actual_scoped_physical_target']];need(len(rows)==306 and len(target)==41,'same material original visible actor+scope')
 world=[];data={}
 for i,x in rows.items():
  r,w,_,v,ff,rm,_,_=A[i];r=x['actual_original_source_actor'];M=np.asarray(x['actual_source_rest_matrix']);need(w==x['actual_source_display_weight']and dig(v,'<f8')==x['actual_source_donor_sha256']and dig(v*w@M.T+V0[r['host']])==x['actual_world_sha256'],'same actual source donor and prior world')
  P=np.asarray(v*w@M.T+V[r['host']],'<f4');q=dict(x);q['actual_previous_v6_world_sha256']=x['actual_world_sha256'];q['actual_world_sha256']=dig(P);q['actual_world_bounds_m']=[P.min(0).tolist(),P.max(0).tolist()];world.append(q);data[i]=(r,w,M,v,ff,rm)
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 checks=[]
 for diag in (0,1):
  actors={}
  for i,(r,w,M,v,ff,rm)in data.items():
   def donor(kind,var):return v.tolist(),ff,rm
   actors[i]=leafgeom(r,V,w,M,donor,diag)
  bounds={i:(q['t'].min((0,1)),q['t'].max((0,1)))for i,q in actors.items()}
  for i in target:
   x=actors[i];l,h=bounds[i];ids=np.flatnonzero(active&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(ids)<40000,'unchanged local source candidate cap');faces={int(k):f[o[k]:o[k+1]]for k in ids};ss,fi=triangulate(list(faces.values()),list(faces),diag);_,fi,T=valid(V,ss,fi);wh,e=wood_contacts(x,T,fi,faces)if len(T)else(set(),0);peer={};overlap=0
   for k,y in actors.items():
    if i==k:continue
    ll,hh=bounds[k]
    if np.any(ll>h+1e-9)or np.any(hh<l-1e-9):continue
    overlap+=1;H=peer_contacts(x,y)
    if H:peer[k]=sorted(H)
   checks.append({'source_id':i,'diag':diag,'actual_local_wood_face_count':len(ids),'actual_local_wood_triangle_count':len(T),'actual_own_material_seat_contact_count':e,'actual_peer_bounds_overlap_count':overlap,'actual_held_wood_pairs':sorted(wh),'actual_held_peer_pairs':peer})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_combined_crown_source','actual_combined_geometry_sha256':sha(key),'actual_previous_v6_actors_sha256':sha(D/'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json'),'actual_current_source_actor_count':len(rows),'actual_original_source_actor_rows':world,'actual_combined_scoped_source_checks':checks,'actual_held_rows':[q for q in checks if q['actual_held_wood_pairs']or q['actual_held_peer_pairs']],'actual_unchanged_original_two_unavailable_source_ids':[83130,83131],'scope':'V7 .404 root/taper distinct combined source, original V6 scoped leaf IDs/rest/shape/clock exact, actual new material world positions re-evaluated against local wood and all source peer bounds. No branch-growth candidate integration, terminal cap still separate, broader/full crown, wind, native and visual qualification held.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(checks),len(result['actual_held_rows']),flush=True)
if __name__=='__main__':main()
