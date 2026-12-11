import bpy,json,sys,hashlib,numpy as np
from pathlib import Path
P=Path(sys.argv[sys.argv.index('--')+1]);before=Path(sys.argv[sys.argv.index('--')+2]);after=Path(sys.argv[sys.argv.index('--')+3])
def read(file):
 bpy.ops.wm.open_mainfile(filepath=str(file));g=bpy.context.evaluated_depsgraph_get();out={}
 for o in bpy.context.scene.objects:
  if o.get('kind') not in ('source-leaf','source-wood'):continue
  ev=o.evaluated_get(g);mesh=ev.data;coords=np.empty((len(mesh.vertices),3),dtype=np.float32);mesh.vertices.foreach_get('co',coords.ravel())
  world=coords@np.array(ev.matrix_world)[:3,:3].T+np.array(ev.matrix_world)[:3,3]
  out[o['source_organ_id']]=dict(kind=o['kind'],parent=o.get('source_parent_id'),node=o.get('source_node_id'),loc=list(o.location),scale=list(o.scale),geometry=hashlib.sha256(world.tobytes()).hexdigest(),stalkCenter=world[526:534].mean(0).tolist() if o['kind']=='source-leaf' else None)
 return out
a=read(before);b=read(after);assert a.keys()==b.keys()
changes=[];max_stalk=0
for key,x in a.items():
 y=b[key];assert x['loc']==y['loc'] and x['scale']==y['scale'] and x['parent']==y['parent'] and x['node']==y['node']
 if x['kind']=='source-wood':assert x==y
 else:
  max_stalk=max(max_stalk,float(np.linalg.norm(np.array(x['stalkCenter'])-y['stalkCenter'])))
  if x['geometry']!=y['geometry']:changes.append(key)
old=json.loads((P/'baseline-v10-policy.json').read_text())['corrections'];policy=json.loads((P/'shared-policy.json').read_text())['policy']
expected=set()
for key,value in policy.items():
 c=old.get(key);prior=c['rotationDegrees']+[c['midribWeight'],c['edgeWeight']] if c else [0,0,0,0,0]
 if value!=prior and key in a:expected.add(key)
assert set(changes)==expected and max_stalk<1e-7
after.with_suffix('.preservation.json').write_text(json.dumps(dict(organCount=len(a),changedLeafIDs=changes,allWoodGeometryIdentical=True,allAttachmentsScalesIDsIdentical=True,allOtherEvaluatedLeafGeometryIdentical=True,maxStalkBaseCenterDeltaM=max_stalk),indent=2))
print('preserved; changed',len(changes),'leaves; stalk delta',max_stalk)
