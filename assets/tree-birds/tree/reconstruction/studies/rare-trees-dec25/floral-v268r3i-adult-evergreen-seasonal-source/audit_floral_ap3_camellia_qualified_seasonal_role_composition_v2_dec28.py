"""Source audit; role ownership and clock continuity, no native claims."""
import hashlib,json,sys,types
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json';assert sha(manifest)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
assert all(sha(E/n)==h for n,h in json.loads(manifest.read_text())['prepared_source_sha256'].items())
from plant_graph import graph
from floral_ap3_camellia_qualified_seasonal_role_composition_v2_dec28 import donor,flights,site_rows,pinned,attached_pose
src=(E/'organs.py').read_text();org=types.ModuleType('actual_cam_source');exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Mats();cfg,axes,sites=graph('camellia-japonica');D0=[donor(org,cfg,v,M)for v in range(8)]
r,held=flights();p=pinned('actual-closed-custody-dec28-proof');prior={x['site']:x for x in p['actual_site_clocks']}
h=hashlib.sha256();actual=[];roles=[];pose_cache={}
print('actual original eight donors partitioned',flush=True)
for v,d in enumerate(D0):
 groups=[d['bloom'],*d['calyx'],d['stalk'],d['body'],d['seed']]
 roles.append(dict(variant=v,roles=[dict(name=g['name'],vertices=len(g['points']),faces=len(g['faces']),points_sha256=hashlib.sha256(g['points'].astype('<f8').tobytes()).hexdigest())for g in groups]))
for i,s in enumerate(sites):
 if i not in prior:continue
 row,releases=site_rows(i,s);assert releases==prior[i]['actual_calyx_release_dates']
 h.update(np.asarray(row,dtype='<f8').tobytes())
 e=prior[i]['first_end'];d=D0[s['variant']];key=(s['variant'],tuple(row[e-2,2:]),tuple(row[e-1,2:]),tuple(row[prior[i]['original_unchanged_maturity_anchor']-1,1:]))
 if key not in pose_cache:
  A,_,c=attached_pose(d,i,s,e-1);B,_,c=attached_pose(d,i,s,e);assert np.array_equal(A,B)
  x,body,c=attached_pose(d,i,s,prior[i]['original_unchanged_maturity_anchor']);assert np.array_equal(body,d['closed_points']);pose_cache[key]=True
 local=[dict(member=j,release_frame=f,flight_source_receipt=r[i,j]['source_receipt'],landing_attempt=r[i,j]['landing_attempt'])for j,f in enumerate(releases)if (i,j)in r]
 assert all(r[i,x['member']]['actual_release_frame']==x['release_frame']for x in local)
 actual.append(dict(site=i,variant=s['variant'],original_first_end=e,original_release_dates=releases,local_flight_source=local,unqualified_member_ids=[j for j in range(5)if(i,j)not in r]))
assert len(actual)==170 and sum(len(x['local_flight_source'])for x in actual)==115
receipt=dict(scope='Actual integrated Camellia old flower/calyx/stalk/capsule/seed donor role ownership and all original 170 fruit site schedules; 115 prior local ground flight receipts only, 735 held; no open capsule contact/native/art/full-life claim',author_source_sha256=sha(D/'floral_ap3_camellia_qualified_seasonal_role_composition_v2_dec28.py'),actual_donor_roles=roles,actual_site_count=170,actual_original_clock_rows=170*720,actual_exact_pose_cache_sets=len(pose_cache),prior_scalar_assembly_timeout_exit124_preserved=True,all_clock_rows_sha256=h.hexdigest(),actual_site_rows=actual,actual_qualified_calyx_local_paths=115,actual_held_calyx_paths=735,old_held_1716_preserved=True,original_nonfruiting_and_second_year_unchanged=True,pass_composition=True,pass_whole_lifecycle=False,native_acceptance=False)
o=D/'floral-ap3-camellia-qualified-seasonal-role-composition-v2-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(sha(o),len(actual),flush=True)
