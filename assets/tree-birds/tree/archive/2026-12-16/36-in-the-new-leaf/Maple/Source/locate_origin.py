"""Point the review-only camera at the actual, unchanged near-age leaf leaves."""
import sys,json,numpy as np
from pathlib import Path
d=json.loads(Path(sys.argv[1]).read_text())
res={}
for f,older in ((116,False),(132,False),(154,True)):
    q=[]
    for row in d['rows']:
        b=int(next(k[0] for r in row['curves']if r['path']=='hide_render' for k in r['keys']if k[1]==0.))
        p=row.get('frames',{}).get(str(f))
        if not p:continue
        age=f-b
        size=float(np.linalg.norm(p['size']))
        if 5<=age<=23 and size>.007:q.append((abs(age-11),-size,row['name'],p,b))
    if not q:
        q=[(0,-float(np.linalg.norm(v['size'])),r['name'],v,0)for r in d['rows']if (v:=r.get('frames',{}).get(str(f)))]
    _,_,k,p,b=sorted(q)[:1][0]
    n=np.array(p['norm']);n=n if n[2]>0 else -n
    facing=n*.64+np.array([.17,-.48,.53]);facing/=np.linalg.norm(facing)
    span=max(.10,min(.20,float(np.linalg.norm(p['size']))*2.16))
    res[str(f)]=dict(centre=p['look'],direction=facing.tolist(),span=span,sample=k,own_birth=b,kind='Actual deformed leaf on the original fresh fork. Not an extra model object.')
res['_meta']='Camera calculations use the exact parent in native Blender, not a separate geometry asset.'
Path(sys.argv[2]).write_text(json.dumps(res,ensure_ascii=False,indent=2))
