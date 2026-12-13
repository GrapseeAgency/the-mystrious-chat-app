"""Extract a compact keyed notebook from the certified continuation records.
The actual stems and leaf prototypes are read from the existing .blend.
This file is unnecessary for play, render, or authoring with the supplied ledger.
Usage: python3 records.py [pose-1800.json] [framework-birth-days.json] [output.json]"""
from pathlib import Path
import json,sys,hashlib,collections
pose,framework,out=map(Path,sys.argv[1:])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(pose)=='a9f05a7bcb24dff799af4225261fa998e4dcca70600d99048189483dc8d3d2e7'
source=json.loads(pose.read_bytes());first=json.loads(framework.read_bytes())['first']
wood={o['id']:o for o in source['wood'] if o['lengthM']>1e-9}
registered={o['id']:o['formedDay']for o in source['buds'] if o['woodRegistered'] and o['id']in wood}
nodes=collections.defaultdict(list)
for n in source['nodes']:
    if n['parentId']not in wood:continue
    p=wood[n['parentId']]
    if n['along']<.2 or n['kind']=='framework-intermediate':continue
    norm=n['sides'][0]['basis']['radial']
    nodes[n['parentId']].append([n['id'],round(n['along'],8),*[round(v,6) for v in [norm[0],-norm[2],norm[1]]]])
rows=[]
for k,w in wood.items():
    birth=w.get('authoredBirth',first.get(k,registered.get(k)))
    assert birth!=None
    rows.append([k,w['kind'],birth,nodes[k]])
assert len(rows)==2889
data={'pose_sha256':sha(pose),'births_sha256':sha(framework),'rows':['source organ','kind','first record (synthetic days)','nodes [ID, axis station, Blender radial xyz]'],'parts':rows}
out.write_text(json.dumps(data,separators=(',',':'))+'\n')
