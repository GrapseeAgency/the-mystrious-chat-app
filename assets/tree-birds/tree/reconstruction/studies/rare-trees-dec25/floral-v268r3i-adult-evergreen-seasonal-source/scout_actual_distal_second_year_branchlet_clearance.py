"""Actual old donor mesh cross test against each proposed new branchlet,
both triangle diagonals and true growing stem dimensions. Select azimuth
only from actual geometric clear alternatives; no native/optical claim."""
import argparse,sys,types,importlib.util,json,math,re,inspect
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--vector-reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.engine))
sp=importlib.util.spec_from_file_location('vectorref',a.vector_reference);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);stub=types.ModuleType('mathutils');stub.Vector=m.Vector;sys.modules['mathutils']=stub
from plant_graph import graph
import organs
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
s=inspect.getsource(organs.second_year_branchlet_geo).replace('variant,M):','variant,M,azimuth_shift=0.):').replace('phi=variant*2.399963229728653+rng.uniform(-.3,.3)','phi=variant*2.399963229728653+rng.uniform(-.3,.3)+azimuth_shift');exec(s,organs.__dict__)
def tris(faces,diag):
 out=[]
 for j,f in enumerate(faces):
  if len(f)==4 and diag:out.extend(((f[0],f[1],f[3]),(f[1],f[2],f[3])))
  else:out.extend((f[0],f[k],f[k+1])for k in range(1,len(f)-1))
 return np.array(out)
def edges(p,q,tri):
 d=q-p;v0=tri[:,0];e1=tri[:,1]-v0;e2=tri[:,2]-v0;h=np.cross(d,e2);den=np.einsum('ij,ij->i',e1,h);good=np.abs(den)>1e-13;safe=np.where(good,den,1.);ss=p-v0;u=np.einsum('ij,ij->i',ss,h)/safe;x=np.cross(ss,e1);v=x@d/safe;t=np.einsum('ij,ij->i',e2,x)/safe
 return good&(u>1e-5)&(v>1e-5)&(u+v<1-1e-5)&(t>1e-5)&(t<1-1e-5)
def cross_count(tri,other,bounds):
 lo,hi=bounds;count=0
 for q in tri:
  sel=np.all(hi>=q.min(0)-1e-8,axis=1)&np.all(lo<=q.max(0)+1e-8,axis=1);rv=other[sel]
  if not len(rv):continue
  yes=np.zeros(len(rv),dtype=bool)
  for k in range(3):yes|=edges(q[k],q[(k+1)%3],rv)
  for k in range(3):
   p=rv[:,k];r=rv[:,(k+1)%3];d=r-p;v0=q[0];e1=q[1]-v0;e2=q[2]-v0;h=np.cross(d,e2);den=h@e1;good=np.abs(den)>1e-13;safe=np.where(good,den,1.);ss=p-v0;u=np.einsum('ij,ij->i',ss,h)/safe;x=np.cross(ss,e1);vv=x@e2/safe;t=np.einsum('ij,ij->i',d,x)/safe
   yes|=good&(u>1e-5)&(vv>1e-5)&(u+vv<1-1e-5)&(t>1e-5)&(t<1-1e-5)
  count+=int(yes.sum())
 return count
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');rows=[]
 for variant in range(8):
  old,L=organs.foliage_geo(rho,c,variant,M);v=np.array(old.v);alltri=[v[tris(old.f[26:],d)] for d in (0,1)]
  trials=[];selected=None
  for bf in (.975,.95,.99,.92):
   base=np.array((0,0,L*bf));oldtri=[];bounds=[]
   for q in alltri:
    lo=q.min(1);hi=q.max(1);sel=np.all(hi>=base-.15,axis=1)&np.all(lo<=base+.15,axis=1);q=q[sel];oldtri.append(q);bounds.append((q.min(1),q.max(1)))
   for k in range(13):
    shift=0. if k==0 else ((k+1)//2)*math.tau/12*(1 if k%2 else -1)
    g,tip,tan,leaves=organs.second_year_branchlet_geo(rho,c,variant,M,shift);verts=np.array(g.v);tt=[tris(g.f,d)for d in (0,1)];hits=[]
    # Final actual physical stem first. Only clear candidates run all
    # intermediate growth fractions. This cannot mask an accepted hit.
    for scale in (1.,.18,.36,.58,.79):
     for d in (0,1):hits.append(cross_count((base+verts*scale)[tt[d]],oldtri[d],bounds[d]))
     if any(hits):break
    trials.append(dict(base_fraction=bf,azimuth_shift_rad=shift,strict_triangle_cross_hits=hits))
    if len(hits)==10 and not any(hits):selected=(bf,shift);break
   if selected is not None:break
  rows.append(dict(variant=variant,selected_base_fraction=selected[0] if selected else None,selected_azimuth_shift_rad=selected[1] if selected else None,actual_trials=trials))
  print(slug,variant,selected,trials[-1]['strict_triangle_cross_hits'],flush=True)
 results.append(dict(species=slug,variants=rows))
a.output.write_text(json.dumps(dict(scope='Actual raw old donor leaf/side branch geometry vs new branchlet, both diagonal strict intersections at 5 real growth fractions; old central wood base overlap intentionally excluded. Holds retained.',species=results),indent=2,sort_keys=True)+'\n')
