"""Actual faceted bud body and perule shell base/free-edge separation."""
import argparse,hashlib,importlib.util,json,math,pathlib,re,sys,types
p=argparse.ArgumentParser();p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
V=load('vector_stub',a.vector_stub).Vector;m=types.ModuleType('mathutils');m.Vector=V;sys.modules['mathutils']=m
org=load('actual_organs',a.candidate/'organs.py');legacy=load('legacy_graph',a.candidate/'legacy_plant_graph.py')
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
rows=[]
for variant in range(8):
 g=org.bud_geo(False,legacy.SPECIES['camellia-japonica'],variant,M)
 rx,ry,H,c,end=g.cam_bud_body_shape;center=V((0,0,c))
 planes=[]
 for f in g.f:
  if not all(i<end for i in f):continue
  for j in range(1,len(f)-1):
   x,y,z=map(lambda i:V(g.v[i]),(f[0],f[j],f[j+1]))
   n=(y-x).cross(z-x).normalized()
   if n.dot(center-x)>0:n=-n
   planes.append((x,n))
 # Convex polytope proves actual finite-body containment.
 assert max(n.dot(V(q)-x) for q in g.v[:end] for x,n in planes)<1e-12
 def outside(q):q=V(q);return max(n.dot(q-x) for x,n in planes)
 root=max(outside(q) for _,lo,hi,_,_ in g.cam_bud_scale_groups for q in g.v[lo:lo+14])
 free=min(outside(q) for _,lo,hi,_,_ in g.cam_bud_scale_groups for q in g.v[hi-14:hi])
 rows.append({'variant':variant,'actual_body_triangles':len(planes),'max_perule_basal_vertex_signed_support_distance_m':root,'min_perule_free_edge_signed_support_distance_m':free,'all_bases_inside_actual_faces':root<0,'all_free_edges_outside_actual_faces':free>0})
 print(variant,root,free,flush=True)
assert all(q['all_bases_inside_actual_faces'] and q['all_free_edges_outside_actual_faces'] for q in rows),rows
a.output.write_text(json.dumps({'actual_source_organ_sha256':hashlib.sha256((a.candidate/'organs.py').read_bytes()).hexdigest(),'source_only':True,'variants':rows},sort_keys=True,indent=2)+'\n')
