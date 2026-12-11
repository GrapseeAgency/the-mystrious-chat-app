import bpy,sys,pathlib,json,numpy as np
from mathutils.bvhtree import BVHTree
D=pathlib.Path(sys.argv[sys.argv.index('--')+1]); times=[float(x) for x in sys.argv[sys.argv.index('--')+2].split(',')];s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();oL=[o for o in s.objects if o.get('kind')=='source-leaf'];data={};allpairs=0
for t in times:
 f=int(t);sf=t-f;s.frame_set(f,subframe=sf);dg.update();alive=[o for o in oL if o['source_first_day']<=min(t,719) and ('explicit_release_day' not in o or o['explicit_release_day']>min(t,719)) and o.evaluated_get(dg).matrix_world.to_scale().x>.000005];A=[]
 for o in alive:
  p=o.evaluated_get(dg);m=p.data;arr=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',arr.ravel());M=np.array(p.matrix_world);w=(arr[:526]@M[:3,:3].T+M[:3,3]).astype('f');A.append([o['source_organ_id'],w.min(0),w.max(0),w,m,None])
 def get(i):
  a=A[i]
  if a[-1] is None:
   me=a[-2];me.calc_loop_triangles();tr=me.loop_triangles;ii=np.empty((len(tr),3),np.int32);tr.foreach_get('vertices',ii.ravel());ii=ii[np.all(ii<526,axis=1)];assert len(ii)==945;a[-1]=BVHTree.FromPolygons(a[3].tolist(),ii.tolist(),all_triangles=True,epsilon=0)
  return a[-1]
 broad=0;hits=[];ids=sorted(range(len(A)),key=lambda i:A[i][1][0])
 for ai,i in enumerate(ids):
  a=A[i]
  for j in ids[ai+1:]:
   b=A[j]
   if b[1][0]>a[2][0]:break
   if np.any(a[1]>b[2]) or np.any(b[1]>a[2]):continue
   broad+=1;h=get(i).overlap(get(j))
   if h:hits.append([a[0],b[0],len(h)])
 pair=len(A)*(len(A)-1)//2;allpairs+=pair;data[str(t)]={'attached':len(A),'allPairs':pair,'boxOverlap':broad,'surfaceContacts':hits};print('CROWN',t,len(A),pair,len(hits),flush=True)
D.write_text(json.dumps({'reading':'Actual evaluated triangle surface of attached blade laminas only. Finite sampled instants; not bird/stem/litter/self intersections.','samples':data,'pairObservations':allpairs},separators=(',',':'))+'\n')
