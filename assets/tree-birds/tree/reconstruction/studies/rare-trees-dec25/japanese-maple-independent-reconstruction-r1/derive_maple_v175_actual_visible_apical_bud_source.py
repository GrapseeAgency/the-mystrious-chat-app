"""Real pointed terminal Acer bud on the actual visible welded source
leader front. One actor for each persistent source cap interval; exact old
host vertex IDs, no extra bare pole or moving floating decoration."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v175 import pose,inverse_smooth,smooth
from maple_source_live_closed_growth_front_v14 import lookup,visible
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
def donor():
    V=[];F=[];roles=[];s=8
    for j,(z,r)in enumerate(((0,.76),(.22,1.),(.52,.83),(.76,.43),(.89,.19))):
        for i in range(s):
            a=i*math.tau/s+.05*j;V.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(4):
        for i in range(s):
            a=j*s+i;b=j*s+(i+1)%s;F.extend(((a,b,b+s),(a,b+s,a+s)));roles.extend((0,0))
    tip=len(V);V.append((0,0,1.));bottom=len(V);V.append((0,0,-.035))
    for i in range(s):F.extend(((4*s+i,4*s+(i+1)%s,tip),(bottom,(i+1)%s,i)));roles.extend((0,0))
    # Six overlapping minute scale tongues as actual convex physical
    # mesh surfaces around the closed pointed living bud, not spikes.
    for j in range(6):
        a=j*math.tau/6+.13;ix=len(V)
        for k,(z,r,w)in enumerate(((.08,.86,.18),(.23,1.045,.34),(.47,.90,.27),(.68,.56,.08))):
            for u in (-1.,0.,1.):
                phi=a+w*u;rr=r+.025*(1-abs(u));V.append((rr*math.cos(phi),rr*math.sin(phi),z))
        for k in range(3):
            for i in range(2):
                t=ix+k*3+i;F.extend(((t,t+1,t+4),(t,t+4,t+3)));roles.extend((1,1))
    x=np.asarray(V,'f8');f=np.asarray(F,'i4');assert len(f)==len(roles) and np.min(np.linalg.norm(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]),axis=1))>1e-5
    return V,F,roles
def main(cache,schedule,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);a=D['axis_records'][0];L=lookup(D);s=np.asarray(a['source_station_fraction']);bounds=a['birth']+a['extension']*inverse_smooth(s);actors=[];fb=(schedule/'temporal-face-schedule.json').read_bytes();assert H(fb)=='2a3dee301ac336569d0892d153ce1017fce24906b5535b4d2b4a1ad5bbe027cd';fs=json.loads(fb)
    for j in range(1,len(s)):
        ids=[L[0][j,k]for k in (0,4,8,12)];ring=set(a['mesh_rings'][j]);face=[f for f in fs if f['owner']==0 and set(f['face'])==ring];assert len(face)==1,(j,face);start,end=face[0]['start'],face[0]['end'];actors.append(dict(id=j-1,actual_leader_front_ring=j,actual_old_4_opposite_source_cap_indices=ids,actual_start_year_exclusive=start,actual_end_year_inclusive=end,actual_source_normal_reference=a['source_U'][j]))
    V,F,R=donor();arr=np.asarray(V);obs=[];held=[]
    dates=sorted(set([.55,.65,.85,1.4,2.8,4.7,8.,12.,27.5]+[float(r['actual_end_year_inclusive']+d)for r in actors if .55<r['actual_end_year_inclusive']<4.7 for d in(-1e-6,1e-6)]))
    for age in dates:
        Q,_,_=pose(D,age);vis=visible(D,L,age);j=vis['front'][0];live=[r for r in actors if r['actual_start_year_exclusive']<age<=r['actual_end_year_inclusive']]
        assert len(live)==1 and live[0]['actual_leader_front_ring']==j,(age,j,live)
        rr=live[0];p=Q[rr['actual_old_4_opposite_source_cap_indices']];c=p.mean(0);x=unit(p[0]-p[2]);y=unit(p[1]-p[3]);n=unit(np.cross(x,y));sign=float(n@np.asarray(rr['actual_source_normal_reference']))
        young=1.-float(smooth((age-.85)/3.85));radius=(.86+.34*young)*min(float(np.linalg.norm(p[0]-p[2])/2),float(np.linalg.norm(p[1]-p[3])/2));ln=.0015+.0025*float(smooth((age-.55)/4.15))+.0008*young;world=c+arr[:,0,None]*x*radius+arr[:,1,None]*y*radius+arr[:,2,None]*n*ln
        row=dict(age=age,actual_active_bud_actor=rr['id'],actual_cap_ring=j,actual_native_host_cap_vertex_ids=rr['actual_old_4_opposite_source_cap_indices'],actual_cap_center=c.tolist(),actual_bud_radius_m=radius,actual_bud_length_m=ln,actual_normal_outward_dot=sign,actual_bud_tip_beyond_cap_m=float(np.max((world-c)@n)),actual_cap_plane_center_error_m=float(np.max(np.abs((p-c)@n))))
        ok=sign>.95 and radius>5e-5 and radius<.024 and row['actual_bud_tip_beyond_cap_m']>.001 and row['actual_cap_plane_center_error_m']<.0005
        row['actual_candidate_ready']=ok;obs.append(row)
        if not ok:held.append(row)
        print('actual persistent terminal source cap age',age,j,ok,flush=True)
    out.mkdir(mode=0o700);blob=J(dict(actors=actors,normalized_vertices=V,normalized_faces=F,face_material_roles=R));(out/'actual-apical-bud-donor-source.json').write_bytes(blob);q=dict(scope='Actual source terminal cap actor follows four real opposite current cap vertices, one real bud per source growth front interval; physical pointed bud and overlapping small scale donor, source positive outward frame and cap seating. No native/art claim.',actual_parent_source_geometry_sha256=H(raw),actual_exact_temporal_face_schedule_sha256=H(fb),actual_apical_bud_source_sha256=H(blob),actual_apical_bud_source_bytes=len(blob),actual_actual_cap_actor_count=len(actors),actual_donor_vertices=len(V),actual_donor_faces=len(F),actual_source_pose_rows=obs,actual_held_rows=held,actual_candidate_ready=not held)
    (out/('source-proof.json'if not held else'held-proof.json')).write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_source_pose_rows','actual_held_rows')},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','schedule','out')];q=a.parse_args();main(q.cache,q.schedule,q.out)
