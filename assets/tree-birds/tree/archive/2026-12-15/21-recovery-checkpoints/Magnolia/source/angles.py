"""Narrow-phase crossing census on original and continuing scene readbacks.
No fit is performed here. Use the same pair engine to test reopened forms at
both fitted and out-of-fit dates, including the secondary terminal cohort."""
from pathlib import Path
from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree
import sys,json,numpy as np,ctypes as ct,time
ROOT=Path(sys.argv[1]);TARGET=Path(sys.argv[2])
t0=time.time()
def audit(q,sites):
    v=np.ascontiguousarray(q['skin'],np.float64)
    tri=np.ascontiguousarray(q['tri'],np.int32)
    lib=ct.CDLL(str((ROOT/'pairs.so').resolve()))
    lib.prepare.argtypes=[ct.c_int]*3+[ct.c_void_p]*2
    lib.prepare.restype=None
    lib.prepare(*v.shape[:2],len(tri),v.ctypes.data,tri.ctypes.data)
    lib.evaluate.argtypes=[ct.c_int]*2+[ct.c_void_p]*5
    lib.evaluate.restype=None
    visible=np.flatnonzero(q['silkStation']>.5)
    e=q['silkEuler'][visible].astype('d')
    donor=q['silkForm'][visible].astype(np.int32)
    root=q['base'][visible].astype('d')
    diam=q['silkSize'][visible].astype('d')
    def matrices(a,s):return R.from_euler('xyz',a).as_matrix()*s[:,None,:]
    pose=matrices(e,diam)
    cloud=cKDTree(root)
    def hits(index,options):
        shape=np.ascontiguousarray(options,np.float64)
        output=np.empty((len(options),len(index)-1),np.int8)
        neighbors=[np.ascontiguousarray(f[index])for f in (donor,root,pose)]
        lib.evaluate(len(index),len(options),*[h.ctypes.data for h in [*neighbors,shape,output]])
        return output
    
    def length(a):return np.linalg.norm(a,axis=-1)
    mid=(np.min(v,axis=1)+np.max(v,axis=1))*.5
    rr=np.max(length(v-mid[:,None,:]),axis=1)
    radius=np.max(diam,axis=1)*rr[donor]
    origin=root+(pose@mid[donor,:,None]).reshape(-1,3)
    reach=np.max(diam,axis=1)*np.max(length(v),axis=1)[donor]
    def linked(i,explore=False):
        # Every donor fits in its own sphere. Enlarge the spinning
        # leaf's sphere about its root (not about its old centre) to
        # admit *all* possible rotated poses to the narrow phase.
        nb=np.asarray(cloud.query_ball_point(root[i],reach[i]+reach.max()))
        nb=nb[nb!=i]
        if explore:nb=nb[length(origin[nb]-root[i]) <= radius[nb]+reach[i]+.0005]
        else:nb=nb[length(origin[nb]-origin[i]) <= radius[nb]+radius[i]+.0005]
        return np.r_[i,nb]
    
    assert len(visible)>0
    indices=np.flatnonzero(np.isin(visible,sites))
    active=indices[q['silkFalling'][visible[indices]] < 1.e-4]
    first=int(q['firstCount'])
    assert np.all(visible[active]<first) and len(set(sites))==len(sites)
    pairs=set();seen=set();tested=set();transmitted=0
    for i in active:
        ix=linked(i)
        nearby=ix[1:][q['silkFalling'][visible[ix[1:]]]<1.e-4]
        if len(nearby)==0:continue
        for j in visible[nearby]:
            pair=tuple(sorted([int(visible[i]),int(j)]))
            tested.add(pair)
        hit=nearby[hits(np.r_[i,nearby],pose[i:i+1])[0]>0]
        for j in visible[hit]:
            pair=tuple(sorted([int(visible[i]),int(j)]))
            pairs.add(pair)
    return pairs,visible[active],len(tested),sum(p[1]>=first for p in pairs)
angles=json.loads((TARGET/'pitch.json').read_text())
plan=angles['applied_radians_xyz'];expected=json.loads((TARGET/'continuity.json').read_text())
subjects=sorted(set(angles['visible_sites'])|set(map(int,plan)))
assert not (set(map(int,plan))-set(angles['visible_sites'])-set(angles['first_pairs']))
def sample(arr,fr,edition):
    A=arr
    assert A['frame']==fr and str(A['sha256'])==expected[edition+'_SHA256']
    assert int(A['firstCount'])==23643
    return audit(A,subjects)
hero=angles['hero'];rows=[]
for fr in map(int,sys.argv[3:] or [9685,9693,9711,9721,9738,9754,9795,9810,9826,9829,9830,9833,9842,9850]):
    old=np.load(ROOT/'reference'/('frame-%s.npz'%fr))
    new=np.load(ROOT/'after'/('frame-%s.npz'%fr))
    for k in ('base','matrix','silkStation','silkFalling','silkForm','silkSize','axis','tri','skin'):
        assert np.max(np.abs(old[k]-new[k]))<1e-6,(fr,k)
    turning=new['silkEuler']-old['silkEuler']
    shifted=np.flatnonzero(np.max(np.abs(turning),axis=1)>2.e-6)
    assert np.all(np.isin(shifted,list(map(int,plan))))
    assert np.allclose(turning[hero],0,atol=1.e-6)
    assert np.max(np.abs(turning[new['silkFalling']>.99999]),initial=0)<1.e-5
    if fr==9721:
        assert new['matricesChecked']>=60
        a=np.asarray([turning[int(k)]for k in plan])
        b=np.asarray(list(plan.values()))
        assert np.max(np.abs(a-b))<1.e-5
    before,I,na,ta=sample(old,fr,'input');after,J,nb,tb=sample(new,fr,'output')
    assert np.array_equal(I,J)
    p0=sorted(v for v in before if hero in v);p1=sorted(v for v in after if hero in v)
    if fr in angles['fitted_frames']:
        assert len(p1)==0 and len(after)<=len(before)
        assert not after-before
    rows.append(dict(frame=fr,fitted=fr in angles["fitted_frames"],sites=int(len(I)),before=len(before),after=len(after),
        clear=len(before-after),added=len(after-before),station_before=p0,station_after=p1,
        old_pairs_checked=na,new_pairs_checked=nb,old_terminal_pairs=ta,new_terminal_pairs=tb,
        changed_carrier_rotations=len(shifted),active_station=bool(hero in I),
        readback_matrices=int(new['matricesChecked'])if 'matricesChecked'in new else 0))
    print('ORIENTATION',rows[-1],round(time.time()-t0,4),flush=True)
    old.close();new.close()
def subset(rows):return {k:sum(r[k] for r in rows)for k in ['sites','before','after','clear','added','old_terminal_pairs','new_terminal_pairs']}
report=dict(fit=subset([r for r in rows if r['fitted']]),additional=subset([r for r in rows if not r['fitted']]),input=expected['input_SHA256'],output=expected['output_SHA256'],scope='Scene 01, attached lamina triangles against attached lamina triangles. Subjects are the selected donor-11 stations and the turned neighbours, versus all live members of the two adult carriers at each date. A pair is counted once per date. AABB broad phase, segment-triangle intersections in double precision. Excludes detached blades, exact coplanar coincidence, margins between surfaces, stalks, branches, hair and other organs. Seven fitting dates and seven additional dates flagged separately. This is not a per-frame physics simulation.',
  first_label='Leaf • living calendar, zero-based station',second_label='Field / Soft terminal leaves, offset by 23643',
  subject_count=len(subjects),study_station=hero,stations_in_pitch=len(plan),observations=rows,
  totals={k:sum(r[k] for r in rows)for k in ['sites','before','after','clear','added','old_terminal_pairs','new_terminal_pairs']})
(TARGET/'crown-check.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('CROWN PASS',report['totals'])
