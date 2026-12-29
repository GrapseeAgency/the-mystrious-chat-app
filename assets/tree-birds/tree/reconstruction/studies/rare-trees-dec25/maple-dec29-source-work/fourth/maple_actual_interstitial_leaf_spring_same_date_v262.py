"""Actual 178 new large interstitial leaf source bodies, seasonal unfolding
on literal own host seats and simultaneous local source clock peers. Exact
all old mature geometry preserved; conservative finite full broad guarantee
from shape norm bound, both fans current local checks. Not continuous/native."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from maple_actual_local_same_date_spring_v239 import shape,smooth,inv
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(payload,branch,source,previous,previous2,collar,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=(branch/'maple-actual-interstitial-secondary-renewal-v247-source.json').read_bytes();assert H(b)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644';B=json.loads(b)['actual_fine_branchlets'];W0=(collar/'maple-v2551-wood.f64').read_bytes();assert H(W0)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';V=np.frombuffer(W0,'<f8').reshape(-1,3);f=(branch/'maple-v247-wood-faces.json').read_bytes();assert H(f)=='1f1ddc5d95dac264175f81ca9d34a572d731d1aa99ad8d8e8f3f0207158c0a28';F=[tuple(z)for z in json.loads(f)];wood=mesh(V,F);owners=np.full(len(F),-1,'i4');nr=sum(len(x['actual_faces'])for x in B);owners[-nr:]=[x['id']for x in B for _ in x['actual_faces']]
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3);LI=ar('leaf-loops.i32','<i4');LS=ar('leaf-polygon-start.i32','<i4');LT=ar('leaf-polygon-total.i32','<i4');leaf=[];seats=[];offsets=[];start=0
 for r in rec:
  i,n=r['first_vertex'],r['vertices'];vv=LP[i:i+n].astype('f8');ff=[tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']])];leaf.append((vv,ff));seats.append(V[r['actual_host_vertex']]);offsets.append(r['source_day_offset']);start+=r['faces']
 D=source.read_bytes();assert H(D)=='6ec6693dba2478ed28226fbb215aa7d1457d7aa83a7d6d4834627222d4e53d04';new=json.loads(D);assert len(new)==178 and len(leaf)==4446;P0=previous.read_bytes();P1=previous2.read_bytes();assert H(P0)=='22def8096dde7e0d8c654b72cffbf63edf25a2904f51b94612c68276394606ff' and H(P1)=='661efa932960de75e0c7cb503a5f1be0c694507ca8280a505c88a7eb07751281';earlier=[json.loads(x)for x in P0.splitlines()+P1.splitlines()]
 for r in earlier+new:
  i=r['id'];v=np.asarray(r['vertices'],'f8');assert H(v.astype('<f4').tobytes())==r['actual_source_world_f32_sha256'] and np.array_equal(v.astype('<f4'),leaf[i][0].astype('<f4')) and np.array_equal(seats[i],np.asarray(r['actual_source_root']));leaf[i]=(v,[tuple(x)for x in r['faces']])
 seats=np.asarray(seats);offsets=np.asarray(offsets);bounds=[]
 for (v,F0),seat in zip(leaf,seats):
  P0=v[:24].reshape(4,6,3);C=P0.mean(1);tip=C[-1];h=(len(v)-24)//2;assert len(v)==24+2*h;mid=(v[24:24+h]+v[24+h:])*.5;thick=(v[24:24+h]-v[24+h:])*.5;radius=max(float(np.max(np.linalg.norm(v-seat,axis=1))),float(np.max(np.linalg.norm(C-seat,axis=1))+np.max(np.linalg.norm(P0-C[:,None],axis=2))),float(np.linalg.norm(tip-seat)+np.max(np.linalg.norm(mid-tip,axis=1))+np.max(np.linalg.norm(thick,axis=1))))+1e-9;bounds.append(radius)
 bounds=np.asarray(bounds);lo=seats-bounds[:,None];hi=seats+bounds[:,None]
 out.mkdir(exist_ok=False);rows=[];held=[];tests=0;ck=out/'actual-interstitial-spring-checkpoint.jsonl'
 def hit(a,b,own=None):
  n=0;h=[]
  for z in(0,1):
   X=a['Q'][z];Y=b['Q'][z];u,v=query(X,Y)
   if own is not None:k=~((owners[Y['face'][v]]==own)&np.isin(X['face'][u],list(range(12))+[36,38,40,42]));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    c=tri_hits(X['T'][u],Y['T'][v])
    if np.any(c):h.append([z,int(c.sum())])
  return n,h
 def pose(i,day):
  f=smooth((day+offsets[i]-78)/36)
  if f<=.002:return None,f
  W,F0=leaf[i];Z=shape(W,seats[i],f);assert np.linalg.norm(Z-seats[i],axis=1).max()<=bounds[i];return mesh(Z,F0),f
 for k in range(0,len(new),2):
  r0,r1=new[k:k+2];assert r0['actual_host_branchlet']==r1['actual_host_branchlet'] and r0['actual_source_node_row']==r1['actual_source_node_row'];ids=[r0['id'],r1['id']]
  for f0 in(.25,.5,.75,1.):
   day=78+36*inv(f0)-r0['source_day_offset'];cache={}
   for id in ids:
    m,f=pose(id,day);cache[id]=(m,f)
    if m is None:continue
    n,h=hit(m,wood,rec[id]['actual_host_axis']);tests+=n;peer=[];count=0
    for j in np.flatnonzero(np.all(hi>=m['lo']-1e-10,axis=1)&np.all(lo<=m['hi']+1e-10,axis=1)):
     j=int(j)
     if j==id:continue
     if j not in cache:cache[j]=pose(j,day)
     a,ff=cache[j]
     if a is None or np.any(a['hi']<m['lo'])or np.any(m['hi']<a['lo']):continue
     count+=1;n,z=hit(m,a);tests+=n
     if z:peer.append([j,ff,z])
    row=dict(id=id,actual_reference_open_fraction=f0,actual_global_day=day,actual_own_open_fraction=f,actual_local_peer_candidates=count,actual_current_world_sha256=H(m['vertices'].astype('<f8').tobytes()),actual_wood_holds=h,actual_peer_holds=peer)
    rows.append(row);ck.open('ab').write(raw(row))
    if h or peer:held.append(row)
    if tests>15_000_000:raise RuntimeError('V262 current local actual geometry cap; exact incremental source retained')
  if k%20==0:print('actual new same date spring pair',k//2,'states',len(rows),'held',len(held),'narrow',tests,flush=True)
 data=raw(rows);assert raw([json.loads(x)for x in ck.read_bytes().splitlines()])==data;(out/'maple-actual-interstitial-spring-v262-source.json').write_bytes(data);q=dict(scope='Actual new V2511 interstitial leaf bodies at their literal source same global spring dates, all nearby old/new model geometry concurrently evaluated using conservative norm bound; exact original mature source retained. Residual contacts held; no continuous whole lifecycle/native/art claim.',actual_prior_V260_payload_sha256=H(p),actual_new_original_source_sha256=H(D),actual_new_actor_count=178,actual_source_sampled_states=len(rows),actual_held_states=len(held),actual_source_clear_states=len(rows)-len(held),actual_source_held_ids=len(set(r['id']for r in held)),actual_narrow_candidates=tests,actual_source_sha256=H(data),actual_source_bytes=len(data),prior_old_global_hold_preserved=True);(out/'maple-actual-interstitial-spring-v262-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','branch','source','previous','previous2','collar','out')];a=p.parse_args();main(a.payload,a.branch,a.source,a.previous,a.previous2,a.collar,a.out)
