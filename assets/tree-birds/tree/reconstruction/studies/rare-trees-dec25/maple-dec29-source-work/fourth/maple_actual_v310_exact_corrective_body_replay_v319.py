"""Reconstruct exact 81 physically corrected source leaf bodies independently.
No new solve, no native, original V271 and V200 actual root ring mapping intact."""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import around
def H(b):return hashlib.sha256(b).hexdigest()
def unit(v):return v/np.linalg.norm(v)
def main(out):
 here=Path(__file__).parent;receipt=(here/'v310-proof/maple-v310-whole-crown-petiole-torsion-proof.json').read_bytes();assert H(receipt)=='5f0ff8ebd72ecb50bf59ebd3b52d1c5c73dd0befe0a1af698d106e610c88a739';Q=json.loads(receipt);b=(here/'v2931-proof/maple-v2931-leaf.f64').read_bytes();assert H(b)=='194f6e31a918b1aa9a6939b58602802d3dbab20fb43d59b74fdfdbb4edd7540a';W=np.frombuffer(b,'<f8').reshape(-1,3).copy();rec=json.loads((here/'v271-proof/maple-v271-leaf-actor-records.json').read_bytes());b=(here/'v269-proof/maple-v269-wood.f64').read_bytes();assert H(b)=='c0e64afdeaea76d0c7edbd146cce3714373eaaad3fdcf266096d33fc8bc10c65';V=np.frombuffer(b,'<f8').reshape(-1,3);d=(root/'maple-v7-replay/source-geometry-plan.json').read_bytes();assert H(d)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';AX=json.loads(d)['axis_records'];p0=json.loads((here/'v260-proof/maple-coherent-mature-payload-v260-proof.json').read_bytes());b=(here/'v260-proof/wood-owner.i32').read_bytes();assert H(b)==p0['source_files']['wood-owner.i32']['sha256'];owner=np.frombuffer(b,'<i4');renewal=(here/'v200-proof/maple-actual-terminal-renewal-v200-source.json').read_bytes();assert H(renewal)=='7f5cec3508f6de63779852621b783a698dfc95fb4b63cf7963292c0eb5baa3ec';RN={q['host']:np.asarray(q['actual_new_global_vertex_ids']).reshape(-1,8).tolist()for q in json.loads(renewal)['actual_new_terminal_source']}
 def physical_bend(src,u,lat,yaw,pitch,roll):
  A=src.copy();P=A[:24].reshape(4,6,3);C=P.mean(1);seg=np.diff(C,axis=0);c=C[0].copy();N=P.copy();rotations=[]
  for j in range(1,4):
   t=j/3;mid=(j-.5)/3;a=t*t*(3-2*t);b=mid*mid*(3-2*mid);R=around(lat,math.radians(pitch*a))@around(u,math.radians(yaw*a));T=around(lat,math.radians(pitch*b))@around(u,math.radians(yaw*b));R=around(unit(R@seg[j-1]),math.radians(roll*a))@R;c=c+T@seg[j-1];N[j]=c+(P[j]-C[j])@R.T;rotations.append(R)
  A[:24]=N.reshape(24,3);A[24:]=c+(src[24:]-C[-1])@rotations[-1].T;assert np.array_equal(A[:6],src[:6]);arc=float(np.max(np.abs(np.linalg.norm(np.diff(N.mean(1),axis=0),axis=1)-np.linalg.norm(seg,axis=1))));assert arc<1e-12;err=float(np.max(np.abs(np.linalg.norm(A[24:]-c,axis=1)-np.linalg.norm(src[24:]-C[-1],axis=1))));assert err<1e-12;return A,arc,err
 def ringframe(host,seat):
  if host<315:
   rings=AX[host]['mesh_rings'];rings=rings if any(seat in r for r in rings) else RN[host];assert any(seat in r for r in rings);R=[V[r]for r in rings]
  else:
   idx=np.flatnonzero(owner==host);assert len(idx)%8==0;rings=idx.reshape(-1,8).tolist();R=V[idx].reshape(-1,8,3)
  j=next(i for i,r in enumerate(rings)if seat in r);C=np.asarray([np.asarray(r).mean(0)for r in R]);u=unit(C[min(len(C)-1,j+1)]-C[max(0,j-1)]);rad=unit(V[seat]-C[j]);lat=unit(np.cross(u,rad));return u,lat,rad
 for z in Q['actual_accepted_rows']:
  id=z['id'];r=rec[id];j,n=r['first_vertex'],r['vertices'];src=W[j:j+n].copy();assert H(src.astype('<f8').tobytes())==z['actual_previous_source_sha256'];u,lat,rad=ringframe(r['actual_host_axis'],r['actual_host_vertex']);v,e0,e1=physical_bend(src,u,lat,z['actual_yaw_deg'],z['actual_pitch_deg'],z['actual_roll_deg']);assert H(v.astype('<f8').tobytes())==z['actual_corrected_source_sha256'] and H(v.astype('<f4').tobytes())==z['actual_corrected_source_f32_sha256'];W[j:j+n]=v
 b=W.astype('<f8').tobytes();assert H(b)==Q['actual_full_current_new_leaf_sha256']=='64f50519564538f3b7364b2da6c534022cdb4e8ba053aa709db6dacf919a7496';out.mkdir(exist_ok=False);(out/'maple-v319-reconstructed-corrected-leaf.f64').write_bytes(b);q=dict(actual_exact_source_reconstructed_sha256=H(b),actual_bytes=len(b),actual_correction_count=len(Q['actual_accepted_rows']),actual_prior_geometry_exact=True);(out/'maple-v319-exact-correction-replay-proof.json').write_text(json.dumps(q,sort_keys=True)+'\n');print(q)
if __name__=='__main__':main(Path(sys.argv[1]))
