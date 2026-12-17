"""One living shoot-to-crown leaf opening. The same stations, original leaf length and full crown remain."""
import bpy,sys,json,hashlib,os,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
from leaf_basis import basis
D=bpy.data;S=bpy.context.scene
PARENT='3a8b4d0f507aa813e59c6046794786f4f77bb4b6'
BASE={'Yoshino-Light-Along-the-Spurs-Studio.blend':'e3a815de55a4551ef73c3a5fbaade316f97450c15b6cc3b397e9e01b21c4aba7',
      'Yoshino-Light-Along-the-Spurs-Profile.blend':'3b7ae8478bac3db4baa408c77d6a95ab780303d4386c9dede9436ff1bb8d8d56'}
BANKS={'04 • Leaf fans':35521,'06 • Whip and scaffold foliage':1398,'07 • Copper terminal flush':5,
 'Fan | alternate blades':8972,'Nurse wood | alternating serrate blades':841,'Short shoots | alternate foliage':751}
title='Yoshino · The Shape of a New Leaf'
tag='The Shape of a New Leaf | '
C='D | Serrate blades with petiole'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ptr(x):
 assert len(x.links)==1,(x.name,len(x.links));return x.links[0].from_socket
def proto():
 items=D.collections[C].objects
 assert len(items)==22 and not len(D.collections[C].children)
 a=[]
 for i,o in enumerate(sorted(items,key=lambda x:x.name)):
  assert o.type=='MESH' and o.data.vertices
  b=basis(o);lo,hi=np.array(b['aabb'])
  assert np.ptp([lo[2],hi[2]])>np.max(hi[:2]-lo[:2]) and abs(lo[2])<.006 and hi[2]>.02
  assert b['width_depth_ratio']>2.,(o.name,b)
  b.update(collection_sorted_instance_index=i,stored_mesh=o.data.name)
  a.append(b)
 return a
def change(old,spec):
 g=old.copy();g.name=tag+old.name.removeprefix('Under the Young Wood | original flight to the lawn | ')
 # Retain the exact original native graph as an editable fallback in each new master.
 old.use_fake_user=True
 g['original_breathing_leaf_bank']=old.name
 g.description='A newly emerging, already-attached blade opens across its midrib and lowers gently from its shoot. Original bank optics, seasonal dates, first/last and autumn mechanics are retained.'
 k=Nodes(g);N=g.nodes
 I=N['Instance on Points'];F=N['Map Range.005'].outputs['Result'];oldscale=ptr(I.inputs['Scale']);oldrot=ptr(I.inputs['Rotation'])
 assert oldscale.node.name=='Math.024' and oldrot.node.name=='Mix'
 assert ptr(N['Map Range.005'].inputs['Value'])==N['Math.001'].outputs[0]
 # F is the original per-seat spring expansion already driven by the season plus that seat's microclimate.
 # A smooth first flicker of area raises a folded blade; the fold disappears before full leaf size.
 begin=k.map(F,.0,.16,0.,1.,'Only a newly visible leaf can open',1080,-2260)
 exit=k.map(F,.19,.90,1.,0.,'The same blade broadens into its inherited outline',1080,-2590)
 env=k.math('MULTIPLY',begin,exit,'Only the original leaf flush',1360,-2350)
 release=N['Map Range.004'].outputs['Result']
 landed=k.math('LESS_THAN',release,1e-8,'Never redirect the original release, fall or held leaf',1360,-2690)
 env=k.math('MULTIPLY',env,landed,'Only while rooted to its original shoot',1580,-2350)
 raw_salt=N['Named Attribute.003'].outputs['Attribute']
 salt=k.math('MINIMUM',1.,k.math('MAXIMUM',raw_salt,0.,'Do not use unbounded original salt as shape',1440,-3080),'Emit one bounded developmental variation',1580,-3050)
 t=k.math('MULTIPLY_ADD',salt,.095,'One adjacent flush opens before the next',1580,-2690)
 t.node.inputs[2].default_value=.450
 halfwidth=k.math('MULTIPLY',env,t,'Narrow across the midrib, not down the petiole',1810,-2330)
 ratio=k.math('SUBTRACT',1.,halfwidth,'Retain full original length and free the width gently',2040,-2330)
 amp=k.math('MULTIPLY_ADD',salt,.118,'Variation between neighboring serrate blades',1810,-2640)
 amp.node.inputs[2].default_value=.128
 angle=k.math('MULTIPLY',env,amp,'Early spring posture measured around the original petiole seat',2050,-2640)
 # Collection Info (separate children) uses the original alphabetical object order; wrap the original selector
 # just as Instance on Points does. The source templates are already rolled, so world X is intentionally not used.
 C0=N['Collection Info'];assert C0.inputs['Collection'].default_value.name==C and C0.inputs['Separate Children'].default_value and C0.inputs['Reset Children'].default_value
 index=k.math('FLOORED_MODULO',ptr(I.inputs['Instance Index']),float(len(spec)),'Same original variant index, already wrapped by Blender',2210,-2750)
 switch=k.add('GeometryNodeIndexSwitch','Measured true width orientation of each original blade',2420,-2740)
 switch.data_type='FLOAT';switch.index_switch_items.clear()
 for t in spec:switch.index_switch_items.new()
 assert len(switch.inputs)>=len(spec)+1 and all(x.bl_idname=="NodeSocketFloat"for x in list(switch.inputs)[1:len(spec)+1])
 k.feed(index,switch.inputs['Index'])
 for i,t in enumerate(spec,1):switch.inputs[i].default_value=t['local_xy_roll_rad']
 co=k.xyz(switch.outputs[0],ratio,angle,'Measured width-direction, opening, local lift',2640,-2490)
 points=ptr(I.inputs['Points'])
 payload='new_leaf_opening_local_triplet'
 a=k.store(points,payload,co,'Carry one native opening field into each existing instance',2850,-2410,typ='FLOAT_VECTOR')
 assert a.node.inputs['Value'].type=='VECTOR' and co.type=='VECTOR'
 k.feed(a,I.inputs['Points'])
 readonly=k.attr(payload,'Each leaf carries only its own opening field',2970,-2880,typ='FLOAT_VECTOR')
 separate=k.add('ShaderNodeSeparateXYZ','Variant angle, width and petiole lift',3180,-2840);k.feed(readonly,separate.inputs[0])
 phi,w,lift=(separate.outputs[a]for a in ('X','Y','Z'))
 negate=k.math('MULTIPLY',phi,-1.,'Return to the exact original template basis',3330,-3120)
 def rotation(ax,ay,az,x,y):
  v=k.xyz(ax,ay,az,'Blade-local Euler axes only',x,y)
  n=k.add('FunctionNodeEulerToRotation','Turn about the original petiole seat',x+180,y);k.feed(v,n.inputs[0]);return n.outputs[0]
 def transform(r,s,x,y,lab):
  n=k.add('FunctionNodeCombineTransform',lab,x,y);k.feed(r,n.inputs['Rotation']);k.feed(s,n.inputs['Scale']);return n.outputs[0]
 def multiply(a,b,x,y,lab):
  n=k.add('FunctionNodeMatrixMultiply',lab,x,y);k.feed(a,n.inputs[0]);k.feed(b,n.inputs[1]);return n.outputs[0]
 left=transform(rotation(0.,0.,phi,3510,-2450),(1.,1.,1.),3920,-2450,'Return to the surveyed blade orientation')
 right=transform(rotation(0.,0.,negate,3510,-3120),(1.,1.,1.),3920,-3120,'Become aligned with that leaf’s own midrib')
 local=transform(rotation(lift,0.,0.,3510,-2750),k.xyz(w,1.,1.,'Width only; original depth and midrib length',3720,-2920),3920,-2750,'The same blade broadens and settles')
 c=multiply(local,right,4140,-2940,'Open the blade around its petiole')
 c=multiply(left,c,4360,-2800,'Respect the native variant’s natural roll')
 matrix=k.add('GeometryNodeInstanceTransform','Original wind/translation/rotation/scale retained',4370,-2410).outputs[0]
 c=multiply(matrix,c,4580,-2750,'Keep the original world seat')
 active=k.math('LESS_THAN',w,.99999995,'Apply only for a truly unfolding leaf',4580,-2980)
 active=k.math('MULTIPLY',active,readonly.node.outputs['Exists'],'A missing dressing field never alters an old instance',4770,-3030)
 stage=k.add('GeometryNodeSetInstanceTransform','A temporary leaf shape at the original branch station',4800,-2570)
 targets=[e.to_socket for e in I.outputs[0].links];assert targets
 k.feed(I.outputs[0],stage.inputs['Instances']);k.feed(active,stage.inputs['Selection']);k.feed(c,stage.inputs['Transform'])
 for sink in targets:k.feed(stage.outputs[0],sink)
 return g
def author(dest=None):
 src=Path(D.filepath);assert sha(src)==BASE[src.name]
 frame,sub,camera=S.frame_current,S.frame_subframe,S.camera
 spec=proto();r=[];groups={}
 for n,count in BANKS.items():
  o=D.objects[n];assert len(o.data.vertices)==count
  mod=next(p for p in o.modifiers if p.type=='NODES'and p.node_group)
  old=mod.node_group
  assert 'Math.024'in old.nodes and 'Yoshino • 07' in old.name or old.name.startswith('Under the Young Wood | original flight to the lawn | ')
  if old.name not in groups:groups[old.name]=change(old,spec)
  mod.node_group=groups[old.name]
  r.append(dict(bank=n,parent_graph=old.name,new_graph=mod.node_group.name,source_points=count))
 S.frame_set(frame,subframe=sub);S.camera=camera;bpy.context.view_layer.update()
 dic=dict(title=title,source_commit=PARENT,input_sha256=BASE[src.name],previous_master=src.name,
   altered_bank_stations=r,untouched_renewal_bank='Renewal | petioles and blades',native_original_templates=spec,
   active='Existing local spring scale / original no-release state. Width only, length and thickness preserved; original wind retained with a temporary local posture lift.',
   scope='A stylized unfolding pose informed by Yoshino leaf stages. It is not a petal edit, new geometry source, structural or collision solver.')
 if dest:
  assert not dest.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,check_existing=False)
  dic.update(output_file=dest.name,output_bytes=dest.stat().st_size,output_sha256=sha(dest))
 return dic
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 if a[0]=='pilot':
  r=author();Path(a[1]).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  print('YOSHINO LEAF PILOT IN MEMORY',sum(v['source_points']for v in r['altered_bank_stations']),flush=True)
  
 elif a[0]=='save':
  r=author(Path(a[1]));p=Path(a[2]);assert not p.exists();p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  print('YOSHINO LEAF NATIVE SAVED',a[1],flush=True)
