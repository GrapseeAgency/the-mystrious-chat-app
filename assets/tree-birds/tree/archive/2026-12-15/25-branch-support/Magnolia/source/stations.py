"""Build the terminal support register from matching original annual cages."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
from mathutils.kdtree import KDTree
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
def ar(a,k='co',n=3,dtype='f'):
 b=np.empty(len(a)*n,dtype=dtype);a.foreach_get(k,b);return b.reshape(-1,n).astype('d')
def attr(o,n):
 return ar(o.data.attributes[n].data,'value',1).ravel()
root_bud=558
result={}
for s in bpy.data.scenes:
 if not s.name.startswith(('01','04')):continue
 bpy.context.window.scene=s
 field=s.name[:2]=='01';pre='' if field else 'P / '
 scene_name=s.name[:2]
 buds=s.objects[pre+'Bud • winter casing'];F=s.objects[pre+'Flower • before leaves']
 x=ar(buds.data.shape_keys.key_blocks[-1].data)
 early=attr(F,'first spring');last=attr(F,'last spring');size=attr(F,'size')
 registry=KDTree(len(x))
 for k,v in enumerate(x):registry.insert(v,k)
 registry.balance()
 rows=[];closest=None
 for o in s.objects:
  if o.get('branch order')!=4 or 'V67 ID' not in o:continue
  q=ar(o.data.shape_keys.key_blocks[-1].data)
  assert q.shape==(54,3),(o.name,q.shape)
  cells=q.reshape(9,6,3);center=cells.mean(1)
  sep=np.linalg.norm(cells-center[:,None,:],axis=2).mean(1)
  step=np.linalg.norm(np.diff(center,axis=0),axis=1)
  focus,k,d=registry.find(center[-1])
  scores=[]
  for j1 in range(20,24):
   kb=next((a for a in o.data.shape_keys.key_blocks if a.name.endswith(str(j1+2))),None)
   if kb is None:continue
   Q=ar(kb.data);B=ar(buds.data.shape_keys.key_blocks[j1].data)[k]
   R=Q.reshape(9,6,3);C=R.mean(1)
   scores.append(dict(year=j1+2,tip_gap_mm=float(1000*np.linalg.norm(C[-1]-B)),radii_mm=(1000*np.linalg.norm(R-C[:,None,:],axis=2).mean(1)).tolist(),step_mm=(1000*np.linalg.norm(np.diff(C,axis=0),axis=1)).tolist()))
  row=dict(id=o['V67 ID'],name=o.name,ancestor=o['support'],born=int(o['first sampled age']),station=int(k),tip_error_mm=float(1000*d),
      day_first_flower=float(early[k]),last_year=float(last[k]),flower_size=float(size[k]),radii_mm=(sep*1000).tolist(),segment_lengths_mm=(step*1000).tolist(),
      last_length_over_radius=float(step[-1]/sep[-1]),cameras=[a.name for a in o.modifiers],controls=scores)
  rows.append(row)
  if field and o['V67 ID']=='trunk-1-late1-3-2':closest=row
 if field:
  assert closest and closest['station']==558,closest
  print('Focus',json.dumps(closest,ensure_ascii=False),flush=True)
 counts={}
 for lim in (1.,4.,8.,15.,25.):
  for radius in (1.5,2.,2.5,3.):
   c=sum(x['tip_error_mm']<=lim and x['day_first_flower']<25. and x['segment_lengths_mm'][-1]>45. and x['radii_mm'][-1]<radius and x['last_length_over_radius']>50 for x in rows)
   counts[str((lim,radius))]=c
 print('COUNT',s.name,len(rows),counts,flush=True)
 result[scene_name]=dict(all=rows,counts=counts,focus=closest)
(D/'stations.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
