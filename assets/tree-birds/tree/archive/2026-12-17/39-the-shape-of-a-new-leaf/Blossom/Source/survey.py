"""Read the native foliage transitions of the exact published Yoshino, no Blender edits."""
import sys,json,hashlib,math
from collections import defaultdict
from pathlib import Path
import bpy
import numpy as np
D=bpy.data;S=bpy.context.scene
names=['04 • Leaf fans','06 • Whip and scaffold foliage','07 • Copper terminal flush',
       'Fan | alternate blades','Nurse wood | alternating serrate blades','Renewal | petioles and blades',
       'Short shoots | alternate foliage','Original autumn leaves | What Winter Keeps','Original young autumn leaves | Under the Young Wood']
sets={
 'young':sorted(set(range(44,103,2))|set(range(61,78))|{1,8,22,29,35,115,127,143}),
 'middle':sorted(set(range(452,513,3))|set(range(484,501))|set(range(832,872,4))|{233,382,547,699,802,843,1012,1117,1218,1220,1221,1222,1223,1224,1226,1230,1240,1282,1326}),
 'mature':sorted(set(range(1368,1415,2))|set(range(1609,1656,2))|{1327,1456,1500,1515,1522,1530,1538,1545,1551,1555,1559,1563,1567,1568,1570,1623,1702}),
}
src=Path(D.filepath)
dig=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert dig(src)=='e3a815de55a4551ef73c3a5fbaade316f97450c15b6cc3b397e9e01b21c4aba7'
dest,mode=sys.argv[sys.argv.index('--')+1:]
def nativeval(x):
 if x is None or isinstance(x,(str,bool,int,float)):return x
 if hasattr(x,'name'):return x.name
 try:return list(x)
 except:return repr(x)
cl=[]
for o in D.objects:
 if o.type!='MESH':continue
 if o.name not in names and not('wind' in o.name.lower() or 'foliage' in o.name.lower() or 'blade' in o.name.lower()):continue
 attrs=[(a.name,a.data_type)for a in o.data.attributes]
 if not attrs:continue
 if o.name not in names and not ('first_frame' in dict(attrs) or 'salt' in dict(attrs) or 'wind' in o.name.lower()):continue
 groups=[]
 for m in o.modifiers:
  if m.type!='NODES' or not m.node_group:continue
  g=m.node_group
  nodes=[]
  for n in g.nodes:
   ns=[]
   for a in n.inputs:
    if a.hide or not a.enabled:continue
    ns.append(dict(name=a.name,socket=a.identifier,default=nativeval(a.default_value)if hasattr(a,'default_value')else None,
      links=[(k.from_node.name,k.from_socket.name,k.from_socket.identifier)for k in a.links]))
   nodes.append(dict(name=n.name,label=n.label,type=n.bl_idname,operation=getattr(n,'operation',None),interp=getattr(n,'interpolation_type',None),inputs=ns))
  action=[]
  if g.animation_data and g.animation_data.action:
   action=[dict(name=c.data_path,idx=c.array_index,frames=[list(k.co)for k in c.keyframe_points])for c in g.animation_data.action.fcurves]
  groups.append(dict(name=g.name,nodes=nodes,action=action))
 cl.append(dict(name=o.name,points=len(o.data.vertices),attrs=attrs,groups=groups))
nameset={x['name']for x in cl}
# Count origin poses and canopy area proxies independently from landed banks. Strength is instance scale squared,
# not pixel area or anatomical measurement. IDs are used only for within-bank adjacent-shape comparisons.
F=defaultdict(dict)
prev={}
for t in sets[mode]:
 S.frame_set(t);bpy.context.view_layer.update()
 G=bpy.context.evaluated_depsgraph_get()
 banks=defaultdict(list)
 for x in G.object_instances:
  if not x.is_instance or not x.parent:continue
  n=x.parent.original.name
  if n not in nameset or not ('leaf' in n.lower() or 'foliage'in n.lower() or 'blade' in n.lower() or 'copper'in n.lower()):continue
  M=x.matrix_world.copy();det=M.to_3x3().determinant()
  if abs(det)<=1e-12:continue
  xx,yy,zz=M.translation
  q=float(M.to_scale().length_squared)
  label=tuple(x.persistent_id)
  banks[n].append((q,xx,yy,zz,label))
 rows={}
 for n,rr in banks.items():
  vals=np.array([v[:4]for v in rr]);field=vals[:,0];z=vals[:,-1];a={v[-1]:v[:4]for v in rr};old=prev.get(n,{})
  delta=np.array([a[k][0]-old[k][0]for k in a.keys()&old.keys()])
  rows[n]=dict(count=len(rr),scale2=float(field.sum()),above_turf_count=int((z>.08).sum()),above_turf_scale2=float(field[z>.08].sum()),
    ground_scale2=float(field[z<=.08].sum()),scale_min_max=[float(field.min()),float(field.max())],height_min_max=[float(z.min()),float(z.max())],
    persistent_common=len(delta),persistent_area_delta_p95=float(np.quantile(abs(delta),.95))if len(delta)else 0.)
  prev[n]=a
 F[t]=rows
 print('LIFECYCLE SURVEY',mode,t,round(sum(v['above_turf_scale2']for n,v in rows.items()),2),flush=True)
Path(dest).write_text(json.dumps(dict(input_sha=dig(src),mode=mode,scene=S.name,intervals=json.loads(S['annual_windows']),
 render_fps=S.render.fps,graph_survey=cl if mode=='young'else [],rows=F),ensure_ascii=False,separators=(',',':'))+'\n')
