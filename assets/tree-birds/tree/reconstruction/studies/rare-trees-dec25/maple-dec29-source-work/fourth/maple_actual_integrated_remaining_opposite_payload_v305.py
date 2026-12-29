"""Actual mature V297/4800 exact old current source plus54 qualified
additional opposite actual renewal leaves. Preserve all old fields exactly
until new whole exposure updated, no wood/habitat change or artist claim."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,branch,b210,b247,leaf0,proof,orig,out):
 p=(prior/'maple-coherent-mature-payload-v297-proof.json').read_bytes();assert H(p)=='1dd787726e1cf014824581d082cf84cc2c8abd93f1fca91c8062aa81fa0fdb21';P=json.loads(p)
 def get(k):b=(prior/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return b
 def ar(k,t):return np.frombuffer(get(k),t)
 w=(branch/'maple-v275-wood.f64').read_bytes();assert H(w)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a';W=np.frombuffer(w,'<f8').reshape(-1,3);assert np.array_equal(W.astype('<f4'),ar('wood-vertices.f32','<f4').reshape(-1,3));B={}
 for path,h in ((b210,'d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b'),(b247,'fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644')):
  z=path.read_bytes();assert H(z)==h;B.update({r['id']:r for r in json.loads(z)['actual_fine_branchlets']})
 c=proof.read_bytes();cq=json.loads(c);a=leaf0.read_bytes();assert H(a)==cq['actual_source_sha256']=='ce309170553b51d81d9e245c2e766460941e8c5461584a142e9f5983ae73ecaf' and cq['actual_prior_payload_sha256']=='f66278b70b990482f51a8af8d36b5372a1cfb709c0b5a157816f1120f86e64dc' and cq['actual_new_actual_leaves']==54;new=[json.loads(x)for x in a.splitlines()]
 q=(orig/'source-geometry-plan.json').read_bytes();assert H(q)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';AX=json.loads(q)['axis_records'];rows=json.loads(get('leaf-actor-records.json'));assert len(rows)==4800;types={'leaf-vertices.f32':'<f4','leaf-loops.i32':'<i4','leaf-polygon-start.i32':'<i4','leaf-polygon-total.i32':'<i4','leaf-role.u8':'u1','leaf-actor.i32':'<i4','leaf-face-actor.i32':'<i4','leaf-inherited-model-pigment.f32':'<f4','leaf-real-vein-mask.f32':'<f4'};data={k:[ar(k,t)]for k,t in types.items()};pig=data['leaf-inherited-model-pigment.f32'][0].reshape(-1,4);off=len(data['leaf-vertices.f32'][0])//3;loff=len(data['leaf-loops.i32'][0]);prior_rows=rows[:1920]
 for r in new:
  i=r['id'];assert i==len(rows);v=np.asarray(r['vertices'],'<f4');f=r['faces'];n,m=len(v),len(f);assert H(v.tobytes())==r['actual_source_world_f32_sha256'] and np.array_equal(W[r['actual_host_vertex']],np.asarray(r['actual_source_root']));t=np.asarray([len(z)for z in f],'<i4');s=(np.r_[0,np.cumsum(t[:-1],dtype='i4')]+loff).astype('<i4');l=np.asarray([j+off for z in f for j in z],'<i4')
  parent=B[r['actual_host_branchlet']]['host'];desc=set(AX[parent]['children'])|{parent};pool=[x for x in prior_rows if x['actual_host_axis']in desc];assert pool;donor=min(pool,key=lambda x:abs(x['source_day_offset']-r['source_day_offset']));field=pig[donor['first_vertex']:donor['first_vertex']+donor['vertices']].mean(0);vals=[v.ravel(),l,s,t,1-np.asarray(r['actual_roles'],'u1'),np.full(n,i,'<i4'),np.full(m,i,'<i4'),np.repeat(field[None,:],n,axis=0).astype('<f4').ravel(),np.asarray(r['actual_vein_mask'],'<f4')]
  for k,a0 in zip(types,vals):data[k].append(a0)
  rows.append(dict(id=i,actual_host_vertex=r['actual_host_vertex'],actual_host_axis=r['actual_host_branchlet'],actual_original_juvenile_donor_id=r['actual_original_juvenile_donor_id'],actual_original_donor_id=donor['id'],source_birth_age=r['actual_source_birth_age'],source_day_offset=r['source_day_offset'],first_vertex=off,vertices=n,faces=m,source_vertex_sha256=r['actual_source_world_f32_sha256'],material_exposure='actual original same-parent/daughter inherited modeled field; independent actual new crown exposure pending'));off+=n;loff+=len(l)
 assert len(rows)==4854;replace={'leaf-actor-records.json':raw(rows)}
 for k,x in data.items():z=np.concatenate(x).tobytes();assert z.startswith(get(k));replace[k]=z
 assert json.loads(get('leaf-actor-records.json'))==rows[:4800];out.mkdir(exist_ok=False);files={}
 for k in P['source_files']:
  a0=get(k);z=replace.get(k,a0);(out/k).write_bytes(z);assert H((out/k).read_bytes())==H(z);files[k]=dict(bytes=len(z),sha256=H(z))
 q=dict(P);q.update(scope='Actual V297 same 459 fine shoots plus54 new original unused paired-node leaves, all prior 4800 bodies/wood/habitat exact. Incremental complete exposure pending; all former global prior holds retained.',actual_original_V297_payload_sha256=H(p),actual_V300_complete_source_proof_sha256=H(c),actual_new_V300_source_actors=54,actual_total_leaves=4854,actual_leaf_vertices=off,actual_leaf_faces=len(np.concatenate(data['leaf-polygon-total.i32'])),actual_old_V297_leaf_geometry_prefix_and_all_wood_habitat_exact=True,actual_current_source_full_crown_exposure_pending=True,source_files=files);q.pop('actual_source_full_crown_exposure_actor_count',None);(out/'maple-coherent-mature-payload-v305-proof.json').write_bytes(raw(q));print(H((out/'maple-coherent-mature-payload-v305-proof.json').read_bytes()),off,4854)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','branch','b210','b247','leaf0','proof','orig','out')];a=p.parse_args();main(a.prior,a.branch,a.b210,a.b247,a.leaf0,a.proof,a.orig,a.out)
