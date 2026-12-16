"""Inspect the actual inherited leaf fields, timing links and nearby sockets."""
import bpy,sys,numpy as np,json,hashlib
from pathlib import Path
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];W.scene=S
P=Path(D.filepath);Q=Path(sys.argv[-1]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(P)=='73aa1ea3367459f4d8f8e1760c53c0b799ac7b00475172cbe8b2b0eb39abf6b8'
K='first_flush last_flush abscission float_days landing_delta wr_touch sway chord_m'.split()
R=dict(master_sha256=H(P),groups={},banks={},scene=S.name)
def coordinates(M,tag):
 a=M.attributes[tag];d=a.data_type;v='vector'if d=='FLOAT_VECTOR'else'value';n=3 if v=='vector'else 1
 x=np.empty((len(M.vertices),n),'f');a.data.foreach_get(v,x.ravel());return x
def bbox(P):
 return np.percentile(P,[0,10,25,50,75,90,100],axis=0).tolist()
def short(i):
 j=i.links[0]if i.links else None
 if j:return [j.from_node.name,j.from_socket.name]
 d=getattr(i,'default_value',None)
 if isinstance(d,(int,float,bool,str,type(None))):return d
 try:return list(d)
 except TypeError:return d.name if hasattr(d,'name')else str(d)
for g in D.node_groups:
 if g.bl_idname!='GeometryNodeTree':continue
 orig={i.inputs['Name'].default_value for i in g.nodes if i.bl_idname=='GeometryNodeInputNamedAttribute'and not i.inputs['Name'].is_linked}
 if not {'abscission','float_days'}<=orig:continue
 R['groups'][g.name]=dict(users=g.users,labels=[n.name for n in g.nodes if n.bl_idname in ('ShaderNodeMapRange','GeometryNodeInstanceOnPoints','GeometryNodeSetPosition','GeometryNodeInputSceneTime')],
  nodes={n.name:dict(type=n.bl_idname,operation=getattr(n,'operation',None),range_type=getattr(n,'interpolation_type',None),clamp=getattr(n,'clamp',None),
      inputs={i.name:short(i)for i in n.inputs if i.enabled},out={i.name:[[s.to_node.name,s.to_socket.name]for s in i.links]for i in n.outputs if i.enabled})
   for n in g.nodes if n.name in ('Days since release','Detach and settle','Airborne until its own arrival','Local frame · retain the clearing calendar','Airborne until its own arrival','The previous leaf is still here','Current cohort · never realize') or
     n.bl_idname=='ShaderNodeMapRange' and any(any(se in a.name.lower()for se in ('settle','release','descen','drop','leav'))for a in n.inputs)})
for o in S.objects:
 if o.type!='MESH' or not all(o.data.attributes.get(k) is not None for k in K):continue
 active=[m.node_group.name for m in o.modifiers if m.type=='NODES' and m.node_group and m.node_group.name in R['groups']]
 if not active:continue
 M=o.data;d={k:coordinates(M,k)for k in K}
 a=np.empty(3*len(M.vertices),'f');M.vertices.foreach_get('co',a);p=a.reshape(-1,3)
 c=[q.name for q in o.users_collection]
 R['banks'][o.name]=dict(n=len(p),groups=active,attrs=sorted(q.name for q in M.attributes),stats={k:bbox(v)for k,v in d.items()},
    source_z=bbox(p[:,2]),height_against_old_landing=bbox(p[:,2]-d['wr_touch'][:,2]),cole=c,
    actual_old_height_from_landing_delta=bbox(-d['landing_delta'][:,2]))
 print('QUIET BANK',o.name,len(p),active,'base height',','.join(str(round(t,2))for t in bbox(p[:,2])),flush=True)
 z=Q.parent/(f'bank-{len(R["banks"]):02d}.npz');np.savez_compressed(z,p=p,**d);R['banks'][o.name]['local_study']=z.name
Q.write_text(json.dumps(R,ensure_ascii=False,indent=2))
print('QUIET INSPECTION COMPLETE',len(R['banks']),len(R['groups']),flush=True)
