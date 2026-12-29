"""Actual V305 coherent current mature fine wood and 4854 physical leaf
actors, full modeled canopy light occlusion on exact current source. Original
clock and real geometry custody. Full lifecycle/native/artist acceptance held."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/max(1e-14,np.linalg.norm(a))
def smooth(q):
    q=np.clip(q,0,1);return q*q*(3-2*q)
def main(data,original,physical,out):
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'next'))
    from maple_actual_arch_canopy_exposure_v194 import ray_box,ray_triangle
    pr=(data/'maple-coherent-mature-payload-v305-proof.json').read_bytes();assert H(pr)=='146d0bce04c20d15b0ebca5fa693a02d0ec0d0c4ebf43a697e7c7fb27f9e7421';Q=json.loads(pr)
    for k,r in Q['source_files'].items():b=(data/k).read_bytes();assert len(b)==r['bytes']and H(b)==r['sha256']
    rec=json.loads((data/'leaf-actor-records.json').read_bytes());assert len(rec)==4854
    G=(original/'source-geometry-plan.json').read_bytes();assert H(G)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(G);old=D['source_leaf_actors'];assert len(old)==1920
    b=(physical/'leaf-actor-records.json').read_bytes();assert H(b)=='8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b';leaf0=json.loads(b)
    def ar(n,typ):return np.fromfile(data/n,typ)
    def mesh(prefix):
        P=ar(prefix+'-vertices.f32','<f4').reshape(-1,3);I=ar(prefix+'-loops.i32','<i4');S=ar(prefix+'-polygon-start.i32','<i4');T=ar(prefix+'-polygon-total.i32','<i4');assert np.all(T>=3);return P,I,S,T
    p,i,s,t=mesh('leaf');w,wi,ws,wt=mesh('wood');lf=ar('leaf-face-actor.i32','<i4');roles=ar('leaf-role.u8','u1')
    def tri(v,index,start,total):
        a=v[index[start]];b=v[index[start+1]];c=v[index[start+2]];main=np.stack((a,b,c),1);extra=[main]
        for k in range(3,int(total.max()) if len(total) else 3):
            sel=total>k
            if np.any(sel):extra.append(np.stack((a[sel],v[index[start[sel]+k-1]],v[index[start[sel]+k]]),1))
        return np.concatenate(extra)if len(extra)>1 else main
    leaves=[];bounds=[];centers=[];normals=[];offset=0
    for j,r in enumerate(rec):
        n=r['faces'];assert r['id']==j and np.all(lf[offset:offset+n]==j) and np.all(roles[offset:offset+44]==0)
        A=tri(p,i,s[offset:offset+n],t[offset:offset+n]);upper_n=leaf0[r.get('actual_original_juvenile_donor_id',r['actual_original_donor_id'])]['actual_face_count']-44;sl=s[offset+44:offset+44+upper_n];tl=t[offset+44:offset+44+upper_n];assert np.all(tl==3)
        upper=tri(p,i,sl,tl).astype('f8');cross=np.cross(upper[:,1]-upper[:,0],upper[:,2]-upper[:,0]);area=np.linalg.norm(cross,axis=1);assert np.all(area>0);center=(upper.mean(1)*area[:,None]).sum(0)/sum(area);normal=unit(cross.sum(0))
        leaves.append(A);bounds.append((A.min((0,1)),A.max((0,1))));centers.append(center);normals.append(normal);offset+=n
    assert offset==len(s)
    wo_v=ar('wood-owner.i32','<i4');wo=wo_v[wi[ws]];assert len(wo)==len(ws);keys=sorted(set(int(x)for x in wo));wood=[tri(w,wi,ws[wo==x],wt[wo==x])for x in keys];wb=[(x.min((0,1)),x.max((0,1)))for x in wood]
    lo=np.asarray([x[0]for x in bounds]);hi=np.asarray([x[1]for x in bounds]);wl=np.asarray([x[0]for x in wb]);wh=np.asarray([x[1]for x in wb])
    solar=[unit([math.cos(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(e))])for a,e in ((13,25),(61,42),(107,61),(151,77),(197,61),(243,42),(289,25))];weights=np.asarray([.65,.9,1.,1.1,1.,.9,.65]);weights/=weights.sum()
    counts=dict(open=0,wood=0,leaf=0);narrow=0;rows=[];exposure=[];actual_actors=[];prior_b=(Path(__file__).parent/'v296-proof/maple-actual-deeper-crown-exposure-v296-source.json').read_bytes();assert H(prior_b)=='4146ac5bae101393fd77572eb111bed5021243f5dcf99b84b85cd6d7567579f9';prior=json.loads(prior_b);assert len(prior)==4800;changed=0;unchanged=0
    out.mkdir(exist_ok=False);partial=out/'actual-ray-actor-checkpoint.jsonl'
    for j,(center,normal) in enumerate(zip(centers,normals)):
        direct=0.;rays=[]
        for k,(direction,wgt) in enumerate(zip(solar,weights)):
            start=center+direction*.00020;near=math.inf;kind='open';owner=None
            if j<4800:
                oldr=prior[j];oldray=oldr['rays'][k];assert oldr['id']==j and oldr['original_geometry_sha256']==rec[j]['source_vertex_sha256'] and np.array_equal(center,np.asarray(oldr['center'])) and np.array_equal(normal,np.asarray(oldr['normal']))
                near=oldray['distance_m']if oldray['distance_m']is not None else math.inf;kind=oldray['first_physical_surface'];owner=oldray['owner'];u0,e0=ray_box(start,direction,lo[4800:],hi[4800:]);ids=np.flatnonzero(u0)+4800;e=np.r_[np.full(4800,math.inf),e0];ids2=[];e2=np.empty(0)
            else:
                u,e=ray_box(start,direction,lo,hi);u[j]=False;ids=np.flatnonzero(u);u2,e2=ray_box(start,direction,wl,wh);ids2=np.flatnonzero(u2)
            for a in ids[np.argsort(e[ids])]:
                if e[a]>near:break
                T=leaves[a];narrow+=len(T);d=ray_triangle(start,direction,T)
                if j<4800 and math.isfinite(d):assert d!=near,'exact old/new ray hit tie requires explicit full tie resolution'
                if d<near:near=d;kind='leaf';owner=int(a)
            for a in (ids2[np.argsort(e2[ids2])]if len(ids2)else []):
                if e2[a]>near:break
                T=wood[a];narrow+=len(T);d=ray_triangle(start,direction,T)
                if d<near:near=d;kind='wood';owner=keys[a]
            if narrow>120_000_000:raise RuntimeError('V306 physical actual crown exposure bound held; no partial source acceptance')
            if j<4800:
                if (kind,owner,near)!=(oldray['first_physical_surface'],oldray['owner'],oldray['distance_m']if oldray['distance_m']is not None else math.inf):changed+=1
                else:unchanged+=1
            counts[kind]+=1
            if kind=='open':direct+=float(wgt*abs(normal@direction))
            rays.append(dict(direction=k,first_physical_surface=kind,owner=owner,distance_m=near if math.isfinite(near)else None))
        e=float(np.clip(direct/.85,0,1));f=[.96+.08*(1-e),.72+.28*e,.98-.10*e,.98+.06*(1-e)];r=rec[j];oid=r['actual_original_donor_id'];oldq=old[oid]
        if j<1920:assert j==oid and r['source_birth_age']==oldq['source_birth_age'] and r['source_day_offset']==oldq['day_offset']
        # The two true new opposite actors keep station age and their own day
        # offsets. No fake synchronized change. Original exact fall phase
        # retained, new nodes use corresponding physical donor phase only.
        phase_donor=r.get('actual_original_juvenile_donor_id',oid);phase=295.+5.*math.sin(phase_donor*.713);row=dict(id=j,host_vertex=r['actual_host_vertex'],source_birth_age=r['source_birth_age'],local_day_offset=r['source_day_offset'],fall_start_local_day=phase,actual_original_donor_id=oid,actual_original_juvenile_donor_id=r.get('actual_original_juvenile_donor_id'),center=center.tolist(),normal=normal.tolist(),rays=rays,model_exposure=e,source_material_factors=f,original_geometry_sha256=r['source_vertex_sha256'])
        rows.append(row);exposure.append(e)
        with partial.open('ab')as f:f.write(raw(row));f.flush()
        if j%300==0:print('actual actor',j,'physical narrow',narrow,counts,flush=True)
    assert sum(counts.values())==4854*7
    # One mature calendar field across all actual actors. Attached and released
    # are distinct records; falling/ground geometric paths remain held.
    offsets=np.array([r['local_day_offset']for r in rows]);birth=np.array([r['source_birth_age']for r in rows]);phase=np.array([r['fall_start_local_day']for r in rows]);factors=np.array([r['source_material_factors']for r in rows]);ages=(.85,2.8,8.,17.,27.5);days=(5,75,85,95,110,160,242,250,265,280,290,295,300,305,315,340,355,365);payload=[];summary=[]
    for age in ages:
        y=smooth((age-birth)/.24)
        for day in days:
            local=day+offsets;opening=y*smooth((local-78)/36);autumn=smooth((local-242)/44);release=smooth((local-phase)/4.5);life=(1-smooth((local-343)/17))*y;active=(opening>.002)&(life>.01);attached=active&(release==0);detached=active&(release>0);chlor=factors[:,0]*(1-.92*autumn);carot=factors[:,2]*(.21+.69*autumn);anth=factors[:,1]*autumn
            # Source geometry stays locked; these support actual attached stage
            # and colour, not a published collision-free growth or fall pose.
            F=np.c_[opening,autumn,release,life,chlor,carot,anth,factors[:,3],attached,detached].astype('<f4');payload.append(F)
            summary.append(dict(age=age,day=day,active=int(active.sum()),attached=int(attached.sum()),detached_geometry_pending=int(detached.sum()),partial_open=int(np.sum(attached&(opening<1))),source_mean_autumn=float(autumn.mean())))
    data0=raw(rows);assert raw([json.loads(x)for x in partial.read_bytes().splitlines()])==data0;d=out/'maple-actual-deeper-crown-exposure-v306-source.json';d.write_bytes(data0)
    payload=np.stack(payload).astype('<f4');b=payload.tobytes();(out/'maple-actual-local-phenology-v306.f32').write_bytes(b);q=dict(scope='Actual V305 mature physical canopy ray source over all 4854 retained source actors, original clock formula and new station dates; local calendar gates only, no new geometry/native/optical/departure flight claim.',actual_v305_payload_sha256=H(pr),actual_wood_ray_grouping_by_literal_first_vertex_owner_not_anatomical_face_owner=True,original_1920_source_clocks_preserved=True,actual_source_actor_count=4854,actual_same_geometry_hashes_preserved=True,actual_rays=sum(counts.values()),actual_old_V296_source_sha256=H(prior_b),actual_old_4800_geometry_exact=True,actual_old_measured_rays_changed_by_new_leaves=changed,actual_old_measured_rays_unchanged=unchanged,actual_new_measured_ray_count=54*7,physical_first_surface_counts=counts,actual_ray_triangle_candidates=narrow,actual_exposure_quantiles=np.quantile(exposure,[0,.1,.25,.5,.75,.9,1]).tolist(),actual_source_sha256=H(data0),actual_source_bytes=len(data0),actual_calendar_shape=list(payload.shape),actual_calendar_fields=['opening','autumn','release','life','chlor','carot','anth','roughness','attached','detached_geometry_pending'],actual_calendar_sha256=H(b),actual_calendar_rows=summary,prior_V199_actual_wood_ngon_schema_hold_preserved=True,prior_V189_full_crown_hold_preserved=True,prior_V1961_217_pairs_held=True)
    (out/'maple-actual-deeper-crown-exposure-v306-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_calendar_rows'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('data','original','physical','out')];a=p.parse_args();main(a.data,a.original,a.physical,a.out)
