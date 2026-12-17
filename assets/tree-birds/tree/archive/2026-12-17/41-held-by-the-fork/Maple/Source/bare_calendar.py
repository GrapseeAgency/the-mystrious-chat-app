"""Measure original living leaf and air-mask counts before scheduling a dormant-bough edit."""
from pathlib import Path
import sys,json,hashlib,bpy,numpy as np
D=bpy.data;P=Path(D.filepath)
with P.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h=='341d4004c814c45454a9a1a998afaef71274399b3852304341b6b9cabf16a32e'
S=D.scenes['Maple | Between the Lobes']
moss=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
U=D.scenes.new('Probe only · exact original leaf calendar');bpy.context.window.scene=U
def make(base):
 g=base.copy();g.is_modifier=True
 node=g.nodes['Current cohort · never realize'];out=next(o for o in g.nodes if o.type=='GROUP_OUTPUT'and o.is_active_output)
 p=node.inputs['Points'].links[0].from_socket
 for name,x in (('calendar_subject',node.inputs['Selection'].links[0].from_socket),('calendar_flight_phase',g.nodes['Detach and settle'].outputs['Result'])):
  n=g.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type='FLOAT';n.domain='POINT';n.inputs['Name'].default_value=name
  g.links.new(p,n.inputs['Geometry']);g.links.new(x,n.inputs['Value']);p=n.outputs['Geometry']
 g.links.new(p,next(i for i in out.inputs if i.type=='GEOMETRY'))
 return g
G={};subjects={}
for row in moss['actors']:
 o=S.objects[row['actor']];source=o.modifiers[row['modifier']].node_group
 if source.name not in G:G[source.name]=make(source)
 q=D.objects.new('Calendar '+o.name,o.data);U.collection.objects.link(q);q.modifiers.new('Read exact original attested gate','NODES').node_group=G[source.name];subjects[o.name]=q
assert len(subjects)==12
wings=[]
for q in S.objects:
 if not q.name.startswith('Windborne |')or not q.animation_data or not q.animation_data.action:continue
 a=q.animation_data.action
 vis=a.fcurves.find('hide_render',index=0);sc=a.fcurves.find('scale',index=0)
 if vis and sc:
  c=a.fcurves.find('constraints["On the pedicel until release"].influence',index=0)
  assert c and not any(m.type=='LATTICE' for m in q.modifiers),q.name
  wings.append((q,vis,sc,c))
assert len(wings)==90
def attr(m,n):
 b=m.attributes[n].data;z=np.empty(len(b),'f');b.foreach_get('value',z);return z
F=sorted(set([2698,2775,2816,2846,2897,2972,2996,3026,3098,*[2820+i*.5 for i in range(25)],*[2999+i*.5 for i in range(27)]]))
ans={}
N=0
for frame in F:
 U.frame_set(int(frame),subframe=frame-int(frame));dg=bpy.context.evaluated_depsgraph_get()
 total=[0,0]
 for o in subjects.values():
  m=o.evaluated_get(dg).data;v=attr(m,'calendar_subject')>.5;a=attr(m,'calendar_flight_phase')>0.
  total[0]+=int((v&~a).sum());total[1]+=int((v&a).sum());N+=len(v)
 ans[format(frame,'g')]=dict(attached_or_not_detached=total[0],airborne_or_finishing=total[1],
    visible_wings=int(sum(vis.evaluate(frame)<.5 and s.evaluate(frame)>.025 for o,vis,s,c in wings)),
    attached_visible_wings=int(sum(vis.evaluate(frame)<.5 and s.evaluate(frame)>.025 and c.evaluate(frame)>.0001 for o,vis,s,c in wings)))
print('BARE CALENDAR',len(F),'poses',N,'station dates; attached-visible winds considered separately from grounded wings',flush=True)
Path(sys.argv[-1]).write_text(json.dumps(dict(parent_sha256=h,actors=len(subjects),station_dates=N,
   source_fixtures='The committed native seasonal/flight node output fields using each original base station record. Not a full Crown particle simulation.',rows=ans),indent=2,ensure_ascii=False)+'\n')
