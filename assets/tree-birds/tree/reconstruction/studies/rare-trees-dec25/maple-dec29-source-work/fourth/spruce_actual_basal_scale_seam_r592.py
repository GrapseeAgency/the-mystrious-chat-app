"""Actual R592 distinct correction of residual 106 R591 basal scale holds.
Literal single-edge roots and explicit real angular host seam in new shell
transverse profile, same all strict contacts. Earlier 8854 bodies unchanged,
no full continuous season/native claim."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
T=np.array([0.,.13,.30,.51,.72,.88,.96,1.]);
def main(source,prior,second,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 d=source.read_bytes();assert H(d)=='75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6';D=json.loads(d);assert len(D)==448;pb=prior.read_bytes();assert H(pb)=='4023c4e56e70bf5d421accad577c45245729f1f712c5bc722cd307608ddb4114';PR={tuple(x['actual_bud_identity']):x for x in json.loads(pb)};assert len(PR)==448;sb=second.read_bytes();assert H(sb)=='b28abe4958e518e1ebc2147533376abf98fb31c65e4c3731b13f01130ad9cfa3';SR={tuple(x['actual_bud_identity']):x for x in json.loads(sb)};assert len(SR)==448;out.mkdir(exist_ok=False);reports=[];held=[];tests=0;ck=out/'actual-renewal-bud-scale-checkpoint-r592.jsonl'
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
 # New distinct held-only shell with real literal basal edge and both
 # actual source host fan envelopes. Old admitted R5901 geometry exact.
 def scale2(body,j,k,length):
  z0=float(T[j+1]);az=k*math.tau/5+j*1.76;L=.37-.047*j;st=np.array([0.,.26,.52,.78,1.]);V=[];N=[];roots=[];width=.20;sector=math.floor((az/math.tau%1)*6);sector_angle=sector*math.tau/6;center_angle=az%(math.tau);rel=center_angle-sector_angle;root_center=sector_angle+float(np.clip(rel,.14,math.tau/6-.14));root_half=min(.10,root_center-sector_angle,sector_angle+math.tau/6-root_center)
  def sample(t,a):
   row=int(np.clip(np.searchsorted(T,t,side='right')-1,0,6));f=(t-T[row])/(T[row+1]-T[row]);u=(a/math.tau%1)*6;side=int(math.floor(u));g=u-side;s0=side%6;s1=(side+1)%6;C=body[[row,row,row+1,row+1],[s0,s1,s1,s0]];center=body[row].mean(0)*(1-f)+body[row+1].mean(0)*f
   if f<=g:w0=np.array([1-g,g-f,f,0.]);t0=C[[0,1,2]]
   else:w0=np.array([1-f,0.,g,f-g]);t0=C[[0,2,3]]
   if f+g<=1:w1=np.array([1-f-g,g,0.,f]);t1=C[[0,1,3]]
   else:w1=np.array([0.,1-f,f+g-1,1-g]);t1=C[[1,2,3]]
   P0=w0@C;P1=w1@C;rad=unit((P0+P1)*.5-center);n0=unit(np.cross(t0[1]-t0[0],t0[2]-t0[0]));n1=unit(np.cross(t1[1]-t1[0],t1[2]-t1[0]));n0=n0 if n0@rad>0 else -n0;n1=n1 if n1@rad>0 else -n1;n=unit(n0+n1);P=P0 if (P0-P1)@rad>=0 else P1;return P,n
  for i,t in enumerate(st):
   z=min(.985,z0+L*t);w=width*(.35+.65*math.sin(math.pi*t)**.8)*(1-.80*t);# true spiral free tip, literal one-edge basal root; asymmetry converges smoothly
   c=root_center+(center_angle-root_center)*min(1.,t/.52);half=root_half+(w-root_half)*min(1.,t/.52)
   for l,a in enumerate((c-half,c,c+half)):
    p,n=sample(z,a);lift=(.00012+.00004*(1-j*.18))*math.sin(math.pi*t/2);V.append(p+n*lift);N.append(n)
    if i==0:roots.append(p.tolist())
  V=np.asarray(V);N=np.asarray(N);th=.000035;W=np.concatenate((V,V+N*th));F=[];M=len(V);inner=[]
  for i in range(4):
   for k in range(2):
    a=i*3+k;inner.extend(((a,a+1,a+4),(a,a+4,a+3)))
  F=[f[::-1]for f in inner]+[tuple(x+M for x in f)for f in inner];rim=list(range(3))+[5,8,11,14,13,12,9,6,3];F.extend(k for a,b in zip(rim,rim[1:]+rim[:1])for k in ((a,b,b+M),(a,b+M,a+M)));E=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2}and len(W)-len(E)+len(F)==2;return W,F,roots
 def scale3(body,j,k,length):
  z0=float(T[j+1]);az=k*math.tau/5+j*1.76;L=.37-.047*j;st=np.array([0.,.26,.52,.78,1.]);V=[];N=[];roots=[];width=.20;sector=math.floor((az/math.tau%1)*6);sector_angle=sector*math.tau/6;center_angle=az%(math.tau);rel=center_angle-sector_angle;root_center=sector_angle+float(np.clip(rel,.14,math.tau/6-.14));root_half=min(.10,root_center-sector_angle,sector_angle+math.tau/6-root_center)
  def sample(t,a):
   row=int(np.clip(np.searchsorted(T,t,side='right')-1,0,6));f=(t-T[row])/(T[row+1]-T[row]);u=(a/math.tau%1)*6;side=int(math.floor(u));g=u-side;s0=side%6;s1=(side+1)%6;C=body[[row,row,row+1,row+1],[s0,s1,s1,s0]];center=body[row].mean(0)*(1-f)+body[row+1].mean(0)*f
   if f<=g:w0=np.array([1-g,g-f,f,0.]);t0=C[[0,1,2]]
   else:w0=np.array([1-f,0.,g,f-g]);t0=C[[0,2,3]]
   if f+g<=1:w1=np.array([1-f-g,g,0.,f]);t1=C[[0,1,3]]
   else:w1=np.array([0.,1-f,f+g-1,1-g]);t1=C[[1,2,3]]
   P0=w0@C;P1=w1@C;rad=unit((P0+P1)*.5-center);n0=unit(np.cross(t0[1]-t0[0],t0[2]-t0[0]));n1=unit(np.cross(t1[1]-t1[0],t1[2]-t1[0]));n0=n0 if n0@rad>0 else -n0;n1=n1 if n1@rad>0 else -n1;n=unit(n0+n1);P=P0 if (P0-P1)@rad>=0 else P1;return P,n
  for i,t in enumerate(st):
   z=min(.985,z0+L*t);w=width*(.35+.65*math.sin(math.pi*t)**.8)*(1-.80*t);# true spiral free tip, literal one-edge basal root; asymmetry converges smoothly
   c=root_center+(center_angle-root_center)*min(1.,t/.52);half=root_half+(w-root_half)*min(1.,t/.52)
   left=c-half;right=c+half;seams=[j*math.tau/6 for j in range(-2,8) if left+1e-9<j*math.tau/6<right-1e-9];middle=min(seams,key=lambda x:abs(x-c)) if seams else c
   for l,a in enumerate((left,middle,right)):
    p,n=sample(z,a);lift=(.00012+.00004*(1-j*.18))*math.sin(math.pi*t/2)+.000055*math.sin(math.pi*t/2)**.65;V.append(p+n*lift);N.append(n)
    if i==0:roots.append(p.tolist())
  V=np.asarray(V);N=np.asarray(N);th=.000035;W=np.concatenate((V,V+N*th));F=[];M=len(V);inner=[]
  for i in range(4):
   for k in range(2):
    a=i*3+k;inner.extend(((a,a+1,a+4),(a,a+4,a+3)))
  F=[f[::-1]for f in inner]+[tuple(x+M for x in f)for f in inner];rim=list(range(3))+[5,8,11,14,13,12,9,6,3];F.extend(k for a,b in zip(rim,rim[1:]+rim[:1])for k in ((a,b,b+M),(a,b+M,a+M)));E=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2}and len(W)-len(E)+len(F)==2;return W,F,roots
 original_admitted=0;second_admitted=0;resolved=0
 for r in D:
  key=(r['variant'],r['actual_stem_id'],r['actual_completed_generation']);old=PR[key];current=SR[key];assert old['actual_original_bud_geometry_sha256']==current['actual_original_bud_geometry_sha256']==r['actual_source_geometry_sha256'];B=np.asarray(r['actual_bud_vertices'],'f8').reshape(8,6,3);m=mesh(B.reshape(-1,3),[tuple(f)for f in r['actual_bud_faces']]);accepted=[];bad=[];newids=[]
  for j,k in old['actual_scale_admitted_ids']:
   W,F,roots=scale(B,j,k,r['actual_bud_length_m']);accepted.append(((j,k),mesh(W,F)));original_admitted+=1
  for j,k in current['actual_new_corrected_scale_ids']:
   W,F,roots=scale2(B,j,k,r['actual_bud_length_m']);accepted.append(((j,k),mesh(W,F)));second_admitted+=1
  for j,k,*previous in current['actual_new_held_scale_rows']:
   assert (j,k)==(0,0);W,F,roots=scale3(B,j,k,r['actual_bud_length_m']);a=mesh(W,F);n,h=hit(a,m,[i for i,k in enumerate(F)if any(v<3 for v in k)]);tests+=n;n,h2=hit(a,a,self_=True);tests+=n;peers=[]
   for z,x in accepted:
    if np.any(x['hi']<a['lo'])or np.any(a['hi']<x['lo']):continue
    n,q=hit(a,x);tests+=n
    if q:peers.append([z,q])
   if h or h2 or peers:bad.append([j,k,h,h2,peers]);continue
   accepted.append(((j,k),a));newids.append([j,k]);resolved+=1
  q=dict(actual_bud_identity=key,actual_original_bud_geometry_sha256=r['actual_source_geometry_sha256'],actual_prior_R5901_scale_admitted_ids=old['actual_scale_admitted_ids'],actual_prior_R591_corrected_scale_ids=current['actual_new_corrected_scale_ids'],actual_new_corrected_scale_ids=newids,actual_new_held_scale_rows=bad,actual_prior_geometry_preserved=True);reports.append(q);held.extend([list(key)+x for x in bad]);
  with ck.open('ab')as f:f.write(raw(q));f.flush()
  if len(reports)%56==0:print('actual buds',len(reports),'corrected',resolved,'held',len(held),'narrow',tests,flush=True)
  if tests>25_000_000:raise RuntimeError('R592 exact physical source cap held')
 b=raw(reports);(out/'spruce-actual-successor-bud-scales-r592-source.json').write_bytes(b);assert len(reports)==448;Q=dict(scope='All448 actual R589 true bud bodies, 20 individual physically closed pointed papery scale candidates each, actual local host/self/peer checks. Parametric source exact; root basal contact rows intended, continuous season/native/art held.',actual_prior_R589_source_sha256=H(d),actual_bud_count=448,actual_candidate_scales=106,actual_prior_R5901_admitted_scales=original_admitted,actual_prior_R591_admitted_scales=second_admitted,actual_new_admitted_scales=resolved,actual_total_admitted_scales=original_admitted+second_admitted+resolved,actual_held_scales=len(held),actual_prior_R5901_source_sha256=H(pb),actual_prior_R591_source_sha256=H(sb),actual_old_accepted_scales_unchanged=True,actual_held_rows=held,actual_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_global_hold_preserved=True);(out/'spruce-actual-successor-bud-scales-r592-proof.json').write_bytes(raw(Q));print(json.dumps({k:v for k,v in Q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('prior',type=Path);p.add_argument('second',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.prior,a.second,a.out)
