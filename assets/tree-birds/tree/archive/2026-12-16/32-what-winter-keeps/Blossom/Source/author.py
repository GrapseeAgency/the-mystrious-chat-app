"""A native late-autumn handoff on the exact Air in the Branches scenes."""
import bpy,sys,hashlib,json,math,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from donors import raw,BANKS,FRAME,TEMPLATE,TARGET,linked
from geometry import Nodes,attribute,schema
D=bpy.data;S=bpy.context.scene
z=sys.argv.index('--')
target,sheet,ledger=(Path(x).resolve()for x in sys.argv[z+1:z+4])
base=Path(D.filepath).resolve()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=H(base)
assert S['revision']=='Air in the branches' and not D.libraries
assert digest in ('ba1e816737591ae37792708f3773ef513e31ff555d1e6acbab8e8f304fa0ad39','1cf53aa7ac6f9b97c144e027eeab72f3a815aa55c2d81069fbf9e28a7873ea11')
mode=sys.argv[z+4] if len(sys.argv)>z+4 else 'A';assert mode in ('A','B')
previous=S.frame_current
required=None
if target.name.endswith('-Profile.blend'):
 studio=json.loads((sheet.parent/'Studio-Leaf-Seats.json').read_text())
 required={(q['bank'],q['id'])for q in studio['records']};assert len(required)==TARGET and studio['frame']==FRAME
records,names,donors=raw(S,required);assert S.frame_current==FRAME
DG=bpy.context.evaluated_depsgraph_get()
original=next(m for m in D.objects[BANKS[0]].modifiers if m.type=='NODES').node_group
assert original.name.startswith('Quiet Fall | earlier landing')
assert next(m for m in D.objects[BANKS[1]].modifiers if m.type=='NODES').node_group==original
copy=original.copy();copy.name='What winter keeps | handoff from the original autumn leaves'
original.use_fake_user=True
N=Nodes(copy);V=N.nodes
gate=V['Scene Time'].outputs['Frame'];selection=V['Instance on Points'].inputs['Selection']
original_selection=linked(selection)
chosen=N.attr('what_winter_keeps_selected','Actual traced litter IDs',2750,-1050)
proof=N.math('GREATER_THAN',chosen,.5,'Only these leaves already found on the grass',2930,-1050)
hit=N.math('GREATER_THAN',gate,FRAME-.0005,'No old leaf removed before handoff',2720,-1210)
end=N.math('LESS_THAN',gate,1567.5,'Do not select next spring’s new leaves',2930,-1210)
still=N.math('GREATER_THAN',V['Map Range.004'].outputs['Result'],.999999,'Only when this blade is really landed',2720,-1380)
off=N.math('MULTIPLY',N.math('MULTIPLY',proof,still,'Same exact landed leaf',3130,-1050),
           N.math('MULTIPLY',hit,end,'Original autumn only',3130,-1220),
           'Let the matched instance take over append-only',3350,-1050)
keep=N.math('SUBTRACT',1.,off,'Keep every other source instance',3530,-1050)
N.feed(N.math('MULTIPLY',original_selection,keep,'Keep original selection except its handed-off litter',3720,-1050),selection)
for i,k in enumerate(BANKS):
 ob=D.objects[k];mask=np.zeros(len(ob.data.vertices),'f')
 for r in records:
  if r['bank']==i:mask[r['id']]=1.
 attribute(ob.data,'what_winter_keeps_selected',mask)
 next(m for m in ob.modifiers if m.type=='NODES').node_group=copy

C=D.collections.new('What Winter Keeps | still sheets from the original blade templates')
C.use_fake_user=True
R=D.collections.new('What Winter Keeps | one floor, no new ground')
S.collection.children.link(R)
materials={};reference={}
def mat(src):
 if src is None:return None
 if src.name in materials:return materials[src.name]
 dst=src.copy();dst.name='Rested paper | '+src.name
 materials[src.name]=dst
 g=dst.node_tree
 if not g:return dst
 # Freeze any source socket property driven by the short illustrative calendar.
 # A detached, dormant blade must not colour as a living blade next spring.
 if g.animation_data:
  A=src.node_tree.evaluated_get(DG)
  freezes={}
  for f in list(g.animation_data.drivers)+list(g.animation_data.action.fcurves if g.animation_data.action else []):
   try:v=A.path_resolve(f.data_path)
   except ValueError:raise RuntimeError((src.name,f.data_path))
   freezes[f.data_path]=v if isinstance(v,(bool,float,int)) else tuple(v)
  g.animation_data_clear()
  for p,v in freezes.items():
   x,attr=p.rsplit('.',1);setattr(g.path_resolve(x),attr,v)
 q=Nodes(g);props=[x for x in g.nodes if x.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')]
 if not props:return dst
 a=q.add('ShaderNodeAttribute','Age since these actual leaves were next to grass',-1060,-975)
 a.attribute_type='INSTANCER';a.attribute_name='winter_keeps_age'
 tc=q.add('ShaderNodeTexCoord','Paper-like mottling follows the old blade',-1060,-1260)
 noise=q.add('ShaderNodeTexNoise','Mixed tan margins and darker pockets',-840,-1250)
 noise.inputs['Scale'].default_value=7.9;noise.inputs['Detail'].default_value=3.2
 q.feed(tc.outputs['Generated'],noise.inputs['Vector'])
 factor=q.math('ADD',.68,q.math('MULTIPLY',noise.outputs['Fac'],.30,'Variation across the real blade',-630,-1230),'Uneven ages under the same branch',-435,-1230)
 f=q.math('MULTIPLY',factor,a.outputs['Fac'],'Weathering is exactly zero on the takeover date',-290,-1060)
 color=(.31,.225,.145,1.) if mode=='A'else (.48,.35,.225,1.)
 for i,n in enumerate(props):
  socket=n.inputs['Color'if n.type=='BSDF_TRANSLUCENT'else'Base Color']
  v=linked(socket);m=q.add('ShaderNodeMixRGB','Dry, darkened tissue, not a paint layer on the grass',-70,-1020-i*180)
  m.blend_type='MULTIPLY';q.feed(f,m.inputs[0]);q.feed(v if isinstance(v,bpy.types.NodeSocket)else tuple(v),m.inputs[1])
  m.inputs[2].default_value=color;q.feed(m.outputs[0],socket)
  if n.type=='BSDF_PRINCIPLED':
   socket=n.inputs['Roughness'];value=linked(socket)
   mix=q.add('ShaderNodeMix','Older leaf skin is less shiny',-95,-1360);mix.data_type='FLOAT'
   q.feed(f,mix.inputs[0]);q.feed(value,mix.inputs[2]);q.feed(.88,mix.inputs[3]);q.feed(mix.outputs[0],socket)
 return dst
for i,name in enumerate(names):
 orig=D.objects[name];e=orig.evaluated_get(DG)
 m=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=DG)
 slots=[w.name if w else None for w in m.materials]
 for k,p in enumerate(list(m.materials)):
  if p:m.materials[k]=mat(p)
 o=D.objects.new('Resting blade %02d'%i,m);C.objects.link(o)
 reference[str(i)]=dict(original=name,clone=o.name,vertices=len(m.vertices),source_materials=slots)
 assert len(m.vertices)>10 and m.shape_keys is None

p=D.meshes.new('Known original leaf landings | before the bare winter')
p.from_pydata([r['origin']for r in records],[],[]);p.update()
o=D.objects.new('Original autumn leaves | What Winter Keeps',p);R.objects.link(o)
def add(n,v,t='FLOAT'):
 attribute(p,n,v,t)
def add_index(n,v):
 a=p.attributes.new(name=n,type='INT',domain='POINT');a.data.foreach_set('value',np.asarray(v,'i'))
for a in records:
 r=a['salt'];s=a['shelter']
 a['dry_until']=1581.+23*r+12*s
 a['late_wear_from']=1563.+42*r+10*s
 a['wear_ends']=1621.+78*r+30*s
add_index('winter_source_bank',[x['bank']for x in records])
add_index('winter_source_id',[x['id']for x in records])
add_index('winter_template',[x['template']for x in records])
add('winter_euler',[x['euler']for x in records],'FLOAT_VECTOR')
add('winter_original_scale',[x['scale']for x in records],'FLOAT_VECTOR')
add('winter_dry_until',[x['dry_until']for x in records])
add('winter_wear_from',[x['late_wear_from']for x in records])
add('winter_wear_to',[x['wear_ends']for x in records])
add('winter_patina0',[x['shade']for x in records])
G=D.node_groups.new('What winter keeps | the same leaf after falling','GeometryNodeTree');schema(G,'Geometry');schema(G,'Geometry',io='OUTPUT')
m=o.modifiers.new('Real native leaf landings, with a later paper life','NODES');m.node_group=G
N=Nodes(G)
input=N.add('NodeGroupInput','Exact leaf origins from the original winter approach',-1300,980).outputs['Geometry']
out=N.add('NodeGroupOutput','Finished litter within the earlier lawn',1090,980).inputs['Geometry']
T=N.add('GeometryNodeInputSceneTime','Age of this year’s settled litter',-1300,720).outputs['Frame']
def F(name,label,x,y,type='FLOAT'):return N.attr(name,label,x,y,type)
rt=F('winter_euler','Initial resting orientation of this leaf',-1150,400,'FLOAT_VECTOR')
dims=F('winter_original_scale','Exact original leaf scale at transfer',-1150,190,'FLOAT_VECTOR')
a0=F('winter_patina0','Same pigment on the instant of transfer',-1150,-40)
tf=F('winter_dry_until','A different dry age for each settling site',-1120,-290)
sf=F('winter_wear_from','Sheltered individuals keep their area longer',-1120,-525)
se=F('winter_wear_to','Other blades become small fragments by spring',-1120,-760)
adry=N.map(T,FRAME,tf,0.,.80,'Dry-out under the bare crown',-835,-250)
arain=N.map(T,1573.,1694.,0.,.20,'Mild later weathering',-835,-500)
age=N.math('ADD',adry,arain,'Weathering time starts at zero on the exact seated pose',-590,-275)
cover=N.map(T,sf,se,1.,0.,'Different ages of loss, not a calendar eraser',-840,-710)
scale=N.vector('SCALE',dims,cover,'Do not move the original seat while an edge wears away',-550,145)
dated=N.math('GREATER_THAN',T,FRAME-.0005,'Only after this real share of the fall has settled',-550,555)
visible=N.math('GREATER_THAN',cover,.00012,'Naturally exhausted blades stop rendering',-550,400)
g=N.store(input,'winter_keeps_age',age,'Progressively dried leaf skins',-258,885)
age0=N.math('MINIMUM',N.math('ADD',a0,N.math('MULTIPLY',age,.18,'Continue the inherited age fade',-565,-490),
                                 'Quiet Fall pigmentation stays joined at handoff',-340,-510),
            .99,'Keep old pigment inside its native range',-130,-510)
g=N.store(g,'quiet_fall_litter',age0,'Match the actual wear of the leaf before transfer',-20,885)
inst=N.add('GeometryNodeCollectionInfo','Snapshots of the exact original sculpted leaf blades',-120,375)
inst.transform_space='ORIGINAL';inst.inputs['Collection'].default_value=C
inst.inputs['Separate Children'].default_value=True;inst.inputs['Reset Children'].default_value=True
pick=N.add('GeometryNodeInstanceOnPoints','The same blade and original floor endpoint',545,900)
pick.inputs['Pick Instance'].default_value=True
N.feed(g,pick.inputs['Points']);N.feed(inst.outputs['Instances'],pick.inputs['Instance'])
N.feed(F('winter_template','Exactly the same existing prototype',100,170,'INT'),pick.inputs['Instance Index'])
N.feed(N.math('MULTIPLY',dated,visible,'Never duplicate a new living blade',55,-75),pick.inputs['Selection'])
N.feed(rt,pick.inputs['Rotation']);N.feed(scale,pick.inputs['Scale'])
N.feed(pick.outputs['Instances'],out)
o['donor_model_sha256']=digest;o['handoff_frame']=FRAME;o['existing_leaf_identities']=TARGET
S['revision']='What winter keeps'
S['winter_keeps_parent_sha256']=digest;S['winter_keeps_base']='7f1e57fac77659743bb0700be12256c0eb3eb62a'
S['winter_keeps_scope']='Same actual previously landed original leaves continue after the authored fall. Existing living blade calendar, wind and soil stay unchanged. Not a decomposition or grass collision simulation.'
source=dict(previous=base.name,source_sha256=digest,parent_git=S['winter_keeps_base'],output=target.name,frame=FRAME,
            mode=mode,leaf_count=len(records),model_refs=reference,transfer=donors,old_fields=list(BANKS),active_group=copy.name,
            templates=len(reference),cloned_materials=sorted(materials),source_shape_scene_frame=FRAME)
S.frame_set(previous);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
sheet.write_text(json.dumps(source,ensure_ascii=False,indent=2))
ledger.write_text(json.dumps(dict(source_sha256=digest,frame=FRAME,records=records),ensure_ascii=False,separators=(',',':')))
print('SAVED',target.name,target.stat().st_size,'leaf IDs',len(records),flush=True)
