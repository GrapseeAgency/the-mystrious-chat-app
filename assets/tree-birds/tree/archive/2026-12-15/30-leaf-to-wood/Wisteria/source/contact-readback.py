"""Independent before/after review from the reopened Sawa native file.
The old surface from its retained cage and keyframes is evaluated by disabling
only the newest group. The calculation shares no solver code.
"""
import bpy,hashlib,json,math,os
from collections import defaultdict
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Sawa •')
PARENT='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
p=Path(os.environ.get('PLAN','contacts-plan.json'))
spec=json.loads(p.read_text());assert spec['parent_sha256']==PARENT
rows=spec['edited'];names={q['leaf']for q in rows}
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
wood=[o for c in plant.children if c.name[:2] in ('01','02','09','10','13','18') for o in c.objects if o.type=='MESH']
leaves={D.objects[n]for n in names}
cameras=[o for o in s.objects if o.type=='CAMERA'and o.name[:2] in ('20','21','22','25')]
assert len(cameras)==4
keep=set(wood)|set(leaves)|set(cameras)|{o for o in s.objects if o.name.startswith('Sawa · living contact')}
for o in list(keep):
 p1=o.parent
 while p1:keep.add(p1);p1=p1.parent
 for c in o.constraints:
  t=getattr(c,'target',None)
  if t:keep.add(t)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def native(o,de):
 e=o.evaluated_get(de);m=e.data
 E=np.asarray(e.matrix_world,dtype='d')
 v=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype('d')
 m.calc_loop_triangles()
 faces=np.empty(len(m.loop_triangles)*3,dtype='i');m.loop_triangles.foreach_get('vertices',faces)
 return v@E[:3,:3].T+E[:3,3],faces.reshape(-1,3)
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def wx(v):
 q=np.empty(4,dtype='f')
 for c in cameras:
  E=np.array(c.matrix_world.inverted());tv=v@E[:2,:3].T+E[:2,3]
  w=c.data.ortho_scale*c.get('Width',768)/c.get('Height',1366);h=c.data.ortho_scale
  x=tv[:,0]/w+.5;y=.5-tv[:,1]/h
  qx=min(x.min(),1.-x.max(),y.min(),1.-y.max())
  yield c.name[:2],float(qx)
def signed_edges(v,t,w):
 indices={tuple(sorted((i,j)))for tri in t for i,j in zip(tri,np.roll(tri,-1))}
 hit=0
 for i,j in indices:
  a=Vector(v[i]);b=Vector(v[j]);z=b-a;length=z.length
  if length>2.e-6:
   q,_,_,distance=w.ray_cast(a,z/length,length)
   if q is not None and distance<length-1.e-6:hit+=1
 return hit
task=defaultdict(list)
for q in rows:
 f=sorted(int(k) for k in q['fit_dates'])
 kf=[int(z[0])for z in q['keys']]
 # The source planning frames and independent midpoints between old/new
 # motion extrema are both evaluated in the actual native dependency graph.
 extra={x+int((y-x)*.52)for x,y in zip(kf,kf[1:]) if y-x>2 and y-x<19}
 events=set(f)|{x for x in kf if 1<=x<=1092}|extra
 for x in events:task[x].append(q)
sites=defaultdict(list)
for f,requests in sorted(task.items()):
 s.frame_set(f);de=bpy.context.evaluated_depsgraph_get()
 shots=[q for q in requests if not D.objects[q['leaf']].hide_render]
 if not shots:continue
 act={D.objects[q['leaf']]for q in shots}
 look={o:native(o,de)for o in act}
 base={o:[m for m in o.modifiers if m.name.startswith('Sawa · brush relief')]for o in act}
 for o,mods in base.items():
  for m in mods:m.show_viewport=False
 de=bpy.context.evaluated_depsgraph_get()
 unedited={o:native(o,de)for o in act}
 w0=[(x,*native(x,de))for x in wood if not x.hide_render]
 mins=np.array([p.min(0)for x,p,t in w0]);maxs=np.array([p.max(0)for x,p,t in w0])
 tc={}
 for ob in act:
  a,t=look[ob];b,t0=unedited[ob]
  assert a.shape==b.shape and np.array_equal(t,t0),(ob.name,f)
  # Hold every point outside all addressed leaflets in this object.
  keys=[q for q in rows if q['leaf']==ob.name]
  indices=np.ones(len(a),dtype=bool)
  pin=[]
  for q in keys:
   n=q['first_index'];indices[n:n+61]=False;pin.extend([n+40,n+41,n+42])
  rest=float(np.linalg.norm(a[indices]-b[indices],axis=1).max()*1000.)
  root=float(np.linalg.norm(a[pin]-b[pin],axis=1).max()*1000.)
  assert rest<.00001 and root<.00001,(ob.name,f,rest,root)
  for q in [r for r in shots if r['leaf']==ob.name]:
   k=q['first_index'];sel=t[(t>=k).all(1)&(t<k+40).all(1)]-k
   xx=a[k:k+61];yy=b[k:k+61]
   aa=xx[sel].min((0,1));bb=xx[sel].max((0,1));cc=yy[sel].min((0,1));dd=yy[sel].max((0,1))
   cand=np.where(((np.maximum(bb,dd)>=mins)&(np.minimum(aa,cc)<=maxs)).all(1))[0]
   T1,T0=tree(xx,sel),tree(yy,sel)
   old=[];new=[];edge0=0;edge1=0
   for i in cand:
    w,v,F=w0[i]
    if i not in tc:tc[i]=tree(v,F)
    m0=len(T0.overlap(tc[i]));m1=len(T1.overlap(tc[i]))
    if m0:old.append([w.name,m0]);edge0+=signed_edges(yy,sel,tc[i])
    if m1:new.append([w.name,m1]);edge1+=signed_edges(xx,sel,tc[i])
   shift=float(np.linalg.norm(xx-yy,axis=1).max()*1000)
   a0=dict(wx(yy));a1=dict(wx(xx))
   if min(a0.values())>0.:assert min(a1.values())>0.,(ob.name,f,a1)
   sites[ob.name+'|'+str(q['blade'])].append({'frame':f,'was_planner_frame':str(f) in q['fit_dates'],
     'inlet_motion_mm':root,'outside_leaflet_motion_mm':rest,'local_tip_and_panel_motion_mm_max':shift,
     'old_pairs':sum(x[1]for x in old),'new_pairs':sum(x[1]for x in new),'old_acute_edge_crossings':edge0,'new_acute_edge_crossings':edge1,
     'old_wood':old,'new_wood':new,'before_profile_insets':a0,'after_profile_insets':a1})
 for o,mods in base.items():
  for m in mods:m.show_viewport=True
 if f%5==0:print('REVIEW',f,len(shots),len(sites),flush=True)
allrows=[r for x in sites.values()for r in x]
assert allrows
assert any(t['local_tip_and_panel_motion_mm_max']>.3 for t in allrows),'the native contact driver may not have evaluated'
tot={k:sum(r[k]for r in allrows)for k in ('old_pairs','new_pairs','old_acute_edge_crossings','new_acute_edge_crossings')}
def md(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
out={'master_sha256':md(D.filepath),'parent_sha256':PARENT,'native_contacts_authored':len(rows),
  'sampled_edited_sites':len(sites),'all_checks':len(allrows),'totals':tot,
  'new_contact_pose_count':sum(r['new_pairs']>0 and r['old_pairs']==0 for r in allrows),
  'worse_contact_pose_count':sum(r['new_pairs']>r['old_pairs'] for r in allrows),
  'preserved_inlet_max_mm':max(r['inlet_motion_mm']for r in allrows),
  'unchanged_rachis_and_other_pinnae_max_mm':max(r['outside_leaflet_motion_mm']for r in allrows),
  'named_control_counts':{f.name:len(f.animation_data.action.fcurves)for f in D.objects if f.name.startswith('Sawa · living contact')},
  'scope':'Native before/after control-panel triangles on the whole visible woody cage, including ray intersections along real leaf triangle edges. Independent midpoint samples supplement planning dates. Still not a continuous all-leaf cascade solver, a claim about rendered micro-thickness, or a device check.',
  'per_site':sites}
Path(os.environ.get('REPORT','contact-readback.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('READBACK',len(sites),len(allrows),tot,'new clear-to-contact',out['new_contact_pose_count'],'worse',out['worse_contact_pose_count'],flush=True)
