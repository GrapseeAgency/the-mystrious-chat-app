"""Actual .404 V6 long primary fans with physically welded source donor templates 0 and3 versus all 306 live peers
and their local extant wood candidates. Existing dormant/material holds retained."""
import argparse,json
from pathlib import Path
import numpy as np
from compose_ginkgo_dec28_actual_0404_0460_later_fan_source import compose,exact,sha,need,dig
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh local actual .404 receipt')
 proof=exact(D/'Ginkgo-Dec29-Actual-V6-Later-Material-Crown-Source.json','535e69a848a8243fba22b63cf954ecc284c26941a4dcf046fe3a5e209b7f5e6d')['actual_later_age_rows'][0]
 v0,o,f,A,_,_=compose(W/'ginkgo-dec28-v3-cache-cold',W/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound.f32le',.404)
 key=W/'ginkgo-dec28-actual-leader-material-internode-development-v6/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p404.f32le';need(sha(key)==proof['actual_v6_geometry_sha256'],'actual V6 material stage');V=np.fromfile(key,'<f4').reshape(-1,3);rows={x['source_id']:x for x in proof['actual_current_source_rows']};need(len(rows)==306,'actual 306 material available actors')
 physical=exact(D/'Ginkgo-Dec29-Actual-Long-Fan-Welded-Petiole-V2-Source.json','c015bf6aa3f6e3dbbf7bf29ef9bbca5fd3d1e2342ff04067ad6e7341939ea663');templates={q['actual_source_variant']:q for q in physical['actual_source_templates']if not q['actual_held_strict_nonincident_pairs']};need(set(templates)=={0,3},'two exact individually passed templates');target=[i for i,r in rows.items()if r['origin']=='actual_new_later_direct_primary' and r['source_variant'] in templates];need(len(target)==16,'all 16 actual direct primary actors with passed physical donors')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 reports=[]
 for diag in (0,1):
  actors={}
  for i,x in rows.items():
   r,w,M,v,ff,rm,origin,pigment=A[i];r=dict(r,host=x['source_host']);M=np.asarray(x['actual_source_rest_matrix'])
   need(dig(np.asarray(v*w@M.T+V[r['host']],'<f4'))==x['actual_source_world_sha256'],'prior exact source world replay')
   if i in target:
    z=templates[x['source_variant']];v=np.asarray(z['actual_joined_vertices_m']);ff=z['actual_joined_triangles'];rm=z['actual_joined_roles']
   def donor(kind,var):return v.tolist(),ff,rm
   actors[i]=leafgeom(r,V,w,M,donor,diag)
  bounds={i:(x['t'].min((0,1)),x['t'].max((0,1))) for i,x in actors.items()}
  for i in target:
   x=actors[i];l,h=bounds[i];ids=np.flatnonzero(active&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(ids)<40000,'unchanged actual local source face cap');faces={int(k):f[o[k]:o[k+1]] for k in ids};ss,fi=triangulate(list(faces.values()),list(faces),diag);_,fi,T=valid(V,ss,fi);wh,e=wood_contacts(x,T,fi,faces)if len(T)else(set(),0)
   peer={};overlap=0
   for k,y in actors.items():
    if i==k:continue
    ll,hh=bounds[k]
    if np.any(ll>h+1e-9)or np.any(hh<l-1e-9):continue
    overlap+=1;hold=peer_contacts(x,y)
    if hold:peer[k]=sorted(hold)
   reports.append({'source_id':i,'diag':diag,'actual_source_branch':rows[i]['source_branch'],'actual_local_wood_face_count':len(ids),'actual_local_wood_tri_count':len(T),'actual_own_material_seat_contact_count':e,'actual_held_wood_pairs':sorted(wh),'actual_held_peer_pairs':peer,'actual_peer_candidate_overlap_count':overlap})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v6_0404_long_fan_welded_body_contacts','actual_v6_geometry_sha256':sha(key),'actual_source_visible_actor_count':len(rows),'actual_scope_target_ids':target,'actual_prior_unavailable_material_holds':[q['actual_immutable_original_actor']['source_id']for q in proof['actual_original_held_unavailable_records']],'actual_source_contact_rows':reports,'actual_holds':[r for r in reports if r['actual_held_wood_pairs']or r['actual_held_peer_pairs']],'scope':'All 16 actual direct living primary-extension fans with passed template physical joined body/petiole tested against 305 other currently visible source actors and local wood on both actual diagonals. Original vein surface/interface not part of candidate body and remains held. No whole existing crown/wood/continuous contact, .460 or native qualification.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(reports),len(result['actual_holds']),flush=True)
if __name__=='__main__':main()
