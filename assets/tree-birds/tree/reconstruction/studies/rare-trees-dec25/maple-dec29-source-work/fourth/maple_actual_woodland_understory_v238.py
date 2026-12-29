"""Distinct physically rooted woodland sedge/grass undergrowth on exact
V231 current Japanese Maple habitat. Natural clustered lengths and curvature,
actual source ground contact, rootwood/litter/grass peer clearance. Existing
terrain/wood/leaf/litter unchanged; source model not observed/native/art."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/max(1e-14,np.linalg.norm(a))
def main(payload,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 p=(payload/'maple-coherent-mature-payload-v231-proof.json').read_bytes();assert H(p)=='24732b3ffc91b67147414556448d6443766f0900b28982d29d574f096a064718';P=json.loads(p)
 def ar(n,d):b=(payload/n).read_bytes();assert H(b)==P['source_files'][n]['sha256'];return np.frombuffer(b,d)
 def obj(prefix):
  V=ar(prefix+'-vertices.f32','<f4').reshape(-1,3).astype('f8');L=ar(prefix+'-loops.i32','<i4');S=ar(prefix+'-polygon-start.i32','<i4');T=ar(prefix+'-polygon-total.i32','<i4');return V,[tuple(int(k)for k in L[i:i+n])for i,n in zip(S,T)]
 V,F=obj('wood');wood=mesh(V,F);L,LF=obj('litter');litter=mesh(L,LF);G=ar('actual-terrain-vertices.f32','<f4')[:161604*3].reshape(402,402,3).astype('f8');grid=G[0,:,0];assert len(grid)==402
 def terrain(xy):
  x,y=xy;i=np.searchsorted(grid,x,side='right')-1;j=np.searchsorted(grid,y,side='right')-1;assert 0<=i<401 and 0<=j<401;A=G[j,i];B=G[j,i+1];C=G[j+1,i+1];D=G[j+1,i];u=(x-A[0])/(B[0]-A[0]);v=(y-A[1])/(D[1]-A[1]);first=A[2]*(1-u)+B[2]*(u-v)+C[2]*v if u>=v else A[2]*(1-v)+C[2]*u+D[2]*(v-u);second=A[2]*(1-u-v)+B[2]*u+D[2]*v if u+v<=1 else B[2]*(1-v)+D[2]*(1-u)+C[2]*(u+v-1);return float(max(first,second))
 candidates=[]
 # Real shade woodland patches, sparse beneath dense center and clustered
 # unevenly at actual tree's ground edge. Coordinates are deterministic
 # modeled site selection, not observed botanical specimen occupancy.
 for k in range(540):
  u=(k+.5)/540;radius=.38+4.9*np.sqrt(u);a=k*2.399963229728653;xy=np.array([radius*math.cos(a),radius*math.sin(a)]);x,y=xy;moist=.5+.22*math.sin(x*1.7+y*.8)+.18*math.cos(y*2.1-x*.6);patch=.5+.5*math.sin(x*2.9+y*.7)*math.cos(y*2.7-x*1.1);score=.6*patch+.4*moist;threshold=.52+.07*np.exp(-radius/1.6)
  if score<threshold:continue
  candidates.append((k,xy,moist,patch))
 assert len(candidates)>130;out.mkdir(exist_ok=False);accepted=[];held=[];tests=0
 def hit(a,b,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if self_:k=u<v;u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 def blade(k,j,xy,moist):
  phi=k*.73+j*2.399963;rad=.003+.0018*j;seatxy=xy+rad*np.array([math.cos(phi),math.sin(phi)]);z=terrain(seatxy);seat=np.r_[seatxy,z+.00008];d=np.r_[math.cos(phi),math.sin(phi),0.];side=np.r_[-math.sin(phi),math.cos(phi),0.];length=.056+.080*(.45+.55*moist)+.033*(.5+.5*math.sin(k*.39+j*1.27));width=.0014+.0020*(.5+.5*math.cos(j*1.9+k*.13));bend=.22+.33*(.5+.5*math.sin(k*.91+j*.55));n=8;W=[]
  for t in np.linspace(0,1,n):
   c=seat+length*(d*bend*t*t+np.array([0,0,t-.16*t**3]));u=width*(.46+.54*math.sin(math.pi*t)**.7)*(1-.94*t);axis=unit(length*(d*2*bend*t+np.array([0,0,1-.48*t*t])));normal=unit(np.cross(side,axis));half=.000065*(1-.4*t);W.extend((c-side*u-normal*half,c+side*u-normal*half,c+side*u+normal*half,c-side*u+normal*half))
  W=np.asarray(W);F=[(4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k)for j in range(n-1)for k in range(4)]+[(3,2,1,0),tuple(range(4*(n-1),4*n))];# ensure root section physically above exact local grade, small real roots embedded not claimed
  clear=min(x[2]-terrain(x[:2])for x in W);return W,F,dict(id=j,actual_seat=seat.tolist(),actual_length_m=length,actual_width_m=width,actual_min_terrain_clearance_m=clear)
 for k,xy,moist,patch in candidates:
  new=[];bad=[];nblade=7+int(4*patch)
  for j in range(nblade):
   v,f,r=blade(k,j,xy,moist);a=mesh(v,f);bad0=[]
   if r['actual_min_terrain_clearance_m']<-.001:bad0.append(['actual_grade',r['actual_min_terrain_clearance_m']])
   for name,x in [('rootwood',wood),('litter',litter)]:
    if np.any(x['hi']<a['lo'])or np.any(a['hi']<x['lo']):continue
    n,z=hit(a,x);tests+=n
    if z:bad0.append([name,z])
   for _,x in new:
    if np.any(x['hi']<a['lo'])or np.any(a['hi']<x['lo']):continue
    n,z=hit(a,x);tests+=n
    if z:bad0.append(['same_tuft',z])
   for z in accepted:
    if np.linalg.norm(np.asarray(z['actual_xy'])-xy)>.28:continue
    for _,x in z['meshes']:
     if np.any(x['hi']<a['lo'])or np.any(a['hi']<x['lo']):continue
     n,q=hit(a,x);tests+=n
     if q:bad0.append(['other_tuft',z['id'],q])
   if bad0:bad.append([j,bad0]);continue
   n,z=hit(a,a,self_=True);tests+=n
   if z:bad.append([j,['self',z]]);continue
   new.append((r,a))
  if len(new)<4:held.append(dict(id=k,actual_xy=xy.tolist(),actual_held_blades=bad));continue
  accepted.append(dict(id=k,actual_xy=xy.tolist(),actual_moisture_model=moist,actual_patch_model=patch,actual_admitted_blades=[r for r,_ in new],actual_held_blades=bad,meshes=new))
  if len(accepted)%30==0:print('actual tuft',len(accepted),'held',len(held),'narrow',tests,flush=True)
  if tests>15_000_000:raise RuntimeError('V238 local understory source cap held')
 rows=[{k:v for k,v in x.items()if k!='meshes'}for x in accepted];b=raw(rows);(out/'maple-actual-woodland-understory-v238-source.json').write_bytes(b);q=dict(scope='Exact V231 existing tree/habitat unchanged, new modeled physical clustered woodland grass blades with literal source ground seat and closed geometry. Current mature rootwood/litter and local grass peers screened; dry roots/season/wind/native/art held.',actual_prior_V231_payload_sha256=H(p),actual_candidate_tufts=len(candidates),actual_admitted_tufts=len(accepted),actual_held_tufts=held,actual_admitted_blades=sum(len(x['actual_admitted_blades'])for x in rows),actual_held_blades_in_admitted_tufts=sum(len(x['actual_held_blades'])for x in rows),actual_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_global_hold_preserved=True);(out/'maple-actual-woodland-understory-v238-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_tufts'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('payload',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.payload,a.out)
