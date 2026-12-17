"""Connect native cohort age to small-branch bark without touching any living geometry."""
from pathlib import Path
import sys,json,hashlib,bpy
P=Path(sys.argv[sys.argv.index('--')+1]);P.mkdir(parents=True,exist_ok=True)
H='163c9ae17fc0fee89a84b66b22e8db44f4d61143087aad374106f763f2667b0d'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==H
A='Wood record · years from this branch birth'
OLD=bpy.data.materials['Bark • cinnamon shoot']
M=OLD.copy();M.name='Bark • Wood remembers its summers'
assert M.node_tree.as_pointer()!=OLD.node_tree.as_pointer()
N,L=M.node_tree.nodes,M.node_tree.links
pr=next(o for o in N if o.type=='BSDF_PRINCIPLED')
src=pr.inputs['Base Color'].links[0].from_socket
F=N.new('NodeFrame');F.label='Periderm remembers the branch’s own summers'
def n(t,a,x,y):
 q=N.new(t);q.name=q.label=a;q.parent=F;q.location=(x,y);q.width=197;return q
def v(pin,x):
 if isinstance(x,bpy.types.NodeSocket):L.new(x,pin)
 else:pin.default_value=x
att=n('ShaderNodeAttribute','Age read from this actual branch',0,0)
att.attribute_name=A
r=n('ShaderNodeMapRange','Young warm cortex gradually weathers',248,0);r.interpolation_type='SMOOTHERSTEP';r.clamp=True
for p,x in zip(r.inputs[:5],(att.outputs['Fac'],1.15,6.4,0.,.83)):v(p,x)
gray=n('ShaderNodeRGBToBW','Preserve the old lit and shaded pattern',247,265)
L.new(src,gray.inputs[0])
dim=n('ShaderNodeMixRGB','Smooth gray-brown bark, not a white coat',475,255);dim.blend_type='MULTIPLY'
dim.inputs[0].default_value=1.
L.new(gray.outputs[0],dim.inputs[1]);dim.inputs[2].default_value=(.99,1.014,1.045,1.)
t=n('ShaderNodeMixRGB','The old texture through every year',705,15)
for p,x in zip(t.inputs,(r.outputs[0],src,dim.outputs[0])):v(p,x)
L.new(t.outputs[0],pr.inputs['Base Color'])
F.location=(1920,-815)
records=[]
for prefix,tag in [('Field','01'),('Profile','04')]:
 s=next(q for q in bpy.data.scenes if q.name.startswith(tag))
 for actor,modifier in [('Feather shoots','First laterals'),('Spur wood','Age and habit')]:
  o=s.objects[prefix+' / '+actor]; mod=o.modifiers[modifier];g=mod.node_group
  assert g.nodes['Bud wood'].inputs['Material'].default_value==OLD
  g.use_fake_user=True
  C=g.copy();C.name=prefix+' / '+actor+' • inherited bark with living years';mod.node_group=C
  assert C.animation_data.action==g.animation_data.action
  N,L=C.nodes,C.links
  F=N.new('NodeFrame');F.label='Exact existing branch clock writes its own bark age'
  def m(name,operation,a,b,x,y):
   q=n('ShaderNodeMath',name,x,y);q.operation=operation
   v(q.inputs[0],a);v(q.inputs[1],b);return q.outputs[0]
  clock=n('GeometryNodeInputSceneTime','Do not change the legacy preview chapters',0,-245)
  allowed=m('Chronological tree only','GREATER_THAN',clock.outputs['Frame'],1144.5,225,-245)
  pos=m('Old elapsed time, ten units per growing year','MULTIPLY',N['Established time'].outputs[0],.1,0,5)
  mask=m('Native elapsed age on this shoot','MULTIPLY',pos,allowed,460,-45)
  store=n('GeometryNodeStoreNamedAttribute','Same topology: tag fine wood before mesh-to-curve',695,0)
  store.domain='POINT';store.data_type='FLOAT';store.inputs['Name'].default_value=A
  old=N['Individual shoots'].inputs['Mesh'].links[0].from_socket
  L.new(old,store.inputs['Geometry']);L.new(mask,store.inputs['Value'])
  L.new(store.outputs['Geometry'],N['Individual shoots'].inputs['Mesh'])
  N['Bud wood'].inputs['Material'].default_value=M
  F.location=(-600,-1250)
  records.append(dict(scene=s.name,actor=o.name,original_group=g.name,additive_group=C.name,source_points=len(o.data.vertices)))
note=bpy.data.texts.new('Magnolia | Each Branch Keeps Its Years')
note.write('The existing four feeder and spur wood carriers read their own original birth dates, not the age of the whole tree. The youngest wood keeps the old cinnamon. Once older, the same relief and mottling ease toward smoother gray-brown tones like the larger established wood. This changes small-branch surface coloration only. Original tip positions, geometry, clocks, buds, fruit, leaves, first winter litter, older bark, materials, cameras and published source stay exact. This is an authored transition, not empirical bark colour vs age.')
bpy.context.window.scene=next(q for q in bpy.data.scenes if q.name.startswith('01'))
bpy.context.scene.frame_set(9539)
bpy.context.preferences.filepaths.save_version=0
out=P/'Magnolia-Each-Branch-Keeps-Its-Years.blend';assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
(P/'authoring.json').write_text(json.dumps(dict(parent_SHA256=H,parent_commit='3a8b4d0f507aa813e59c6046794786f4f77bb4b6',master_SHA256=sha(out),master_bytes=out.stat().st_size,
 source_author_SHA256=sha(__file__),attribute=A,protected_legacy_before_frame=1145,young_material_protected_through_local_year=1.15,full_response_at_cohort_year=6.4,
 affected_carriers=records,Blender=bpy.app.version_string),ensure_ascii=False,indent=2)+'\n')
