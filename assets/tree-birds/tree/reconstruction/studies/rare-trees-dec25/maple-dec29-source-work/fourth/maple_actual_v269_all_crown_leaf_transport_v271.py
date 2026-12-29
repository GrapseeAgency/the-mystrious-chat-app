"""V269 exact physically corrected wood, original 4446 current leaf bodies
unscaled; only family11 leaves move relative to prior V2644. Exact real seat
and rigid polar rotation plus actual late 3132 ring rotations. All other
family actors exact V2644, full physical leaf contacts/native remain separate."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(payload,old,arch,woodproof,branch,old1,old2,old3,out):
 a=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(a)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(a)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=old.read_bytes();assert H(b)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';V=np.frombuffer(b,'<f8').reshape(-1,3);b=(arch/'maple-v2644-wood.f64').read_bytes();assert H(b)=='d98b9a09d9045cb4f144adad3f48b9f29359a479a800295bd7da1266f23613a1';W0=np.frombuffer(b,'<f8').reshape(-1,3);b=(woodproof/'maple-v269-wood.f64').read_bytes();assert H(b)=='c0e64afdeaea76d0c7edbd146cce3714373eaaad3fdcf266096d33fc8bc10c65';W=np.frombuffer(b,'<f8').reshape(-1,3)
 q=(woodproof/'maple-v269-actual-renewal-tip-steering-proof.json').read_bytes();Q=json.loads(q);assert Q['actual_new_wood_sha256']==H(b) and Q['actual_no_new_wood_contact_candidate'];Rring=np.asarray(Q['actual_steered_ring_rotations'],'f8');assert Rring.shape==(13,3,3)
 a=(arch/'maple-v2644-architecture-source-parameters.json').read_bytes();assert H(a)=='70632494578fd2b0a499de6d900bff84997c35828575592191ccfd08459819f6';P0=json.loads(a);origin,u,side,length,c,width=P0['actual_fields']['11'];origin,u,side=map(np.asarray,(origin,u,side));spread,drop,sway,lift=Q['actual_best_original_family11_coefficients'];coef=(spread*u+np.array([0.,0.,lift-drop])+sway*side)/(length-width/2)
 B=branch.read_bytes();assert H(B)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644';r=next(z for z in json.loads(B)['actual_fine_branchlets']if z['id']==3132);mapring={int(z):i//8 for i,z in enumerate(r['actual_global_vertex_ids'][4:])}
 b=(arch/'maple-v2644-leaf.f64').read_bytes();assert H(b)=='2bf756d3f8071083b06123f2b08ab65cc96f25612f0eb661cc0135daab143cbd';L=np.frombuffer(b,'<f8').reshape(-1,3).copy();b=(arch/'maple-v2644-leaf-actor-records.json').read_bytes();assert H(b)=='eb18ab26b14744c2410905b3130067bc915fedcfd3e13bdfd5ba031bc2612a8d';records=json.loads(b);oldrec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3);old_exact={}
 for path,h in ((old1,'22def8096dde7e0d8c654b72cffbf63edf25a2904f51b94612c68276394606ff'),(old2,'661efa932960de75e0c7cb503a5f1be0c694507ca8280a505c88a7eb07751281'),(old3,'2113061a3beb65669829b5ab5bd15cdbdca709c38992336817669610140ea47a')):
  a=path.read_bytes();assert H(a)==h
  for z in map(json.loads,a.splitlines()):old_exact[z['id']]=z
 changed=[];rooterr=0.;rigiderr=0.;fineroots=[]
 for prior,r in zip(oldrec,records):
  assert prior['id']==r['id'];i,n=r['first_vertex'],r['vertices'];j=r['actual_host_vertex'];host=r['actual_host_axis']
  if r['actual_arch_family'][0]!=11:
   assert np.array_equal(W[j],W0[j]);continue
  A=LP[i:i+n].astype('f8');seat=V[j];dest=W[j]
  if r['id']in old_exact:
   z=old_exact[r['id']];A=np.asarray(z['vertices'],'f8');assert H(A.astype('<f4').tobytes())==z['actual_source_world_f32_sha256'] and np.array_equal(A.astype('<f4'),LP[i:i+n]) and np.array_equal(seat,np.asarray(z['actual_source_root']))
  t=np.clip(((seat-origin)@u)/width,0.,1.);dh=1. if host!=11 or (seat-origin)@u>width else 3*t*t-2*t*t*t;J=np.eye(3)+dh*coef[:,None]*u[None,:];U,s,Z=np.linalg.svd(J);R=U@Z
  if host==3132:R=Rring[mapring[j]]@R;fineroots.append(r['id'])
  assert np.linalg.det(R)>.999999;B=dest+(A-seat)@R.T;rigiderr=max(rigiderr,float(np.max(np.abs(np.linalg.norm(B-dest,axis=1)-np.linalg.norm(A-seat,axis=1)))));rooterr=max(rooterr,float(np.linalg.norm(B[:6].mean(0)-dest)));L[i:i+n]=B;r['prior_V2644_source_vertex_sha256']=r['source_vertex_sha256'];r['source_vertex_sha256']=H(B.astype('<f4').tobytes());r['actual_arch_rigid_rotation']=R.tolist();r['actual_transported_root']=dest.tolist();changed.append(dict(id=r['id'],actual_fine_late_ring=mapring[j]if host==3132 else None,actual_source_world_f32_sha256=r['source_vertex_sha256']))
 assert len(records)==4446 and rigiderr<1e-12 and rooterr<1e-6;out.mkdir(exist_ok=False);b=L.astype('<f8').tobytes();a=raw(records);(out/'maple-v271-leaf.f64').write_bytes(b);(out/'maple-v271-leaf-actor-records.json').write_bytes(a);z=raw(changed);(out/'maple-v271-changed-leaf-source-hashes.json').write_bytes(z)
 q=dict(scope='Actual mature V269 physical wood and V2644 original all other families exact; all original4446 unscaled leaf shapes, actual family11 rigid transport on exact source seats incl literal 3132 ring rotations. Physical whole current new leaf contact/native still held.',actual_prior_V269_wood_sha256=H(W.astype('<f8').tobytes()),actual_prior_V2644_leaf_sha256='2bf756d3f8071083b06123f2b08ab65cc96f25612f0eb661cc0135daab143cbd',actual_new_leaf_f64_sha256=H(b),actual_new_leaf_records_sha256=H(a),actual_changed_leaf_source_hashes_sha256=H(z),actual_all_leaf_actors=len(records),actual_changed_family11_leaf_actors=len(changed),actual_all_other_actors_preserved=len(records)-len(changed),actual_steered_3132_leaf_actor_ids=fineroots,actual_max_rigid_distance_error_m=rigiderr,actual_max_root_mean_error_m=rooterr,prior_global_hold_preserved=True);(out/'maple-v271-actual-leaf-transport-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','old','arch','woodproof','branch','old1','old2','old3','out')];a=p.parse_args();main(a.payload,a.old,a.arch,a.woodproof,a.branch,a.old1,a.old2,a.old3,a.out)
