"""Track the same native settled tepal at identical ground centers across inherited dates."""
import bpy,sys,json,hashlib,math,itertools
from pathlib import Path
import numpy as np
P=Path(sys.argv[-1])
with open(bpy.data.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='1530c7af0b502fff8de4de9e6725e150cb1792dec2390e6e163e34b60d3ad4c4'
Z={}
for tag,frames in [('01',(3780,3786,3790,3795,3800,9633,9640,9648,9652,9656,9660)),('04',(3780,3786,3790,3795,3800,9628,9631,9635,9638,9642,9644))]:
 s=next(x for x in bpy.data.scenes if x.name.startswith(tag));bpy.context.window.scene=s
 actors={'Flower • before leaves','Field / Side flowers','Field / Early cups','P / Flower • before leaves','Profile / Side flowers','Profile / Early cups'}
 B={}
 for f in frames:
  s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();vis={}
  for k in g.object_instances:
   if not k.is_instance or k.parent.name not in actors or not k.object.name.startswith('Tepal '):continue
   M=np.array(k.matrix_world,'<f4');p=M[:3,3]; n=np.linalg.norm(M[:3,:3],axis=0)
   if not 0.013<float(p[2])<.135 or not np.all(n>.0001):continue
   # Native settled origins are held; matched normalized orientation is checked separately.
   key=(k.parent.name,k.object.name,tuple(round(float(v),5)for v in p))
   if key in vis:vis[key]=None;continue
   vis[key]={'origin':p.tolist(),'size':n.tolist(),'orientation':(M[:3,:3]/n).tolist(),'matrix':M.tolist()}
  B[f]={k:v for k,v in vis.items()if v is not None}
  print(tag,f,'outer floor keys',len(B[f]),flush=True)
 steps=[]
 for f,g0 in itertools.combinations(frames,2):
  if not 3<=g0-f<=15:continue
  a,b=B[f],B[g0]
  K=[];same=0;sm=0
  for k in a.keys()&b.keys():
   X,Y=a[k],b[k];delta=np.max(abs(np.asarray(X['orientation'])-Y['orientation']))
   if delta>2.e-5:continue
   if np.linalg.norm(np.asarray(X['origin'])-Y['origin'])>1.e-5:continue
   same+=1
   r=np.asarray(Y['size'])/X['size']
   if max(r)<.85 and min(r)>.08 and max(r)-min(r)<2.e-5 and X['size'][0]>.35:
    sm+=1
    K.append(dict(owner=k[0],donor=k[1],position=X['origin'],from_pose=X,to_pose=Y,ratio=r.tolist(),
         floor_distance=math.hypot(k[2][0],k[2][1])))
  K.sort(key=lambda v:abs(v['ratio'][0]-.44)+(v['floor_distance']*.013))
  steps.append(dict(start=f,end=g0,same_centers_and_orientation=same,uniform_shrink_rows=sm,proof_instances=K[:8]))
 Z[tag]=dict(frames=frames,tracking=steps)
(P/'rest-track.json').write_text(json.dumps(Z,indent=1,ensure_ascii=False))
