"""Actual V7463/V748 seven physical broad bark sheets, fixed living root
edges, modest smooth humidity-related curl response at same existing source
age/date. Tropical evergreen model; not an observed specimen, full annual
weather, actual native or artistic acceptance. All old papers unchanged.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def main(one,six,out):
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();scope={'__file__':str(p)};exec(compile(s[:s.index('for id in chosen:')],str(p),'exec'),scope)
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 B=scope['B'];bole=scope['bole'];active=scope['active'];assert len(active)==50;host=mesh(bole,[tuple(f)for f in B['faces']]);old={int(k):mesh(v,[tuple(f)for f in F])for k,(_,v,F)in active.items()};p1=one.read_bytes();p2=six.read_bytes();assert H(p1)=='08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f'and H(p2)=='020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989';rows=json.loads(p1)+json.loads(p2);assert len(rows)==7
 def hit(a,b,self_=False):
  n=0;h=[]
  for d in (0,1):
   A=a['Q'][d];B=b['Q'][d];u,v=query(A,B)
   if self_:
    k=u<v;u=u[k];v=v[k];k=~np.any(np.all(A['T'][u,:,None,:]==B['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    w=tri_hits(A['T'][u],B['T'][v]);
    if np.any(w):h.append([d,int(w.sum())])
  return n,h
 def curl(r,level):
  v=np.asarray(r['actual_vertices'],'f8').reshape(2,25,11,3);base=(v[0]+v[1])*.5;seat=base[:,5];axis=unit(np.r_[seat[1:2]-seat[:1],seat[2:]-seat[:-2],seat[-1:]-seat[-2:-1]]);assert np.max(np.abs(base[:,:6]-np.asarray(r['actual_source_root_core_midpoints'])))<1e-10
  # humidity bends only flexible free part; established sheet root section
  # remains literal, and rigid cross-section rotation preserves thickness.
  a=np.deg2rad(level*7.)*(.7+.3*np.sin(np.linspace(0,math.pi,25)));q=np.r_[np.zeros(5),np.linspace(0,1,6)];a=a[:,None]*(q*q*(3-2*q))[None,:];u=axis[:,None,:];d=v-seat[None,:,None,:];c=np.cos(a)[None,:,:,None];s=np.sin(a)[None,:,:,None];rot=d*c+np.cross(u[None,...],d)*s+u[None,...]*np.sum(u[None,...]*d,axis=-1,keepdims=True)*(1-c);V=seat[None,:,None,:]+rot;V[:,:,:6]=v[:,:,:6];assert np.array_equal(V[:,:,:6],v[:,:,:6]);assert np.max(np.abs(np.linalg.norm(V[1]-V[0],axis=-1)-np.linalg.norm(v[1]-v[0],axis=-1)))<1e-12
  T=np.asarray(r['faces'],'i4');A=v.reshape(-1,3);W=V.reshape(-1,3);e=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);ratio=np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=-1)/np.linalg.norm(A[e[:,0]]-A[e[:,1]],axis=-1);assert np.min(ratio)>=.8 and np.max(ratio)<=1.2;return W,[float(ratio.min()),float(ratio.max())]
 out.mkdir(exist_ok=False);records=[];tests=0;holds=[]
 for l in (-1.,-.5,0.,.5,1.):
  cur=[]
  for r in rows:
   v,ratio=curl(r,l);f=[tuple(x)for x in r['faces']];m=mesh(v,f);n,h=hit(m,host);tests+=n;n,h2=hit(m,m,True);tests+=n;bad=[]
   for j,o in old.items():
    if np.any(o['hi']<m['lo'])or np.any(m['hi']<o['lo']):continue
    n,z=hit(m,o);tests+=n
    if z:bad.append([j,z])
   for j,o in cur:
    if np.any(o['hi']<m['lo'])or np.any(m['hi']<o['lo']):continue
    n,z=hit(m,o);tests+=n
    if z:bad.append([j,z])
   rec=dict(id=r['id'],actual_humidity_response=l,actual_source_vertices=v.tolist(),actual_faces=f,actual_same_sheet_root_exact=True,actual_edge_ratio=ratio,actual_host_hits=h,actual_peer_hits=bad,actual_self_hits=h2,actual_geometry_sha256=H(v.astype('<f8').tobytes()));records.append(rec);cur.append((r['id'],m));
   if h or h2 or bad:holds.append([r['id'],l,h,h2,bad])
  print('humidity',l,'holds',len(holds),'narrow',tests,flush=True)
 d=raw(records);(out/'eucalyptus-actual-broad-paper-humidity-v7521-source.json').write_bytes(d);q=dict(scope='Actual seven broad paper source geometries on exact existing same-date physical host with fixed roots; five modest sampled humidity curl states with host/self/paper peer checks. Climatic model, not specimen measurements, native or continuous annual acceptance.',actual_prior_seven_papers_sha256=[H(p1),H(p2)],actual_old_sheet_count_preserved=50,actual_source_states=len(records),actual_narrow_candidates=tests,actual_held_states=holds,actual_source_sha256=H(d),actual_source_bytes=len(d),prior_native_scope_distinct=True);(out/'eucalyptus-actual-broad-paper-humidity-v7521-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('one','six','out')];a=p.parse_args();main(a.one,a.six,a.out)
