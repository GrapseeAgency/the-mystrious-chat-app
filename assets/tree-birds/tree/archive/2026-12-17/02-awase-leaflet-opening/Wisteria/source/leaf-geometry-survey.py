"""Find the exact local leaflet islands and compare the existing young pair gesture."""
import bpy,numpy as np,math,json
from collections import Counter
from pathlib import Path
D=bpy.data;s=bpy.context.scene;assert s.name.startswith('Nokori R2 •')
def buf(a):
 z=np.empty(len(a)*3,'f');a.foreach_get('co',z);return z.reshape(-1,3)
def island_info(mesh):
 n=len(mesh.vertices);par=list(range(n))
 def find(i):
  while i!=par[i]:par[i]=par[par[i]];i=par[i]
  return i
 for e in mesh.edges:
  i,j=e.vertices;x=find(i);y=find(j)
  if x!=y:par[x]=y
 comp={}
 for i in range(n):comp.setdefault(find(i),[]).append(i)
 return sorted(comp.values(),key=min)
names=['A · stem__n1__leaf__9','A · stem__n4__leaf__9','A · arm0__n1__leaf__9','A · arm4__n4__leaf__9','A · arm0.side0.shoot0__n1__leaf__9','Unfurling pinna • 13.02','Pinna • 09']
res={}
for name in names:
 o=D.objects.get(name)
 if o is None:continue
 M=o.data;K=M.shape_keys.key_blocks;F=buf(K['Full form'].data);P=buf(K['Folded primordium'].data);Z=buf(K['Mizue • opening pairs'].data)if 'Mizue • opening pairs'in K else None
 vals=[];V=island_info(M);print(name,'coordinates',F.min(0),F.max(0),'vertices',len(F),'shape-movement',np.max(np.linalg.norm(P-F,axis=1)), 'first', F[:2].tolist(),flush=True)
 for ids in V:
  c=F[ids];d=P[ids];x=Z[ids]if Z is not None else None
  g={k:np.round(v,5).tolist()for k,v in dict(base=c.mean(0),first=c[0],last=c[-1],fold=d.mean(0),extent=c.ptp(0),move=(d-c).max(0)).items()}
  if x is not None:g['youngGesture']=(x-c).mean(0).round(5).tolist()
  vals.append(dict(n=len(ids),lo=ids[0],hi=ids[-1],**g))
 print('islands',[(x['n'],x['lo'],x['base'],x['fold'])for x in vals],flush=True)
 au=K[1].id_data.animation_data.action if K[1].id_data.animation_data else None
 print('attributes',[(k.name,k.domain,k.data_type)for k in o.data.attributes],flush=True)
 p=None if not au else [(a.data_path,[(round(k.co.x,2),round(k.co.y,4))for k in a.keyframe_points])for a in au.fcurves if 'Folded primordium'in a.data_path or 'opening pairs'in a.data_path]
 res[name]=dict(attrs=[(k.name,k.domain,k.data_type)for k in o.data.attributes],islands=vals,shape_clocks=p)
print('leaf topology signatures',Counter((len(o.data.vertices),o.get('Leaflets'))for o in s.objects if 'Leaflets'in o and o.type=='MESH'),flush=True)
Path('tmp/leaf-geometry-survey.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
