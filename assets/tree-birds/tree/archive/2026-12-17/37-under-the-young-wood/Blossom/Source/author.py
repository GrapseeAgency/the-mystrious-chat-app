"""Under the Young Wood. Additive native continuation of the published Yoshino."""
import bpy, numpy as np, math, json, sys, runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes,attribute,schema
from donors import INPUTS,BASE,WINDOWS,TAKE,sha,plugged,bindings
D=bpy.data;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];kind=args[0];config=Path(args[1]);target=Path(args[2])
base=Path(D.filepath);h=sha(base);assert INPUTS[base.name]==h
cfg=json.loads(config.read_text());assert cfg['body']==h and cfg['base']==BASE
rows=cfg['records'];assert rows
original_frame=S.frame_current;original_sub=S.frame_subframe;original_camera=S.camera
match_banks=bindings()
BANK_LABEL='Under the Young Wood | original flight to the lawn'
FLOOR_NAME='Original young autumn leaves | Under the Young Wood'
FLOOR_ATTR='under_young_wood_age'
FLOOR_BITS='under_young_wood_annual_bits'
FLOOR_SEED='under_young_wood_original_shade_seed'
KIT=D.collections.new('Under the Young Wood | frozen original blade prototypes')
KIT.use_fake_user=True
FLOOR=D.collections.new('Under the Young Wood | prior young autumns')
S.collection.children.link(FLOOR)

def patch_original_collection():
 copies={}
 masks={}
 for r in rows:
  bank=r['bank'];o=D.objects[bank]
  mask=masks.setdefault(bank,np.zeros(len(o.data.vertices),'f'))
  y=r['year'];i=r['id'];assert float(mask[i]).is_integer()
  mask[i]=int(mask[i])|(1<<y)
 for bank,mask in masks.items():
  o=D.objects[bank];modifier=match_banks[bank];old=modifier.node_group
  if old.name not in copies:
   g=old.copy();g.name=BANK_LABEL+' | '+('orchard' if old.name.startswith('What winter')else'young tips')
   g['under_young_wood_parent']=old.name;old.use_fake_user=True
   N=Nodes(g);V=g.nodes
   f=V['Scene Time'].outputs['Frame'];s=V['Instance on Points'].inputs['Selection']
   initial=plugged(s);x=2800;y=2650
   def m(op,a,b,t,dx=0,dy=0):return N.math(op,a,b,t,x+dx,y+dy)
   bits=N.attr(FLOOR_BITS,'The exact same previously settled station',x,y-450)
   absolute=m('ADD',f,38.,'Native short-year sequence')
   year=m('FLOOR',m('DIVIDE',absolute,105.,'No geometry timeline is retimed',200),0.,'Current original young cycle',410)
   pow2=m('POWER',2.,year,'Per-original-site mask for this cycle',620,-140)
   bit=m('FLOOR',m('DIVIDE',bits,pow2,'Read only the record for this particular autumn',845,-360),0.,'Ground record exists',1060,-360)
   selected=m('MODULO',bit,2.,'No touching future leaf growth',1260,-360)
   local=m('MODULO',absolute,105.,'Existing absolute annual clock',195,-195)
   started=m('GREATER_THAN',local,TAKE-.00025,'Lift the original position only after the capture date',435,-205)
   ygate=m('LESS_THAN',year,13.,'Leave mature weather, petals and ground intact',645,30)
   settled=m('GREATER_THAN',V['Map Range.004'].outputs['Result'],.999999,'Do not detach any leaf that is still flying',870,0)
   marker=m('MULTIPLY',m('MULTIPLY',started,ygate,'18-sample growth timeline stays in place',1050,-201),
     m('MULTIPLY',selected,settled,'Replace only the exact previously landed source leaf',1480,-300), 'No overlapping old and continued instance',1685,-205)
   mroot=m('SUBTRACT',1.,marker,'Every other point is unchanged',1900,-203)
   N.feed(m('MULTIPLY',initial,mroot,'Original selection except matched young litter',2110,-200),s)
   copies[old.name]=g
  attribute(o.data,FLOOR_BITS,mask)
  modifier.node_group=copies[old.name]
 return {k:v.name for k,v in copies.items()}

def clone_material(src,year,dg,cache):
 key=(year,src.name)
 if key in cache:return cache[key]
 warm=src.copy();warm.name=f'Under Young Wood {year+1:02d} | {src.name}';cache[key]=warm
 T=warm.node_tree
 if not T:return warm
 # Original seasonal palette is evaluated at the original observed landing;
 # the saved dry blade doesn't re-green with the next spring's living leaves.
 if T.animation_data:
  live=src.node_tree.evaluated_get(dg)
  frozen={}
  for f in list(T.animation_data.drivers)+list(T.animation_data.action.fcurves if T.animation_data.action else []):
   v=live.path_resolve(f.data_path);frozen[f.data_path]=v if isinstance(v,(int,float,bool))else tuple(v)
  T.animation_data_clear()
  for p,w in frozen.items():
   d,a=p.rsplit('.',1);setattr(T.path_resolve(d),a,w)
 N=Nodes(T)
 # Cycles uses the evaluated source instance's actual uint32 / UINT_MAX
 # for Object Info.Random. Keep that input rather than re-rolling after handover.
 rnd=N.add('ShaderNodeAttribute','The original blade’s measured shader seed',-1260,-1570)
 rnd.attribute_type='INSTANCER';rnd.attribute_name=FLOOR_SEED
 for n in list(T.nodes):
  if n.type=='OBJECT_INFO':
   for link in list(n.outputs['Random'].links):N.feed(rnd.outputs['Fac'],link.to_socket)
 K=N.add('ShaderNodeAttribute','Age of the actual young leaf on grass',-1260,-1120);K.attribute_type='INSTANCER';K.attribute_name=FLOOR_ATTR
 tc=N.add('ShaderNodeTexCoord','Mottling stays within the original blade',-1280,-1350)
 tex=N.add('ShaderNodeTexNoise','A small change in dried paper',-1060,-1350)
 tex.inputs['Scale'].default_value=6.2;tex.inputs['Detail'].default_value=2.2
 N.feed(tc.outputs['Generated'],tex.inputs['Vector'])
 v=N.math('ADD',.66,N.math('MULTIPLY',tex.outputs['Fac'],.30,'Small dry tissue contrast',-840,-1340),'Partly sheltered tissue',-625,-1280)
 w=N.math('MULTIPLY',K.outputs['Fac'],v,'No colour correction at the takeover',-415,-1150)
 for i,node in enumerate(n for n in list(T.nodes) if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')):
  s=node.inputs['Base Color' if node.type=='BSDF_PRINCIPLED'else'Color']
  old=plugged(s)
  m=N.add('ShaderNodeMixRGB','Warm, dry blade, not painted grass',-205,-1165-i*160);m.blend_type='MULTIPLY'
  N.feed(w,m.inputs[0]);N.feed(old if isinstance(old,bpy.types.NodeSocket)else tuple(old),m.inputs[1]);m.inputs[2].default_value=(.41,.30,.19,1.)
  N.feed(m.outputs[0],s)
 return warm

def freeze_templates():
 mats={};lookup={};report={}
 keys=sorted({(r['year'],r['template'])for r in rows})
 for t in sorted({y for y,n in keys}):
  S.frame_set(WINDOWS[t]+TAKE);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  def key(bank,leaf,v):return bank,leaf,tuple(round(float(x),6)for x in v)
  lookup_seeds={}
  need={key(r['bank'],r['template'],r['origin']):r for r in rows if r['year']==t}
  for dupli in dg.object_instances:
   if not dupli.is_instance or not dupli.parent:continue
   M=dupli.matrix_world
   K=key(dupli.parent.original.name,dupli.object.original.name,M.translation)
   if K not in need:continue
   r=need[K]
   if np.max(np.abs(np.asarray(r['native_matrix'],'f')-np.asarray(M,'f')))>3.e-6:continue
   v=np.float32(int(dupli.random_id)&0xffffffff)*np.float32(1./0xffffffff)
   lookup_seeds[K]=float(v)
  assert lookup_seeds.keys()==need.keys(),(t,len(lookup_seeds),len(need),'expected native shade seeds')
  for K,r in need.items():r['source_shader_seed']=lookup_seeds[K]
  for _,name in (k for k in keys if k[0]==t):
   p=D.objects[name];q=p.evaluated_get(dg);mesh=D.meshes.new_from_object(q,preserve_all_data_layers=True,depsgraph=dg)
   assert len(mesh.vertices)>15 and mesh.shape_keys is None
   idx=len(lookup);clone=D.objects.new(f'Young wood paper {idx:03d}',mesh);KIT.objects.link(clone)
   for i,m in enumerate(list(mesh.materials)):
    if m is not None:mesh.materials[i]=clone_material(m,t,dg,mats)
   lookup[t,name]=idx;report[str(idx)]=dict(year=t,original=name,frozen=clone.name,vertices=len(mesh.vertices))
 assert [o.name for o in KIT.objects]==sorted(o.name for o in KIT.objects)
 return lookup,report

def clearances(lookup,templates):
 # First support from the original low vertex under each archived dry blade.
 # Do not change grass or calculate a collision response through it.
 dg=bpy.context.evaluated_depsgraph_get()
 turf=D.objects['Neutral matte ground'];mat=turf.matrix_world.copy();inv=mat.inverted()
 bvh=BVHTree.FromObject(turf,dg)
 down=(inv.to_3x3()@Vector((0,0,-1))).normalized()
 xyz={}
 for k,info in templates.items():
  data=D.objects[info['frozen']].data
  A=np.empty(len(data.vertices)*3,'f');data.vertices.foreach_get('co',A)
  xyz[int(k)]=A.reshape(-1,3).astype('d')
 for r in rows:
  key=lookup[r['year'],r['template']]
  M=np.asarray(r['native_matrix'],dtype='d')
  V=xyz[key]@M[:3,:3].T+M[:3,3]
  verts=V[np.argsort(V[:,2])[:20]]
  supports=[]
  for x,y,z in verts:
   q,_,_,_=bvh.ray_cast(inv@Vector((x,y,1.25)),down,3.)
   if q is not None:supports.append(z-(mat@q).z)
  clearance=min(supports)if supports else None
  r['original_turf_clearance_m']=clearance
  r['support_settle_m']=-max(0.,min(.026,(clearance-.003)if clearance is not None else 0.))
  r['low_point_from_origin_m']=float(V[:,2].min()-M[2,3])
  r['supported_until_frame']=r['frame']+11.+4.*r['salt']

def create_rest(lookup):
 p=D.meshes.new('Traced original young leaves at the time they reached grass')
 p.from_pydata([r['origin']for r in rows],[],[]);p.update()
 wood=D.objects.new(FLOOR_NAME,p);FLOOR.objects.link(wood)
 for r in rows:
  f=r['frame'];n=r['salt'];v=r['rank']
  r['brown_at']=f+17.0+15.0*n+7.0*v
  r['wear_from']=f+25.0+16.0*n+7.0*v
  r['wear_to']=min(1370.,f+47.0+20.0*n+8.0*v)
  r['clone_index']=lookup[r['year'],r['template']]
 def float_attr(name,key,typ='FLOAT'):attribute(p,name,[r[key]for r in rows],typ)
 def int_attr(name,key):
  a=p.attributes.new(name=name,type='INT',domain='POINT');a.data.foreach_set('value',np.asarray([r[key]for r in rows],dtype='i'))
 for n,k in [('young_ground_site','id'),('young_ground_year','year'),('young_ground_prototype','clone_index')]:int_attr(n,k)
 for n,k in [('young_ground_start','frame'),('young_ground_brown','brown_at'),('young_ground_wear_from','wear_from'),('young_ground_wear_to','wear_to'),('young_preserved_patina','prior_wear'),(FLOOR_SEED,'source_shader_seed')]:float_attr(n,k)
 for a,k in [('young_support_delta','support_settle_m'),('young_support_date','supported_until_frame'),
             ('young_pivot_low_z','low_point_from_origin_m')]:float_attr(a,k)
 float_attr('young_ground_euler','rotation','FLOAT_VECTOR');float_attr('young_ground_pose_scale','scale','FLOAT_VECTOR')
 g=D.node_groups.new('Under the Young Wood | fallen leaves hold their original sites','GeometryNodeTree')
 schema(g,'Geometry');schema(g,'Geometry',io='OUTPUT')
 mod=wood.modifiers.new('Successive young winters and the same grass','NODES');mod.node_group=g
 N=Nodes(g)
 def F(n,l,x,y,t='FLOAT'):return N.attr(n,l,x,y,t)
 before=N.add('NodeGroupInput','Exactly traced original landing instances',-1280,880).outputs['Geometry']
 out=N.add('NodeGroupOutput','Previous young autumns on the existing terrain',1100,890).inputs['Geometry']
 frame=N.add('GeometryNodeInputSceneTime','Existing animation and native dates',-1280,540).outputs['Frame']
 born=F('young_ground_start','One exact original landing time',-1200,278)
 dry=F('young_ground_brown','Staggered leaf paper changes',-1200,70)
 wm=F('young_ground_wear_from','No instant disappearance at winter',-1200,-150)
 wx=F('young_ground_wear_to','Gradual and individual',-1200,-345)
 age=N.map(frame,born,dry,0.,.85,'Native time since the leaf was observed on the ground',-930,-50)
 cover=N.map(frame,wm,wx,1.,0.,'The original blade wears in place without being reissued',-930,-329)
 allow=N.math('GREATER_THAN',frame,N.math('SUBTRACT',born,.00025,'Exact source take-over tolerance',-985,310),'Only after the original landed pose',-750,460)
 allow=N.math('MULTIPLY',allow,N.math('GREATER_THAN',cover,.00014,'Dormant worn fragments are culled',-540,170),'No original active or future duplicates',-290,330)
 g=N.store(before,FLOOR_ATTR,age,'Keep its own gradual dry colour',-660,870)
 g=N.store(g,'quiet_fall_litter',F('young_preserved_patina','The old colour at exact take-over',-590,-500),'Preserve inherited surface shade',-386,875)
 dim=F('young_ground_pose_scale','Original scale at the measured rest pose',-630,-657,'FLOAT_VECTOR')
 sc=N.vector('SCALE',dim,cover,'Site and orientation remain exact while area fades',-330,-480)
 # The original registered pose is exact at takeover. Only a suspended
 # blade later settles down towards the original ground; as it shrinks the
 # low point stays vertically fixed instead of visibly rising.
 t=F('young_support_date','Half a short darkening window to settle',-590,-1020)
 down=F('young_support_delta','Short measured clearance above the original turf',-580,-1190)
 low=F('young_pivot_low_z','Keep the blade low point while dry edges wear',-560,-1360)
 seat=N.map(frame,born,t,0.,1.,'No move at the original handover',-335,-1000)
 dz=N.math('MULTIPLY',seat,down,'Ease onto the underlying original surface',-120,-1040)
 shrink=N.math('MULTIPLY',low,N.math('SUBTRACT',1.,cover,'Amount of blade lost',-350,-1400),'Keep the actual low point down',-120,-1340)
 delta=N.math('ADD',dz,shrink,'Never drift horizontally along the grass',70,-1120)
 settled=N.add('GeometryNodeSetPosition','Relax down at the original point only',350,1180)
 N.feed(g,settled.inputs['Geometry'])
 N.feed(N.xyz(0.,0.,delta,'Vertical settling and low-pivot shrink only',95,-1350),settled.inputs['Offset'])
 g=settled.outputs['Geometry']
 i=N.add('GeometryNodeCollectionInfo','Same original serrate blade prototypes',-365,655)
 i.transform_space='ORIGINAL';i.inputs['Collection'].default_value=KIT
 i.inputs['Separate Children'].default_value=True;i.inputs['Reset Children'].default_value=True
 j=N.add('GeometryNodeInstanceOnPoints','Original positions from the actual young autumns',565,899)
 j.inputs['Pick Instance'].default_value=True
 N.feed(g,j.inputs['Points']);N.feed(allow,j.inputs['Selection']);N.feed(i.outputs['Instances'],j.inputs['Instance'])
 N.feed(F('young_ground_prototype','Same archived original template',88,310,'INT'),j.inputs['Instance Index'])
 N.feed(F('young_ground_euler','Exact original resting rotation',58,40,'FLOAT_VECTOR'),j.inputs['Rotation']);N.feed(sc,j.inputs['Scale']);N.feed(j.outputs['Instances'],out)
 wood['original_native_body_sha256']=h
 wood['year_windows']='Thirteen short early cycles only. Same published mature floor protects its own history.'
 wood['limits']='Shape, origin and release are authored native data. Relative dry-out, not field measurements or collision.'
 return wood
look,templates=freeze_templates()
clearances(look,templates)
parents=patch_original_collection()
wood=create_rest(look)
S.frame_set(original_frame,subframe=original_sub);S.camera=original_camera;bpy.context.view_layer.update()
receipt=dict(published_input=h,parent_commit=BASE,records=rows,parent_groups=parents,
             chosen_by_year=cfg['diagnostics'],frozen_templates=templates)
if kind=='save':
 report=Path(args[3]);assert not target.exists()and not report.exists()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),compress=True,check_existing=False)
 receipt.update(output_name=target.name,output_bytes=target.stat().st_size,output_sha256=sha(target))
 report.write_text(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n')
elif kind=='review':
 assert kind=='review'
 capture=Path(__file__).with_name('review_capture.py').resolve()
 sys.argv=[str(capture),'--',str(target),'trial',*args[3:]]
 runpy.run_path(str(capture),run_name='__main__')
else:
 assert kind=='diagnose'
