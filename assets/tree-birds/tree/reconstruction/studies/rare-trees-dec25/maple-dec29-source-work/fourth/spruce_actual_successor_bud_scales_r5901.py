"""Actual R589 annual successor bud body scales. Individual physical closed
pointed papery shells on literal source bud body chart; modeled imbricate
arrangement follows original D6 4x5 spiral but no reused broad open shell.
Current local body and physical peer checks. No full seasonal/native claim."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
T=np.array([0.,.13,.30,.51,.72,.88,.96,1.]);
def main(source,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 d=source.read_bytes();assert H(d)=='75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6';D=json.loads(d);assert len(D)==448;out.mkdir(exist_ok=False);reports=[];held=[];tests=0;ck=out/'actual-renewal-bud-scale-checkpoint-r5901.jsonl'
 def hit(a,b,allowroot=(),self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if self_:k=u<v;u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   if len(allowroot):k=~np.isin(X['face'][u],allowroot);u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 def scale(body,j,k,length):
  # Original D6 spiral rows(0.03+j*.16), angular shift1.76; new paired
  # shell follows actual pointed body tapered surface chart, not a cone.
  z0=float(T[j+1]);az=k*math.tau/5+j*1.76;L=.37-.047*j;st=np.array([0.,.26,.52,.78,1.]);V=[];N=[];roots=[];width=.20
  def sample(t,a):
   row=int(np.clip(np.searchsorted(T,t,side='right')-1,0,6));f=(t-T[row])/(T[row+1]-T[row]);u=(a/math.tau%1)*6;side=int(math.floor(u));g=u-side;s0=side%6;s1=(side+1)%6;C=body[[row,row,row+1,row+1],[s0,s1,s1,s0]];wt=np.array([(1-f)*(1-g),(1-f)*g,f*g,f*(1-g)]);# true two fan ambiguity avoided: use literal diagonal split branch
   if f<=g:weights=np.array([1-g,g-f,f,0.]);tri=C[[0,1,2]]
   else:weights=np.array([1-f,0.,g,f-g]);tri=C[[0,2,3]]
   P=weights@C;n=unit(np.cross(tri[1]-tri[0],tri[2]-tri[0]));center=body[row].mean(0)*(1-f)+body[row+1].mean(0)*f;n=n if n@(P-center)>0 else -n;return P,n
  for i,t in enumerate(st):
   z=min(.985,z0+L*t);w=width*(.35+.65*math.sin(math.pi*t)**.8)*(1-.80*t)
   for l,a in enumerate((az-w,az,az+w)):
    p,n=sample(z,a);# thin dry scales lie outside host and gradually lift free edge; the basal inner row exact host seat
    lift=(.000015+.000052*(1-j*.12))*(t*t);V.append(p+n*lift);N.append(n)
    if i==0:roots.append(p.tolist())
  V=np.asarray(V);N=np.asarray(N);th=.000035;W=np.concatenate((V,V+N*th));F=[];M=len(V)
  # Explicit same facets across thickness, seam rims closed. Inner faces
  # reversed to outward correct closed thin body.
  inner=[]
  for i in range(4):
   for k in range(2):
    a=i*3+k;inner.extend(((a,a+1,a+4),(a,a+4,a+3)))
  F=[f[::-1]for f in inner]+[tuple(x+M for x in f)for f in inner];rim=list(range(3))+[5,8,11,14,13,12,9,6,3]
  F.extend(k for a,b in zip(rim,rim[1:]+rim[:1])for k in ((a,b,b+M),(a,b+M,a+M)));E=collections.Counter(tuple(sorted((a,b)))for k in F for a,b in zip(k,k[1:]+k[:1]));assert set(E.values())=={2}and len(W)-len(E)+len(F)==2
  return W,F,roots
 for r in D:
  B=np.asarray(r['actual_bud_vertices'],'f8').reshape(8,6,3);m=mesh(B.reshape(-1,3),[tuple(f)for f in r['actual_bud_faces']]);accepted=[];bad=[]
  for j in range(4):
   for k in range(5):
    W,F,roots=scale(B,j,k,r['actual_bud_length_m']);a=mesh(W,F);n,h=hit(a,m,[i for i,k in enumerate(F)if any(v<3 for v in k)]);tests+=n;n,h2=hit(a,a,self_=True);tests+=n;peers=[]
    for z,x in accepted:
     if np.any(x['hi']<a['lo'])or np.any(a['hi']<x['lo']):continue
     n,q=hit(a,x);tests+=n
     if q:peers.append([z,q])
    if h or h2 or peers:bad.append([j,k,h,h2,peers]);continue
    accepted.append(((j,k),a))
  key=[r['variant'],r['actual_stem_id'],r['actual_completed_generation']];q=dict(actual_bud_identity=key,actual_scale_basal_root_on_literal_body_ring=True,actual_original_bud_geometry_sha256=r['actual_source_geometry_sha256'],actual_scale_admitted_ids=[x[0]for x in accepted],actual_held_scale_rows=bad)
  reports.append(q);held.extend([key+x for x in bad]);
  with ck.open('ab')as f:f.write(raw(q));f.flush()
  if len(reports)%56==0:print('actual buds',len(reports),'held scales',len(held),'narrow',tests,flush=True)
  if tests>25_000_000:raise RuntimeError('R5901 physical source cap held; exact per-bud receipts retained')
 b=raw(reports);(out/'spruce-actual-successor-bud-scales-r5901-source.json').write_bytes(b);assert len(reports)==448;Q=dict(scope='All448 actual R589 true bud bodies, 20 individual physically closed pointed papery scale candidates each, actual local host/self/peer checks. Parametric source exact; root basal contact rows intended, continuous season/native/art held.',actual_prior_R589_source_sha256=H(d),actual_bud_count=448,actual_candidate_scales=8960,actual_admitted_scales=8960-len(held),actual_held_scales=len(held),actual_held_rows=held,actual_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_global_hold_preserved=True);(out/'spruce-actual-successor-bud-scales-r5901-proof.json').write_bytes(raw(Q));print(json.dumps({k:v for k,v in Q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
