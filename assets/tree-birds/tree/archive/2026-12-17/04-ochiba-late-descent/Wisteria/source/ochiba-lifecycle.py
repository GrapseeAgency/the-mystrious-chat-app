"""Native whole-life counts and exact evaluated original wood envelope."""
from pathlib import Path
import os, math, json, hashlib, numpy as np, bpy
D=bpy.data; S=bpy.context.scene
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
assert S.name.startswith(('Tare •','Ochiba •')) and (S.frame_start,S.frame_end)==(1,1092)
assert sorted(x.frame_end for x in D.scenes)==[1092,1815]
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
young={x.name:json.loads(x['Ibuki attachment intervals'])for x in plant.all_objects if 'Ibuki attachment intervals'in x}
leaf=[o for o in plant.all_objects if o.type=='MESH'and 'Leaflets'in o]
flowers=[o for o in plant.all_objects if o.type=='MESH'and 'Floret'in o]
shoots=[D.objects['A · arm%d'%d]for d in range(6)]
stationary=[o for o in S.objects if 'Nokori · real first autumn donor'in o]
pods=[o for o in S.objects if 'Grain · floral axis'in o]
kernels=[o for o in S.objects if 'Grain · mother'in o]
husk=[o for o in S.objects if 'Grain · husk'in o]
fall_archive=[o for o in S.objects if 'Ochiba original falling leaf'in o]
assert len(young)==77 and len(flowers)==6306 and len(pods)==68 and len(kernels)==204 and len(husk)==68 and len(stationary)==5
def saved(o,k):
 a=o.animation_data
 old=D.actions[o['Ochiba exact stored original action']] if 'Ochiba exact stored original action'in o else (a.action if a else None)
 c=old.fcurves.find(k)if old else None
 return c if c is not None else (float(o.scale[0])if k=='scale'else float(o.hide_render))
def scale(o,t):
 c=saved(o,'scale');return c.evaluate(t)if hasattr(c,'evaluate')else c
def visible(o,t):
 c=saved(o,'hide_render');return (c.evaluate(t)if hasattr(c,'evaluate')else c)<.5
def active(o,t):return visible(o,t)and scale(o,t)>.024
W={}
for f,name in [(1,'rooted cutting'),(29,'first own lateral'),(94,'first climber training'),(129,'first old leaf fall'),
 (155,'young dormancy'),(178,'next green over its own fallen leaves'),(217,'early advancing cane'),(320,'first main arms'),
 (420,'trained juvenile arch'),(527,'the main arm scaffold'),(622,'older rest'),(686,'adult flower extension'),
 (726,'mature flowering'),(776,'first green pods'),(810,'adult canopy and hanging fruit'),(863,'ripening starts'),
 (910,'gold with mature fruit'),(955,'winterward leaf fall'),(978,'bare canopy with persistent fruit'),(1016,'next adult spring'),(1084,'flowering returns'),(1092,'original last standing phase')]:
 W[f]=dict(stage=name,new_visible_late_fall_or_rest_actors=sum(o['Ochiba handoff']<=f<o['Ochiba exact zero material']for o in fall_archive),live_leaf_rigs=sum(active(o,f)and (o.name not in young or any(u<=f<=v for u,v in young[o.name]))for o in leaf),
  active_floret_actors=sum(active(o,f)for o in flowers),active_permanent_arms=sum(active(o,f)for o in shoots),
  living_pod_actors=sum(active(o,f)for o in pods),visible_seed_actors=sum(visible(o,f)for o in kernels),visible_spent_shell_actors=sum(visible(o,f)for o in husk),
  visible_inherited_first_spring_litter_actors=sum(o['Nokori · settled handoff']<=f<o['Nokori · fully transparent']for o in stationary))
trunk=D.objects['A · stem']; group=shoots+[trunk]
keep=set(group)
for o in group:
 p=o.parent
 while p:keep.add(p);p=p.parent
 for a in o.constraints:
  if getattr(a,'target',None):keep.add(a.target)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def Wcoords(o,d):
 e=o.evaluated_get(d);m=e.data
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 M=np.asarray(e.matrix_world,dtype='d');return x.reshape(-1,3)@M[:3,:3].T+M[:3,3]
for n,q in W.items():
 S.frame_set(n); d=bpy.context.evaluated_depsgraph_get()
 T=Wcoords(trunk,d);pts=[T]
 for o in shoots:
  if active(o,n):pts.append(Wcoords(o,d))
 v=np.concatenate(pts)
 q['original_cane_vertical_span_mm']=round(float(np.ptp(T[:,2])*1000.),6)
 q['world_bounds_for_original_active_permanent_wood_mm']=np.round(np.asarray([v.min(0),v.max(0)])*1000.,5).tolist()
out=dict(master_sha256=sha,source_calendar=[1,1092],linked_review=[1,1815],frames=W,
 scope='Actual native saved original seasonal visibility and scale channels plus stock evaluated world-space positions of the unchanged main cane and all six permanent arms. Counts are authored actors, not measured botany. Crown wood envelope is not a physical total-plant height. Linked review repeats excerpts rather than creating new independent years.')
Path(os.environ['WHOLE_REPORT']).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('WHOLE LIFE NATIVE CONTROL',len(W),W[1]['live_leaf_rigs'],W[726]['active_floret_actors'],W[978]['living_pod_actors'],flush=True)
