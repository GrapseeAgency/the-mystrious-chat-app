"""Read exact original Yoshino phenology and native airborne/settled positions; no Blender save."""
import bpy,sys,json,hashlib,math,re
import numpy as np
from collections import defaultdict,Counter
from pathlib import Path
D=bpy.data;S=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:]
path=Path(D.filepath)
with path.open('rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
assert digest=='3ef740ad53ceee0513da9a30d4a7287bcd74a6ae56a6c91112a37e1c489d7af1'
phase=a[0];output=Path(a[1])
frames={'first':[1,60,101,233,547,836,1282,1327,1342,1354,1374,1382,1390,1403,1408,1415,1422,1430,1438,1448,1456,1464,1475,1490,1522,1545,1567],
'return':[1568,1570,1588,1599,1611,1623,1631,1634,1640,1649,1655,1660,1670,1682,1690,1695,1702,1707,1715,1728,1744,1760,1775,1785,1800,1807]}
leaf_names={'04 • Leaf fans','Fan | alternate blades','Renewal | petioles and blades','Nurse wood | alternating serrate blades','Short shoots | alternate foliage','06 • Whip and scaffold foliage','07 • Copper terminal flush'}
def val(x):
 if x is None or isinstance(x,(str,int,bool,float)):return x
 if hasattr(x,'name'):return x.name
 try:return list(x)
 except:return str(x)
def graph(g):
 a=[]
 for n in g.nodes:
  q=[]
  for s in n.inputs:
   if not s.enabled:continue
   q.append(dict(name=s.name,identifier=s.identifier,d=val(s.default_value)if hasattr(s,'default_value')else None,
              source=[(l.from_node.name,l.from_socket.name,l.from_socket.identifier)for l in s.links]))
  a.append(dict(name=n.name,label=n.label,id=n.bl_idname,op=getattr(n,'operation',None),interp=getattr(n,'interpolation_type',None),inputs=q))
 return dict(name=g.name,nodes=a)
targets={}
graphs={}
for o in D.objects:
 if o.type!='MESH':continue
 if not re.search('petal|cluster|fruit|cherr|corolla',o.name,re.I):continue
 for n in o.modifiers:
  if n.type=='NODES'and n.node_group:
   G=n.node_group
   targets[o.name]=dict(name=o.name,native_points=len(o.data.vertices),attrs=[(p.name,p.data_type)for p in o.data.attributes],graph=G.name)
   if phase=='first' and G.name not in graphs:graphs[G.name]=graph(G)
fruit=set()
for c in D.collections:
 if 'fruit'in c.name.lower()or 'drupe'in c.name.lower():
  for o in c.all_objects:fruit.add(o.name)
prefix={x.name:dict(stem=x.name,objects=[dict(name=o.name,materials=[m.name if m else None for m in o.data.materials])for o in x.objects if o.type=='MESH'])for x in D.collections if 'fruit'in x.name.lower() or 'drupe'in x.name.lower() or (x.name.startswith('E | Petal'))}
rows=[];prev={}
for f in frames[phase]:
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 y=defaultdict(list);types=defaultdict(Counter)
 c=Counter()
 for q in dg.object_instances:
  if not q.is_instance or not q.parent:continue
  bank=q.parent.original.name;proto=q.object.original.name
  if bank in leaf_names:
   if abs(q.matrix_world.to_3x3().determinant())>1e-12:c['leaf_count']+=1
   continue
  if bank not in targets and not(proto in fruit):continue
  m=q.matrix_world.copy();det=m.to_3x3().determinant()
  if abs(det)<=1e-12:continue
  pos=tuple(m.translation);p=m.to_scale().length_squared
  k='fruit | '+bank if proto in fruit else bank
  y[k].append((pos[0],pos[1],pos[2],p,tuple(q.persistent_id),proto))
  types[k][proto]+=1
 z={}
 for n,k in y.items():
  ps=np.asarray([r[:4]for r in k]);h=ps[:,2];s=ps[:,3];steps=[]
  for lo,hi in zip((-100.,.009,.04,.13,.50,2.0),( .009,.04,.13,.50,2.,100.)):
   a0=(h>=lo)&(h<hi)
   steps.append((int(np.sum(a0)),float(np.sum(s[a0]))))
  old=prev.get(n,{})
  same=[math.dist(p[:3],old[(p[4],p[5])][:3])for p in k if (p[4],p[5])in old]
  z[n]=dict(n=len(k),area_scale=float(np.sum(s)),z_layers=steps,by_prototype=dict(types[n]),
   heights=np.quantile(h,[0,.1,.5,.9,1]).tolist(),visible_scale2=np.quantile(s,[0,.1,.5,.9,1]).tolist(),
   same_evaluated_slots=len(same),same_slot_median_travel_m=float(np.median(same))if same else 0.)
  prev[n]={(p[4],p[5]):p for p in k}
 row=dict(f=f,leaf_count=c['leaf_count'],banks=z)
 rows.append(row)
 print('YOSHINO NATIVE',f,c['leaf_count'],{k:(v['n'],sum(x[0]for x in v['z_layers'][3:]))for k,v in z.items()if 'petal' in k.lower() or k.startswith('fruit |')},flush=True)
output.write_text(json.dumps(dict(exact_input_sha256=digest,frame_rate=S.render.fps,annual_windows=json.loads(S['annual_windows']),
 height_thresholds=[-100,.009,.04,.13,.50,2,100],targets=targets,graphs=graphs,native_template_banks=prefix,rows=rows),ensure_ascii=False,indent=2)+'\n')
