"""Resolve two exact V279 independent source cross-contacts without deleting
new branches/leaves or changing their donor size/clocks/root identity. Actual
petiole orientation on literal source host, all 4446 old and 234 new leaf
bodies and complete V275 wood, both physical triangle fans."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import mesh,query,around
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.linalg.norm(v)
def main(payload,wood,faces,b210,b247,b275,leaf,cross,out):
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
 q=json.loads(cross.read_bytes());assert [x['actual_new_leaf_id']for x in q['actual_held_cross_pairs']]==[4515,4530];b=leaf.read_bytes();assert H(b)==q['actual_V268_source_sha256']=='52913b9cfce3a20cc458d14085ea69bba3630dffbc620cdd635c09e14241ee65';rr=[json.loads(x)for x in b.splitlines()];rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3);LI=ar('leaf-loops.i32','<i4');LS=ar('leaf-polygon-start.i32','<i4');LT=ar('leaf-polygon-total.i32','<i4');leaf0=[];start=0
 for r in rec:
  i,n=r['first_vertex'],r['vertices'];z=LP[i:i+n].astype('f8');f=[tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']])];leaf0.append((z,f));start+=r['faces']
 leaf0+=[(np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])for r in rr];lo=np.asarray([z.min(0)for z,f in leaf0]);hi=np.asarray([z.max(0)for z,f in leaf0]);cache={};tests=0;attempts=[];fixed=[]
 def hit(m,n,host=None):
  nonlocal tests
  result=[]
  for d in (0,1):
   x=m['Q'][d];y=n['Q'][d];a,b=query(x,y);tests+=len(a)
   if host is not None:z=~((owners[y['face'][b]]==host)&np.isin(x['face'][a],list(range(12))+[36,38,40,42]));a=a[z];b=b[z]
   if len(a)and np.any(z:=tri_hits(x['T'][a],y['T'][b])):result.append([d,int(z.sum())])
  return result
 def check(m,id,host):
  if z:=hit(m,w,host):return ['wood',z]
  for i in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
   i=int(i)
   if i==id:continue
   if i not in cache:cache[i]=mesh(*leaf0[i])
   if z:=hit(m,cache[i]):return ['leaf',i,z]
  return []
 for id in (4515,4530):
  r=rr[id-4446];host=r['actual_host_branchlet'];b=B[host];seat=r['actual_host_vertex'];root=V[seat];assert np.array_equal(root,np.asarray(r['actual_source_root']));C=V[b['actual_global_vertex_ids'][4:]].reshape(-1,8,3).mean(1);row=r['actual_source_node_row'];u=unit(C[row+1]-C[row-1]);rad=unit(root-C[row]);lat=unit(np.cross(u,rad));A,f=leaf0[id];src=np.asarray(A,'f8');orig=unit(src[6:12].mean(0)-src[:6].mean(0));ranked=[]
  for yaw,pitch in ((10,0),(-10,0),(20,0),(-20,0),(0,15),(0,-15),(20,15),(20,-15),(-20,15),(-20,-15),(35,0),(-35,0),(0,25),(0,-25),(30,15),(-30,15)):
   R=around(lat,math.radians(pitch))@around(u,math.radians(yaw))
   if (R@orig)@rad<=.5:continue
   z=root+(src-root)@R.T;ranked.append((abs(yaw)+abs(pitch),yaw,pitch,z,R))
  ranked.sort(key=lambda z:z[:3]);found=None
  for cost,yaw,pitch,z,R in ranked:
   m=mesh(z,f);bad=check(m,id,host);attempts.append(dict(id=id,actual_yaw=yaw,actual_pitch=pitch,actual_hold=bad))
   if bad:continue
   err=float(np.max(np.abs(np.linalg.norm(z-root,axis=1)-np.linalg.norm(src-root,axis=1))));assert err<1e-12;found=dict(r,prior_V268_source_world_f32_sha256=r['actual_source_world_f32_sha256'],actual_V281_physical_pose_yaw=yaw,actual_V281_physical_pose_pitch=pitch,actual_V281_exact_pose_matrix=R.tolist(),actual_source_world_f32_sha256=H(z.astype('<f4').tobytes()),vertices=z.tolist(),actual_max_rigid_distance_error_m=err);leaf0[id]=(z,f);lo[id]=z.min(0);hi[id]=z.max(0);cache[id]=m;fixed.append(found);rr[id-4446]=found;break
  print('actual cross-source petiole',id,'accepted',found is not None,flush=True)
 out.mkdir(exist_ok=False);b=raw(fixed);(out/'maple-v281-two-contact-corrections.json').write_bytes(b);z=b''.join(raw(r)for r in rr);(out/'maple-v281-corrected-complete-opposite-source.jsonl').write_bytes(z);q=dict(scope='Exact actual V279 two residual branch vs leaf cross-source holds addressed by physical petiole orientation on literal source seat. All old and new peers and complete V275 wood checked. All other232 current leaves and29 branches unchanged. Current scope only, global/native/art holds preserved.',actual_new_corrected_count=len(fixed),actual_new_corrected_ids=[r['id']for r in fixed],actual_narrow_candidates=tests,actual_attempts=attempts,actual_new_correction_source_sha256=H(b),actual_complete_new_leaf_source_sha256=H(z),actual_unresolved_ids=sorted(set((4515,4530))-{r['id']for r in fixed}),prior_global_hold_preserved=True);(out/'maple-v281-cross-contact-petiole-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','wood','faces','b210','b247','b275','leaf','cross','out')];a=p.parse_args();main(a.payload,a.wood,a.faces,a.b210,a.b247,a.b275,a.leaf,a.cross,a.out)
