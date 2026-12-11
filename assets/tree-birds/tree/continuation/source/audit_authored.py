import json,math,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).parent
base={x['day']:x for x in map(json.loads,(P/'base-poses.jsonl').read_text().splitlines())}
report=[];previous={}
for day in [720,1080,1440,1800]:
 d=json.loads((P/f'pose-{day}.json').read_text());old=base[day]
 if day==720:assert d==old
 wood={x['id']:x for x in d['wood']};nodes={x['id']:x for x in d['nodes']}
 assert len(wood)==len(d['wood']) and len(nodes)==len(d['nodes'])
 assert len({x['id'] for x in d['leaves']})==len(d['leaves'])
 assert all(x['id'] in wood for x in old['wood'])
 order={x['id']:i for i,x in enumerate(d['wood'])};maxjoin=0;maxstation=0
 for w in d['wood']:
  if not w['id'].startswith('art9b-'):continue
  assert w['authoredBirth']>720 and w['authoredBirth']<day
  assert order[w['parentId']]<order[w['id']]
  parent=wood[w['parentId']]
  if w['originNodeId']:
   node=nodes[w['originNodeId']];assert node['parentId']==w['parentId']
   want=node['sides'][0]['baseM']
  else:want=parent['endM']
  maxjoin=max(maxjoin,float(np.linalg.norm(np.array(want)-w['baseM'])))
  assert w['lengthM']<=w['authoredFullLengthM']+1e-9
  if w['id'] in previous:assert w['lengthM']+1e-9>=previous[w['id']]
  previous[w['id']]=w['lengthM']
 for leaf in d['leaves']:
  if not leaf['id'].startswith('art9b-'):continue
  node=nodes[leaf['nodeId']];w=wood[leaf['parentId']]
  assert node['parentId']==w['id'] and node['materialStationM']<=w['lengthM']+1e-9
  expected=np.array(w['baseM'])+np.array(w['axis'])*node['materialStationM']
  maxstation=max(maxstation,float(np.linalg.norm(expected-node['centerM'])))
  assert np.linalg.norm(np.array(leaf['baseM'])-node['sides'][leaf['side']]['baseM'])<1e-9
 assert maxjoin<1e-9 and maxstation<1e-9
 report.append(dict(day=day,maxJointErrorM=maxjoin,maxMaterialStationErrorM=maxstation,prefixExact=(day==720),poseSHA256=hashlib.sha256((P/f'pose-{day}.json').read_bytes()).hexdigest()))
(P/'independent-topology-audit.json').write_text(json.dumps(report,indent=2));print(report)
