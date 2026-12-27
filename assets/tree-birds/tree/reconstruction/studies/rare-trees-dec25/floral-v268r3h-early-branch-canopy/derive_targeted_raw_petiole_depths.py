"""Independent raw native-input triangle ray: actual wood faces rather than
complete-ring interpolation. Conservatively triangulate both quad diagonals.
Source-only; Blender subdivision can differ, actual native optics pending."""
import argparse,sys,math,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.engine.resolve()))
import plant_graph as pg
from vascular_skin_final import Skin
from native_anatomy import shape_frames
from animation_plan import upper_individual_leaf_rows,scale_rows
import numpy as np
c,axes,sites=pg.graph(a.species);skin=Skin(c,axes,a.species);frames=shape_frames();tracks=pg.source_mounted_tracks(skin,axes,sites,a.species,frames)
all_individual=[(j,s) for j,s in enumerate(sites)if s.get('individual_upper')];hosts={s['axis']for j,s in all_individual}
seqs=(36,44) if a.species.startswith('rho') else (36,37)
selected=[(j,s)for j,s in all_individual if s.get('early_ramification') and s['real_leaf_sequence'] in seqs]
# Include all welded branch collar patches whose parent is a sampled host.
use=hosts|{i for i in skin.plans if axes[i].parent in hosts};roots={a.id for a in axes if a.kind=='root'}
base_idx=[j for j,x in enumerate(skin.descriptors)if x[0]in use];mp={j:k for k,j in enumerate(base_idx)}
faces=[tuple(mp[x]for x in f)for f,axis in zip(skin.faces,skin.face_axis)if axis in use and all(x in mp for x in f)]
# Two valid diagonal choices: record separately, so one cannot mask the other.
tt=[]
for k in (0,1):
 tri=[]
 for f in faces:
  if len(f)==4 and k:tri.extend([(f[0],f[1],f[3]),(f[1],f[2],f[3])])
  else:tri.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 tt.append(np.array(tri,dtype=np.int32))
skin.plans={i:p for i,p in skin.plans.items() if i in use|roots|{0}};skin.descriptors=[skin.descriptors[j]for j in base_idx]
def line_hits(tv,origin,d):
 # origin at petiole pivot. A positive hit is the actual bark surface
 # outside the insertion; negative hit places pivot outside. Nearest signed
 # face intersection on the direction line within 20mm of target.
 vv=tv[:,0];e1=tv[:,1]-vv;e2=tv[:,2]-vv
 h=np.cross(np.broadcast_to(d,e2.shape),e2);den=np.einsum('ij,ij->i',e1,h)
 good=np.abs(den)>1e-14;safe=np.where(good,den,1.);sub=origin-vv
 u=np.einsum('ij,ij->i',sub,h)/safe;q=np.cross(sub,e1);v=np.einsum('ij,j->i',q,d)/safe;t=np.einsum('ij,ij->i',e2,q)/safe
 keep=good&(u>=-1e-8)&(v>=-1e-8)&((u+v)<=1+1e-8)&(np.abs(t)<.020)
 ts=t[keep];return None if len(ts)<1 else float(ts[np.argmin(np.abs(ts))])
holds=[];mins=[1e9,1e9];maxs=[-1e9,-1e9];witness=0;actual_depths=[]
for f in frames:
 v=np.array(skin.positions(f));tri=[v[t]for t in tt]
 bounds=[(u.min(1),u.max(1))for u in tri]
 for j,s in selected:
  w=float(np.interp(f,*zip(*scale_rows(upper_individual_leaf_rows(s)))))
  if w<.18:continue
  d=np.array(pg.individual_leaf_radial(s));o=np.array(pg.add(s['point'],dict(tracks[j])[f]))
  gaps=[]
  for k,tv in enumerate(tri):
   lo,hi=bounds[k];sel=np.all(o+.021>=lo,axis=1)&np.all(o-.021<=hi,axis=1);gap=line_hits(tv[sel],o,d)
   gaps.append(gap)
   if gap is None or gap<-.0004 or gap>.002:holds.append(dict(site=j,frame=f,triangulation=k,actual_signed_raw_face_depth_m=gap,new_lateral=bool(s.get('ascending_lateral'))))
   if gap is not None:mins[k]=min(mins[k],gap);maxs[k]=max(maxs[k],gap)
  witness+=1;actual_depths.append(dict(site=j,sequence=s['real_leaf_sequence'],frame=f,actual_raw_face_signed_depth_m=gaps))
report=dict(species=a.species,exact_candidate_actual_raw_triangle_rays=witness*2,signed_depth_ranges_by_triangulation_m=list(zip(mins,maxs)),raw_triangle_holds=holds,all_targeted_actual_dates=actual_depths,scope='Actual source raw faces two quad diagonals; no renderer/subdivision or native proof. Source mount holds retained if found.')
a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(a.species,'rays',witness*2,'hold',len(holds),'first',holds[:4],flush=True)
