"""Add distinct early, opposed Acer leaves on actual leader/branch sleeve
vertices, without changing mature wood or 1920 original adult leaf IDs.
Real local node formation precedes lamina unfolding, then branch-specific
juvenile cohort retirement is gradual. Geometry/source proof only."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v14 import pose,smooth,inverse_smooth,unit,organ,grade
from maple_source_live_closed_growth_front_v14 import lookup,visible

def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def main(cache,out):
    assert not out.exists()
    raw=(cache/'source-geometry-plan.json').read_bytes()
    prior=json.loads((cache/'source-proof.json').read_bytes())
    assert H(raw)==prior['actual_local_source_geometry_sha256']
    D=json.loads(raw);P=np.array(D['wood_vertices']);A=D['axis_records'];L=lookup(D)
    old=D['source_leaf_actors'];assert len(old)==1920
    occupied={int(x['host_mesh_index']) for x in old}
    sockets={int(k) for a in A[1:] for k in a['shared_parent_boundary']}
    rows=[]
    for a in A:
        if a['role'] not in ('persistent leader','primary branch','secondary branch'):continue
        i=a['id'];N=a['sides'];C=np.asarray(a['source_centerline']);U=np.asarray(a['source_U'])
        jlist=(3,4,5,6,7,9,11,13,16,18,23,28,33,36) if i==0 else (2,4,6,8,10)
        for j in jlist:
            if j>=len(C)-1:continue
            # Actual pair opposed and alternating between nodes. Select only
            # existing ring vertices that are not sculpted child apertures.
            preferred=(j//2)%max(1,N//2)
            pairs=[((preferred+x)%N,(preferred+x+N//2)%N) for x in range(N//2)]
            candidate=next(((k,l) for k,l in pairs if L[i][j,k] not in occupied|sockets and L[i][j,l] not in occupied|sockets),None)
            if candidate is None:continue
            for k in candidate:
                ix=L[i][j,k];p=P[ix];r=unit(p-C[j]);t=U[j];az=(i*.728+j*.917+k*.31)
                birth=float(a['birth']+a['extension']*inverse_smooth(np.array(a['source_station_fraction'][j]))+.055)
                # Long young shoot leaves differ subtly in size; all persistent
                # identity/points fixed. Later woody position follows actual pose.
                length=.039+.018*(.5+.5*math.sin(az));pet=.018+.011*(.5+.5*math.cos(az))
                retirement=birth+2.1+.7*(.5+.5*math.sin(az+1.7))
                base=p+r*pet;d=unit(r+.12*t+np.array([0,0,.14]));side=unit(np.cross(d,t));normal=unit(np.cross(d,side))
                lobes=5 if (j+i)%3 else 7;edge=[]
                for h,theta in enumerate(np.linspace(-1.34,1.34,lobes)):
                    q=h/(lobes-1);v=d*math.cos(theta)+side*math.sin(theta);edge.append(base+v*length*(.61+.39*math.sin(math.pi*q))+normal*.002*math.sin(h*1.73))
                    if h<lobes-1:
                        mid=theta+1.34/(lobes-1);edge.append(base+(d*math.cos(mid)+side*math.sin(mid))*length*.34)
                rows.append(dict(id=len(old)+len(rows),host_axis=i,host_station=j,host_source_side=k,host_mesh_index=ix,original_persistent_source_seat=p.tolist(),petiole_tip=base.tolist(),blade=[base.tolist()]+[x.tolist()for x in edge],lobes=lobes,source_birth_age=birth,source_retirement_age=retirement,day_offset=8.*math.sin(az),blade_length_m=length,petiole_length_m=pet,juvenile_cohort=True))
                occupied.add(ix)
    assert len(rows)>0
    # Existing source arrays and all adult IDs remain byte-identical: separate
    # additive juvenile source. No retired juvenile remains in adult cohort.
    observed=[]
    for age in (.40,.65,.85,1.4,2.8,4.7,6.2,8.,12.,17.,27.5):
        V,ex,active=pose(D,age);z=visible(D,L,age);assert z['actual_closed_oriented']
        for day in (35.,95.,160.,265.,307.,351.):
            alive=0;min_out=1.;grounded=0
            for leaf in rows:
                # A young lamina actually opens within ~22 days of node
                # production; the old mature cohort clock has 0.24 yr.
                local={**leaf,'source_birth_age':age-(age-leaf['source_birth_age'])*4.}
                r=organ(local,age,day,V);lifetime=1-float(smooth((age-leaf['source_retirement_age'])/.4))
                if r['visible']*lifetime<.015 or r['open_fraction']<.05:continue
                a=A[leaf['host_axis']];assert leaf['host_mesh_index'] in z['verts'] and ex[a['id']]>=a['source_station_fraction'][leaf['host_station']]-1e-10
                assert np.array_equal(r['seat'],V[leaf['host_mesh_index']]);assert r['seat'][2]>grade(r['seat'][:2])+.01
                if r['fall_fraction']==0:
                    delta=r['petiole']-r['seat'];old_dir=np.asarray(leaf['petiole_tip'])-P[leaf['host_mesh_index']]
                    assert np.dot(delta,old_dir)>0
                    min_out=min(min_out,float(np.dot(unit(delta),unit(old_dir))))
                if r['fall_fraction']>=1:grounded+=1
                alive+=1
            observed.append(dict(age=age,day=day,actual_visible_juvenile_cohort=alive,actual_grounded_fallen=grounded,actual_petiole_outward_direction_min=min_out))
    assert next(x['actual_visible_juvenile_cohort']for x in observed if x['age']==.85 and x['day']==160)>0
    assert all(x['actual_visible_juvenile_cohort']==0 for x in observed if x['age']==27.5)
    out.mkdir(mode=0o700);b=J(rows);(out/'juvenile-opposed-leaf-source.json').write_bytes(b)
    proof=dict(scope='Independent Maple R7 actual seated ephemeral juvenile opposed leaves; mature wood and 1920 existing adult leaves untouched. Source dates only, no native/visual/strict collision claim.',actual_parent_geometry_sha256=H(raw),actual_existing_leaf_source_sha256=H(J(old)),actual_new_cohort_sha256=H(b),actual_new_cohort_count=len(rows),actual_unique_new_host_seats=len(set(x['host_mesh_index']for x in rows)),actual_leaf_birth_after_host_production=True,actual_all_66_date_rows=observed)
    (out/'source-proof.json').write_bytes(J(proof));print(json.dumps({k:v for k,v in proof.items()if k!='actual_all_66_date_rows'},indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.cache,q.out)
