import sys,json,math,hashlib
from pathlib import Path
import numpy as np
SRC=Path(__file__).resolve().parent.parent/'colorado-blue-spruce/revision-d6/Source';sys.dont_write_bytecode=True;sys.path.insert(0,str(SRC))
from architecture import build
from continuity_wood import blueprint,branch_geometry
import spruce_juvenile_d6 as J
P=build('spruce');B=blueprint(P,'spruce');rows=J.prepare(P,B,branch_geometry);proof=J.pure_proof(P,B,branch_geometry,rows)
print('original',proof['source_new_actual_single_needle_sites'],proof['local_living_seat_states'][1],flush=True);age=2.8
def smooth(t):u=np.clip(t,0,1);return u*u*(3-2*u)
def world(id):
 b=P.axes[id];path=[]
 while True:
  path.append(b)
  if b.parent<0:break
  b=P.axes[b.parent]
 origin=np.zeros(3);scale=1.
 for b in path[::-1]:
  if b.parent>=0:origin+=np.asarray(P.axes[b.parent].at(b.socket))*scale
  scale*=max(.000035,float(smooth((age-b.birth)/b.extension)))
 return origin,scale
W={i:world(i)for i in rows}
def capsule(r):
 seat,L,live=J.state(r,age)
 if not live or L<.001:return None
 o,s=W[r['axis']];L*=s;p=o+seat*s;d=np.asarray(r['direction']);return p,p+d*L,.080*L
def segdist(a,b,c,d):
 u=b-a;v=d-c;w=a-c;A=u@u;B=u@v;C=v@v;D=u@w;E=v@w;den=A*C-B*B;cand=[]
 for s in (0.,1.):cand.append((s,float(np.clip((E+B*s)/C,0,1))))
 for t in (0.,1.):cand.append((float(np.clip((B*t-D)/A,0,1)),t))
 if den>1e-24:
  s=(B*E-C*D)/den;t=(A*E-B*D)/den
  if 0<=s<=1 and 0<=t<=1:cand.append((s,t))
 return min(float(np.linalg.norm(w+s*u-t*v))for s,t in cand)
oldrows=[r for rs in rows.values()for r in rs if capsule(r) is not None];caps=[capsule(r)for r in oldrows]
def make(b,left,right,index,side_index):
 t=.5*(left['source_site_t']+right['source_site_t']);leader=b.role=='leader';origin=np.asarray(P.xyz(b.id))
 if leader:
  side=32;rr=[j for j,r in enumerate(B['rings'])if r['owner']==b.id];ts=[B['rings'][j]['t']for j in rr];full=B['full'];thin=B['thin'];centers=[B['rings'][j]['p']for j in rr];local=lambda v:np.asarray(v)-origin
 else:
  Q=branch_geometry(P,'spruce',B,b);side=Q['sides'];rr=list(range(Q['rings']));ts=[j/(len(rr)-1)for j in rr];full=Q['full'];thin=Q['thin'];centers=Q['centers'];local=lambda v:np.asarray(v)
 i=max(0,min(len(ts)-2,next((k for k in range(len(ts)-1)if ts[k]<=t<=ts[k+1]),len(ts)-2)));u=(t-ts[i])/(ts[i+1]-ts[i]);assert 0<=u<=1
 center=J.mix(centers[i],centers[i+1],u);tangent=J.unit(np.asarray(b.at(min(.999,t+.013)))-np.asarray(b.at(max(0,t-.013))));k=side_index%side;ix=rr[i]*side+k;iy=rr[i+1]*side+k;rad=J.unit(J.mix(full[ix],full[iy],u)-center);direction=J.unit(rad*.96+tangent*.27);assert direction@rad>.90
 return dict(index=index,axis=b.id,kind=left['kind'],wood_index0=ix,wood_index1=iy,edge_fraction=float(u),source_site_t=float(t),thin=local(J.mix(thin[ix],thin[iy],u)).tolist(),full=local(J.mix(full[ix],full[iy],u)).tolist(),direction=direction.tolist(),length=.90*.5*(left['length']+right['length']),birth=.5*(left['birth']+right['birth']),retire=min(left['retire'],right['retire']),tone=.5*(left['tone']+right['tone']),axis_birth=b.birth)
accepted=[];tested=0;held=0;by={}
for id,rs in rows.items():
 b=P.axes[id];side=32 if b.role=='leader'else branch_geometry(P,'spruce',B,b)['sides']
 for j,(l,r) in enumerate(zip(rs,rs[1:])):
  if j%2!=0 or capsule(l)is None or capsule(r)is None:continue
  i0=l['wood_index0']%side;i1=r['wood_index0']%side;choices=sorted(range(side),key=lambda k:min(min((k-z)%side,(z-k)%side)for z in (i0,i1)),reverse=True)[:3];best=None
  for k in choices:
   cand=make(b,l,r,len(rs)+by.get(id,0),k);c=capsule(cand)
   if c is None:continue
   tested+=1;lo=np.minimum(c[0],c[1])-c[2];hi=np.maximum(c[0],c[1])+c[2];near=[z for z in caps if np.all(np.maximum(z[0],z[1])+z[2]+.0001>=lo)and np.all(np.minimum(z[0],z[1])-z[2]-.0001<=hi)];clearance=min((segdist(c[0],c[1],z[0],z[1])-c[2]-z[2]for z in near),default=.1)
   if clearance>=.0001 and (best is None or clearance>best[0]):best=(clearance,cand,c)
  if best:
   v,cand,c=best;accepted.append((cand,v));caps.append(c);by[id]=by.get(id,0)+1
  else:held+=1
print('final',json.dumps({'original_active':len(oldrows),'added':len(accepted),'held_gap_count':held,'tested_choices':tested,'by_axis':by,'min_clearance':min([v for r,v in accepted],default=None),'source_candidate_sha256':hashlib.sha256(json.dumps(accepted,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'first':accepted[:3]},sort_keys=True),flush=True)
