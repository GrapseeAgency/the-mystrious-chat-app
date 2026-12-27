"""Actual metric source donor checks, not Blender or artistic pixel validation."""
import argparse, collections, hashlib, importlib.util, json, math, pathlib, random, re, sys, types
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
stub=load('vector_stub',a.vector_stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py')
sys.path.insert(0,str(a.candidate));import plant_graph as pg
MO={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.base/'author.py').read_text()))}
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
assert all(M[n]==i for n,i in MO.items()) and len(M)==len(MO)+3
assert set(x.name for x in a.base.glob('*.py'))==set(x.name for x in a.candidate.glob('*.py'))
assert [n for n in sorted(x.name for x in a.base.glob('*.py')) if sha(a.base/n)!=sha(a.candidate/n)]==['author.py','organs.py']
def same(g,h):return g.v==h.v and g.f==h.f and g.mi==h.mi and g.folded_v==h.folded_v and g.leaf_pivots==h.leaf_pivots
def topology(g,h):return g.f==h.f and g.mi==h.mi and g.leaf_pivots==h.leaf_pivots
def closed(g,lo,hi):
 faces=[q for q in g.f if all(lo<=k<hi for k in q)]
 edges=collections.Counter(tuple(sorted((v,w))) for q in faces for v,w in zip(q,q[1:]+q[:1]))
 assert edges and set(edges.values())=={2},(lo,hi,collections.Counter(edges.values()))
 return len(faces)
result={'rhodo_unchanged':[],'camellia_leaf':[],'camellia_bud':[],'source_only':True}
for rho,slug in [(True,'rhododendron-arboreum'),(False,'camellia-japonica')]:
 cfg,_,_=pg.graph(slug)
 for j in range(8):
  for renewal in (False,True):
   g,L=old.foliage_geo(rho,cfg,j,MO,renewal);h,S=new.foliage_geo(rho,cfg,j,M,renewal);assert L==S and topology(g,h)
   for l,z,base in h.leaf_pivots:assert g.v[l:l+18]==h.v[l:l+18]
   if rho:assert same(g,h)
   else:assert g.v!=h.v
  for fn in ('pioneer_geo','upper_individual_leaf_geo','adult_annual_foliage_geo'):
   g=getattr(old,fn)(rho,cfg,j,MO);h=getattr(new,fn)(rho,cfg,j,M)
   if isinstance(g,tuple):g,gl=g;h,hl=h;assert gl==hl
   assert topology(g,h)
   if rho:assert same(g,h)
   else:assert g.v!=h.v
  g=old.bud_geo(rho,cfg,j,MO);h=new.bud_geo(rho,cfg,j,M)
  if rho:
   assert same(g,h);result['rhodo_unchanged'].append(j);continue
  rx,ry,H,c,body_end=h.cam_bud_body_shape;closed(h,0,body_end)
  groups=h.cam_bud_scale_groups;assert len(groups)==16
  base_inside=[];free_outside=[]
  for tier,lo,hi,start,stop in groups:
   closed(h,lo,hi)
   def implicit(q):return (q[0]/rx)**2+(q[1]/ry)**2+((q[2]-c)/(H*.5))**2
   base_inside.append(max(implicit(q) for q in h.v[lo:lo+14]))
   free_outside.append(min(implicit(q) for q in h.v[hi-14:hi]))
   assert all(math.isfinite(x) for q in h.v[lo:hi] for x in q)
  assert max(base_inside)<1 and min(free_outside)>1.03
  diam=max(max(q[i] for q in h.v)-min(q[i] for q in h.v) for i in (0,1));height=max(q[2] for q in h.v)-min(q[2] for q in h.v)
  assert .018<=diam<=.025 and .019<=height<=.024 and .8<height/diam<1.25
  result['camellia_bud'].append(dict(variant=j,scale_tiers=[5,6,5],closed_scales=len(groups),diameter_m=diam,height_m=height,max_base_ellipsoid_implicit=max(base_inside),minimum_free_tip_ellipsoid_implicit=min(free_outside),vertices=len(h.v),faces=len(h.f)))
  for length,width in [(0.055,.026),(0.075,.037),(0.100,.05)]:
   before=old.Geo();after=new.Geo()
   old.leaf(before,False,(0,0,0),0,length,width,.008,0,random.Random(j),MO)
   new.leaf(after,False,(0,0,0),0,length,width,.008,0,random.Random(j),M)
   assert topology(before,after) and before.v[:18]==after.v[:18]
   half=[(after.v[18+i*14+12][1]-after.v[18+i*14][1]) for i in range(49)]
   assert all(x>0 for x in half)
   mid=half.index(max(half));assert .38<=mid/48<=.55 and .94<=max(half)/width<=1.06
   assert .22<=half[43]/max(half)<=.40 and half[-1]/max(half)<.02
   assert all(after.v[18+i*14][0]<after.v[18+(i+1)*14][0] for i in range(48))
   result['camellia_leaf'].append(dict(variant=j,length_m=length,width_m=max(half),widest_fraction=mid/48,distal_width_fraction=half[43]/max(half),petiole_unchanged=True,face_topology_unchanged=True))
result['source_sha256']={n.name:sha(n) for n in a.candidate.glob('*.py')}
a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('PASS Rhodo variants',len(result['rhodo_unchanged']),'Cam actual outline',len(result['camellia_leaf']),'Cam bud',len(result['camellia_bud']))
