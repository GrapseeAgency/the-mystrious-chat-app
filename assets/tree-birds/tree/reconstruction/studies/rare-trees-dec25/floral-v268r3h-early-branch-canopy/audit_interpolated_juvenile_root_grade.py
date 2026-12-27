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
report=[];frames=shape_frames()
points={f:np.array(skin.positions(f)) for f in frames if 57<=f<=263}
for a0,b0 in zip(frames,frames[1:]):
 if a0<65 or b0>263:continue
 for t in (.25,.50,.75):
  f=a0+(b0-a0)*t
  v=points[a0]*(1-t)+points[b0]*t
  q=np.einsum('ij,ijk->ik',w,v[tr]);rad=np.hypot(q[:,0],q[:,1]);base=c['base_radius']*depth_fraction(axes[0],f)
  r_limit=base*(4.10+1.10*max(0.,min(1.,(f-205)/58)))
  outer=rad>=r_limit;dist=q[:,2]-low(q[:,0],q[:,1]);holds=outer&(dist>.001)
  row=dict(frame=f,source_native_shape_key_interval=[a0,b0],actual_both_triangle_samples=len(q),outside_envelope_positive_over_1mm_count=int(holds.sum()),outside_envelope_max_gap_m=float(dist[outer].max())if outer.any()else -1e9)
  report.append(row)
result=dict(species=a.species,actual_interpolated_native_input_root_face_scopes=report,actual_strict_hold_count=sum(x['outside_envelope_positive_over_1mm_count']for x in report),scope='Independent raw shape key interpolation, both triangle diagonals, quarter/half/three-quarter dates; exact original lower grade. No native float32/subdivision or art claim.')
a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(a.species,result['actual_strict_hold_count'],max(report,key=lambda x:x['outside_envelope_max_gap_m']),flush=True)
