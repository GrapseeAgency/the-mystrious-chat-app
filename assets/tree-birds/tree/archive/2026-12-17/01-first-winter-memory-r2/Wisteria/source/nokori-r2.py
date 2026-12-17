"""Re-author the documented first-winter carry in the exact published Yuragi.
This is Nokori R2, not a recovery of the unavailable original binary.
"""
import bpy,hashlib,json,os,math,numpy as np
from pathlib import Path
from mathutils import Matrix
D=bpy.data;s=bpy.context.scene
plan=json.loads(Path(__file__).with_name('nokori-plan.json').read_text())
base=Path(D.filepath)
with base.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==plan['parent_sha256'] and s.name.startswith('Yuragi •')
nosave=os.environ.get('NOSAVE')=='1'
target=Path(os.environ.get('TARGET','Wisteria-Nokori-R2.blend'))
report=Path(os.environ.get('AUTHOR','nokori-author.json'))
assert nosave or not target.exists()
f0=s.frame_current
P=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
ids=plan['subjects'];native={n:D.objects[n] for n in ids}
collection=D.collections.new('13  /  Nokori · first winter on the ground')
s.collection.children.link(collection)
clocks=None;hold_mats={};verified={}
def array(c):
 p=np.empty(3*len(c),'f');c.foreach_get('co',p)
 return p.reshape(-1,3)
def xyz(data,mat):
 t=np.asarray(mat,dtype='d')
 return data.astype('d')@t[:3,:3].T+t[:3,3]
def motion_hash(m):
 h=hashlib.sha256()
 for fc in sorted(m.fcurves,key=lambda k:(k.data_path,k.array_index)):
  h.update(repr((fc.data_path,fc.array_index,fc.extrapolation,fc.mute)).encode())
  for key in fc.keyframe_points:
   h.update(np.asarray([*key.co,*key.handle_left,*key.handle_right],dtype='<f4').tobytes())
   h.update(str((key.interpolation,key.handle_left_type,key.handle_right_type)).encode())
 return h.hexdigest()
def read_gate(o,t):
 return o.animation_data.action.fcurves.find('hide_render').evaluate(float(t))>.5
def view_state(o):
 return [(m,bool(m.show_viewport),m.levels if m.type=='SUBSURF' else None)for m in o.modifiers]
def restore(states):
 for m,was,lv in states:
  m.show_viewport=was
  if lv is not None:m.levels=lv
 bpy.context.view_layer.update()
def render_geometry(o):
 st=view_state(o)
 try:
  for m,was,lv in st:
   m.show_viewport=m.show_render
   if lv is not None:m.levels=m.render_levels
  bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  x=o.evaluated_get(g)
  return array(x.data.vertices),x.matrix_world.copy(),tuple(x.color),len(x.data.polygons)
 finally:restore(st)
def settled_base(o):
 old=view_state(o)
 try:
  for m,was,lv in old:m.show_viewport=False
  bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  e=o.evaluated_get(g)
  return D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=g),e.matrix_world.copy(),tuple(e.color)
 finally:restore(old)
def fixed_down(group):
 original=[node for node in group.nodes if node.bl_idname=='GeometryNodeInputSceneTime']
 assert len(original)==1
 g=group.copy();g.name='Nokori · original cuticle evaluated at rest';g.is_modifier=True
 port=g.interface.new_socket(name='Settled native day',in_out='INPUT',socket_type='NodeSocketFloat')
 p=next(node for node in g.nodes if node.type=='GROUP_INPUT')
 q=next(node for node in g.nodes if node.bl_idname=='GeometryNodeInputSceneTime')
 out=list(q.outputs['Frame'].links)
 assert out and not list(q.outputs['Seconds'].links)
 for e in out:
  neighbour=e.to_socket;g.links.remove(e)
  g.links.new(p.outputs['Settled native day'],neighbour)
 g.nodes.remove(q)
 return g,port.identifier
def wrap_material(old):
 if old in hold_mats:return hold_mats[old]
 assert old is not None and old.use_nodes
 m=old.copy();m.name='Nokori · weathered '+old.name
 tr=m.node_tree;N=tr.nodes
 layer=next(o for o in N if o.type=='OUTPUT_MATERIAL'and o.is_active_output)
 link=tr.links.new;surface=layer.inputs['Surface']
 assert surface.is_linked
 src=surface.links[0].from_socket;tr.links.remove(surface.links[0])
 def add(kind,tag,pos):
  q=N.new(kind);q.label=tag;q.location=pos;return q
 def fn(op,a,b,pos,tag):
  q=add('ShaderNodeMath',tag,pos);q.operation=op
  for i,v in enumerate((a,b)):
   if hasattr(v,'node'):link(v,q.inputs[i])
   else:q.inputs[i].default_value=v
  return q.outputs[0]
 tex=add('ShaderNodeTexCoord','Positions on this one settled leaf',(-850,-700))
 a=add('ShaderNodeTexNoise','Uneven wear along the surface',(-650,-650))
 b=add('ShaderNodeTexNoise','Smaller brittle edges',(-650,-940))
 for q,v,dt in ((a,7.25,2.1),(b,24.3,1.9)):
  q.noise_dimensions='3D';q.inputs['Scale'].default_value=v
  q.inputs['Detail'].default_value=dt;q.inputs['Roughness'].default_value=.65
  link(tex.outputs['Generated'],q.inputs['Vector'])
 coarse=fn('MULTIPLY',a.outputs['Fac'],.70,(-414,-630),'Coarse mottling')
 fine=fn('MULTIPLY',b.outputs['Fac'],.30,(-414,-800),'Fine mottling')
 w=fn('ADD',coarse,fine,(-225,-690),'Same weathered areas on every pose')
 tougher=any(x in old.name.casefold() for x in ('petiol','rachis','stalk','vein','axis','midrib','stipe'))
 w=fn('MULTIPLY',w,.63,(-65,-690),'Variation without a hard edge')
 w=fn('ADD',w,.225 if tougher else .125,(100,-680),'Slower stem tissue' if tougher else 'Thin leaf tissue')
 info=add('ShaderNodeObjectInfo','Native colour and independent wear amount',(-650,-350))
 assert 'Alpha' in info.outputs
 age=fn('SUBTRACT',1.,info.outputs['Alpha'],(-480,-350),'Weathering starts from zero')
 edge=fn('MULTIPLY',age,1.16,(-320,-350),'Age progresses individually')
 edge=fn('ADD',edge,-.075,(-145,-350),'Full first pose, zero at endpoint')
 pt=fn('SUBTRACT',w,edge,(268,-580),'A ragged shoreline, not scale loss')
 mask=add('ShaderNodeMapRange','Narrow soft edge',(440,-565))
 mask.clamp=True;mask.interpolation_type='SMOOTHSTEP'
 link(pt,mask.inputs['Value']);mask.inputs['From Min'].default_value=-.032;mask.inputs['From Max'].default_value=.032
 trn=add('ShaderNodeBsdfTransparent','Open cracks in the dry blade',(420,-300))
 mx=add('ShaderNodeMixShader','Dry material persists around the cracks',(725,-115))
 link(mask.outputs['Result'],mx.inputs[0]);link(trn.outputs[0],mx.inputs[1]);link(src,mx.inputs[2])
 link(mx.outputs[0],surface)
 m['Nokori · donor original material']=old.name;m['Nokori · tougher tissue']=tougher
 m['Nokori · alpha inherited at handoff then encodes dryness']=True
 hold_mats[old]=m
 return m
def shade(o,f,cols):
 o.color=cols;o.keyframe_insert('color',frame=f,group='Weathering, never uniform shrink')
def flip(o,k,when,value):
 setattr(o,k,value);o.keyframe_insert(k,frame=when,group='Only after the camera sees no tissue')
for index,(n,row) in enumerate(ids.items()):
 impact,t,old_clear,next_live,d0,d1,d2,done=row
 assert impact<t<old_clear<169<=d0<d1<d2<done
 o=native[n]
 assert o.parent is None and not o.constraints and 'Ibuki attachment intervals'in o
 assert int(o['Ibuki contact'])==impact and not read_gate(o,t) and read_gate(o,old_clear)
 rel=int(o['Ibuki release']);assert rel<impact
 old_action=o.animation_data.action;old_hash=motion_hash(old_action)
 assert not o.animation_data.drivers
 s.frame_set(t)
 r,M,col,F=render_geometry(o)
 q,C,col0=settled_base(o);base_points=len(q.vertices)
 q.name='Nokori · held local leaf cage %02d'%(index+1)
 assert np.max(np.abs(np.array(col)-np.array(col0)))<1e-6 and col[3]==1.
 clone=o.copy();clone.name='Nokori · rested leaf %02d'%(index+1)
 clone.animation_data_clear();clone.parent=None;clone.data=q
 for prop in list(clone.keys()):del clone[prop]
 collection.objects.link(clone);clone.matrix_parent_inverse=Matrix.Identity(4)
 clone.delta_location=(0,0,0);clone.delta_rotation_euler=(0,0,0);clone.delta_rotation_quaternion=(1,0,0,0);clone.delta_scale=(1,1,1)
 clone.matrix_world=M;clone.color=col;clone.hide_viewport=False;clone.hide_render=False
 for mod in clone.modifiers:
  if mod.name.startswith('Sprig · Growing down'):
   if clocks is None:clocks=fixed_down(mod.node_group)
   mod.node_group=clocks[0];mod[clocks[1]]=float(t)
 bpy.context.view_layer.update()
 R,N,co2,F2=render_geometry(clone)
 assert r.shape==R.shape and F==F2 and np.max(np.abs(R-r))<.0000002,(n,len(R),len(r),F,F2)
 error=float(np.linalg.norm(xyz(R,N)-xyz(r,M),axis=1).max()*1e3)
 assert error<.0005,(n,error)
 leaf_low=float((xyz(R,N)[:,2].min()-.018)*1000.)
 assert leaf_low>=-.1,(n,leaf_low)
 for j,mat in enumerate(tuple(q.materials)):q.materials[j]=wrap_material(mat)
 clone['Nokori · real first autumn donor']=n;clone['Nokori · old release']=rel
 clone['Nokori · exact impact']=impact;clone['Nokori · settled handoff']=t
 clone['Nokori · fully transparent']=done;clone['Nokori · holder hidden']=done+3
 for prop in ('hide_viewport','hide_render'):
  for k,val in ((1,True),(t,False),(done+3,True)):flip(clone,prop,k,val)
 shade(clone,t,col)
 c=np.asarray(col[:3],dtype='d');i=index%3
 keys=[(d0,c*(np.asarray((.68,.61,.52))+.036*i)+np.asarray((.020,.010,.004)),.97),
       (d1,c*(np.asarray((.51,.45,.37))+.027*i)+np.asarray((.018,.009,.003)),.68),
       (d2,c*(np.asarray((.38,.30,.23))+.022*i)+np.asarray((.014,.007,.003)),.25),
       (done,c*np.asarray((.30,.24,.17))+np.asarray((.010,.006,.002)),0.)]
 for date,rgb,alpha in keys:shade(clone,date,(*[float(x)for x in rgb],alpha))
 for fc in clone.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   k.interpolation='CONSTANT'if fc.data_path.startswith('hide_')else 'BEZIER'
   if k.interpolation=='BEZIER':k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 old_action.use_fake_user=True
 o.animation_data.action=old_action.copy();o.animation_data.action.name='Nokori · only ground visibility / '+n
 o['Nokori · exact stored original action']=old_action.name
 o['Nokori · held litter object']=clone.name
 for prop in ('hide_render','hide_viewport'):
  fc=o.animation_data.action.fcurves.find(prop)
  assert fc is not None and fc.evaluate(t)<.5 and fc.evaluate(old_clear)>.5
  k=fc.keyframe_points.insert(t,1.,options={'FAST'});k.interpolation='CONSTANT';fc.update()
 assert old_hash==motion_hash(old_action)
 verified[n]=dict(holder=clone.name,handoff=t,launch=rel,impact=impact,old_clear=old_clear,source_living_return=next_live,
     inherited_action=old_action.name,inherited_action_sha256=old_hash,frozen_leaf_cage_points=base_points,
     exact_donor_render_vertices=len(r),old_render_faces=F,render_handoff_error_mm=error,held_floor_clearance_mm=leaf_low,
     first_dimming=d0,weathering_middle=[d1,d2],exact_all_material_zero=done,render_gate_off=done+3,original_colour=list(col))
assert len(verified)==5 and clocks is not None
review=next(sc for sc in D.scenes if sc.name.startswith('Hibiki |'))
assert len(review.sequence_editor.sequences)==3 and all(a.scene==s for a in review.sequence_editor.sequences)
s.name='Nokori R2 • Japanese wisteria';review['Hibiki · native source']=s.name
s['Nokori · exact Yuragi main']=plan['parent_main'];s['Nokori · exact Yuragi source SHA256']=sha
s['Nokori · first autumn leaf donors preserved']=len(verified)
s['Nokori · R2 provenance']='Faithful new revision authored from exact published Yuragi. The earlier Nokori binary was unavailable.'
s.render.filepath='//renders/Nokori-R2-'
D.texts.new('00 · Nokori R2 | What winter leaves').write("""Re-authored from exact Yuragi on verified main. This is not the earlier lost
binary. Five old leaves keep their physical seats and original shape after
the first autumn. They remain beneath the new green and fade in differing
dry patches rather than collapse in scale. Original flight, contact, wood,
bloom and growing actions remain in this editable. The whole native clock
is unchanged; decomposition is authored continuity, not measured rates.
""")
D.texts.new('Nokori R2 · author.py').write(Path(__file__).read_text())
D.texts.new('Nokori R2 · plan.json').write(json.dumps(plan,ensure_ascii=False,indent=2))
s.frame_set(f0);bpy.context.view_layer.update()
if not nosave:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
report.write_text(json.dumps(dict(parent_sha256=sha,nosave=nosave,selected_leaf_count=len(verified),material_clone_count=len(hold_mats),
   render_settings_verified=verified,stock_blender=bpy.app.version_string,revision='Nokori R2, not recovered prior master'),
   ensure_ascii=False,indent=2)+'\n')
print('NOKORI R2 AUTHORED',len(verified),len(hold_mats),nosave,[(n,q['exact_donor_render_vertices'],q['frozen_leaf_cage_points'],q['render_handoff_error_mm']) for n,q in verified.items()],flush=True)
