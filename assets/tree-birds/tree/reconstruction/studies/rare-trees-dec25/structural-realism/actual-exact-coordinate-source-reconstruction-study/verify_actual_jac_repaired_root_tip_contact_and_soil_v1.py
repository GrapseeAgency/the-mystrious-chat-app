"""Independent all actual old wood / corrected terminal tip contact comparison.
Only actual new terminal ring11/12 source changes; original pre-existing
unrelated contacts are not claimed resolved. Exact old root crest and upper
source geometry plus exact owner action curves in world; both triangle fans.
Actual changed tip whole face rectangle below actual soil, no hidden-only
point assumptions. All halfdates spanning altered root source keys, no native.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_and_repaired_host_focal_v2 import tip_repair,TIP_PINS
from verify_recovered_curved_section_physical_coverage_v1 import soil,footprint
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base):
    e=original.binding(base,'jac');K=e['K'];ring=e['arr']
    owner=original.owner_path(base,'jac');assert sha(owner)==original.OWNER_PINS['jac']['owner_archive_sha']
    assert sha(ring)==original.RING_PINS['jac']['expected_ring_archive']
    old={};new={};O={};top={}
    with np.load(ring,allow_pickle=False)as z,np.load(owner,allow_pickle=False)as a:
        for i in range(original.RING_PINS['jac']['total_axes']):
            key=f'axis_{i:04d}';d=z[key+'_dates'];v=z[key+'_rings']
            if i in e['combined']:v=e['combined'][i]
            old[i]=(d,v);top[i]=[K['indices'](*v.shape[1:3],m)for m in(0,1)]
            if 1<=i<=6:new[i]=(d,tip_repair(v,i))
            if i>=7:O[i]=(a[key+'_dates'],a[key+'_uniform_scale'],a[key+'_location'])
    active={i for i in new if not np.array_equal(old[i][1],new[i][1])};assert active=={1,2,3,5,6}
    soilmodels={}
    for i in active:
        d,a=old[i];_,b=new[i]
        allv=np.concatenate((a[:,10:].reshape(len(d),-1,3),b[:,10:].reshape(len(d),-1,3)),1)
        soilmodels[i]=soil(base/'structural-realism','jac',allv.astype('f8'))[0]
    dates=set()
    for i in active:
        d,a=old[i];_,b=new[i]
        bad=np.flatnonzero(np.any(a!=b,axis=(1,2,3)))
        for j in bad:dates.update(np.arange(d[max(0,j-1)],d[min(len(d)-1,j+1)]+.01,.5).tolist())
    times=sorted(dates);rows=[];held=[];worst=-1e30
    for f in times:
        X={};Y={};M={};bounds={};affected=set();grade=[]
        for i,(d,v) in old.items():
            x=e['sample'](d,v,f)
            y=e['sample'](new[i][0],new[i][1],f)if i in active else x
            if i in O:
                dd,g,l=O[i];scale=np.interp(f,dd,g);loc=np.array([np.interp(f,dd,l[:,j])for j in range(3)])
                if scale==0:continue
                x=x*scale+loc;y=y*scale+loc
            X[i]=x;Y[i]=y
            m=np.any(x!=y,axis=2);M[i]=m
            q=y.reshape(-1,3);bounds[i]=(q.min(0),q.max(0))
            if m.any():
                affected.add(i)
                assert not m[:11].any()
                # Entire changed physical faces are inside ring10..12
                # rectangle, so terrain maximum bound encloses both skins.
                s=soilmodels[i];p=max(footprint(s,x[10:].reshape(-1,3),f),footprint(s,y[10:].reshape(-1,3),f))
                worst=max(worst,p);grade.append(dict(axis=i,old_and_new_complete_changed_tip_skin_grade_upper_m=p))
        count=0;pairs=0;contacts=[]
        for m in (0,1):
            cache={}
            def mesh(i):
                if i not in cache:cache[i]=K['Mesh'](X[i],Y[i],top[i][m],M[i])
                return cache[i]
            seen=set()
            for i in affected:
                a=mesh(i)
                for j in X:
                    if i==j:continue # independent host self-contact source proof retained
                    pair=tuple(sorted((i,j)))
                    if pair in seen:continue
                    seen.add(pair)
                    # When both axes changed, a changed region of either
                    # may overlap the other whole mesh. candidate geometry
                    # broad-phase exact no unrelated axes omitted.
                    j_changed=j in affected
                    if not K['overlaps'](a.changed_bound,bounds[j]) and not (j_changed and K['overlaps'](mesh(j).changed_bound,bounds[i])):continue
                    b=mesh(j);r,n=K['new_pairs'](a,b,same=False)
                    count+=n;pairs+=1
                    if len(r):contacts.append(dict(owner_pair=[i,j],fan=m,new_possible_triangle_pairs=r.tolist()))
        failure=bool(contacts) or any(q['old_and_new_complete_changed_tip_skin_grade_upper_m']>=-.0003 for q in grade)
        if failure:held.append(float(f))
        rows.append(dict(frame=float(f),actual_tip_changed_axes=sorted(affected),actual_changed_skin_terrain_bounds=grade,actual_old_wood_broad_axis_pair_fans=pairs,actual_candidate_possible_touched_triangle_pairs=count,actual_new_unrelated_old_wood_contacts=contacts))
    result=dict(scope='Actual exact repaired terminal tip source all old wood contact changes, complete changed old/new tip skin conservative soil bound through each altered source interval. Inherited old original unrelated contacts not called fixed, no native or continuous-between-sample claim.',species='jac',
        actual_root_tip_source_receipt_pins=TIP_PINS,actual_checked_halfdates=len(rows),actual_halfdate_range=[times[0],times[-1]],actual_minimum_changed_tip_skin_burial_m=-worst,
        actual_changed_tip_contact_broad_axis_pair_fans=sum(r['actual_old_wood_broad_axis_pair_fans']for r in rows),actual_possible_touched_triangle_pairs=sum(r['actual_candidate_possible_touched_triangle_pairs']for r in rows),held_halfdates=held,actual_changed_tip_old_wood_contact_and_soil_source_pass=not held,rows=rows)
    print(json.dumps(result,separators=(',',':')))
    if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
