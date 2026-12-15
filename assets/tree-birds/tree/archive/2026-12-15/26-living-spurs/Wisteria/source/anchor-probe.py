"""Measure woody tube patterns and same-parent support seats in the published file."""
from pathlib import Path
from collections import Counter
import bpy,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Nodo')
whips=sorted((o for o in s.objects if o.name.startswith('Whip · ')),key=lambda q:q.name)
axils=sorted((o for o in s.objects if o.name.startswith('Axil · ')),key=lambda q:q.name)
tube_objects=[]
preserve=set()
def pattern(o):
 m=o.data;ns=[p for p in m.polygons if len(p.vertices)>4]
 f=ns[0];n=len(f.vertices)
 if set(f.vertices)!=set(range(n)):return
 ends=[p for p in ns[1:]if p.material_index==0 and len(p.vertices)==n and len(set(i//n for i in p.vertices))==1]
 if not ends:return
 f1=ends[0];L=max(f1.vertices)+1
 assert (L//n)*n==L and ns.index(f1)==1
 # One capped woody tube; later islands and their connections are untouched.
 assert len(set(f1.vertices))==n and all(p.material_index==0 for p in m.polygons[:f1.index+1])
 coords=np.array([q.co[:]for q in m.vertices[:L]],dtype='d').reshape(-1,n,3)
 radii=np.linalg.norm(coords-coords.mean(1)[:,None,:],axis=2).mean(1)
 return n,L,len(coords),float(radii[0]),float(radii[-1]),[p.index for p in (f,f1)]
for a in whips+axils:
 q=pattern(a)
 if not q:continue
 stem=a.name.split(' · ',1)[1].split('/')[0]
 o=D.objects.get('A · '+stem)
 if not o or o.type!='MESH' or not o.data.shape_keys or o.parent!=a.parent:continue
 assert not a.data.shape_keys and not a.modifiers
 tube_objects.append((a,o,q));preserve|={a,o}
roots=set(preserve)
for o in roots:
 p=o.parent
 while p:preserve.add(p);p=p.parent
print('CANDIDATES',len(whips),len(axils),len(tube_objects),Counter((p[0],p[2])for _,_,p in tube_objects),flush=True)
assert tube_objects
D.batch_remove(ids=[o for o in D.objects if o not in preserve]);D.orphans_purge(do_recursive=True)
def xyz(o):
 m=o.data;a=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def W(o,a):
 x=np.array(o.matrix_world);return a@x[:3,:3].T+x[:3,3]
def hide(o):return o.hide_viewport or o.hide_render
data={}
for f in (12,48,93,149,190,302,423,525,620,700,820,920,967,991,1017,1040,1068,1092):
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();cached={}
 for a,o,p in tube_objects:
  if hide(a)or hide(o):continue
  w=a.evaluated_get(d);b=o.evaluated_get(d)
  if o not in cached:
   z=W(b,xyz(b));m=b.data
   first=len(m.polygons[0].vertices);records=z.reshape(-1,first,3);c=records.mean(1)
   B=BVHTree.FromPolygons(z.tolist(),[list(poly.vertices)for poly in m.polygons])
   cached[o]=(B,c,records)
  B,c,records=cached[o];r,_,_,d0,_,_=p
  X=W(w,xyz(w)[:r*2]).reshape(-1,r,3);a0,a1=X.mean(1);near=B.find_nearest(V(a0))
  if near[0]is None:continue
  point=np.asarray(near[0]);nor=np.asarray(near[1]);out=(a0-point)@nor
  u=c[1:]-c[:-1];path=np.clip(np.einsum('ij,ij->i',a0-c[:-1],u)/np.maximum(np.einsum('ij,ij->i',u,u),1e-14),0,1)
  p0=c[:-1]+path[:,None]*u;j=int(np.linalg.norm(a0-p0,axis=1).argmin())
  rr=np.linalg.norm(records-records.mean(1)[:,None,:],axis=2).mean(1)
  z={'f':f,'out_m':float(out),'gap_m':float((V(a0)-near[0]).length),'normal':nor.tolist(),
     'axis0':a0.tolist(),'axis1':a1.tolist(),'nearest_wall':point.tolist(),'radius':d0,'wood_radius':float(rr[j]*(1-path[j])+rr[j+1]*path[j]),
     'path_index':j,'weight_to_next':float(path[j]),'world_centerline':p0[j].tolist(),
     'normal_in_local':list((w.matrix_world.to_3x3().transposed()@near[1]).normalized()),
     'to_wall_in_local':list(w.matrix_world.to_3x3().inverted()@(near[0]-V(a0))),
     'path_vec_in_local':list(w.matrix_world.to_3x3().inverted()@(V(p0[j])-V(a0)))}
  item=data.setdefault(a.name,{'support':o.name,'pattern':p,'seen':[]})
  item['seen'].append(z)
Path('anchor-probe.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
for k,v in sorted(data.items(),key=lambda a:(not(a[0].startswith('Whip')),a[0]))[:20]:
 print(k,v['support'],[(z['f'],round(z['out_m']*1000,3),round(z['wood_radius']*1000,2))for z in v['seen']],flush=True)
print('COUNT',len(data),sum(len(i['seen'])for i in data.values()),flush=True)
