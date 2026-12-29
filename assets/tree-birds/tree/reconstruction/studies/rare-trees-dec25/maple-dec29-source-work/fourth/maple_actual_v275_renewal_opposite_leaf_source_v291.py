"""New physically matured leaves on actual V275 asymmetric-renewal branches at their newly genuine opposite nodes. Independent opposite petiole orientation on actual unused renewal
node pairs, real original lamina dimensions, physically sparse gap ranking.
Both members must independently clear old/new leaf bodies and wood and one
another; exact living seat and original bud chronology. No arbitrary foliage
scatter, blanket lamina scale, partial pair or native/lifecycle acceptance."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import mesh,query,around
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.linalg.norm(v)
def frame(d,n):
 d=unit(d);n=unit(n-d*(n@d));return np.stack((d,unit(np.cross(n,d)),n),1)
def main(payload,woodpath,woodfaces,b210,b247,b275,prior,bank,juvenile,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=woodpath.read_bytes();assert H(b)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a';V=np.frombuffer(b,'<f8').reshape(-1,3);fb=woodfaces.read_bytes();assert H(fb)=='728f35998b4f080254177b238d82eeab8602c3e5f03340b46c59b0d378912600';F=[tuple(x)for x in json.loads(fb)];wood=mesh(V,F);byface={frozenset(f):i for i,f in enumerate(F)};owners=np.full(len(F),-1,'i4');branches=[];allbranches=[]
 for path,h in ((b210,'d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b'),(b247,'fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644'),(b275,'f7a91392aa7adbbe8f91b90d6b72bdf7cc00b2aa4c7e0221ea97597e7837b754')):
  z=path.read_bytes();assert H(z)==h;r=json.loads(z)['actual_fine_branchlets'];allbranches+=r
  if path==b275:branches=r
 assert len(branches)==29
 for q in allbranches:
  ids=q['actual_global_vertex_ids']
  for f in q['actual_faces']:
   i=byface.get(frozenset(ids[k]for k in f))
   if i is not None:assert owners[i] in (-1,q['id']);owners[i]=q['id']
 bd=bank.read_bytes();assert H(bd)=='be72dfeb4ae43d3adf802b4a00b0349386ec460742ddfaae4fcbc075ecd5427e';B=json.loads(bd);assert len(B)==42;JB=juvenile.read_bytes();assert H(JB)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9';J={q['id']:q for q in json.loads(JB)}
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3);LI=ar('leaf-loops.i32','<i4');LS=ar('leaf-polygon-start.i32','<i4');LT=ar('leaf-polygon-total.i32','<i4');leaf=[];start=0
 for q in rec:
  i,n=q['first_vertex'],q['vertices'];w=LP[i:i+n].astype('f8');f=[tuple(int(x)-i for x in LI[j:j+m])for j,m in zip(LS[start:start+q['faces']],LT[start:start+q['faces']])];leaf.append((w,f));start+=q['faces']
 assert len(leaf)==4446;pr=prior.read_bytes();assert H(pr)=='f21ff1ab96927634a19b1db990b49a4599fa4389d3327e45fcc8c4b6aeee4060';P1=[json.loads(x)for x in pr.splitlines()];assert len(P1)==234;leaf.extend((np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])for r in P1);assert len(leaf)==4680;lo=np.asarray([v.min(0)for v,f in leaf]);hi=np.asarray([v.max(0)for v,f in leaf]);center=(lo+hi)*.5;tree=cKDTree(center);occupied={(q['actual_host_axis'],q['actual_host_vertex'])for q in rec};nodes=[]
 for q in branches:
  ids=q['actual_global_vertex_ids'];r=V[ids[4:]].reshape(-1,8,3);C=r.mean(1)
  for j in range(0,len(q['actual_new_leaf_nodes']),2):
   pair=q['actual_new_leaf_nodes'][j:j+2];seats=[ids[t['local_vertex']]for t in pair];bits=[(q['id'],i)in occupied for i in seats];assert bits[0]==bits[1]
   if not bits[0]:
    z=C[pair[0]['row']];d,k=tree.query(z,k=5);nodes.append((float(np.mean(d)),q,pair,r,C))
 assert len(nodes)==87;nodes.sort(key=lambda x:(-x[0],x[1]['id'],x[2][0]['row']))
 out.mkdir(exist_ok=False);new=[];held=[];cache={};tests=0;ck=out/'actual-new-opposite-source.jsonl';hc=out/'actual-held-opposite-source.jsonl'
 def hit(a,b,host=None):
  nonlocal tests
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);tests+=len(u)
   if host is not None:k=~((owners[Y['face'][v]]==host)&np.isin(X['face'][u],list(range(12))+[36,38,40,42]));u=u[k];v=v[k]
   if len(u)and np.any(z:=tri_hits(X['T'][u],Y['T'][v])):return [d,int(z.sum())]
  return []
 def check(m,host):
  if z:=hit(m,wood,host):return ['wood',z]
  for i in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
   i=int(i)
   if i not in cache:cache[i]=mesh(*leaf[i])
   if z:=hit(m,cache[i]):return ['prior_leaf',i,z]
  for q,n in new:
   if np.any(n['hi']<m['lo'])or np.any(m['hi']<n['lo']):continue
   if z:=hit(m,n):return ['new_leaf',q['id'],z]
  return []
 def rank(q,node,R,C):
  row=node['row'];seat=q['actual_global_vertex_ids'][node['local_vertex']];rootp=V[seat];assert np.array_equal(rootp,np.asarray(node['source_root']));rad=unit(rootp-C[row]);u=unit(C[row+1]-C[row-1]);host_radius=np.linalg.norm(R[row]-C[row],axis=1).mean();target=min(.057,max(.050,q['actual_source_shoot_length_m']*.38));bank0=sorted(B,key=lambda z:(abs(z['actual_original_blade_length_m']-target),(z['id']+q['id']*13+node['side']*7)%47));candidates=[];local=np.flatnonzero(np.all(hi>=rootp-.18,axis=1)&np.all(lo<=rootp+.18,axis=1));nl=np.asarray([m['lo']for z,m in new]);nh=np.asarray([m['hi']for z,m in new])
  for donor in (bank0[0],min(B,key=lambda z:z['actual_original_blade_length_m'])):
   A=np.asarray(donor['actual_vertices'],'f8').copy();ff=[tuple(z)for z in donor['actual_faces']];rings=A[:24].reshape(4,6,3);centers=rings.mean(1);radius=np.linalg.norm(rings[0]-centers[0],axis=1).mean();factor=min(1.,host_radius*.55/radius);A[:24]=(centers[:,None]+(rings-centers[:,None])*factor).reshape(-1,3);oldframe=frame(np.asarray(donor['actual_source_direction']),np.asarray(donor['actual_source_blade_normal']))
   for yaw,pitch,roll in [(0,.16,0),(35,.16,20),(-35,.16,-20),(55,.35,30),(-55,.35,-30),(0,-.35,0),(0,.65,0),(30,-.30,-30),(-30,-.30,30),(50,.05,-25),(-50,.05,25)]:
    direction=unit(around(u,math.radians(yaw))@rad+u*pitch+np.array([0.,0.,.10]))
    if direction@rad<=.50:continue
    n=unit(np.array([0.,0.,1.])-direction*direction[2]);Q=around(direction,math.radians(roll))@frame(direction,n)@oldframe.T;W=rootp+A@Q.T;p0=W[24:].min(0);p1=W[24:].max(0);a=np.maximum(0,np.minimum(hi[local],p1)-np.maximum(lo[local],p0));score=float(np.prod(a,axis=1).sum())
    if len(nl):a=np.maximum(0,np.minimum(nh,p1)-np.maximum(nl,p0));score+=float(np.prod(a,axis=1).sum())
    candidates.append((score,abs(yaw),abs(pitch-.16),abs(roll),donor['id'],W,ff,donor,factor,yaw,pitch,roll,seat))
  candidates.sort(key=lambda z:z[:5]);return candidates
 for index,(gap,q,pair,R,C) in enumerate(nodes):
  bodies=[];attempt=[]
  for node in pair:
   accepted=[];seen=set()
   for z in rank(q,node,R,C):
    _,_,_,_,_,W,ff,donor,factor,yaw,pitch,roll,seat=z;sig=H(W.astype('<f8').tobytes())
    if sig in seen:continue
    seen.add(sig);m=mesh(W,ff);h=check(m,q['id']);attempt.append([node['side'],donor['id'],yaw,pitch,roll,h])
    if not h:accepted.append((z,m))
    if len(accepted)==2 or len(seen)>=4:break
   bodies.append(accepted)
  chosen=None
  for a in bodies[0]:
   for b in bodies[1]:
    if not hit(a[1],b[1]):chosen=(a,b);break
   if chosen:break
  if chosen is None:
   z=dict(host=q['id'],node=pair[0]['row'],actual_source_gap_m=gap,actual_attempts=attempt);held.append(z);hc.open('ab').write(raw(z))
  else:
   for node,(z,m) in zip(pair,chosen):
    _,_,_,_,_,W,ff,donor,factor,yaw,pitch,roll,seat=z;i=4680+len(new);r=dict(id=i,actual_host_branchlet=q['id'],actual_host_vertex=seat,actual_source_root=V[seat].tolist(),actual_source_node_row=node['row'],actual_opposed_side=node['side'],actual_original_juvenile_donor_id=donor['id'],actual_source_birth_age=float(q['actual_birth_age']+node['row']/12*.22+.03),source_day_offset=J[donor['id']]['day_offset'],actual_original_blade_length_m=donor['actual_original_blade_length_m'],actual_original_lamina_geometry_unscaled=True,actual_petiole_radius_factor=float(factor),actual_source_local_yaw_deg=yaw,actual_source_local_pitch=pitch,actual_source_roll_deg=roll,vertices=W.tolist(),faces=ff,actual_roles=donor['actual_roles'],actual_vein_mask=donor['actual_vein_mask'],actual_source_world_f32_sha256=H(W.astype('<f4').tobytes()));new.append((r,m));ck.open('ab').write(raw(r))
  if index%20==0:print('actual independent opposite light gap',index,'new leaves',len(new),'holds',len(held),'narrow',tests,flush=True)
  if tests>12_000_000:raise RuntimeError('actual independent local physical cap held; prior complete pairs preserved')
 q=dict(scope='Actual newly matured opposite leaves on true V275 living renewal shoot nodes; independent asymmetric petiole orientations preserve literal paired source root sites; native and full cross-date/lifecycle remain held.',actual_prior_payload_sha256=H(p),actual_all_prior_leaf_count=len(leaf),actual_available_paired_nodes=len(nodes),actual_new_complete_leaf_pairs=len(new)//2,actual_new_actual_leaves=len(new),actual_held_nodes=len(held),actual_narrow_candidates=tests,actual_source_sha256=H(ck.read_bytes())if ck.exists()else None,actual_held_sha256=H(hc.read_bytes())if hc.exists()else None,actual_prior_V281_source_sha256=H(pr),actual_prior_V275_wood_sha256=H(b),prior_global_hold_preserved=True);(out/'maple-v291-new-renewal-opposite-leaf-proof.json').write_bytes(raw(q));print(q)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','woodpath','woodfaces','b210','b247','b275','prior','bank','juvenile','out')];a=p.parse_args();main(a.payload,a.woodpath,a.woodfaces,a.b210,a.b247,a.b275,a.prior,a.bank,a.juvenile,a.out)
