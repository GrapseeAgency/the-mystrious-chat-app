"""Actual all juvenile-only changed donors, original fixed petiole and shell.
No full tree dates/native or whole-crown collision evaluation."""
import argparse,hashlib,json,pathlib,sys,math,importlib.util,types,re,ast
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
oldpins={p.name:h(p)for p in sorted(a.base.glob('*.py'))};newpins={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in oldpins if oldpins[n]!=newpins[n]]==['organs.py'];assert set(newpins)-set(oldpins)=={'juvenile_photosynthetic_blade.py'}
def funcs(p):return {q.name:ast.dump(q,include_attributes=False)for q in ast.parse(p.read_text()).body if isinstance(q,ast.FunctionDef)}
of,nf=funcs(a.base/'organs.py'),funcs(a.candidate/'organs.py')
assert [k for k in of if of[k]!=nf[k]]==['pioneer_geo','juvenile_upper_leaf_geo']
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
stub=load('stub',a.stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.candidate));old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py')
from legacy_plant_graph import SPECIES
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
rows=[];fixed=0;paired=0;unchanged_rho_t2=0
def side(g,lo):
 a=[sum(g.v[lo+i][j]for i in range(6))/6 for j in range(3)];b=[sum(g.v[lo+12+i][j]for i in range(6))/6 for j in range(3)]
 dx,dy=b[0]-a[0],b[1]-a[1];norm=math.hypot(dx,dy);return -dy/norm,dx/norm,0.
def area(a,b,c):
 x=tuple(b[i]-a[i]for i in range(3));y=tuple(c[i]-a[i]for i in range(3));q=(x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]);return .5*math.sqrt(sum(t*t for t in q))
for rho,slug in ((False,'camellia-japonica'),(True,'rhododendron-arboreum')):
 cfg=SPECIES[slug]
 for name in ('pioneer_geo','juvenile_upper_leaf_geo'):
  for v in range(8):
   g0=getattr(old,name)(rho,cfg,v,M);g1=getattr(new,name)(rho,cfg,v,M)
   assert g0.f==g1.f and g0.mi==g1.mi and g0.leaf_pivots==g1.leaf_pivots and g0.leaf_count==g1.leaf_count
   if rho and name=='juvenile_upper_leaf_geo':
    assert g0.v==g1.v;unchanged_rho_t2+=1;continue
   for lo,hi,base in g0.leaf_pivots:
    assert g0.v[lo:lo+18]==g1.v[lo:lo+18];fixed+=18
    n=35 if rho else 49;first=lo+18;end=first+n*14
    assert end<hi
    d=side(g0,lo)
    def width(g):
     q=[sum(x*y for x,y in zip(g.v[i],d))for i in range(first,end)];return max(q)-min(q)
    w0,w1=width(g0),width(g1);ratio=w1/w0
    thick0=min(math.dist(g0.v[i],g0.v[i+1])for i in range(first,end,2))
    thick1=min(math.dist(g1.v[i],g1.v[i+1])for i in range(first,end,2))
    paired+=n*7
    assert thick1>.90*thick0 and thick1>.00043
    maxdelta=max(math.dist(g0.v[i],g1.v[i])for i in range(lo,hi));assert .0005<maxdelta<.018
    # Actual front/back shell face triangles remain nondegenerate.
    minarea=1.
    for f in g1.f:
     if len(f)!=4 or not all(first<=i<end for i in f):continue
     minarea=min(minarea,area(*(g1.v[i]for i in f[:3])),area(g1.v[f[0]],g1.v[f[2]],g1.v[f[3]]))
    assert minarea>1.e-10
    rows.append({'species':slug,'donor':name,'variant':v,'member_lo':lo,'actual_width_before_m':w0,'actual_width_after_m':w1,'width_ratio':ratio,'min_actual_pair_thickness_before_m':thick0,'min_actual_pair_thickness_after_m':thick1,'max_physical_vertex_delta_m':maxdelta,'min_shell_triangle_area_m2':minarea})
r={'source_only':True,'native_or_full_collision_acceptance':False,'actual_changed_juvenile_blades':len(rows),'actual_fixed_petiole_vertices':fixed,'actual_shell_pairs':paired,'unchanged_original_Rhodo_T2_variants':unchanged_rho_t2,'adult_donor_and_original_global_clock_functions_exact':True,'rows':rows,'source_sha256':newpins}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(len(rows),fixed,paired,unchanged_rho_t2,flush=True)
