"""One short in-memory go/no-go before writing an additive editable."""
import bpy, numpy as np, json, math, os
from pathlib import Path
D=bpy.data; S=bpy.context.scene;assert S.name.startswith('Tare •')
s=json.loads(Path(os.getenv('TARE_PLAN','tmp/pod-response-plan-v3.json')).read_text())['donor_pods']
q=json.loads(Path(os.getenv('AUTHOR','tmp/tare-author-v2.json')).read_text())
names=[n for n,d in sorted(s.items(),key=lambda a:a[1]['rotation_body_displacement_proxy_mm'],reverse=True)[:3]]
def subset(o):
 keep={o}; w=o.parent
 while w:keep.add(w);w=w.parent
 return keep
keep=set()
for n in names:
 keep|=subset(D.objects[n]);keep.add(D.objects[q['verified_controller_sites'][n]['controller']])
seen=set()
def refs(g):
 if not g or g.name in seen:return set()
 seen.add(g.name);r=set()
 for n in g.nodes:
  if hasattr(n,'node_tree'):r|=refs(n.node_tree)
  for f in n.inputs:
   v=getattr(f,'default_value',None)
   if isinstance(v,bpy.types.Object):r.add(v)
   elif isinstance(v,bpy.types.Collection):r.update(v.all_objects)
 return r
for _ in range(5):
 adds=set()
 for o in keep:
  if o.parent:adds.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):adds.add(c.target)
  for m in o.modifiers:
   if m.type=='NODES':
    adds|=refs(m.node_group)
    adds|={v for k,v in m.items()if isinstance(v,bpy.types.Object)}
 keep|=adds
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def arr(o):
 S.view_layers[0].update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 v=np.empty(3*len(e.data.vertices),'f');e.data.vertices.foreach_get('co',v)
 return v.reshape(-1,3),np.asarray(e.matrix_world,dtype='d')
checks=[]
for n in names:
 d=s[n]; a=D.objects[n];m=a.modifiers['Tare · supported pod weight']
 for t in [d['first_developmental_observation']-.06,d['strongest_frame'],d['strongest_frame']+.5,d['first_seed_visible']+.25]:
  w=math.floor(t);S.frame_set(w,subframe=t-w)
  m.show_viewport=False;a.update_tag();x,p=arr(a)
  m.show_viewport=True;a.update_tag();y,q0=arr(a)
  assert np.array_equal(p,q0)and len(x)==len(y)and len(x)>1000,(n,t,len(x),len(y))
  mask=np.linalg.norm(x,axis=1)<=d['pod_upper_radius_mm']*.001-1.e-6
  roots=int(mask.sum())
  assert roots and np.array_equal(x[mask],y[mask])
  depth=float(np.linalg.norm((y-x)@p[:3,:3].T,axis=1).max()*1000.)
  print('ACTUAL LIVE CELLS',n,t,'roots matched',roots,'millimetres',depth,flush=True)
  assert .15<depth<10 if d['first_developmental_observation']<t<d['first_seed_visible']else depth==0.
  checks.append(dict(pod=n,frame=t,root_count=roots,visible_body_difference_mm=depth))
Path(os.getenv('PILOT','tmp/tare-pilot-proof-v2.json')).write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
print('TARE PILOT GEOMETRY PASS',len(checks),flush=True)
