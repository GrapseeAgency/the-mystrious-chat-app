"""Read native spring carrier windows and exact older wind curves; does not save a Blender scene."""
from pathlib import Path
import bpy,sys,re,json,hashlib,numpy as np
D=bpy.data;W=bpy.context.window;P=Path(D.filepath)
with P.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h=='45bc4934776d60f28b9d35c9a517501a6db7dd6ee047fd58795db29a8d46fdb4'
S=D.scenes['Maple | Between the Lobes'];L=S.view_layers['Maple portrait · first fork to crown'];C=D.objects['Acer | higher resolution sway · leeward shoulder']
visible=set()
def visit(l,parent=True):
 ok=parent and not(l.exclude or l.collection.hide_render)
 if ok: visible.update(l.collection.objects)
 for c in l.children:visit(c,ok)
visit(L.layer_collection)
def fc(o,path,i=0):
 a=o.animation_data
 return None if not a or not a.action else a.action.fcurves.find(path,index=i)
def mod(o):return [(m.name,m.type,m.object.name if m.type=='LATTICE'and m.object else m.node_group.name if m.type=='NODES'and m.node_group else None)for m in o.modifiers]
subjects={};wings=[];significant=[];other=[]
for o in S.objects:
 if o in visible and (re.search(r'blossom|calyx|coral|anther|pedicel|peduncle|flower|nutlet|paired samara|^Windborne',o.name,re.I)):
  if re.search(r'^Windborne',o.name):
   vis=fc(o,'hide_render');sz=fc(o,'scale');constraint=fc(o,'constraints["On the pedicel until release"].influence')
   if vis and sz and constraint:wings.append((o,vis,sz,constraint));continue
  if o.type in ('MESH','CURVE','EMPTY'):
   significant.append(dict(name=o.name,ty=o.type,old_hidden=o.hide_render,collections=[c.name for c in o.users_collection],n=len(o.data.vertices)if o.type=='MESH'else None,
      parent=o.parent.name if o.parent else None,rel=[(c.name,c.type,getattr(c,'target',None).name if getattr(c,'target',None) else None)for c in o.constraints],mods=mod(o),
      shapes=[k.name for k in o.data.shape_keys.key_blocks]if o.type=='MESH'and o.data.shape_keys else [],scale_has_clock=bool(fc(o,'scale'))))
 for s in ('After the Rain | New summer axils','Under Silver Wood | New summer axils','Under Silver Wood | Paired leaves after the second winter','Acer | renewal on source sockets','Acer | annual wood','Opposite | scales','Under Silver Wood | Last bough','Silver Wood |'):
  if o.name.startswith(s):
   other.append(dict(visible_in_portrait=o in visible,name=o.name,mesh=o.type=='MESH',old_hidden=o.hide_render,mods=mod(o),parent=o.parent.name if o.parent else None));break
assert len(wings)==90,(len(wings),[x[0].name for x in wings[:4]])
# Copy only the already-registered point carriers in a temporary in-memory audit scene.
U=D.scenes.new('Unsaved audit of spring leaf and seed season gates');W.scene=U;maps={}
ledger=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
for row in ledger['actors']:
 o=S.objects[row['actor']];src=o.modifiers[row['modifier']].node_group
 if src.name not in maps:
  gr=src.copy();gr.is_modifier=True
  node=gr.nodes['Current cohort · never realize'];out=next(q for q in gr.nodes if q.type=='GROUP_OUTPUT'and q.is_active_output)
  p=node.inputs['Points'].links[0].from_socket
  for label,x in (('survey_visible',node.inputs['Selection'].links[0].from_socket),('survey_detached',gr.nodes['Detach and settle'].outputs['Result'])):
   n=gr.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type='FLOAT';n.domain='POINT';n.inputs['Name'].default_value=label
   gr.links.new(p,n.inputs['Geometry']);gr.links.new(x,n.inputs['Value']);p=n.outputs['Geometry']
  gr.links.new(p,next(i for i in out.inputs if i.type=='GEOMETRY'));maps[src.name]=gr
 q=D.objects.new('Unsaved spring census '+o.name,o.data);U.collection.objects.link(q);q.modifiers.new('Measure original release and birth gates','NODES').node_group=maps[src.name];subjects[o.name]=q
assert len(subjects)==12
D0=sorted(set([760,2824,2846,2850,2868,2897,2972,3004,3026,3039,3041,3064,*range(2851,2868),*range(3028,3040)]))
tracks=[]
for row in significant:
 o=S.objects[row['name']];tracks.append((row,o,fc(o,'scale'),fc(o,'hide_render')))
print('SPRING PROBE START',len(D0),len(tracks),flush=True)
result={};N=0
for frame in D0:
 U.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();ct=[0,0]
 for o in subjects.values():
  m=o.evaluated_get(dg).data;n=len(m.vertices);a=np.empty(n,'f');b=np.empty(n,'f')
  m.attributes['survey_visible'].data.foreach_get('value',a);m.attributes['survey_detached'].data.foreach_get('value',b)
  act=a>.5;air=b>0.;ct[0]+=int(np.count_nonzero(act&~air));ct[1]+=int(np.count_nonzero(act&air));N+=n
 attached=[o.name for o,hf,sf,cf in wings if hf.evaluate(frame)<.5 and sf.evaluate(frame)>.025 and cf.evaluate(frame)>.0001]
 wo={}
 for row,o,sf,hf in tracks:
  s=sf.evaluate(frame)if sf else o.scale.x;hid=bool(hf.evaluate(frame)>.5)if hf else row['old_hidden']
  if s>.025 and not hid:wo[o.name]=round(s,4)
 result[str(frame)]=dict(attached_leaves=ct[0],detached_or_finishing=ct[1],attached_wing_count=len(attached),flower_carriers=wo)
 if frame in (2850,2856,2862,2868,3026,3039,3041,3048): print('SPRING',frame,ct,len(attached),sum(n.startswith('Calyx ') for n in wo),flush=True)
A=C.data.shape_keys.animation_data.action
rec=dict(parent_commit='cc33c5fe457f1102639bda72dd235e2b9e05622b',parent_sha256=h,station_dates=N,frames=result,reproductive_objects=significant,source_details=other,
 support_motion=[dict(path=q.data_path,last=float(q.keyframe_points[-1].co.x),at=[float(q.evaluate(t))for t in (2846,2856,2862,3026,3039,3045)])for q in A.fcurves])
Path(sys.argv[-1]).write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n')
print('SPRING NATIVE SOURCE',len(D0),N,len(significant),'cage users',sum(any(m.type=='LATTICE' and m.object==C for m in o.modifiers) for o in S.objects),flush=True)
