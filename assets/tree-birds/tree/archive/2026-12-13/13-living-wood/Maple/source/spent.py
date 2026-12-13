"""Measure the timing of the low, spent whips using the saved edit."""
from pathlib import Path
import math,bpy,hashlib,json,sys,numpy as np
s=bpy.context.scene;D=bpy.data;C=D.collections
W={o['source_organ_id']:o for o in C['Source woody axes'].objects}
g=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
retired=json.loads(D.texts['Summer wood · short-lived spurs'].as_string())
story=json.loads(D.texts['Maple · extension ledger.json'].as_string())
sprouts=json.loads(D.texts['Summer wood · shoot ledger'].as_string())
busy={str(row[1]) for row in story['axes']}|{row[1]for row in sprouts['tips']}
gone=set()
for k,info in retired.items():
    members=set(info['axes']);assert not members.intersection(busy|gone)
    gone.update(members)
    assert info['latest_possible_leaf']<info['start']<info['ground']<info['expire']
assert {k for k,o in W.items()if o['source_parent_id']in gone}<=gone
def evaluate(t):
    s.frame_set(math.floor(t),subframe=t%1)
def bounds(keys):
    seq=[]
    for k in keys:
        o=W[k];assert not o.hide_render
        p=o.evaluated_get(g).data.vertices;q=np.empty(len(p)*3,dtype='f');p.foreach_get('co',q)
        seq.extend(q[2::3]+o.location.z)
    return [float(np.min(seq)),float(np.max(seq))]
metrics={}
for k,info in retired.items():
    a,b,c=[info[x]for x in ('start','ground','expire')];branches=info['axes']
    evaluate(a-.15);before=bounds(branches)
    evaluate((a+b)*.5);falling=bounds(branches)
    evaluate(b+.5);after=bounds(branches)
    evaluate(c+1.)
    assert all(W[j].hide_render and W[j].hide_viewport for j in branches)
    assert after[1]<.056 and before[1]>falling[1]>after[1]
    metrics[k]=dict(**info,pre_drop_z_m=before,half_drop_z_m=falling,litter_z_m=after)
    print('DROP',k,len(branches),[round(n[1],5) for n in [before,falling,after]],flush=True)
assert len(gone)==s['spent_axes']
(out/'spent.json').write_text(json.dumps(dict(groups=len(metrics),axes=len(gone),frames=metrics,
    master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),method='Per group, measure highest and lowest evaluated vertices before, halfway through and just after release. Test expiration and lack of dependent later wood. This checks a ground-height band, not a collision simulation.'),indent=2))



