"""Exact compact physical V275 geometry, no arbitrary file chunking. One
literal common branch topology and binary float64 new physical coordinates,
actual model bud fate/leaf seat reconstructs original source/wood/faces."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def decode(q):
 Z=np.frombuffer(zlib.decompress(base64.b64decode(q['actual_new_branch_f64_zlib_b64'])),'<f8').reshape(-1,108,3);assert H(Z.tobytes())==q['actual_new_branch_f64_sha256'];rows=[]
 for z,v in zip(q['actual_compact_rows'],Z):
  r=dict(z,actual_vertices=v.tolist(),actual_faces=q['actual_shared_branch_topology'],actual_new_leaf_nodes=[]);rr=v[4:].reshape(-1,8,3)
  for k,j in enumerate((6,8,10)):
   for s in (1,5)if k%2==0 else (3,7):
    i=4+j*8+s;p=v[i];u=p-rr[j].mean(0);u=u/max(1e-14,np.linalg.norm(u));r['actual_new_leaf_nodes'].append(dict(local_vertex=i,row=j,side=s,source_root=p.tolist(),source_radial=u.tolist()))
  rows.append(r)
 return dict(actual_fine_branchlets=rows,actual_held_nodes=q['actual_held_nodes'])
def rebuild(source,wood,faces):
 b=wood.read_bytes();assert H(b)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';V=np.frombuffer(b,'<f8').reshape(-1,3);f=faces.read_bytes();assert H(f)=='1f1ddc5d95dac264175f81ca9d34a572d731d1aa99ad8d8e8f3f0207158c0a28';F=[tuple(x)for x in json.loads(f)];rows=source['actual_fine_branchlets'];used={r['actual_old_parent_face_removed']for r in rows};V1=V.tolist();F1=[f for i,f in enumerate(F)if i not in used]
 for r in rows:
  v=r['actual_vertices'];I=r['actual_shared_parent_original_corner_ids']+list(range(len(V1),len(V1)+len(v)-4));assert I==r['actual_global_vertex_ids'] and np.array_equal(V[I[:4]],np.asarray(v[:4]));V1.extend(v[4:]);F1.extend(tuple(I[k]for k in f)for f in r['actual_faces'])
 return np.asarray(V1,'<f8').tobytes(),raw(F1)
def main(mode,inp,wood,faces,out):
 if mode=='pack':
  b=inp.read_bytes();assert H(b)=='f7a91392aa7adbbe8f91b90d6b72bdf7cc00b2aa4c7e0221ea97597e7837b754';z=json.loads(b);rows=z['actual_fine_branchlets'];assert len(rows)==29 and all(r['actual_faces']==rows[0]['actual_faces']for r in rows);V=np.asarray([r['actual_vertices']for r in rows],'<f8');q=dict(actual_original_source_sha256=H(b),actual_shared_branch_topology=rows[0]['actual_faces'],actual_new_branch_f64_sha256=H(V.tobytes()),actual_new_branch_f64_zlib_b64=base64.b64encode(zlib.compress(V.tobytes(),9)).decode('ascii'),actual_compact_rows=[{k:v for k,v in r.items()if k not in ('actual_vertices','actual_faces','actual_new_leaf_nodes')}for r in rows],actual_held_nodes=z['actual_held_nodes']);assert raw(decode(q))==b;W,F=rebuild(z,wood,faces);assert H(W)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a'and H(F)=='728f35998b4f080254177b238d82eeab8602c3e5f03340b46c59b0d378912600';q.update(actual_new_wood_sha256=H(W),actual_new_faces_sha256=H(F));out.write_bytes(raw(q));print(H(out.read_bytes()),len(out.read_bytes()))
 else:
  q=json.loads(inp.read_bytes());z=decode(q);b=raw(z);assert H(b)==q['actual_original_source_sha256'];W,F=rebuild(z,wood,faces);assert H(W)==q['actual_new_wood_sha256']and H(F)==q['actual_new_faces_sha256'];out.mkdir(exist_ok=False);(out/'maple-v275-source.json').write_bytes(b);(out/'maple-v275-wood.f64').write_bytes(W);(out/'maple-v275-wood-faces.json').write_bytes(F);print(H(b),H(W),H(F))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('pack','replay'));[p.add_argument(x,type=Path)for x in ('inp','wood','faces','out')];a=p.parse_args();main(a.mode,a.inp,a.wood,a.faces,a.out)
