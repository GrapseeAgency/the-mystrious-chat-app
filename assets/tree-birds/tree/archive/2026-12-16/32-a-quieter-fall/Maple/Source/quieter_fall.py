"""Shorten individual adult leaf flights without changing their original arrival relay."""
from pathlib import Path
import bpy,sys,json,hashlib,math
sys.dont_write_bytecode=True
A=Path(__file__).resolve().parent;sys.path.insert(0,str(A))
from first_green_utils import D,new,attach
NS='Maple | A Quieter Fall · '
BASE='73aa1ea3367459f4d8f8e1760c53c0b799ac7b00475172cbe8b2b0eb39abf6b8'
COMMIT='37b14f849f64bb164f95baa200b21bbce972e0bd'
ON=2469
PHASE='QUIET | Keep the own landing time'
T=Path(bpy.data.filepath);S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin']
def attr_of(s):
 q=s.node
 if q.bl_idname=='GeometryNodeInputNamedAttribute'and not q.inputs['Name'].is_linked:return q.inputs['Name'].default_value
def match(g):
 for n in g.nodes:
  if n.bl_idname!='ShaderNodeMapRange' or not n.inputs['Value'].is_linked or not n.inputs['From Max'].is_linked:continue
  a=n.inputs['Value'].links[0].from_socket;d=n.inputs['From Max'].links[0].from_socket
  if attr_of(d)!='float_days' or getattr(a.node,'operation',None)!='SUBTRACT':continue
  if not a.node.inputs[1].is_linked or attr_of(a.node.inputs[1].links[0].from_socket)!='abscission':continue
  assert n.clamp and n.inputs['From Min'].default_value==0. and n.inputs['To Min'].default_value==0. and n.inputs['To Max'].default_value==1.
  yield n,a,d
def latest(g):
 hits=list(match(g));assert len(hits)==1,(g.name,len(hits))
 return hits[0]
def make(original,j):
 g=original.copy();g.name=NS+'Retimed leaf flight %02d'%j
 q,a,d=latest(g)
 y=q.location.y-520; x=q.location.x-3500
 seq=0
 def n(kind,tag):
  nonlocal seq
  label='QUIET | '+tag;R=new(g,kind,label,x+186*(seq//4),y-228*(seq%4));seq+=1;return R
 def m(k,a,b,label):
  q=n('ShaderNodeMath',label);q.operation=k;attach(g,q,0,a);attach(g,q,1,b);return q.outputs[0]
 def f(key,fmt,tag):
  q=n('GeometryNodeInputNamedAttribute',tag);q.data_type=fmt;q.inputs['Name'].default_value=key
  return q.outputs['Attribute']
 def switch(t,low,high,tag):
  q=n('GeometryNodeSwitch',tag);q.input_type='FLOAT';attach(g,q,'Switch',t);attach(g,q,'False',low);attach(g,q,'True',high)
  return q.outputs[0]
 h0=f('landing_delta','FLOAT_VECTOR','Retain the native station to original landing height')
 w=n('ShaderNodeSeparateXYZ','Beneath its own leaf')
 attach(g,w,0,h0)
 h=m('MULTIPLY',w.outputs['Z'],-1.,'Original drop height, not the current gust')
 h=m('MAXIMUM',h,.0,'Above its own moss seat')
 h=m('MINIMUM',m('MULTIPLY',h,1./4.18,'Normalize to the original grown canopy'),1.,'No runaway flight at one high tip')
 hf=m('POWER',h,.68,'Upper foliage has more air beneath it')
 sc=f('sway','FLOAT','Retain the leaf’s own phase')
 sc=m('ADD',m('MULTIPLY',m('SINE',m('ADD',sc,.71,'Different nearby leaf faces'),None,'Small aerodynamic variety'),.034,'Keep the same visible wavering'),.034,'Slight variation rather than uniform fall')
 longest=m('ADD',m('MULTIPLY',hf,.344,'Some high leaves still drift longer'),.414,'Low leaf little time in air')
 ratio=m('ADD',longest,sc,'The native leaf sites retain different flight fractions')
 dur=m('MINIMUM',d,m('MAXIMUM',m('MULTIPLY',d,ratio,'Use its own original flight duration'),2.5,'A soft floor for the shortest readable descent'),'Never increase native airborne time')
 delta=m('SUBTRACT',d,dur,'Start later by exactly the removed flight time')
 age=m('SUBTRACT',a,delta,'Never lift a blade before its own autumn separation')
 clock=n('GeometryNodeInputSceneTime','The same native life, not a new calendar').outputs['Frame']
 use=m('GREATER_THAN',clock,ON-.5,'Only the three established autumns')
 phaseage=switch(use,a,age,'Existing or height-aware flight age')
 phasewidth=switch(use,d,dur,'Existing or height-aware transit length')
 assert len(q.outputs['Result'].links)>=1
 # The existing cut-off, calendar, landing sheet and show/hide graph
 # remain wired to their original elapsed time and arrival. Only the
 # geometric progression of this design's own descent is retimed.
 attach(g,q,'Value',phaseage);attach(g,q,'From Max',phasewidth)
 g['quiet_old_flight_group']=original.name
 g['quiet_native_map_range']=q.name
 g['quiet_height_source']='landing_delta.Z as the signed original world height proxy, clamped at zero'
 g['quiet_duration_signal']=dur.node.name
 g['quiet_delay_signal']=delta.node.name
 g['quiet_effective_uses_exact_original_arrival']=True
 g['quiet_first_native_frame']=ON
 original.use_fake_user=True
 return g,dict(base=original.name,branch=g.name,node=q.name,old_elapsed=a.node.name,old_duration=d.node.name,new_duration=dur.node.name,latency=delta.node.name,
  release_anchor_source='original foliage input positions',landing_threshold_related_wires=[(z.to_node.name,z.to_socket.name)for z in a.links])
def main():
 source,out,report=map(Path,sys.argv[sys.argv.index('--')+1:])
 h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
 assert h(T)==BASE and not out.exists()
 survey=json.loads(source.read_text());assert survey['master_sha256']==BASE
 scenes=[(s.name,s.frame_current,s.camera.name if s.camera else None,s.frame_end,
          [(v.name,v.use)for v in s.view_layers])for s in D.scenes]
 tracks=D.scenes['Maple | One continuous life'].sequence_editor.sequences
 shots=[(e.scene.name,e.scene_camera.name,e.frame_final_start,e.frame_final_end)for e in sorted(tracks,key=lambda r:r.frame_start)]
 assert len(scenes)==3 and [r[2:]for r in shots]==[(1,168),(168,3288)]
 actors=[];groups={}
 for name,row in survey['banks'].items():
  obj=D.objects[name]
  if obj.name not in S.objects:continue
  for z in obj.modifiers:
   if z.type!='NODES'or not z.node_group:continue
   g=z.node_group;tpl=list(match(g))
   if not tpl:continue
   if 'Windrows' in g.name or 'keep dormant buds only' in g.name:continue
   if g.name not in groups:
    ng,rec=make(g,len(groups)+1);groups[g.name]=(ng,rec)
   ng,rec=groups[g.name];z.node_group=ng
   actors.append(dict(actor=obj.name,role=z.name,original_point_count=len(obj.data.vertices),old_group=g.name,new_group=ng.name,
     old_sources=list(obj.data.attributes.keys())))
 assert actors and len(groups)<8
 for key in ('Acer | yearly flush · flutter · release · winter buds','Windrows | memory of the last leaf'):
  assert key in D.node_groups
 assert all(x['new_group']!='Windrows | memory of the last leaf'for x in actors)
 expected=sum(x['original_point_count']for x in actors)
 assert expected>20000
 R=dict(parent_sha256=BASE,parent_main_commit=COMMIT,scene_scope=S.name,original_camera_settings=scenes,
    original_native_strips=shots,adult_flight_begins_at_frame=ON,point_count=expected,actors=actors,
    groups=[p[1]for p in groups.values()],baseline_survey=h(source),original_ground_graph='Windrows | memory of the last leaf',
    scope='Native adult leaf descent progression only; previous landing clock, ground endpoints, leaf IDs, growth, optics, seedling, flowers, wing seeds and original leaf assignment untouched.')
 S['quiet_fall_parent_sha256']=BASE
 D.texts.new(NS+'Editable native flight ledger').from_string(json.dumps(R,ensure_ascii=False,separators=(',',':')))
 D.texts.new(NS+'Start here').from_string('''The adult maple no longer holds so many short flights in the same red sheet. Lower leaves reach their already-authored landing quickly, while high and oblique blades still have room to turn. Every existing blade still lands where and when it already did. The original stems, colours, camera, landscape, seedling and other seasonal work remain. Circumstances within the original air field are stylized, not a measured wind or collision simulation.''')
 D.texts.new(NS+'quieter_fall.py').from_string((A/'quieter_fall.py').read_text())
 assert [(s.name,s.frame_current,s.camera.name if s.camera else None,s.frame_end,[(v.name,v.use)for v in s.view_layers])for s in D.scenes]==scenes
 bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
 bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
 report.write_text(json.dumps(R,ensure_ascii=False,indent=2))
 print('QUIET AUTHOR SAVED',out.stat().st_size,len(actors),len(groups),expected,flush=True)
if __name__=='__main__':main()
