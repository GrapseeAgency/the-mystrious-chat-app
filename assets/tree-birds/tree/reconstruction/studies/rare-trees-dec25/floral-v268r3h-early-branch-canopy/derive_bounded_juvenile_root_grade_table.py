"""Actual source raw root face-versus-grade solver on both quad diagonals.
Only per-root-ring vertical translation, no vertex topology or xy mutation.
This derives ordinary correction table; no Blender invocation."""
import argparse,sys,json,math,hashlib
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.engine.resolve()))
from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin
from root_refinement import RootTerrain
from native_anatomy import shape_frames
c,axes,sites=graph(a.species);skin=Skin(c,axes,a.species);roots={x.id for x in axes if x.kind=='root'};use=roots|{0}
idx=[i for i,d in enumerate(skin.descriptors) if d[0]in use];mp={j:k for k,j in enumerate(idx)}
desc=[skin.descriptors[j]for j in idx]
faces=[tuple(mp[i]for i in f)for axis,f in zip(skin.face_axis,skin.faces)if axis in roots and all(i in mp for i in f)]
ring_names=sorted({(i,k)for i,k,j in desc if i in roots});ringid={k:j for j,k in enumerate(ring_names)}
vertex_ring=np.array([ringid.get((i,k),-1)for i,k,j in desc]);skin.plans={i:p for i,p in skin.plans.items()if i in use};skin.descriptors=desc
tri=[]
for f in faces:
 tri.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 if len(f)==4:tri.extend(((f[0],f[1],f[3]),(f[1],f[2],f[3])))
tri=np.asarray(tri);W=np.array([(1-(i+j)/8,i/8,j/8)for i in range(9)for j in range(9-i)])
# Deterministic actual triangles and sample weights, repeated for each age.
tr=np.repeat(tri,len(W),axis=0);w=np.tile(W,(len(tri),1));vr=vertex_ring[tr]
grid=np.asarray(RootTerrain(c,axes).grid());N=len(grid);terrain=RootTerrain(c,axes);z=np.array([[terrain.height(x,y)for y in grid]for x in grid])
def low(x,y):
 i=np.clip(np.searchsorted(grid,x,side='right')-1,0,N-2);j=np.clip(np.searchsorted(grid,y,side='right')-1,0,N-2)
 u=np.clip((x-grid[i])/(grid[i+1]-grid[i]),0,1);v=np.clip((y-grid[j])/(grid[j+1]-grid[j]),0,1)
 aa=z[i,j];b=z[i+1,j];cc=z[i+1,j+1];d=z[i,j+1]
 ac=np.where(u>=v,aa*(1-u)+b*(u-v)+cc*v,aa*(1-v)+d*(v-u)+cc*u)
 bd=np.where(u+v<=1,aa*(1-u-v)+b*u+d*v,cc*(u+v-1)+b*(1-v)+d*(1-u))
 return np.minimum(ac,bd)
report=[];table={}
for f in shape_frames():
 if f<65 or f>=263:continue
 v=np.array(skin.positions(f));q=np.einsum('ij,ijk->ik',w,v[tr]);rad=np.hypot(q[:,0],q[:,1]);b=c['base_radius']*depth_fraction(axes[0],f)
 # This age-calibrated exposed root footprint is a visual anatomy envelope,
 # not general species root extent. Underground root extent remains free.
 # Gradual release as mature root plate develops; source at >=263 exact.
 r_limit=b*(4.10+1.10*max(0.,min(1.,(f-205)/58)))
 outer=rad>=r_limit;distance=q[:,2]-low(q[:,0],q[:,1])
 target=np.maximum(0.,distance+.0015*np.clip((rad-r_limit)/max(.005,b),0,1))
 mask=outer&(target>1e-9);ids=np.where(mask)[0]
 shifts=np.zeros(len(ring_names));before=len(ids);unsolved=0
 # Simultaneous conservative solve. Each sample only depends on its actual
 # root ring weights; distribute needed extra burial across those vertices.
 # The first ring keeps its natural young collar unless a real triangular
 # face extends beyond the allowed visible footprint.
 for i in ids:
  owners=vr[i];weights=w[i];root_weight=weights[owners>=0].sum()
  if root_weight<1e-8:unsolved+=1;continue
  req=target[i]/root_weight
  for j,rid in enumerate(owners):
   if rid>=0 and weights[j]>0:shifts[rid]=max(shifts[rid],req)
 # One dimensional correction per entire ring, conservative all samples.
 extra=np.sum(np.where(vr>=0,shifts[np.maximum(vr,0)],0.)*w,axis=1)
 max_post=max(float((distance-extra)[outer].max()),-1e9)if outer.any()else -1e9
 assert unsolved==0 and max_post<=1e-8 and float(shifts.max())<=.020, (f,unsolved,max_post,float(shifts.max()))
 table[str(f)]={f'{i},{k}':float(shifts[j]) for j,(i,k)in enumerate(ring_names)if shifts[j]>1e-10}
 report.append(dict(frame=f,young_bole_radius_m=b,active_root_face_radius_envelope_m=r_limit,actual_both_triangle_samples=int(len(q)),prior_outside_grade_positive_samples=before,after_outside_grade_max_m=max_post,adjusted_raw_root_rings=len(table[str(f)]),max_extra_ring_burial_m=float(shifts.max()),actual_unresolved_parent_only_samples=unsolved))
 if f in (85,100,115,140,160,180,205,235):print(f,report[-1],flush=True)
a.output.write_text(json.dumps(dict(species=a.species,shape_frame_root_ring_translation_table=table,root_face_constraint_receipts=report,scope='Raw source root face sampled both quad diagonals and exact lower grade at f65..262 established juvenile shape dates. f1..64 original early-root solution retained; initial attempted constraint mistakenly captured parent-only aerial stem samples and is separately held. Max physical per-ring burial cap 20mm. Not native subdivision or rendered optics. Mature f263+ no correction.'),indent=2,sort_keys=True)+'\n')
print('SEALED',hashlib.sha256(a.output.read_bytes()).hexdigest(),flush=True)
