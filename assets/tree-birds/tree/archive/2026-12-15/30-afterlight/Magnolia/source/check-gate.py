"""Probe old vs held instancer index masks inside the reopened editable.
No save; the two inspection copies exist only during this native process."""
import bpy,sys,json,hashlib,runpy
from pathlib import Path
import itertools
Z=runpy.run_path(str(Path(__file__).with_name('annual-litter.py')))
a=sys.argv[sys.argv.index('--')+1:]
D=Path(a[0]);C=Path(a[1]);sid=a[2]
D.mkdir(parents=True,exist_ok=True)
report=Path(bpy.data.filepath).parent/'afterlight-authoring.json'
saved=json.loads(report.read_text())
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert sha==saved['master_SHA256']
S=next(x for x in bpy.data.scenes if x.name.startswith(sid));bpy.context.window.scene=S
series=list(itertools.chain.from_iterable(json.loads(p.read_text())['stations']for p in sorted(C.glob('annual-'+sid+'-*.json'))))
grouped=saved['scenes'][S.name]['annual_rest']['switched_carriers']
objs=[(S.objects[k],Z['group'](S.objects[k]))for k in grouped]
old={o.name:bpy.data.node_groups[m.node_group['Afterlight original group']]for o,m in objs}
A=Z['traces'](S,objs,old)
B=Z['traces'](S,objs)
# Capture handoff in both directions: right before and right after. Probe
# may be repeated by specifying additional ages. Always try cover the
# small nursery, a grown specimen and a consecutive mature year.
anchors=[int(q)for q in a[3:]]or[2,7,15,24,25]
cases=[]
for y in anchors:
    opts=sorted(set(d['sampled_on']for d in series if d['year']==y))
    for f in sorted(set([g+i for g in opts for i in (0,1)])):
        Aa=Z['state'](S,A,f,False);Bb=Z['state'](S,B,f,False)
        count=0;prior=0;check=0
        for k in grouped:
            avail=set(Aa[k][1]);new=set(Bb[k][1])
            selected={d['original_index'] for d in series if d['year']==y and d['sampled_on']+1<=f and d['original_carrier']==k}
            assert avail-selected==new, (sid,f,k,len(avail),len(new),len((avail-selected)^new))
            count+=len(avail-new);check+=len(selected);prior+=len(avail)
        cases.append(dict(frame=f,year=y,exact_unselected=True,removed_existing_carrier_instances=count,targeted_eligible_earlier=check,originally_available=prior))
        print(sid,y,f,prior,check,count,flush=True)
assert cases and sum(x['removed_existing_carrier_instances']for x in cases)>0
(D/('same-station-'+sid+'.json')).write_text(json.dumps(dict(master_SHA256=sha,records=cases),indent=2,ensure_ascii=False)+'\n')
