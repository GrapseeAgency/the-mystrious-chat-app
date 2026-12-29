"""Actual R583 annual successor terminal bud source, physically rooted at
literal living six-sided annual shoot ring. Independent closed cap/body
prefix and true source annual terminal identities. Natural woody winter
bud shape; original D6 pointed papery scales are separate not claimed here.
No native or global crown acceptance."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def main(source,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits;from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
 d=source.read_bytes();assert H(d)=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef';D=json.loads(d);out.mkdir(exist_ok=False);rows=[];held=[];tests=0
 def hit(a,b,skip=None,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if skip is not None:k=Y['face'][v]!=skip;u=u[k];v=v[k]
   if self_:k=u<v;u=u[k];v=v[k]
   k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 for var,template in enumerate(D['templates']):
  for r in template:
   if not r['productive']:continue
   V=np.asarray(r['wood_vertices'],'f8').reshape(-1,6,3);other=[mesh(np.asarray(x['wood_vertices'],'f8')[:24],faces_for_rings(4))for x in template if x['wood_id']!=r['wood_id']]
   for s in r['segments']:
    # Winter renewal bud at actual end of each extension, before the next
    # year stem grows. Last completed ring shared; ordinary annual clock
    # unchanged. Bud is not rendered simultaneously with future extension.
    i=s['end_ring'];g=s['generation'];R=V[i];C=R.mean(0);axis=unit(C-V[i-1].mean(0));rad=R-C;rr=np.linalg.norm(rad,axis=1).mean();u=unit(rad[0]-axis*(rad[0]@axis));w=unit(np.cross(axis,u));L=float(np.clip(.19*s['annual_actual_length_m'],.004,.009));rmax=max(rr*.94,L*.26);rings=[R.copy()];basis=rad/np.linalg.norm(rad,axis=1,keepdims=True)
    for t in (.13,.30,.51,.72,.88,.96,1.):
     # Smooth ovoid pointed apex narrowing gradually; initial living collar
     # expands naturally from exact final wood diameter. No flat spike.
     radius=(1-t)**.68*(rr+(rmax-rr)*min(1,t/.3))+.000035;z=C+axis*(L*t)+u*(.025*L*math.sin(math.pi*t)*math.sin(g*.91+var));ring=z+radius*basis; rings.append(ring)
    W=np.asarray(rings);assert np.array_equal(W[0],R);F=faces_for_rings(len(W));# exclude bottom cap; literal parent current cap removed for joined stock
    # face routine closes both ends; remove actual base cap by set of vertex ids.
    F=[f for f in F if set(f)!=set(range(6))];m=mesh(W.reshape(-1,3),F);A=V[:i+1].reshape(-1,3);Af=faces_for_rings(i+1);cap=next(j for j,f in enumerate(Af)if set(f)==set(range(6*i,6*i+6)));old=mesh(A,Af);n,h=hit(m,old,cap);tests+=n;n,h2=hit(m,m,self_=True);tests+=n;bad=[]
    for k,x in enumerate(other):
     if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
     n,z=hit(m,x);tests+=n
     if z:bad.append([k,z])
    if h or h2 or bad:held.append([var,r['wood_id'],g,h,h2,bad]);continue
    # Actual full local body edge/direction closure including living wood.
    ids=list(range(6*i,6*i+6))+list(range(len(A),len(A)+len(W.reshape(-1,3))-6));faces=[tuple(f)for j,f in enumerate(Af)if j!=cap]+[tuple(ids[k]for k in f)for f in F];E=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2};di=collections.Counter((a,b)for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(di[a,b]==di[b,a]for a,b in E)
    rows.append(dict(variant=var,actual_stem_id=r['wood_id'],actual_completed_generation=g,actual_terminal_ring=i,actual_original_annual_length_m=s['annual_actual_length_m'],actual_root_ring_exact=True,actual_bud_length_m=L,actual_max_bud_radius_m=float(rmax),actual_local_joint_closed_oriented=True,actual_bud_vertices=W.reshape(-1,3).tolist(),actual_bud_faces=F,actual_root_global_indices=ids[:6],actual_source_geometry_sha256=H(W.astype('<f8').tobytes()+raw(F))))
  print('variant',var,'accepted',len(rows),'held',len(held),'narrow',tests,flush=True)
 assert len(rows)+len(held)==448;b=raw(rows);(out/'spruce-actual-successor-bud-cap-r589-source.json').write_bytes(b);q=dict(scope='Actual R583 same annual wood terminal identities, physically closed host-rooted vegetative renewal bud bodies, current previous terminal wood/self and original other local stems checked. Not separate scale shell or phase/needle/external/native/artist acceptance.',actual_prior_R583_source_sha256=H(d),actual_candidate_buds=448,actual_admitted_buds=len(rows),actual_held_buds=held,actual_narrow_candidates=tests,actual_bud_source_sha256=H(b),actual_bud_source_bytes=len(b),physical_scale_shells_not_claimed=True,prior_full_crown_hold_preserved=True);(out/'spruce-actual-successor-bud-cap-r589-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
