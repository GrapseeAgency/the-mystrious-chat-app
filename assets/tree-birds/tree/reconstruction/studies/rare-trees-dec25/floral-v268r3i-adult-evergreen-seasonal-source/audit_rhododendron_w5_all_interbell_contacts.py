"""Actual full-open source corolla triangle contact diagnostic, baseline vs W1.
Not native or visual acceptance; strict segment/triangle noncoplanar crossings."""
import argparse,hashlib,importlib.util,json,pathlib,re,sys,types
import numpy as np
from scipy.spatial import cKDTree
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('variant',type=int);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
stub=load('stub',a.vector_stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
cfg=load('legacy',a.base/'legacy_plant_graph.py').SPECIES['rhododendron-arboreum']
def cross(p,q,T):
 d=q-p;v0=T[:,0];e1=T[:,1]-v0;e2=T[:,2]-v0;h=np.cross(d,e2);den=np.einsum('ij,ij->i',e1,h);ok=np.abs(den)>1e-13;safe=np.where(ok,den,1.);s=p-v0;u=np.einsum('ij,ij->i',s,h)/safe;qq=np.cross(s,e1);v=np.einsum('ij,ij->i',d,qq)/safe;t=np.einsum('ij,ij->i',e2,qq)/safe
 return ok&(u>1e-5)&(v>1e-5)&(u+v<1-1e-5)&(t>1e-5)&(t<1-1e-5)
def data(engine):
 o=load('org_'+engine.name.replace('-','_'),engine/'organs.py')
 M={n:i for i,n in enumerate(n for n in re.findall(r'material\("([A-Za-z0-9_]+)"',(engine/'author.py').read_text())if not n.startswith('cam_bud_'))}
 g=o.local_anthesis_donor(cfg,a.variant,True,M);ids=[tuple(q[0])for q in g.senescence_members];which={v:j for j,q in enumerate(ids)for v in q};tri=[[]for q in ids]
 for f in g.f:
  j=which.get(f[0])
  if j is not None:
   assert all(which[i]==j for i in f);tri[j].extend((f[0],f[k],f[k+1])for k in range(1,len(f)-1))
 P=np.asarray(g.v);out=[]
 for r in tri:
  T=P[np.asarray(r)];center=T.mean(1);radius=np.linalg.norm(T-center[:,None,:],axis=2).max(1)
  out.append((T,center,radius,cKDTree(center),T.min(1),T.max(1)))
 return out
def run(engine):
 blocks=data(engine);pairs=[];total=0
 for i,(A,ca,ra,ka,la,ha) in enumerate(blocks):
  for j in range(i+1,len(blocks)):
   B,cb,rb,kb,lb,hb=blocks[j]
   if np.any(ha.max(0)<lb.min(0))or np.any(hb.max(0)<la.min(0)):continue
   p=ka.sparse_distance_matrix(kb,float(ra.max()+rb.max()),output_type='coo_matrix')
   x,y=p.row,p.col;keep=(p.data<=ra[x]+rb[y])&np.all(ha[x]>=lb[y],axis=1)&np.all(hb[y]>=la[x],axis=1)
   x,y=x[keep],y[keep];U=A[x];V=B[y];yes=np.zeros(len(x),dtype=bool)
   for k in range(3):yes|=cross(U[:,k],U[:,(k+1)%3],V)|cross(V[:,k],V[:,(k+1)%3],U)
   count=int(yes.sum())
   if count:pairs.append([i,j,count]);total+=count
 return {'strict_actual_triangle_crossing_pairs_total':total,'bell_pairs_with_crossings':len(pairs),'bell_pair_counts':pairs}
variants=[]
for j in range(8):
 a.variant=j;baseline=run(a.base);candidate=run(a.candidate)
 variants.append(dict(variant=j,baseline=baseline,candidate=candidate))
 print('variant',j,'baseline',baseline['strict_actual_triangle_crossing_pairs_total'],'candidate',candidate['strict_actual_triangle_crossing_pairs_total'],flush=True)
r={'pure_source_only':True,'variants':variants,'candidate_organs_sha256':hashlib.sha256((a.candidate/'organs.py').read_bytes()).hexdigest(),'baseline_organs_sha256':hashlib.sha256((a.base/'organs.py').read_bytes()).hexdigest(),'scope':'All eight variants strict noncoplanar triangle pairs across distinct actual open corollas, raw donor source only; no native evaluated visibility.'}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
