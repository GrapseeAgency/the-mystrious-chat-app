"""Choose conservative local heel moves from the archived, native seat probe.
A plane estimate is used only to choose a candidate; native triangle readback
tests actual output. Buds and cap references are not inferred as new growth."""
from pathlib import Path
import json,sys,numpy as np
raw=json.loads(Path(sys.argv[1]).read_text())
candidates={}
skipped={}
for name,p in raw.items():
    times=p['seen'];n,L,rows,r0,r1,caps=p['pattern']
    if len(times)<3:
        skipped[name]='short source visibility'
        continue
    dist=np.array([q['out_m'] for q in times])
    nloc=np.array([q.get('normal_in_local',[0.,0.,0.])for q in times],dtype='d')
    directions=np.array([q['path_vec_in_local'] for q in times],dtype='d')
    l=np.linalg.norm(directions,axis=1)
    directions/=np.maximum(l[:,None],1e-14)
    d=-nloc[nloc.shape[0]//2]
    axis=np.median(directions,axis=0)
    if np.linalg.norm(axis)>1e-9:axis/=np.linalg.norm(axis)
    else:axis=d
    if np.linalg.norm(nloc)<.01:
        nloc=-directions
    stem=np.median([q['wood_radius']for q in times])
    ratio=max(.16,min(1.,1.10*stem/r0))
    target=min(.56*r0*ratio,.42*stem)
    # Axils are short. Only a gentle amount of heel correction is allowed
    # so the separate held bud remains on exactly its own inherited clock.
    cap=min(.0044 if name.startswith('Whip ') else .00225,.97*r0+.001)
    values=[]
    for v in (axis,d,(d+axis)*.5):
        k=np.linalg.norm(v)
        if k<1e-7:continue
        v=v/k
        for gain in np.linspace(0,cap,23):
            u=v*gain
            out=dist+nloc@u
            overs=float(np.maximum(out+target,0).max())
            values.append((overs+.15*float(np.linalg.norm(u)),overs,float(np.linalg.norm(u)),u,out))
    if not values:
        skipped[name]='unresolved direction';continue
    _,miss,travel,move,out=min(values,key=lambda a:(a[0],a[2],tuple(a[3])))
    if miss>max(.0014,stem*.32) or max(out)>.0011:
        skipped[name]={'why':'conservative fit failed','prior_max_out_mm':float(dist.max()*1e3),'model_max_out_mm':float(out.max()*1e3)}
        continue
    candidates[name]={'original_support':p['support'],'pattern':p['pattern'],'push_local_metres':move.tolist(),
        'times':[(q['f'],q['out_m'],j)for q,j in zip(times,out)],'peak_estimated_out_mm':float(out.max()*1e3),'travel_mm':travel*1e3,
        'original_wood_radius_mm':float(stem*1e3),'heel_radius_ratio':float(ratio),'witness':int(times[len(times)//2]['f'])}
hero='Whip · arm2.side2.shoot1'
print('WHIPS',sum(k.startswith('Whip ')for k in candidates),'AXILS',sum(k.startswith('Axil ')for k in candidates), 'SKIPPED',len(skipped),'HERO',candidates.get(hero,skipped.get(hero)))
assert hero in candidates
out={'old_master_sha256':'41ad44ccc679e07ebb8103f3991e6566eac8794df982b0c8b61804b1c7fe5776','selection':candidates,'excluded':skipped,
     'scope':'The witness data use the actual saved Nodo. A local plane only fits a bounded heel nudge. The separate native evaluator inspects resulting mesh and joins. No replacement vine.'}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
