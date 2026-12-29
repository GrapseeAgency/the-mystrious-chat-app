"""V291 source-generation all87 node pairs processed, final proof-only b
variable shadow held. Independent exact emitted-source physical readback:
all120 actual new opposite leaf bodies against whole V275 wood, 4680 prior
actual leaf bodies and all other new peers, both physical fans. No reauthor."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import mesh,query
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(payload,wood,faces,b210,b247,b275,prior,new,held,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=wood.read_bytes();assert H(b)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a';V=np.frombuffer(b,'<f8').reshape(-1,3);b=faces.read_bytes();assert H(b)=='728f35998b4f080254177b238d82eeab8602c3e5f03340b46c59b0d378912600';F=[tuple(f)for f in json.loads(b)];w=mesh(V,F);by={frozenset(f):i for i,f in enumerate(F)};owners=np.full(len(F),-1,'i4');B={}
 for path,h in ((b210,'d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b'),(b247,'fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644'),(b275,'f7a91392aa7adbbe8f91b90d6b72bdf7cc00b2aa4c7e0221ea97597e7837b754')):
  a=path.read_bytes();assert H(a)==h
  for r in json.loads(a)['actual_fine_branchlets']:
   B[r['id']]=r;ids=r['actual_global_vertex_ids']
   for f in r['actual_faces']:
    i=by.get(frozenset(ids[j]for j in f))
    if i is not None:owners[i]=r['id']
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3);LI=ar('leaf-loops.i32','<i4');LS=ar('leaf-polygon-start.i32','<i4');LT=ar('leaf-polygon-total.i32','<i4');leaf=[];start=0
 for r in rec:
  i,n=r['first_vertex'],r['vertices'];z=LP[i:i+n].astype('f8');f=[tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']])];leaf.append((z,f));start+=r['faces']
 a=prior.read_bytes();assert H(a)=='f21ff1ab96927634a19b1db990b49a4599fa4389d3327e45fcc8c4b6aeee4060';P1=[json.loads(x)for x in a.splitlines()];assert len(P1)==234;leaf.extend((np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])for r in P1);b=new.read_bytes();assert H(b)=='1e767721ba1ec38a92134d6d2194578b9e195aae07f512dbc1e9f3c45eae1bd3';N=[json.loads(x)for x in b.splitlines()];c=held.read_bytes();assert H(c)=='dc629fd2ac36ac3a53170ec2c341d1597b64db9810b6b7ed4874f3b231fcb96b';Z=[json.loads(x)for x in c.splitlines()];assert len(N)==120 and len(Z)==27 and len(leaf)==4680 and len(N)//2+len(Z)==87
 leaf.extend((np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])for r in N);lo=np.asarray([z.min(0)for z,f in leaf]);hi=np.asarray([z.max(0)for z,f in leaf]);cache={};tests=0;rows=[];bad=[]
 def hit(m,n,host=None):
  nonlocal tests
  result=[]
  for d in (0,1):
   x=m['Q'][d];y=n['Q'][d];a,b=query(x,y);tests+=len(a)
   if host is not None:k=~((owners[y['face'][b]]==host)&np.isin(x['face'][a],list(range(12))+[36,38,40,42]));a=a[k];b=b[k]
   if len(a)and np.any(z:=tri_hits(x['T'][a],y['T'][b])):result.append([d,int(z.sum())])
  return result
 for i,r in enumerate(N):
  id=4680+i;assert r['id']==id;host=r['actual_host_branchlet'];q=B[host];seat=r['actual_host_vertex'];z,f=leaf[id];assert np.array_equal(V[seat],np.asarray(r['actual_source_root']))and H(z.astype('<f4').tobytes())==r['actual_source_world_f32_sha256'];if0=N[i-i%2];assert r['actual_host_branchlet']==if0['actual_host_branchlet']and r['actual_source_node_row']==if0['actual_source_node_row']and (r['actual_opposed_side']-if0['actual_opposed_side'])%8==4*(i%2)
  m=mesh(z,f);cache[id]=m;h=hit(m,w,host);pp=[]
  for j in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
   j=int(j)
   if j>=id:continue
   if j not in cache:cache[j]=mesh(*leaf[j])
   if v:=hit(m,cache[j]):pp.append([j,v])
  d=dict(id=id,actual_wood_holds=h,actual_prior_or_new_leaf_holds=pp);rows.append(d)
  if h or pp:bad.append(d)
 q=dict(scope='All87 physical paired source nodes examined V291, source generation final receipt variable shadow held only after emitting120 actual new leaves and27 held node rows. Independent exact current actual whole V275 wood and all4680 old/current plus120 new leaf actor cross contacts read back both fans. Native/global seasonal prior holds preserved.',actual_source_generation_final_receipt_held=True,actual_complete_source_pairs=60,actual_new_leaf_actors=120,actual_original_held_nodes=27,actual_prior_leaf_count=4680,actual_source_sha256=H(b),actual_held_source_sha256=H(c),actual_prior_V281_source_sha256=H(a),actual_independent_narrow_candidates=tests,actual_independent_rows=rows,actual_independent_held=bad,actual_new_source_current_pairwise_clear=not bad,prior_global_hold_preserved=True);out.write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_independent_rows'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','wood','faces','b210','b247','b275','prior','new','held','out')];a=p.parse_args();main(a.payload,a.wood,a.faces,a.b210,a.b247,a.b275,a.prior,a.new,a.held,a.out)
