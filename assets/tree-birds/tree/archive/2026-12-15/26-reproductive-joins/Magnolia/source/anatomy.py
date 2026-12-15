"""Native lower shoe probe: inventory joins on original terminal reproductive parts."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
from collections import Counter
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
OLD='6551ffd62ea81d69d672016b1f989e5f124e9d9e10d03d967360b48f4f0fdfb5'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==OLD
def A(items,field,n=3,dtype='f'):
 a=np.empty((len(items),n),dtype=dtype);items.foreach_get(field,a.ravel());return a
def components(o):
 m=o.data;q=A(m.vertices,'co');ends=A(m.edges,'vertices',2,'i');center=np.arange(len(q));size=np.ones(len(q))
 def find(j):
  while center[j]!=j:
   center[j]=center[center[j]];j=center[j]
  return j
 for a,b in ends:
  a=find(a);b=find(b)
  if a==b: continue
  if size[a]<size[b]:a,b=b,a
  center[b]=a;size[a]+=size[b]
 groups=np.array([find(i) for i in range(len(q))]);mat=A(m.polygons,'material_index',1,'i').ravel()
 p=A(m.polygons,'loop_start',1,'i').ravel()
 loop=A(m.loops,'vertex_index',1,'i').ravel()
 face_groups=groups[loop[p]]
 rows=[]
 for i,N in Counter(groups).most_common():
  ix=np.flatnonzero(groups==i);P=q[ix]*1000
  faces=np.flatnonzero(face_groups==i);face_material=dict(Counter(int(t)for t in mat[faces]))
  radius=np.linalg.norm(P[:,:2],axis=1)
  rows.append(dict(points=int(N),first=int(ix.min()),component=int(i),lo=P.min(0).tolist(),hi=P.max(0).tolist(),
    rmin=float(radius.min()),rmax=float(radius.max()),face_material=face_material,
    sliced={str(round(float(z),2)):int(np.count_nonzero(abs(P[:,2]-z)<.004))for z in np.unique(P[:,2].round(2)) if z<=14 and N>=28}))
 return q,groups,rows
select=sorted((o for o in bpy.data.objects if o.type=='MESH'and o.name.split()[0] in ('Bud','Cup','Fruit') and len(o.name.split())>=3 and o.name.split()[1].isdigit() and len(o.data.vertices)>30),key=lambda o:o.name)
report=[]
for o in select:
 q,c,parts=components(o)
 row=dict(object=o.name,mesh=o.data.name,num=len(q),users=o.data.users,materials=[mat.name for mat in o.data.materials],
  modifiers=[[m.name,m.type]for m in o.modifiers],shape_keys=bool(o.data.shape_keys),parts=parts)
 report.append(row)
 if o.name.split()[1] in ('00','01'):
  print(row['object'],row['mesh'],len(q),row['materials'],row['modifiers'],[(r['points'],r['lo'],r['hi'],r['face_material'])for r in parts[:8]],flush=True)
  np.savez_compressed(D/(o.name.split()[0]+'-'+o.name.split()[1]+'.npz'),co=q,groups=c)
(D/'terminal-anatomy.json').write_text(json.dumps(dict(input=OLD,protos=report),ensure_ascii=False,indent=2)+'\n')
print('Original terminal prototypes:',Counter(o.name.split()[0]for o in select),flush=True)
