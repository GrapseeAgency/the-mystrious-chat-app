"""Reopen exact Blender masters or evaluate an unsaved trial. Native geometrical proof, not a particle count mock."""
import sys,json,hashlib,struct
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from drift import author,sha,BASE,BANKS,TRAVEL,LABEL
from geometry import Nodes
from exact_static import raw
D=bpy.data;S=bpy.context.scene
DATES={
 'pilot':[1,233,836,1374,1390,1408,1415,1422,1430,1438,1456,1567,1634,1649,1656,1663,1679,1702],
 'nursery':[1,8,22,60,100,233,547,727,832,835.5,836,836.5,838,840,843,848,852,862,1012,1282,1327],
 'orchard':[1342,1354,1374,1382,1390,1403,1408,1414.5,1415,1415.5,1422,1430,1438,1456,1475,1522,1545,1567],
 'return':[1568,1580,1591,1611,1623,1634,1649,1655.5,1656,1656.5,1663,1670,1679,1702,1715,1744,1775,1807],
}
TRACE={'pilot':{1408,1415,1422,1438,1656,1663},
 'nursery':{836,852},'orchard':{1390,1408,1414.5,1415,1415.5,1422,1438,1456},
 'return':{1634,1655.5,1656,1656.5,1663,1679,1702}}
UNCHANGED={1,8,22,60,100,233,547,1012,1282,1327,1342,1354,1456,1475,1522,1545,1567,1568,1580,1591,1702,1715,1744,1775,1807}
WATCH={'TRUNK','Scion | extending apical tip','Yoshino | first leader integration','B01','B03','B05','B08','Fan | clustered flowers',
       '03 • Axillary clusters','Original autumn leaves | What Winter Keeps','Original young autumn leaves | Under the Young Wood',
       'Renewal | wood retained over winter','Nurse wood | annual extension and release'}
def add(h,b):
 if not isinstance(b,bytes):b=repr(b).encode()
 h.update(struct.pack('<I',len(b)));h.update(b)
def ar(c,key,n=1,kind='f'):
 y=np.empty(len(c)*n,kind);c.foreach_get(key,y);return y
def seek(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
def graph_keeps():
 for name,n in BANKS.items():
  G=next(g.node_group for g in D.objects[name].modifiers if g.type=='NODES'and g.node_group)
  prior=D.node_groups[G['native_drift_previous_group']];assert prior.use_fake_user
  for node,inputs in [('Instance on Points',['Selection','Instance','Instance Index','Rotation','Scale']),
    ('Map Range.002',['Value','From Min','From Max']),('Map Range.003',['Value','From Min','From Max','To Min','To Max'])]:
   for label in inputs:
    old=prior.nodes[node].inputs[label];new=G.nodes[node].inputs[label]
    assert [(r.from_node.name,r.from_socket.identifier)for r in old.links]==[(r.from_node.name,r.from_socket.identifier)for r in new.links]
    if not old.is_linked and hasattr(old,'default_value'):assert old.default_value==new.default_value
  glide=G.nodes['Map Range.001'].outputs[0]
  for x in glide.links:
   if x.to_node.label.startswith('Score only'):continue
   assert x.to_node.name not in TRAVEL
 return True
def snap(f):
 seek(f);dg=bpy.context.evaluated_depsgraph_get();watch=hashlib.sha256();other=hashlib.sha256();r=defaultdict(list)
 for n in sorted(WATCH):
  o=D.objects[n].evaluated_get(dg);add(watch,n);add(watch,ar(o.data.vertices,'co',3).tobytes())
  add(watch,np.asarray(o.matrix_world,'f').tobytes())
 rem=[]
 for q in dg.object_instances:
  if not q.is_instance or not q.parent:continue
  n=q.parent.original.name;t=q.object.original.name
  M=q.matrix_world.copy()
  if n in BANKS:
   a=np.asarray(M,'f')
   if np.max(np.linalg.norm(a[:3,:3],axis=0))<1e-8:continue
   r[n].append((t,tuple(q.persistent_id),a))
  elif abs(M.to_3x3().determinant())>1e-12:rem.append((n,t,np.asarray(M,'f').tobytes()))
 for q in sorted(rem):add(other,q[0]);add(other,q[1]);add(other,q[2])
 banks={}
 for n,y in r.items():
  y.sort(key=lambda x:(x[0],x[1]));keys=[(a,b)for a,b,c in y];assert len(keys)==len(set(keys)),n
  banks[n]=(keys,np.stack([c for a,b,c in y]))
 return dict(wood_signature=watch.hexdigest(),unaffected_instances=other.hexdigest(),banks=banks)
def bind(f,state):
 """Measure true donor index and progress in the unmodified predecessor before visibility filtering."""
 if not state['banks']:return {}
 G0={};w=[]
 for n in state['banks']:
  o=D.objects[n];m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group);g=m.node_group
  if g not in G0:
   h=g.copy();k=Nodes(h);N=h.nodes
   before=N['Delete Geometry'].inputs['Geometry'];assert len(before.links)==1
   att=k.add('GeometryNodeInputIndex','Before original birth selection',-3330,-1365).outputs[0]
   v=k.store(before.links[0].from_socket,'audit_native_drift_source_id',att,'Original point index before selection',-3130,-1365,typ='INT')
   k.feed(v,before)
   v=N['Instance on Points'].inputs['Points'];assert len(v.links)==1
   v=k.store(v.links[0].from_socket,'audit_original_drift_p',N['Map Range.001'].outputs[0],
      'Original native flight progression at its actual path station',-2870,-1365)
   k.feed(v,N['Group Output'].inputs['Geometry']);G0[g]=h
  w.append((o,m,g,G0[g]))
 try:
  for o,m,g,h in w:m.node_group=h
  seek(f);dg=bpy.context.evaluated_depsgraph_get();out={}
  for o,m,g,h in w:
   obj=o.evaluated_get(dg);v=obj.data
   key=['audit_native_drift_source_id','audit_original_drift_p','organ_index']
   assert all(q in v.attributes for q in key)
   local=ar(v.vertices,'co',3).reshape(-1,3).astype('d')
   M=np.asarray(obj.matrix_world,'d');points=local@M[:3,:3].T+M[:3,3]
   opaque=ar(v.attributes[key[0]].data,'value',1,'i')
   p=ar(v.attributes[key[1]].data,'value')
   proto=ar(v.attributes[key[2]].data,'value',1,'i')
   I=g.nodes['Collection Info'];C=I.inputs['Collection'].default_value;nms=sorted(a.name for a in C.objects);assert len(nms)>0 and not len(C.children)
   ix={x:i for i,x in enumerate(nms)};buckets=defaultdict(list)
   paths,old_m=state['banks'][o.name]
   for j,(name,_)in enumerate(paths):buckets[name].append(j)
   ids={};unbound=ambiguous=0;maxerr=0.
   for name,indices in buckets.items():
    source=np.flatnonzero(proto%len(nms)==ix[name]);t=KDTree(len(source))
    for j in source:t.insert(points[j],int(j))
    t.balance()
    for i in indices:
     v0=t.find_range(old_m[i,:3,3],2.e-5)
     if len(v0)==0:unbound+=1;continue
     if len(v0)!=1:ambiguous+=1;continue
     _,k,err=v0[0]
     ids[i]=(int(opaque[k]),float(p[k]));maxerr=max(maxerr,err)
   inverse=defaultdict(list)
   for i,(k,p0)in ids.items():inverse[k].append(i)
   for ix0 in inverse.values():
    if len(ix0)>1:
     for i in ix0:ids.pop(i)
     ambiguous+=len(ix0)
   assert len(ids)>=.89*len(paths) and unbound<=.02*len(paths),(f,o.name,len(ids),len(paths),unbound,ambiguous,maxerr)
   tags=o.data.attributes.get('flight_socket')
   protected=[]
   if tags:
    sources=ar(tags.data,'value',1,'i')
    assert sources.shape==(BANKS[o.name],)
    assert any(sources>0) and all(0<=j<len(sources)for j,p in ids.values())
    protected=[i for i,(j,p)in ids.items()if sources[j]>0]
   out[o.name]=dict(sites=ids,unbound=unbound,ambiguous=ambiguous,maxerr=maxerr,protected=protected)
  return out
 finally:
  for o,m,g,h in w:m.node_group=g
  seek(f)
def compare(f,p,q,trace=None):
 assert p['wood_signature']==q['wood_signature']and p['unaffected_instances']==q['unaffected_instances'],(f,'a part of the prior tree or other moving organs changed')
 assert p['banks'].keys()==q['banks'].keys(),f
 banks={}
 for k in sorted(p['banks']):
  ids,A=p['banks'][k];other,B=q['banks'][k]
  assert ids==other,(f,k,'original visible site identity/number')
  sa=np.linalg.norm(A[:,:3,:3].astype('d'),axis=1);sb=np.linalg.norm(B[:,:3,:3].astype('d'),axis=1)
  max_scale=float(np.abs(sa-sb).max())
  assert max_scale<1e-5,(f,k,max_scale)
  v=B[:,:3,3].astype('d')-A[:,:3,3].astype('d');d=np.linalg.norm(v,axis=1)
  oldz=A[:,2,3];newz=B[:,2,3];full=np.abs(A-B).max(axis=(1,2))
  repeat=int((full==0).sum())
  if f in UNCHANGED:assert repeat==len(ids),(f,k,repeat,len(ids),float(np.max(d)))
  guard={};tracks={}
  if trace and k in trace:
   t=trace[k]
   births=[i for i,(ix,p0)in t['sites'].items()if p0==0.]
   landed=[i for i,(ix,p0)in t['sites'].items()if p0==1.]
   airborne=[i for i,(ix,p0)in t['sites'].items()if 0.<p0<1.]
   for mode,ar0 in [('begin',births),('landed',landed)]:
    guard[mode]=len(ar0)
    off=float(np.max(full[ar0]))if ar0 else 0.
    assert off<=2e-6,(f,k,mode,off)
    guard[mode+'_max_matrix_error']=off
   held=t['protected'];held_error=float(np.max(full[held]))if held else 0.
   assert held_error<=2e-6,(f,k,'original detailed flower groups were not meant to move',held_error)
   guard.update(exact_existing_detail_flight_samples=len(held),existing_detail_flight_max_matrix_error=held_error)
   guard.update(actual_registered_source_points=len(t['sites']),unique_donor_storage_id_verified=True,max_donor_eps_m=t['maxerr'],
     excluded_recently_overlapped_source_stations=t['ambiguous'],other_unbound_stations=t['unbound'],registered_while_already_released=len(airborne))
   for i in airborne:
    j,o=t['sites'][i];tracks[j]=(float(o),float(d[i]),float(A[i,2,3]),float(B[i,2,3]))
  banks[k]=dict(same_old_visible_sites=len(ids),same_transform=repeat,moving_positions_changed=int((d>1e-5).sum()),max_origin_travel_same_date_m=float(np.max(d)),median_delta_height_m=float(np.median(v[:,2])),
    percent_flight_moved_down=float(100*np.mean(v[:,2]<-.01)),old_above_lawn_13cm=int((oldz>.13).sum()),new_above_lawn_13cm=int((newz>.13).sum()),
    old_above_lawn_50cm=int((oldz>.5).sum()),new_above_lawn_50cm=int((newz>.5).sum()),old_earliest_occurrence=float(np.min(oldz)),new_earliest_occurrence=float(np.min(newz)),
    old_apparent_size_held_max_axis_delta=max_scale,trace=guard)
  if trace is not None and k in trace:trace[k]['tracks']=tracks
 print('PETAL SAME NATIVE',f,sum(q['moving_positions_changed']for q in banks.values()),sum(q['old_above_lawn_13cm']for q in banks.values()),sum(q['new_above_lawn_13cm']for q in banks.values()),flush=True)
 return dict(frame=f,native_other_plant_motion_and_wood_exact=True,banks=banks)
def summarize_tracks(traces,group):
 d={'nursery':[835.5,836,836.5],'orchard':[1414.5,1415,1415.5],'return':[1655.5,1656,1656.5]}.get(group)
 if not d:return None
 names=set.intersection(*(set(traces[f])for f in d));out={}
 for n in sorted(names):
  S0=[traces[f][n]['tracks']for f in d]
  keep=set.intersection(*(set(x)for x in S0))
  if not keep:continue
  z=np.asarray([[b[k]for k in sorted(keep)]for b in S0])
  span=np.diff(z,axis=0)[:,:,3];old=np.diff(z,axis=0)[:,:,2]
  out[n]=dict(actual_original_seats_followed=len(keep),new_native_downward_steps_p=float(np.mean(span<=1e-5)),old_native_downward_steps_p=float(np.mean(old<=1e-5)),
   p95_height_change_in_old_motion_m=float(np.quantile(abs(old),.95)),p95_height_change_in_current_motion_m=float(np.quantile(abs(span),.95)),
   p95_advance_from_existing_arc_m=float(np.quantile(z[:,:,1],.95)),normalized_original_progress_never_goes_back=bool(np.all(np.diff(z,axis=0)[:,:,0]>=-1e-8)))
 assert sum(x['actual_original_seats_followed']for x in out.values())>0
 assert all(x['normalized_original_progress_never_goes_back']for x in out.values())
 return dict(frame_half_steps=d,native_original_donors=out)
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];mode=a[0]
 if mode=='pilot':
  chapter='pilot';p=Path(D.filepath);dst=Path(a[1]);f0=sha(p);assert BASE[p.name]==f0
  old_data={};tr={}
  for f in DATES[chapter]:
   old_data[f]=snap(f)
   if f in TRACE[chapter]:tr[f]=bind(f,old_data[f])
  recipe=author();graph_keeps()
  rows=[compare(f,old_data[f],snap(f),tr.get(f))for f in DATES[chapter]]
  x=dict(input_sha=f0,pilot_unsaved=True,changed=recipe,native_pose_rows=rows)
 elif mode=='formal':
  p,r,dst=map(Path,a[1:4]);chapter=a[4];f0=sha(p);current=sha(Path(D.filepath))
  b=json.loads(r.read_text());assert b['input_sha256']==f0 and b['output_sha256']==current
  original=raw();graph_keeps()
  now={f:snap(f)for f in DATES[chapter]}
  bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False);D=bpy.data;S=bpy.context.scene
  same=raw();assert original==same,(original,same)
  rows=[];tr={}
  for f in DATES[chapter]:
   old=snap(f)
   if f in TRACE[chapter]or f%1.:tr[f]=bind(f,old)
   rows.append(compare(f,old,now[f],tr.get(f)))
  x=dict(input_sha=f0,output_sha=current,chapter=chapter,original_mesh_and_action_signatures=same,
    original_same_donor_flight_samples=summarize_tracks(tr,chapter),native_pose_rows=rows)
 else:raise ValueError(mode)
 dst.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 print('NATIVE LAST DRIFT CHECK',mode,chapter,len(rows),flush=True)
