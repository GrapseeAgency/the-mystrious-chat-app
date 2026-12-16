"""First-year flex plus four registered older observations, using the exact original mesh data."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Matrix
from collections import defaultdict
r=sys.argv[sys.argv.index('--')+1:];C,D=map(Path,r[:2]);D.mkdir(parents=True,exist_ok=True)
FROM='2327d539c51ceefd9581ad8e0a6b8eb2711317abb04b2590e208a682279b012b'
COMMIT='6cc04dc2d4b9bb3392d11bb2937aca10a3121a5b'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==FROM
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flex_nodes import LAYER,STIFF,build,give
G=build()
def values(q,young):
 L=q['geo_xmax']-q['geo_xmin'];assert L>.08
 p=(q['idx']+1)*1.29 if young else q['point_wind_phase']+q['spatial_wind_phase']
 a=.023 if young else (.016 if q['age']<20 else .0138)
 # Older leaves flatten at maturity, not re-timed. First leaf has its own native action.
 return {'First living frame':q['start'],'Original release frame':q['end'],'Protected stock X':.041 if young else .035,
   'Source tip X':q['geo_xmax'],'Source half span':q['local_width']*.5,
   'Slow branch rate':.237 if young else .092,'Soft blade rate':.441 if young else .373,
   'Original branch phase':p,'Original surface phase':p*.76-.34,'Distal amplitude':a,
   'Different neighbours':(.63*math.sin(p*1.58))}
def splice(s,o,later):
 m=next(q for q in o.modifiers if q.type=='NODES'and q.node_group.nodes.get('Rooted to the branch'))
 old=m.node_group;old.use_fake_user=True
 t=old.copy();t.name='Draw of Air · '+s.name[:2]+' / '+o.name;m.node_group=t
 N,L=t.nodes,t.links
 root=N['Rooted to the branch'];R={k:root.inputs[k].links[0].from_socket for k in ('Points','Selection','Rotation','Scale')}
 assert R['Scale'].node.name.startswith('Spring Span |')
 out=next(q for q in N if q.type=='GROUP_OUTPUT');assert out.inputs[0].links[0].from_node==root
 opts=N['Original editable meshes']
 old_names=tuple(a.name for a in opts.inputs['Collection'].default_value.all_objects)
 rows=[]
 def node(k,n,x,y):
  a=N.new(k);a.name=a.label=n;a.location=(x,y);return a
 def bools(k,n,rs,x,y):
  a=node('FunctionNodeBooleanMath',n,x,y);a.operation=k
  for q,v in zip(a.inputs,rs):L.new(v,q)
  return a.outputs[0]
 def gate(fr,k,n,v,x,y):
  a=node('ShaderNodeMath',n,x,y);a.operation=k;L.new(fr,a.inputs[0]);a.inputs[1].default_value=float(v);return a.outputs[0]
 I=node('GeometryNodeInputIndex','Existing stable point position in the file',root.location.x-855,root.location.y-620).outputs[0]
 F=node('GeometryNodeInputSceneTime','The native seasonal frame',root.location.x-856,root.location.y-895).outputs['Frame']
 shared_join=node('GeometryNodeJoinGeometry','Return to the original complete crown output',root.location.x+490,root.location.y+130)
 L.new(root.outputs['Instances'],shared_join.inputs['Geometry'])
 path=[root.inputs['Selection'].links[0].from_socket]
 allpick=None
 for j,q in enumerate(later):
  d=q['original_donor'];don=bpy.data.objects[d];assert d in old_names
  K=don.data.shape_keys
  print('Donor continuity',d,'object action',don.animation_data.action.name if (don.animation_data and don.animation_data.action) else None,
        'shape keys',[(k.name,float(k.value))for k in K.key_blocks] if K else [],
        'key action',K.animation_data.action.name if (K and K.animation_data and K.animation_data.action)else None,
        'modifiers',[(m.name,m.type)for m in don.modifiers],flush=True)
  v=don.copy();v.data=don.data;v.name=f'Blade flex {s.name[:2]}.{q["age"]}.{q["raw_index"]} | original tissue'
  v.matrix_world=Matrix.Identity(4)
  v.hide_render=False;v.hide_viewport=False
  bank=bpy.data.collections.new(f'Draw of Air source mesh · {s.name[:2]} / {q["age"]} / {q["raw_index"]}')
  bank.use_fake_user=True;bank.objects.link(v)
  vv=values(q,False);give(v,G,q,vv)
  a=f'{q["age"]} · {q["raw_index"]}';x=root.location.x;y=root.location.y-1100-j*660
  c=node('FunctionNodeCompare',a+' original raw point',x-650,y+510);c.data_type='INT';c.operation='EQUAL'
  A=next(v for v in c.inputs if v.enabled and v.name=='A');B=next(v for v in c.inputs if v.enabled and v.name=='B')
  L.new(I,A);B.default_value=int(q['raw_index'])
  f=gate(F,'GREATER_THAN',a+' earlier than this is old',q['first_active']-.5,x-651,y+270)
  e=gate(F,'LESS_THAN',a+' fall and litter stay old',q['last_active']+.5,x-650,y+60)
  cut=bools('AND',a+' same authored season only',[f,e],x-441,y+236)
  select=bools('AND',a+' no new point added',[c.outputs[0],cut],x-252,y+430)
  allpick=select if allpick is None else bools('OR',a+' marked living sockets', [allpick,select],x-31,y+522)
  actual=bools('AND',a+' original visibility controls still govern',[select,R['Selection']],x-33,y+359)
  src=node('GeometryNodeCollectionInfo',a+' exact original mesh via local flex',x-286,y)
  src.inputs['Collection'].default_value=bank;src.inputs['Separate Children'].default_value=True;src.inputs['Reset Children'].default_value=True
  src.transform_space=opts.transform_space
  pick=node('GeometryNodeInstanceOnPoints',a+' original socket and complete old transform',x+235,y+229)
  for k in ('Points','Rotation','Scale'):L.new(R[k],pick.inputs[k])
  L.new(actual,pick.inputs['Selection']);L.new(src.outputs['Instances'],pick.inputs['Instance'])
  L.new(pick.outputs['Instances'],shared_join.inputs['Geometry'])
  rows.append(dict(age=q['age'],raw_index=q['raw_index'],source_donor=d,alias=v.name,shared_original_mesh=v.data.name,
    source_first=q['start'],source_release=q['end'],first_active=q['first_active'],last_active=q['last_active'],settings=vv,
    source_scope=q['source_rec']['role']))
 assert allpick is not None
 notselect=bools('NOT','Before or after marked tissue, entire crown stays stock',[allpick],root.location.x-254,root.location.y+616)
 base=bools('AND','Every unselected original leaf stays exact',[R['Selection'],notselect],root.location.x-35,root.location.y+535)
 L.new(base,root.inputs['Selection']);L.new(shared_join.outputs['Geometry'],out.inputs[0])
 return dict(emitter=o.name,original_group=old.name,current_group=t.name,marked=rows)
report={}
for tag in ('01','04'):
 Q=json.loads((C/f'air-survey-{tag}.json').read_text());assert Q['parent_sha']==FROM
 s=next(x for x in bpy.data.scenes if x.name==Q['scene'])
 young=[]
 for h in Q['first_year']:
  o=s.objects[h['name']];assert o.data.name==h['original_mesh'];vv=values(h,True)
  give(o,G,h,vv);young.append(dict(object=o.name,leaf=h['idx'],original_mesh=o.data.name,settings=vv,
      source_open=h['start'],source_fall=h['end']))
 bat=defaultdict(list)
 for q in Q['old_canopy']:bat[q['emitter']].append(q)
 older=[splice(s,s.objects[k],v)for k,v in bat.items()]
 report[tag]=dict(first_year=young,older=older)
 s['Edition']='Draw of Air | saucer magnolia';s['Draw of Air parent SHA256']=FROM;s['Draw of Air published parent']=COMMIT
print('Authored scopes',[(k,len(v['first_year']),sum(len(t['marked'])for t in v['older']))for k,v in report.items()],flush=True)
notes=bpy.data.texts.new('Magnolia | Draw of Air notes')
notes.write("""Draw of Air, from exact published Spring Span. First blades and registered later living leaves can now bend through the outer tissue just after the existing branch rhythm. The old proximal seat and all native timeline/plant-bank data stay. Leaf flex changes local Z only. The stored leaf positions, planform width and length, original geometry and exact instancing transforms remain; no mesh has been copied. Optional donor wrapper objects use the exact prior mesh and existing original anchor. Their windows are separate and open and settle on the exact old shape before original release. This is a small staged visual response, not a measured wind speed or aerodynamic simulation. See the native comparisons before asserting meaning.""")
bpy.context.preferences.filepaths.save_version=0
p=D/'Magnolia-Draw-of-Air.blend';assert not p.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(p.resolve()),compress=True)
receipt=dict(name='Magnolia Draw of Air',master_SHA256=sha(p),parent_SHA256=FROM,master_bytes=p.stat().st_size,
 published_parent_commit=COMMIT,scopes=report,protection='Exact original seats, donor data, stock width, length, original wind transforms; distal local Z only while attached. The original flights and all original ground data are untouched.')
assert p.stat().st_size<=104857600
(D/'draw-of-air-authoring.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('Saved exact',receipt['master_SHA256'],receipt['master_bytes'],flush=True)
