"""Measure the moving reverse. Blender 4.3.2, no source or scene writes."""
import sys,bpy,json,hashlib,time,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=Path(sys.argv[sys.argv.index('--')+1])
sc=next(o for o in bpy.data.scenes if o.name.startswith('01'))
bpy.context.window.scene=sc
H=json.loads((D/'unfurl.json').read_text());K=H['down']['per_blade']
dg=lambda :bpy.context.evaluated_depsgraph_get()
start=time.time()
def arr(h,field='co',N=3):
 q=np.empty(len(h)*N,'f');h.foreach_get(field,q)
 return q.reshape(-1,N).astype('d') if N>1 else q.astype('d')
def triangles(m):
 m.calc_loop_triangles()
 q=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',q)
 return q.reshape(-1,3)
def bvh(v,t):
 ids,sub=np.unique(t,return_inverse=True)
 return BVHTree.FromPolygons(v[ids],sub.reshape(-1,3),all_triangles=True)
def norm(q):return np.linalg.norm(q,axis=-1)
def unit(q):return q/np.maximum(1.e-12,norm(q)[:,None])
def field(m,key):
 x=m.attributes[key];v=x.data_type=='FLOAT_VECTOR';return arr(x.data,'vector'if v else'value',3 if v else 1)
def tessellated(o):
 m=o.data;X=arr(m.vertices)*1000.;ids=triangles(m)
 down=field(m,'Unfurl hair')>.5
 low=field(m,'Unfurl underside')>.5
 old=~(down|low);q=field(m,'Axil tissue')
 blade=old&(q<.5)
 top=old&(q>2.5)
 assert sum(old)==3839 and sum(down)==K*5 and sum(low)==1530
 assert sum(blade)==1225 and sum(top)==sum(low)
 points=X[old];hair=X[down].reshape(K,5,3)
 n=arr(m.vertices,'normal')[old]
 key=field(m,'Unfurl anchor')[down].reshape(K,5,3)
 assert np.all(key==key[:,0:1])
 a,b=key[:,0,:2].astype('i').T;u=key[:,0,2:3]
 assert np.all((u>0)&(u<1)) and all(q[old][a]<.5) and all(q[old][b]<.5)
 arrow=unit((1-u)*n[a]+u*n[b])
 start=points[a]*(1-u)+points[b]*u
 delta=hair[:,:2].mean(1)-start
 depth=np.sum(delta*arrow,1)
 miss=norm(delta-.011*arrow)
 # Verify both indexed ends belong to an actual, still-intact mesh edge.
 original=np.flatnonzero(old)
 edges=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',edges)
 pairs=set(map(tuple,np.sort(edges.reshape(-1,2),axis=1)))
 assert all(tuple(sorted(z))in pairs for z in zip(original[a],original[b]))
 # Separately verify the visible tapered triangles physically intersect
 # the bent lamina at their roots. Merely touching an edge is insufficient.
 w=ids[blade[ids].all(1)];tuft=ids[down[ids].all(1)]
 assert len(tuft)==K*3
 owner=np.full(len(X),-1);owner[down]=np.repeat(np.arange(K),5)
 rid=owner[tuft[:,0]]
 assert np.all(owner[tuft]==rid[:,None])
 skin=bvh(X,w);strands=bvh(X,tuft)
 matched=set(rid[i] for i,j in strands.overlap(skin))
 vertical=np.sum((start-hair[:,4])*arrow,axis=1)
 assert miss.max()<.00023 and vertical.min()>.091,(miss.max(),vertical.min())
 assert len(matched)>K*.95,(o.name,len(matched),K)
 # Measure both vascular traces independently against the real folded faces.
 def offsets(v):
  return np.array([skin.find_nearest(row)[3]for row in v])
 above=offsets(X[top]);below=offsets(X[low])
 assert np.max(above)<.051 and np.max(below)<.045
 return dict(fibres=K,missing=sorted(set(range(K))-matched),contact_at_surface=int(len(matched)),verified_edges=K,
   root_error_max_mm=float(max(miss)),min_tip_projection_mm=float(vertical.min()),
   median_tip_projection_mm=float(np.median(vertical)),max_tip_projection_mm=float(vertical.max()),
   upper_vein_p50_p100_mm=np.percentile(above,[50,100]).tolist(),
   lower_vein_p50_p100_mm=np.percentile(below,[50,100]).tolist(),
   hash_of_deformed_blade=hashlib.sha256(X[blade].astype('<f4').tobytes()).hexdigest())
if __name__=='__main__':
 rows=[];optics=[]
 for fr in (1285,1294,1319,1390,1434,1447):
  sc.frame_set(fr);g=dg()
  for name,lens in H['lenses'].items():
     if lens['frame']!=fr:continue
     c=sc.objects[name].evaluated_get(g)
     err=1000.*(c.matrix_world@Vector((0.,0.,-c.data.dof.focus_distance))-Vector(lens['aim'])).length
     assert not c.constraints and not c.parent and err<.002
     optics.append(dict(camera=name,frame=fr,centre_error_mm=err,width_mm=1000.*c.data.sensor_width*c.data.dof.focus_distance/c.data.lens))
  if fr not in (1285,1319,1434):continue
  for i in range(16):
     obj=bpy.data.objects['Blade %02d • lamina and veins'%i]
     ev=obj.evaluated_get(g)
     assert 'Unfurl hair'in ev.data.attributes,(obj.name,len(ev.data.vertices))
     rows.append(dict(donor=obj.name,frame=fr,**tessellated(ev)))
  print('TISSUE',fr,'rows',len(rows),'contacts',sum(k['contact_at_surface']for k in rows),'elapsed',round(time.time()-start,1),flush=True)
 assert len(rows)==48 and len(optics)==len(H['lenses'])
 for o in set(q['donor']for q in rows):
  assert len(set(q['hash_of_deformed_blade']for q in rows if q['donor']==o))>=2
 out=dict(master=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
  scope='Contact on the actual reverse of 16 deformed donor blades before placement. A hair is counted at most once per donor per date. Indexed support edges and native triangle intersections are measured separately. Counts are sampled observations, not distinct fibres in a crown. Local donor millimetres, not field dimensions or calibrated botanical data.',
  shape_samples=rows,camera_calibration=optics,contacts=sum(r['contact_at_surface']for r in rows),
  observations=sum(r['fibres']for r in rows),maximum_root_error_mm=max(r['root_error_max_mm']for r in rows))
 (D/'fine-hairs.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print('CONTACT',out['contacts'],'of',out['observations'],'max',out['maximum_root_error_mm'],flush=True)
 
