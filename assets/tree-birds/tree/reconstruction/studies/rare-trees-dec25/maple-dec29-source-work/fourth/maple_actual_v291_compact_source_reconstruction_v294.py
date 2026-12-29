"""Exact compact V291 complete new shoot leaf source replay at a complete-pair snapshot. All
vertices, face topology, donor masks and fields reconstruct from actual source
wood + genuine donor + independent per-leaf posture; no synthetic merge."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import around
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.linalg.norm(v)
def frame(d,n):
 d=unit(d);n=unit(n-d*(n@d));return np.stack((d,unit(np.cross(n,d)),n),1)
def source(wood,b210,b247,b275,bank,juvenile):
 b=wood.read_bytes();assert H(b)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a';V=np.frombuffer(b,'<f8').reshape(-1,3);branches={}
 for p,h in ((b210,'d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b'),(b247,'fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644'),(b275,'f7a91392aa7adbbe8f91b90d6b72bdf7cc00b2aa4c7e0221ea97597e7837b754')):
  b=p.read_bytes();assert H(b)==h;branches.update({q['id']:q for q in json.loads(b)['actual_fine_branchlets']})
 b=bank.read_bytes();assert H(b)=='be72dfeb4ae43d3adf802b4a00b0349386ec460742ddfaae4fcbc075ecd5427e';B={q['id']:q for q in json.loads(b)};b=juvenile.read_bytes();assert H(b)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9';J={q['id']:q for q in json.loads(b)};return V,branches,B,J
def reconstruct(q,V,branches,B,J):
 q=dict(q);branch=branches[q['actual_host_branchlet']];donor=B[q['actual_original_juvenile_donor_id']];node=next(t for t in branch['actual_new_leaf_nodes']if t['row']==q['actual_source_node_row']and t['side']==q['actual_opposed_side']);R=V[branch['actual_global_vertex_ids'][4:]].reshape(-1,8,3);C=R.mean(1);row=node['row'];seat=branch['actual_global_vertex_ids'][node['local_vertex']];rootp=V[seat];assert seat==q['actual_host_vertex'] and np.array_equal(rootp,np.asarray(q['actual_source_root']));rad=unit(rootp-C[row]);u=unit(C[row+1]-C[row-1]);host_radius=np.linalg.norm(R[row]-C[row],axis=1).mean();A=np.asarray(donor['actual_vertices'],'f8').copy();rings=A[:24].reshape(4,6,3);centers=rings.mean(1);radius=np.linalg.norm(rings[0]-centers[0],axis=1).mean();factor=min(1.,host_radius*.55/radius);assert factor==q['actual_petiole_radius_factor'];A[:24]=(centers[:,None]+(rings-centers[:,None])*factor).reshape(-1,3);oldframe=frame(np.asarray(donor['actual_source_direction']),np.asarray(donor['actual_source_blade_normal']));yaw=q['actual_source_local_yaw_deg'];pitch=q['actual_source_local_pitch'];roll=q['actual_source_roll_deg'];direction=unit(around(u,math.radians(yaw))@rad+u*pitch+np.array([0.,0.,.10]));n=unit(np.array([0.,0.,1.])-direction*direction[2]);Q=around(direction,math.radians(roll))@frame(direction,n)@oldframe.T;W=rootp+A@Q.T;assert H(W.astype('<f4').tobytes())==q['actual_source_world_f32_sha256'] and J[donor['id']]['day_offset']==q['source_day_offset'];q.update(vertices=W.tolist(),faces=donor['actual_faces'],actual_roles=donor['actual_roles'],actual_vein_mask=donor['actual_vein_mask']);return q
def main(mode,inp,wood,b210,b247,b275,bank,juvenile,out):
 S=source(wood,b210,b247,b275,bank,juvenile)
 if mode=='pack':
  # Read live source once, retain complete two-member pair only.
  lines=inp.read_bytes().splitlines();r=[]
  for line in lines:
   try:r.append(json.loads(line))
   except json.JSONDecodeError:break
  if len(r)%2:r=r[:-1]
  assert len(r)>0 and len(r)%2==0 and all(x['id']==4680+i for i,x in enumerate(r))
  q=[{k:v for k,v in a.items()if k not in ('vertices','faces','actual_roles','actual_vein_mask')}for a in r];full=b''.join(raw(a)for a in r);rr=b''.join(raw(reconstruct(a,*S))for a in q);assert rr==full
  z=dict(actual_full_source_sha256=H(full),actual_full_source_bytes=len(full),actual_complete_pair_count=len(r)//2,actual_source_records=q);out.write_bytes(raw(z));print(H(out.read_bytes()),len(r),H(full),len(full))
 else:
  z=json.loads(inp.read_bytes());full=b''.join(raw(reconstruct(a,*S))for a in z['actual_source_records']);assert H(full)==z['actual_full_source_sha256']and len(full)==z['actual_full_source_bytes'];out.write_bytes(full);print(H(full),len(full))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('pack','replay'));[p.add_argument(x,type=Path)for x in ('inp','wood','b210','b247','b275','bank','juvenile','out')];a=p.parse_args();main(a.mode,a.inp,a.wood,a.b210,a.b247,a.b275,a.bank,a.juvenile,a.out)
