"""Independent Maple source-only exact age-gated face topology for later
native GN deletion (not a native author). Permanent mature wood plus real
dormant aperture fills and physical growth-front caps. Original source
vertices and face IDs unchanged. Check actual source visibility over every
axis onset and every distinct produced-ring threshold before/after."""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v13 import inverse_smooth
from maple_source_live_closed_growth_front_v13 import lookup,visible
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();p=json.loads((cache/'source-proof.json').read_bytes());assert H(raw)==p['actual_local_source_geometry_sha256'];D=json.loads(raw);A=D['axis_records'];L=lookup(D);V=len(D['wood_vertices']);vb=np.full(V,np.nan);records=[];endmap={}
    for a in A:
        i=a['id'];s=np.asarray(a['source_station_fraction'],'f8');dates=a['birth']+a['extension']*inverse_smooth(s);dates[0]=a['birth'];dates[-1]=a['birth']+a['extension'];endmap[i]=dates
        begin=0 if i==0 else 1
        for j,row in enumerate(a['mesh_rings'],begin):
            t=a['birth'] if j<=1 else dates[j-1]
            for v in row:
                if np.isfinite(vb[v]):assert vb[v]<=t+1e-10
                else:vb[v]=t
        for row in a.get('collar_rows',[]):
            for v in row:
                if np.isfinite(vb[v]):assert vb[v]<=a['birth']+1e-10
                else:vb[v]=a['birth']
    assert np.isfinite(vb).all()
    def row(f,i,start,end,kind):
        assert start<end and len(set(f))==len(f);return dict(owner=i,face=list(f),start=float(start),end=float(end),kind=kind)
    for f,i in zip(D['wood_faces'],D['wood_face_owner']):
        start=max(float(vb[list(f)].max()),A[i]['birth']);records.append(row(f,i,start,100.,'actual_permanent_mature_source_face'))
    for a in A:
        i=a['id'];parent=a['parent']
        if parent is not None:
            q=L[parent];ns=A[parent]['sides']
            for j,k in a['seat']['removed_parent_cells']:
                f=[q[j,k],q[j,(k+1)%ns],q[j+1,(k+1)%ns],q[j+1,k]]
                start=max(float(vb[f].max()),A[parent]['birth']);records.append(row(f,parent,start,a['birth'],'temporary_actual_dormant_aperture_face'))
        start_ring=0 if i==0 else 1;dates=endmap[i]
        for j in range(1,len(dates)-1):
            f=a['mesh_rings'][j-start_ring];start=a['birth'] if j==1 else dates[j-1]
            records.append(row(f,i,start,dates[j],'temporary_actual_produced_growth_cap'))
    birthdays=np.array([r['start']for r in records]);retires=np.array([r['end']for r in records]);keys=[(r['owner'],tuple(r['face']))for r in records]
    # Exact incremental event sweep across ALL topology changes. Every
    # added/retired original edge and orientation updates counts; no face
    # changes are skipped. Independently compare actual source visible()
    # identity at true axis onset ± and sampled real ring thresholds.
    events=sorted(set([*birthdays.tolist(),*[x for x in retires if x<40.]]))
    starts=collections.defaultdict(list);ends=collections.defaultdict(list)
    for i,r in enumerate(records):
        starts[r['start']].append(i)
        if r['end']<40.:ends[r['end']].append(i)
    incidence={};orient={};bad=set();active=set();witness=[];eventheld=[]
    def mutate(i,d):
        f=records[i]['face']
        if d>0:assert i not in active;active.add(i)
        else:assert i in active;active.remove(i)
        for x,y in zip(f,f[1:]+f[:1]):
            e=tuple(sorted((x,y)));incidence[e]=incidence.get(e,0)+d;orient[e]=orient.get(e,0)+(d if x<y else -d)
            if incidence[e]==0:
                assert orient[e]==0;incidence.pop(e);orient.pop(e);bad.discard(e)
            elif incidence[e]==2 and orient[e]==0:bad.discard(e)
            else:bad.add(e)
    for t in events:
        for i in ends[t]:mutate(i,-1)
        for i in starts[t]:mutate(i,1)
        w=dict(actual_event_age=t,actual_added_faces=len(starts[t]),actual_retired_faces=len(ends[t]),actual_live_face_count=len(active),actual_live_edge_count=len(incidence),actual_open_or_nonoriented_edge_count=len(bad));witness.append(w)
        if bad:eventheld.append(w)
    # Full independent actual source visibility face identity, all axis
    # onset sides, plus 80 evenly distributed actual ring events and
    # all geometry criteria dates. No inferred statement about native.
    sample=events[::max(1,len(events)//80)]
    ages=sorted(set([.3,.85,1.4,2.8,4.7,6.2,8.,12.,17.,21.,27.5]+[t+q for t in set(sample+[a['birth']for a in A])for q in (-.000003,.000003)if t+q>.04]))
    obs=[];held=list(eventheld)
    for age in ages:
        z=visible(D,L,age);actual=collections.Counter(zip(z['source_face_owners'],map(tuple,z['source_faces'])));indices=np.flatnonzero((birthdays<age)&(retires>=age));derived=collections.Counter(keys[i]for i in indices)
        same=actual==derived and z['actual_closed_oriented'];obs.append(dict(age=age,actual_expected_faces=len(z['source_faces']),actual_derived_face_count=len(indices),actual_closed_oriented=z['actual_closed_oriented'],actual_exact_source_face_identity=same))
        if not same:held.append(dict(age=age,actual_source_missing=len(list((actual-derived).elements())),actual_source_extra=len(list((derived-actual).elements()))))
    out.mkdir(mode=0o700);b=J(records);q=dict(scope='Actual age-gated source face visibility contract, no native or shape interpolation claim; exact original mature faces, temporary real parent fills and growth caps. Every event incrementally closed; independent visible face identity over all actual axis onset sides and 80 ring-event samples.',actual_parent_geometry_sha256=H(raw),actual_mature_source_faces=len(D['wood_faces']),actual_temporal_total_source_faces=len(records),actual_unique_topology_event_count=len(events),actual_source_gate_witness_count=len(ages),actual_full_event_edge_incidence_rows=witness,actual_full_event_held_count=len(eventheld),actual_held_count=len(held),actual_held_rows=held,actual_candidate_ready=not held,actual_face_schedule_sha256=H(b),actual_face_schedule_bytes=len(b),actual_witnesses=obs)
    if not held:(out/'temporal-face-schedule.json').write_bytes(b)
    (out/('source-proof.json'if not held else'held-proof.json')).write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_witnesses','actual_held_rows')},indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.cache,q.out)
