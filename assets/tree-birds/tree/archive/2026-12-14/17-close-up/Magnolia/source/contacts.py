"""Compare original and revised Blender-evaluated leaf/wood contacts.
Coordinates are taken from separate headless opens. A leaf means the blade
surface, not the petiole that is intended to meet the shoot.
"""
import json,math,sys,hashlib
import numpy as np
from pathlib import Path
cache=np.load(Path(sys.argv[1])/'input.npz',allow_pickle=False)
D=Path(__file__).resolve().parents[1]
src=json.loads((D/'input-blades.json').read_text())
dst=json.loads((D/'output-blades.json').read_text())
lineage=json.loads((D/'continuity.json').read_text())
assert src['sha256']==lineage['input_SHA256'] and dst['sha256']==lineage['output_SHA256']
assert src['stations']==dst['stations']
def polar(M):
    U,sc,V=np.linalg.svd(M)
    Q=U@V
    assert np.isfinite(Q).all() and abs(np.linalg.det(Q))>.999
    return Q,sc
report={'measurement':'Layers are split by the input transform first-axis length (the same 0.10 threshold as angles.py), not the biological age of the leaf. Every sampled blade is included in totals. Turn is the difference between the nearest orthogonal bases of the two instance transforms. Ordinal includes other geometry streams, not a permanent nursery socket ID.',
    'input':src['sha256'],'output':dst['sha256'],'records':{},
    'scope':'Native midseason nursery lamina surface (material 0) vs the evaluated stem and temporary lateral shoots. Does not measure clearance from other leaves, permanent branches, veins, flowers, stems of fallen leaves or foliage from other instancers. Counts are positive BVH triangle-pair overlaps, not physical collision margins.'}
for role in ('01','04'):
    A=src['poses'][role];B=dst['poses'][role]
    assert len(A)==len(B)>0
    seen=0;prev=0;post=0;error=0;dates=[];raw=[0,0]
    layers={tag:dict(samples=0,before=0,after=0)for tag in ('below_0.10','at_least_0.10')}
    turns=[];scale_delta=0.
    def group(k):
        # Joining the three native instance streams in a different order can
        # change dupli ordinals. Match the same donor and nearest pivot instead.
        return sorted(k['leaves'],key=lambda p:(p['source'],*p['position']))
    for a,b in zip(A,B):
        assert a['frame']==b['frame']
        x,y=group(a),group(b)
        assert len(x)==len(y)
        pairs=[]
        for u in x:
            seen+=1
            v=min((z for z in y if z['source']==u['source']),key=lambda z:math.dist(u['position'],z['position']))
            y.remove(v)
            delta=math.dist(u['position'],v['position'])*1000;error=max(error,delta)
            old=u['trunk']+u['shoot'];new=v['trunk']+v['shoot']
            raw[0]+=old;raw[1]+=new
            prev+=old>0;post+=new>0
            prior=cache[role+'_'+str(a['frame'])+'_'+str(u['station'])+'_world']
            updated=np.array(v['transform'])
            assert np.linalg.norm(prior[:3,3]-u['position'])<1e-7
            assert np.linalg.norm(updated[:3,3]-v['position'])<1e-7
            P,n=polar(prior[:3,:3]);Q,m=polar(updated[:3,:3])
            scale_delta=max(scale_delta,float(max(abs(n-m))))
            polarity=P.T@Q
            assert np.linalg.det(polarity)>.999
            turn=math.degrees(math.acos(float(np.clip((np.trace(polarity)-1)*.5,-1,1))))
            turns.append(turn)
            scale=float(np.linalg.norm(prior[:3,0]))
            measure=layers['below_0.10' if scale<.10 else 'at_least_0.10']
            measure['samples']+=1;measure['before']+=old>0;measure['after']+=new>0
            if old or new or turn>.001:
                pairs.append(dict(input_ordinal=u['instance_id'],output_ordinal=v['instance_id'],source=u['source'],before=old,after=new,first_axis_length=scale,turn_degrees=turn,input_transform=prior.tolist(),output_transform=updated.tolist()))
        dates.append(dict(frame=a['frame'],samples=len(x),intersections_or_turned=pairs))
    assert seen>0 and error<.002
    report['records'][role]=dict(dated_instances=seen,before=prev,after=post,input_scale_split=layers,max_singular_value_difference=scale_delta,observed_turns_over_0_001_deg=sum(t>.001 for t in turns),max_turn_degrees=max(turns),overlapping_face_pairs=raw,max_pivot_displacement_mm=error,dates=dates)
    print(role,seen,prev,post,raw,error)
(D/'leaf-contact.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')

