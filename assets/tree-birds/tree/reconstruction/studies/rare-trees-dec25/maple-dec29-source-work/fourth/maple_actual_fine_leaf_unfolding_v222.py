"""Actual V219 immutable coherent new fine leaves during local spring
unfolding. Literal root unchanged, actual mature donor/stalk/lamina captured;
partial tissue length/width and fold progress smoothly, closed paired blade
retains topology. Current mature host/all prior physical leaves and new peer
contacts sampled, not continuous earlier-age/native/art acceptance."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def main(prior,stage,snapshot,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query,around;from spruce_actual_linked_needle_surface_r577 import tri_hits
 p=(prior/'maple-coherent-mature-payload-v208-proof.json').read_bytes();P=json.loads(p);assert H(p)=='899615ec14003e2ec8d36af33650b662e8e5b39e3a9d8925acf1f3386db29f40';r=(stage/'maple-actual-fine-axillary-branchlets-v210-proof.json').read_bytes();R=json.loads(r);b=(stage/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(b)==R['actual_new_source_sha256'];branches=json.loads(b)['actual_fine_branchlets'];V=np.fromfile(stage/'maple-v210-wood.f64','<f8').reshape(-1,3);F=[tuple(k)for k in json.loads((stage/'maple-v210-wood-faces.json').read_bytes())];owners=np.full(len(F),-1,'i4');nr=sum(len(x['actual_faces'])for x in branches);owners[-nr:]=[x['id']for x in branches for _ in x['actual_faces']];wood=mesh(V,F);assert H(V.astype('<f8').tobytes())==R['actual_new_wood_sha256']
 q=snapshot.read_bytes();assert H(q)=='9492a3357c940497b18442caef0d55d9d9823ac34dbe52adc01c1c4bfc5d03a7';new=[json.loads(x)for x in q.splitlines()];assert len(new)==108;rec=json.loads((prior/'leaf-actor-records.json').read_bytes());LP=np.fromfile(prior/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(prior/'leaf-loops.i32','<i4');LS=np.fromfile(prior/'leaf-polygon-start.i32','<i4');LT=np.fromfile(prior/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
 for r in rec:
  i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']]));leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0));start+=r['faces']
 assert len(leaf)==3414;lo=np.asarray(lo);hi=np.asarray(hi);cache={};tests=0;out.mkdir(exist_ok=False);rows=[];held=[]
 def hit(a,b,own=None,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if own is not None:k=~((owners[Y['face'][v]]==own)&np.isin(X['face'][u],list(range(12))+[36,38,40,42]));u=u[k];v=v[k]
   if self_:k=u<v;u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];# actual intended petiole blade join excluded, lamina nonincident internal must clear
   if self_:k=(X['face'][u]<44)==(Y['face'][v]<44);u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 def pose(r,f):
  W=np.asarray(r['vertices'],'f8');seat=np.asarray(r['actual_source_root']);assert np.array_equal(V[r['actual_host_vertex']],seat) and H(W.astype('<f4').tobytes())==r['actual_source_world_f32_sha256'];P=W[:24].reshape(4,6,3);C=P.mean(1);tip=C[-1];base=seat;axis=unit(tip-base);h=(len(W)-24)//2;assert len(W)==24+2*h;lam=W[24:24+h];btm=W[24+h:];n=unit((lam-btm).mean(0));u=unit(axis-n*(axis@n));side=unit(np.cross(n,u));M=np.stack((u,side,n),1);rel=(W[24:]-tip)@M;growth=f;spread=f*(.38+.62*f);thickness=.5+.5*f;pet=base+(C-base)*growth;PP=pet[:,None,:]+(P-C[:,None,:])*(.55+.45*f);Q=rel*np.array([growth,spread,thickness]);# Natural two halves loosely folded along primary leaf axis during early opening.
  fold=math.radians(34)*(1-f)**1.2;sgn=np.sign(Q[:,1]);yy=Q[:,1].copy();zz=Q[:,2].copy();Q[:,1]=yy*math.cos(fold)-sgn*zz*math.sin(fold);Q[:,2]=np.abs(yy)*math.sin(fold)+zz*math.cos(fold);out=np.concatenate((PP.reshape(-1,3),pet[-1]+Q@M.T));assert np.linalg.norm(out[:6].mean(0)-seat)<1e-7
  if f==1:out=W.copy()
  return out
 for f in (.25,.5,.75,1.):
  current=[]
  for r in new:
   a=pose(r,f);F=[tuple(k)for k in r['faces']];m=mesh(a,F);n,h=hit(m,wood,r['actual_host_branchlet']);tests+=n;n,h2=hit(m,m,self_=True);tests+=n;bad=[]
   for j in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
    j=int(j)
    if j not in cache:cache[j]=mesh(*leaf[j]);
    n,z=hit(m,cache[j]);tests+=n
    if z:bad.append(['existing_leaf',j,z])
   for j,x in current:
    if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
    n,z=hit(m,x);tests+=n
    if z:bad.append(['new_peer',j,z])
   if h or h2 or bad:held.append(dict(id=r['id'],fraction=f,actual_wood=h,actual_self=h2,actual_peer=bad))
   rows.append(dict(id=r['id'],fraction=f,actual_root_exact_source=r['actual_source_root'],actual_geometry_sha256=H(a.astype('<f8').tobytes()),actual_world_vertices=a.tolist()));current.append((r['id'],m))
  print('actual unfolding fraction',f,'held',len(held),'narrow',tests,flush=True)
  if tests>20_000_000:raise RuntimeError('actual V222 source cap held')
 d=raw(rows);(out/'maple-actual-fine-leaf-unfolding-v222-source.json').write_bytes(d);Q=dict(scope='Actual V219 immutable new fine leaf spring geometry on literal same mature actual roots, 4 sampled unfolding stages, physical current mature wood/prior leaves/new peers. Old earlier-age foliage/continuous/native/art held.',actual_prior_V219_snapshot_sha256=H(q),actual_source_states=len(rows),actual_source_leaf_actors=108,actual_narrow_candidates=tests,actual_held_states=held,actual_source_sha256=H(d),actual_source_bytes=len(d),prior_full_crown_hold_preserved=True);(out/'maple-actual-fine-leaf-unfolding-v222-proof.json').write_bytes(raw(Q));print(json.dumps({k:v for k,v in Q.items()if k!='actual_held_states'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('prior','stage','snapshot','out')];a=p.parse_args();main(a.prior,a.stage,a.snapshot,a.out)
