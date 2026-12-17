"""Inspect real flowering bank dates/access, no write to the Blender source."""
import bpy,sys,json,hashlib,math
import numpy as np
from pathlib import Path
from collections import defaultdict
D=bpy.data;S=bpy.context.scene
PRIMARY={'03 • Axillary clusters','Fan | clustered flowers'}
PROTECT={'02 • Imbricate buds','Fan | dormant buds','Renewal | flowers on last year’s wood','Renewal | basal flower buds','Nurse wood | first axillary flowers','05 • Scattered petals','Fan | falling petals','Renewal | their petal fall','04 • Leaf fans'}
INPUT={'Yoshino-Under-the-Young-Wood-Studio.blend':'898dcde87ed0479f99faea49fd6fbff6a412f72ca75ac358e78e8c4d98bcc815',
   'Yoshino-Under-the-Young-Wood-Profile.blend':'50e6851b873eeb35fc4ac9b5f21e7ce72f26771b61b3d1b8ae3e98113c2a25a5'}
p=Path(D.filepath)
with p.open('rb')as f:H=hashlib.file_digest(f,'sha256').hexdigest()
assert H==INPUT[p.name]
def value(s):
 if not hasattr(s,'default_value'):return None
 x=s.default_value
 if x is None or isinstance(x,(str,bool,int,float)):return x
 if hasattr(x,'name'):return x.name
 try:return list(x)
 except:return str(x)
def graph(g):
 return dict(name=g.name,nodes={n.name:dict(kind=n.bl_idname,label=n.label,op=getattr(n,'operation',None),
  sockets=[dict(id=s.identifier,name=s.name,value=value(s),links=[(r.from_node.name,r.from_socket.name,r.from_socket.identifier)for r in s.links])for s in n.inputs if s.enabled])
  for n in g.nodes},
  action=[dict(path=f.data_path,keys=[list(k.co)for k in f.keyframe_points])for f in g.animation_data.action.fcurves]if g.animation_data and g.animation_data.action else [])
banks={}
for n in sorted(PRIMARY|PROTECT):
 if (o:=D.objects.get(n)) and o.type=='MESH':
  banks[n]=dict(vertices=len(o.data.vertices),attrs=[(x.name,x.data_type)for x in o.data.attributes],
    groups=[graph(m.node_group)for m in o.modifiers if m.type=='NODES'and m.node_group])
def snap(frame, save_pts):
 S.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 hist=defaultdict(list)
 for q in dg.object_instances:
  if not q.is_instance or not q.parent:continue
  bank=q.parent.original.name
  if bank not in PRIMARY|PROTECT:continue
  M=q.matrix_world.copy()
  if abs(M.to_3x3().determinant())<=1.e-12:continue
  e=M.to_scale().length
  x,y,z=map(float,M.translation)
  hist[bank].append((tuple(q.persistent_id),q.object.original.name,e,x,y,z))
 record={}
 for b,n in hist.items():
  n.sort(key=lambda a:(a[0],a[1]))
  y=np.asarray([x[2]for x in n])
  pos=np.asarray([x[3:]for x in n]);rr=np.linalg.norm(pos[:,:2],axis=-1)
  groups={}
  for name,sel in [('north',pos[:,1]>=0),('south',pos[:,1]<0),('inner',rr<=1.55),('outer',rr>1.55)]:
   groups[name]=dict(n=int(sel.sum()),total_scale2=float(np.square(y[sel]).sum()))
  record[b]=dict(n=len(n),scale_quantiles=np.quantile(y,[0.,.25,.5,.75,.95,1.]).tolist(),
     scale2=float(np.square(y).sum()),probe=groups)
  if b in PRIMARY:
   x=hashlib.sha256()
   for a,kind,scale,*_ in n:x.update(f'{a}/{kind}/{scale:.5f}\n'.encode())
   record[b]['persistent_scale_sha256']=x.hexdigest()
   if save_pts:record[b]['site_sample']=[list(a[:3]) for a in n[::128]]
 print('OPENING',frame,{n:(x['n'],round(x['scale2'],3))for n,x in record.items()if n in PRIMARY},flush=True)
 return dict(frame=frame,banks=record)
ARGS=sys.argv[sys.argv.index('--')+1:]
target,group=Path(ARGS[0]),ARGS[1]
groups={'first':[1332,1338,1342,1346,1350,1354,1358,1362,1366,1370,1374,1378,1382,1386,1391,1403],
        'return':[1573,1579,1583,1587,1591,1595,1599,1603,1607,1611,1615,1619,1623,1627,1632,1644],
        'young':[1,203,219,435,443,474,491,497,501,507,514,523,813,821,829,837,843,862,1456,1522,1567,1702]}
out=[snap(t,t in [1354,1358,1366,1374,1382,1595,1599,1607,1615,1623])for t in groups[group]]
c=[dict(name=o.name,lens=o.data.lens)for o in D.objects if o.type=='CAMERA']
target.write_text(json.dumps(dict(source_sha=H,group=group,frames=out,graphs=banks if group=='first'else None,
               cameras=c if group=='first'else None),ensure_ascii=False,separators=(',',':'))+'\n')
