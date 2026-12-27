"""Two original first leaf actors had source host ring3 on real root
aperture. V173 preserves original IDs/actor fields but seats them on the
actual produced living edge at a fixed axial tissue station above roots.
No geometry shift of old source tree or external source."""
import json,hashlib
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v172 import smooth,pose,grade
from maple_source_live_closed_growth_front_v14 import lookup,visible
def H(b):return hashlib.sha256(b).hexdigest()
def make(D,leaves):
    a=D['axis_records'][0];L=lookup(D);station=a['source_station_fraction'];rows=[]
    for leaf in leaves[:2]:
        assert leaf['id'] in(1920,1921) and leaf['host_axis']==0 and leaf['host_station']==3
        k=leaf['host_source_side'];v0=L[0][3,k];v1=L[0][4,k];assert v0==leaf['host_mesh_index'];t=.0274
        assert station[3]<t<station[4] and float(smooth((leaf['source_birth_age']-a['birth'])/a['extension']))>t
        rows.append(dict(id=leaf['id'],actual_old_original_host_index=v0,actual_same_side_living_edge_end_index=v1,actual_source_owner_axis=0,actual_source_axial_station=t,actual_source_edge_start_fraction=station[3],actual_source_edge_end_fraction=station[4],actual_original_birth_age=leaf['source_birth_age'],actual_leader_birth=a['birth'],actual_leader_extension=a['extension']))
    return {r['id']:r for r in rows}
def fraction(r,age):
    u=float(smooth((age-r['actual_leader_birth'])/r['actual_leader_extension']));v=min(u,r['actual_source_edge_end_fraction']);return float(np.clip((r['actual_source_axial_station']-r['actual_source_edge_start_fraction'])/max(1e-12,v-r['actual_source_edge_start_fraction']),0,1)),u
def seat(r,V,age):
    f,u=fraction(r,age);return V[r['actual_old_original_host_index']]*(1-f)+V[r['actual_same_side_living_edge_end_index']]*f
def audit(cache,juvenile,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);b=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();A=json.loads(b);rows=make(D,A);L=lookup(D);obs=[];minheight=1.
    for age in (.82,.828,.829,.835,.85,.90,1.0,1.1,1.25,1.4,1.55,1.7,1.84,2.0,2.2,2.42,2.6,2.8):
        V,_,_=pose(D,age);w=visible(D,L,age);edges={tuple(sorted((i,k)))for f in w['source_faces']for i,k in zip(f,f[1:]+f[:1])}
        for r in rows.values():
            f,u=fraction(r,age);assert u>=r['actual_source_axial_station'] and tuple(sorted((r['actual_old_original_host_index'],r['actual_same_side_living_edge_end_index'])))in edges
            p=seat(r,V,age);h=float(p[2]-grade(p[:2]));assert h>.01,(age,h);minheight=min(minheight,h);obs.append(dict(id=r['id'],age=age,actual_current_living_edge_fraction=f,actual_current_source_produced_extent=u,actual_new_exact_source_seat=p.tolist(),actual_current_grade_clearance_m=h))
    q=dict(scope='Actual V172 root crown and V173 first opposite leaf node anatomical edge seat correction. Original actors and original first ring endpoint identities retained; true living tissue station achieved before original leaf birth. Exact source visible edge and grade checks, no native/art claim.',actual_parent_source_geometry_sha256=H(raw),actual_original_juvenile_actor_bytes_sha256=H(b),actual_two_first_opposite_source_attachment_rows=list(rows.values()),actual_source_observation_rows=obs,actual_min_live_leaf_host_above_grade_m=minheight,actual_candidate_ready=True)
    out.write_text(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n');print(H(out.read_bytes()),minheight)
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','out')];q=a.parse_args();audit(q.cache,q.juvenile,q.out)
