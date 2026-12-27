"""Pure source geometry and branch/leader extent checks, no native execution."""
import argparse,hashlib,importlib.util,json,math,pathlib,re,sys,types
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
V=load('vector_stub',a.vector_stub).Vector;m=types.ModuleType('mathutils');m.Vector=V;sys.modules['mathutils']=m
old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py');legacy=load('legacy_graph',a.candidate/'legacy_plant_graph.py')
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
assert [n for n in sorted(p.name for p in a.base.glob('*.py')) if sha(a.base/n)!=sha(a.candidate/n)]==['author.py','organs.py','vascular_skin_final.py']
rows=[]
for rho,slug in [(False,'camellia-japonica'),(True,'rhododendron-arboreum')]:
 cfg=legacy.SPECIES[slug]
 for j in range(8):
  g=old.upper_individual_leaf_geo(rho,cfg,j,M);h=new.juvenile_upper_leaf_geo(rho,cfg,j,M)
  adult=new.upper_individual_leaf_geo(rho,cfg,j,M)
  assert g.v==adult.v and g.f==adult.f and g.mi==adult.mi
  assert g.f==h.f and g.mi==h.mi and g.leaf_pivots==h.leaf_pivots and g.v[:18]==h.v[:18]
  if not rho:assert g.v==h.v;continue
  width=lambda o:max(q[1] for q in o.v)-min(q[1] for q in o.v)
  area=lambda o:sum(V(o.v[q[1]]).__sub__(V(o.v[q[0]])).cross(V(o.v[q[2]])-V(o.v[q[0]])).length/2 for q in o.f if len(q)>=3)
  w0,w1=width(g),width(h);assert w1>w0*1.10 and w1<=.049
  tip=max(range(len(g.v)),key=lambda i:g.v[i][0]);assert h.v[tip][2]<g.v[tip][2]
  rows.append({'variant':j,'old_blade_extent_width_m':w0,'new_blade_extent_width_m':w1,'width_gain':w1/w0,'old_surface_proxy_tri_area_m2':area(g),'new_surface_proxy_tri_area_m2':area(h),'petiole_and_topology_exact':True})
print('leaf source PASS',flush=True)
sys.path.insert(0,str(a.candidate));import plant_graph as pg
oldskin=load('old_skin',a.base/'vascular_skin_final.py');newskin=load('new_skin',a.candidate/'vascular_skin_final.py')
land=[]
for rho,slug in [(False,'camellia-japonica'),(True,'rhododendron-arboreum')]:
 cfg,axes,sites=pg.graph(slug);A=oldskin.Skin(cfg,axes,slug)
 # Shallow copies share identical static atlas; only positions method differs.
 import copy
 B=copy.copy(A);B.__class__=newskin.Skin
 assert A.descriptors==B.descriptors and A.faces==B.faces and A.proof==B.proof
 hosts={0}|{x.id for x in axes if hasattr(x,'_living_parent_support')}|{x.id for x in axes if x.kind=='root'}
 A.plans={i:p for i,p in A.plans.items() if i in hosts};B.plans=A.plans
 A.descriptors=[q for q in A.descriptors if q[0] in hosts];B.descriptors=A.descriptors
 for f in (45,85,115,140,180,235,365):
  x=A.positions(f);y=B.positions(f)
  changed=[(d,math.dist(q,r)) for d,q,r in zip(A.descriptors,x,y) if q!=r]
  if not rho or f in (45,235,365):assert not changed,(slug,f,len(changed))
  else:
   assert changed and all(d[0]==0 or hasattr(axes[d[0]],'_living_parent_support') for d,_ in changed)
   maxdelta=max(v for _,v in changed);assert maxdelta<.035
  land.append({'species':slug,'frame':f,'changed_vertices':len(changed),'max_delta_m':max((v for _,v in changed),default=0.),'root_coordinates_exact':True,'path_ids_and_atlas_exact':True})
  print(slug,f,len(changed),flush=True)
a.output.write_text(json.dumps({'source_only':True,'native_or_visual_acceptance':False,'leafs':rows,'wood':land,'source_sha256':{p.name:sha(p) for p in sorted(a.candidate.glob('*.py'))}},sort_keys=True,indent=2)+'\n')
