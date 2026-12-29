"""Exact compact parametric reconstruction of gap-ranked V2511 complete-pair
source. Original actual V247 node coordinates and V2501 unscaled juvenile
donors; actual calibrated petiole radius, physical yaw/pitch/roll, original
donor clocks. Reconstruct exact original JSONL / float32 and float64 bytes,
not a new/contact bypass or native/art claim. Python/NumPy deterministic
source parity is independently checked on every actor."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def donor_frame(direction,normal):
 u=unit(direction);n=unit(normal-u*(normal@u));return np.stack((u,unit(np.cross(n,u)),n),1)
def load(fine,bank,juvenile):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import around
 b=fine.read_bytes();assert H(b)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644';B={r['id']:r for r in json.loads(b)['actual_fine_branchlets']};d=bank.read_bytes();assert H(d)=='be72dfeb4ae43d3adf802b4a00b0349386ec460742ddfaae4fcbc075ecd5427e';D={r['id']:r for r in json.loads(d)};j=juvenile.read_bytes();assert H(j)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9';J={r['id']:r for r in json.loads(j)};assert len(B)==50 and len(D)==42 and len(J)==728;return B,D,J,around

def reconstruct(c,B,D,J,around):
 r=B[c['h']];q=D[c['d']];x=next(x for x in r['actual_new_leaf_nodes']if x['row']==c['n'] and x['side']==c['s']);seat=r['actual_global_vertex_ids'][x['local_vertex']];p0=np.asarray(x['source_root']);v=np.asarray(r['actual_vertices'],'f8')[4:].reshape(-1,8,3);C=v.mean(1);u=unit(C[x['row']+1]-C[x['row']-1]);rad=np.asarray(x['source_radial']);old=np.asarray(q['actual_vertices'],'f8').copy();ff=[tuple(f)for f in q['actual_faces']];rings=old[:24].reshape(4,6,3);centers=rings.mean(1);host_radius=float(np.linalg.norm(v[x['row']]-C[x['row']],axis=1).mean());radius=np.linalg.norm(rings[0]-centers[0],axis=1).mean();factor=min(1.,host_radius*.55/radius);assert factor==c['f'] and seat==c['v'];old[:24]=(centers[:,None,:]+(rings-centers[:,None,:])*factor).reshape(-1,3)
 yaw,pitch,roll=c['y'],c['p'],c['r'];direction=unit(around(u,math.radians(yaw))@rad+u*pitch+np.array([0,0,.10]));normal=unit(np.array([0.,0.,1.])-direction*direction[2]);Q=donor_frame(direction,normal)@donor_frame(np.asarray(q['actual_source_direction']),np.asarray(q['actual_source_blade_normal'])).T;W=p0+old@Q.T;W=p0+(W-p0)@around(direction,math.radians(roll)).T;assert H(W.astype('<f4').tobytes())==c['w32'] and H(W.astype('<f8').tobytes())==c['w64']
 row=dict(id=c['i'],actual_host_branchlet=r['id'],actual_host_vertex=seat,actual_source_root=p0.tolist(),actual_source_node_row=x['row'],actual_opposed_side=x['side'],actual_original_juvenile_donor_id=q['id'],actual_source_birth_age=float(r['actual_birth_age']+x['row']/12*.22+.03),source_day_offset=J[q['id']]['day_offset'],actual_original_blade_length_m=q['actual_original_blade_length_m'],actual_original_lamina_geometry_unscaled=True,actual_petiole_radius_factor=float(factor),actual_source_local_yaw_deg=yaw,actual_source_local_pitch=pitch,actual_source_roll_deg=roll,vertices=W.tolist(),faces=ff,actual_roles=q['actual_roles'],actual_vein_mask=q['actual_vein_mask'],actual_source_world_f32_sha256=c['w32']);assert H(raw(row))==c['line'];return raw(row)

def main(mode,fine,bank,juvenile,input,out,proof):
 B,D,J,around=load(fine,bank,juvenile)
 if mode=='compact':
  d=input.read_bytes();assert H(d)=='2113061a3beb65669829b5ab5bd15cdbdca709c38992336817669610140ea47a';lines=d.splitlines(keepends=True);assert len(lines)==178;compact=[];rebuilt=[]
  for l in lines:
   r=json.loads(l);W=np.asarray(r['vertices'],'f8');c=dict(i=r['id'],h=r['actual_host_branchlet'],v=r['actual_host_vertex'],n=r['actual_source_node_row'],s=r['actual_opposed_side'],d=r['actual_original_juvenile_donor_id'],f=r['actual_petiole_radius_factor'],y=r['actual_source_local_yaw_deg'],p=r['actual_source_local_pitch'],r=r['actual_source_roll_deg'],w32=r['actual_source_world_f32_sha256'],w64=H(W.astype('<f8').tobytes()),line=H(l));assert H(W.astype('<f4').tobytes())==c['w32'];rebuilt.append(reconstruct(c,B,D,J,around));compact.append(c)
  b=b''.join(rebuilt);assert H(raw([json.loads(l) for l in rebuilt]))=='6ec6693dba2478ed28226fbb215aa7d1457d7aa83a7d6d4834627222d4e53d04';assert b==d and all(r==l for r,l in zip(rebuilt,lines));z=raw(dict(source='V2511 actual bounded final complete opposite pair checkpoint',actual_original_full_source_sha256=H(d),actual_original_full_source_bytes=len(d),actual_original_actors=178,actual_fine_source_sha256=H(fine.read_bytes()),actual_donor_bank_sha256=H(bank.read_bytes()),actual_original_juvenile_sha256=H(juvenile.read_bytes()),actors=compact));out.write_bytes(z);q=dict(scope='Exact compact immutable actual V2511 capped complete-pair source representation. All178 original actual JSONL lines reconstructed byte-for-byte, including float64/f32 geometry, actor identity, source clocks, physical petiole, faces, veins and all source metadata. Prior physical unoccupied-site holds remain; no new native/artist/whole crown claim.',actual_original_source_sha256=H(d),actual_original_source_bytes=len(d),actual_compact_source_sha256=H(z),actual_compact_source_bytes=len(z),actual_reconstructed_full_source_sha256=H(b),actual_reconstructed_full_source_bytes=len(b),actual_exact_original_lines=178,actual_exact_original_float64_world_actors=178,actual_exact_original_float32_world_actors=178,actual_python_version=sys.version.split()[0],actual_numpy_version=np.__version__);proof.write_bytes(raw(q));print(json.dumps(q,indent=2))
 else:
  q=json.loads(input.read_bytes());rows=[reconstruct(c,B,D,J,around)for c in q['actors']];b=b''.join(rows);assert H(raw([json.loads(l) for l in rows]))=='6ec6693dba2478ed28226fbb215aa7d1457d7aa83a7d6d4834627222d4e53d04';assert len(rows)==q['actual_original_actors']==178 and H(b)==q['actual_original_full_source_sha256'] and len(b)==q['actual_original_full_source_bytes'];out.write_bytes(b);proof.write_bytes(raw(dict(actual_reconstructed_full_source_sha256=H(b),actual_reconstructed_full_source_bytes=len(b),actual_exact_original_lines=len(rows),actual_source_compact_sha256=H(input.read_bytes()))));print(H(b))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(x,type=Path)for x in ('fine','bank','juvenile','input','out','proof')];a=p.parse_args();main(a.mode,a.fine,a.bank,a.juvenile,a.input,a.out,a.proof)
