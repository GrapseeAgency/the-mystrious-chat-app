"""Measure actual wood emergence and a representative inherited autumn fall sample."""
import bpy,numpy as np,math,json,hashlib,re
from pathlib import Path
from collections import defaultdict
D=bpy.data;S=bpy.context.scene
EXPECT='417eb9d91ac685db21db916d9657a903ae3e36c7ddfb7a6a29ddbff026604e88'
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==EXPECT
assert S.name.startswith('Tare •')and len(D.scenes)==2 and (S.frame_start,S.frame_end)==(1,1092)
def fc(o,name,i=0):
 a=o.animation_data
 return a.action.fcurves.find(name,index=i)if a and a.action else None
def events(o,name,ind=0):
 f=fc(o,name,ind)
 return [[round(float(k.co.x),8),round(float(k.co.y),9),k.interpolation]for k in f.keyframe_points]if f else []
def fr(f):
 i=math.floor(f);S.frame_set(i,subframe=f-i)
def xyz(o,g):
 e=o.evaluated_get(g);p=np.empty(3*len(e.data.vertices),'f');e.data.vertices.foreach_get('co',p)
 M=np.asarray(e.matrix_world,dtype='d')
 return p.reshape(-1,3)@M[:3,:3].T+M[:3,3],M
def approximate_leaf(o,g):
 e=o.evaluated_get(g);x,M=xyz(o,g)
 if not len(x):return dict(render=not e.hide_render,origin=M[:3,3].tolist(),vertex_count=0)
 return dict(render=not e.hide_render,origin=M[:3,3].tolist(),scale=list(e.scale),vertex_count=len(x),
   x_y_ground_center=np.quantile(x[:,:2],.5,axis=0).tolist(),bottom_z=float(x[:,2].min()),top_z=float(x[:,2].max()))
trunk=D.objects['A · stem'];wood=[trunk]+[D.objects[f'A · arm{i}']for i in range(6)]
summary={}
for o in wood:
 q=events(o,'hide_render');birth=next((t for t,v,z in q if v<.5),1)
 summary[o.name]=dict(name=o.name,parent=o.parent.name if o.parent else None,birth=birth,gates=q,
 shape_names=[k.name for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else [],
 modifiers=[(m.name,m.type)for m in o.modifiers],records=[])
leaves=[o for o in S.objects if o.type=='MESH'and 'Leaflets'in o]
A={};C=defaultdict(list)
for o in leaves:
 f=fc(o,'scale');v=fc(o,'hide_render')
 if not f or not v:continue
 z=fc(o,'location',2)
 if z is None:continue
 for t,y,u in events(o,'hide_render'):
  label='trained first autumn' if 540<t<625 else 'mature autumn' if 866<t<980 else None
  if y<.5 or not label:continue
  q=[(a,b,c)for a,b,c in events(o,'scale')if t-48<a<=t+.01]
  if not q:continue
  tmini,minv,_=min(q,key=lambda k:k[1])
  if len(q)<2 or minv>.02 or tmini<t-5:continue
  tmax,old,_=q[-2]
  if old<.14:continue
  points=[(a,b,c)for a,b,c in events(o,'location',2)if t-45<a<=t+.01]
  if points:local_hit=min(points,key=lambda k:k[1])
  else:continue
  row=dict(name=o.name,hide=t,season=label,prior_visible_scale=tmax,collapse_keys=q,
    highest_prior_local_scale=old,location_z_points=points,lowest_local_z=local_hit,
    parent=o.parent.name if o.parent else None,collection=[c.name for c in o.users_collection],
    other_clocks={k:o[k] for k in ('Ibuki release','Ibuki contact','Autumn release','Return')if k in o},poses=[])
  A[o.name+':'+label]=row
  C[label].append((o,row))
print('EXACT TARE HOURS',len(leaves),[(k,len(v))for k,v in C.items()],flush=True)
# Select representative low/middle/high landing-clock and support cohorts.
subject={}
for k,v in C.items():
 s=sorted(v,key=lambda a:(a[1]['hide'],a[0].name))
 for v0 in [s[j]for j in sorted(set(round(k*(len(s)-1)/12)for k in range(13)))]:
  subject[v0[1]['name']+':'+v0[1]['season']]=v0
keep=set(wood)|{o for o,a in subject.values()}
cams={o.name[:2]:o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')}
keep|=set(cams.values())
seen=set()
def deps(g):
 if not g or g.name in seen:return set()
 seen.add(g.name);R=set()
 for n in g.nodes:
  if hasattr(n,'node_tree'):R|=deps(n.node_tree)
  for i in n.inputs:
   a=getattr(i,'default_value',None)
   if isinstance(a,bpy.types.Object):R.add(a)
   elif isinstance(a,bpy.types.Collection):R.update(a.all_objects)
 return R
for _ in range(7):
 a=set()
 for o in keep:
  if o.parent:a.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):a.add(c.target)
  for b in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if b:
    for f in b.drivers:
     for v in f.driver.variables:a.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
  for m in o.modifiers:
   if m.type=='NODES':
    a|=deps(m.node_group);a.update(v for k,v in m.items()if isinstance(v,bpy.types.Object))
 b=keep|a
 if len(b)==len(keep):break
 keep=b
print('SURVEY PROVEN OLD DEPENDENCY CLOSURE',len(keep),flush=True)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
for o in wood:
 b=summary[o.name]['birth']
 frames=sorted(set([max(1,b+x)for x in (-.5,0,1,5,12,26,50,85)]+[527]))
 for f in frames:
  fr(f);g=bpy.context.evaluated_depsgraph_get();x,m=xyz(o,g);t=o.evaluated_get(g).hide_render
  if len(x):q=dict(raw_native_vertices=len(x),z_span_mm=float(np.ptp(x[:,2])*1000.),axis_span_mm=(np.ptp(x,axis=0)*1000.).tolist(),
    extreme_distance_from_origin_mm=float(np.linalg.norm(x-m[:3,3],axis=1).max()*1000.))
  else:q=dict(raw_native_vertices=0)
  summary[o.name]['records'].append(dict(f=f,render=not t,**q))
for k,(o,a)in subject.items():
 t=a['hide'];p=a['prior_visible_scale'];lo=a['lowest_local_z'][0];frames=sorted(set([p-3,p,p+.5,t-2,t-.25,t+.125,lo]))
 for f in frames:
  fr(f);g=bpy.context.evaluated_depsgraph_get();a['poses'].append(dict(f=f,**approximate_leaf(o,g)))
print('CONTROL SURVEY COMPLETE',len(subject),len(A),flush=True)
R=dict(master_sha256=EXPECT,wood=summary,flight_ends=A,known_phases=[1,1092],original_linked_review=[1,1815],
 scope='Actual native source curves at every selected season gate, exact evaluated main wood and representative autumn tissue poses. No model or camera saved.')
Path('tmp/continuity-survey.json').write_text(json.dumps(R,ensure_ascii=False,separators=(',',':'))+'\n')
