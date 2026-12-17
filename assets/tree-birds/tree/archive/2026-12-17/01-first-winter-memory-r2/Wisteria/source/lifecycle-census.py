"""Native saved action/phenology census and permanent-stem control heights."""
import bpy,hashlib,json,os,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene
P=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
o=D.objects['A · stem'];stay=[]
ncoords=len(o.data.vertices);assert ncoords>120
def old_action(o):
 if 'Nokori · exact stored original action'in o:return D.actions[o['Nokori · exact stored original action']]
 a=o.animation_data
 return a.action if a else None
def flow(o,k,f):
 a=old_action(o);c=a.fcurves.find(k,index=0)if a else None
 if c:return float(c.evaluate(float(f)))
 if k=='scale':return float(o.scale[0])
 return float(o.hide_render)
def seen(o,f):
 return flow(o,'hide_render',f)<.5 and flow(o,'scale',f)>.024
young={o.name:json.loads(o['Ibuki attachment intervals'])for o in P.all_objects if 'Ibuki attachment intervals'in o}
leaves=[o for o in P.all_objects if o.type=='MESH'and 'Leaflets'in o]
flowers=[o for o in P.all_objects if o.type=='MESH'and 'Floret'in o]
stems=[D.objects['A · arm%d'%d]for d in range(6)]
assert len(young)==77 and len(flowers)==6306
hold=[o for o in s.objects if 'Nokori · real first autumn donor'in o]
a={f:dict(existing_live_compound_leaves=sum(seen(o,f)and (o.name not in young or any(t<=f<=v for t,v in young[o.name]))for o in leaves),
          whole_published_floret_actors_visible=sum(seen(o,f)for o in flowers),extended_permanent_arms=sum(seen(o,f)for o in stems),
          newly_retained_ground_actors=sum(o['Nokori · settled handoff']<=f<o['Nokori · fully transparent']for o in hold))
 for f in (1,93,142,178,217,259,420,527,645,726,829,910,925,965,1008,1084)}
keep={o};p=o.parent
while p:keep.add(p);p=p.parent
D.batch_remove(ids=[k for k in D.objects if k not in keep]);D.orphans_purge(do_recursive=True)
for f,row in a.items():
 s.frame_set(f);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.asarray(e.matrix_world)
 x=np.empty(3*len(e.data.vertices),'f');e.data.vertices.foreach_get('co',x);z=x.reshape(-1,3)@M[2,:3]+M[2,3]
 row['same_primary_wood_z_extent_mm']=round(float(np.ptp(z))*1000.,6)
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
q=dict(master_sha256=sha,source_calendar=[s.frame_start,s.frame_end],mode='Native sampled phases, not independent new autumns or a runtime.',frames=a)
Path(os.environ['LIFE_REPORT']).write_text(json.dumps(q,indent=2)+'\n')
print('STOCK NATIVE SEASON CENSUS',len(a),a[178],a[726],a[965],a[1084],flush=True)
