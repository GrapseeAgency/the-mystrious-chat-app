"""Actual V219 complete-pair fine leaf source mapped onto literal V218
physical age-specific twig rings. True source ring gating, original mature
world geometry exact, earlier age source leaf rigid geometry retargeted to
actual current host frame/root. Local current wood/new peers checked; prior
earlier-age foliage and partial spring/native/global art still held."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def frame(axis,rad):
 u=unit(axis);r=unit(rad-u*(rad@u));return np.stack((r,unit(np.cross(u,r)),u),1)
def main(fine,ages,snapshot,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 b=(fine/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(b)=='d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b';R={r['id']:r for r in json.loads(b)['actual_fine_branchlets']};q=snapshot.read_bytes();assert H(q)=='9492a3357c940497b18442caef0d55d9d9823ac34dbe52adc01c1c4bfc5d03a7';D=[json.loads(x)for x in q.splitlines()];assert len(D)==108;out.mkdir(exist_ok=False);result=[];holds=[];tests=0
 def hit(a,b,allowfaces=None,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if allowfaces is not None:k=~(np.isin(Y['face'][v],allowfaces)&np.isin(X['face'][u],list(range(12))+[36,38,40,42]));u=u[k];v=v[k]
   if self_:k=u<v;u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];k=(X['face'][u]<44)==(Y['face'][v]<44);u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 for age in (2.8,8.,12.,17.,23.,27.5):
  p=json.loads((ages/f'age-{age}-receipt.json').read_bytes());w=(ages/f'age-{age}-fine-wood.f64').read_bytes();f=(ages/f'age-{age}-fine-wood-faces.json').read_bytes();assert H(w)==p['actual_source_wood_sha256']and H(f)==p['actual_source_faces_sha256']and p['actual_closed_oriented'];V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(k)for k in json.loads(f)];wood=mesh(V,F);active=p['actual_source_current_branchlets'];base=len(V)-sum(x['actual_current_ring_count']*8 for x in active);branchfaces=sum(4+8*(x['actual_current_ring_count']-1)+1 for x in active);fo=len(F)-branchfaces;cur={}
  for r in active:
   n=r['actual_current_ring_count'];X=V[base:base+8*n].reshape(n,8,3);cur[r['id']]=(X,list(range(fo,fo+4+8*(n-1)+1)),base);base+=8*n;fo+=4+8*(n-1)+1
  assert base==len(V)and fo==len(F);current=[];counts=dict(physical_root_active=0,source_age_not_active=0,physical_ring_not_yet_present=0);rows=[]
  for r in D:
   host=r['actual_host_branchlet'];j=r['actual_source_node_row'];side=r['actual_opposed_side'];
   if age<=r['actual_source_birth_age']:counts['source_age_not_active']+=1;continue
   if host not in cur or len(cur[host][0])<=j+1:counts['physical_ring_not_yet_present']+=1;continue
   counts['physical_root_active']+=1;X,allow,base=cur[host];rr=R[host];M=np.asarray(rr['actual_vertices'],'f8')[4:].reshape(-1,8,3);root0=np.asarray(r['actual_source_root']);assert np.array_equal(root0,M[j,side]);root=X[j,side];oldc=M.mean(1);c=X.mean(1);U=frame(oldc[j+1]-oldc[j-1],M[j,side]-oldc[j]);C=frame(c[j+1]-c[j-1],X[j,side]-c[j]);Q=C@U.T;assert np.max(np.abs(Q@Q.T-np.eye(3)))<1e-12;v=np.asarray(r['vertices'],'f8');W=root+(v-root0)@Q.T
   if age==27.5:assert np.array_equal(root,root0);W=v.copy()
   else:
    # Original donor blade and petiole centerline rigid; only physical young
    # host caliber narrows stalk radius while earlier living twig develops.
    P=W[:24].reshape(4,6,3);center=P.mean(1);factor=min(1.,np.linalg.norm(X[j]-c[j],axis=1).mean()*.55/max(np.linalg.norm(P[0]-center[0],axis=1).mean(),1e-14));W[:24]=(center[:,None,:]+(P-center[:,None,:])*factor).reshape(-1,3)
   assert np.linalg.norm(W[:6].mean(0)-root)<1e-7;f0=[tuple(k)for k in r['faces']];m=mesh(W,f0);n,h=hit(m,wood,allow);tests+=n;n,h2=hit(m,m,self_=True);tests+=n;bad=[]
   for i,x in current:
    if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
    n,z=hit(m,x);tests+=n
    if z:bad.append([i,z])
   if h or h2 or bad:holds.append(dict(age=age,id=r['id'],actual_wood_hits=h,actual_self_hits=h2,actual_new_peer_hits=bad))
   rows.append(dict(age=age,id=r['id'],actual_current_host_global_vertex=base+8*j+side,actual_exact_current_root=root.tolist(),actual_current_leaf_geometry_sha256=H(W.astype('<f8').tobytes()),actual_world_vertices=W.tolist(),actual_mature_geometry_exact=age==27.5));current.append((r['id'],m))
  assert sum(counts.values())==108;result.append(dict(age=age,source_counts=counts,actual_rows=rows));print(age,counts,'held',len(holds),'narrow',tests,flush=True)
  if tests>20_000_000:raise RuntimeError('V224 physical source cap held')
 d=raw(result);(out/'maple-actual-fine-leaf-age-support-v224-source.json').write_bytes(d);q0=dict(scope='Actual V219 new fine leaf complete-pair source actor identities mapped to exact V218 age-specific physically present host roots. Rigid source blade, current host stalk radius, local wood and new leaf peer checks. Earlier old foliage/partial spring/full native/artist acceptance held.',actual_prior_V219_snapshot_sha256=H(q),actual_age_count=6,actual_source_leaf_actor_count=108,actual_age_counts=[dict(age=x['age'],source_counts=x['source_counts'])for x in result],actual_held_states=holds,actual_narrow_candidates=tests,actual_source_sha256=H(d),actual_source_bytes=len(d),prior_global_hold_preserved=True);(out/'maple-actual-fine-leaf-age-support-v224-proof.json').write_bytes(raw(q0));print(json.dumps({k:v for k,v in q0.items()if k!='actual_held_states'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('fine','ages','snapshot','out')];a=p.parse_args();main(a.fine,a.ages,a.snapshot,a.out)
