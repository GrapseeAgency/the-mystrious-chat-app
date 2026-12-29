"""Append exact V234 physical 388 leaf actors to exact V240 current woodland.
All previous geometry/records/pigment byte custody preserved as prefix.
No new artist/native lifecycle claim; full current exposure remains pending."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,fine,new,out):
 p=(prior/'maple-coherent-mature-payload-v240-proof.json').read_bytes();assert H(p)=='bdb3b3ecb546c396a110cf2c0c4a3d41479c4aeb6109604f2a013c099f711f11';P=json.loads(p)
 def get(k):b=(prior/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return b
 def ar(k,t):return np.frombuffer(get(k),t)
 B0=(fine/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(B0)=='d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b';B={r['id']:r for r in json.loads(B0)['actual_fine_branchlets']};W=np.fromfile(fine/'maple-v210-wood.f64','<f8').reshape(-1,3);assert np.array_equal(W.astype('<f4'),ar('wood-vertices.f32','<f4').reshape(-1,3))
 d=(new/'maple-actual-gap-directed-renewal-foliage-v234-source.json').read_bytes();assert H(d)=='7e9bdc2d9ad1d987fa28d26c093869b7bee8c79bdb53570fa656a6ff3304e153';R=json.loads((new/'maple-actual-gap-directed-renewal-foliage-v234-proof.json').read_bytes());assert R['actual_source_sha256']==H(d) and R['actual_previous_V219_unchanged'] and R['actual_held_pairs']==713
 rows=json.loads(get('leaf-actor-records.json'));assert len(rows)==3880;newrows=json.loads(d);assert len(newrows)==388 and all(newrows[i]['actual_host_branchlet']==newrows[i+1]['actual_host_branchlet'] and newrows[i]['actual_source_node_row']==newrows[i+1]['actual_source_node_row'] and (newrows[i+1]['actual_opposed_side']-newrows[i]['actual_opposed_side'])%8==4 for i in range(0,388,2))
 types={'leaf-vertices.f32':'<f4','leaf-loops.i32':'<i4','leaf-polygon-start.i32':'<i4','leaf-polygon-total.i32':'<i4','leaf-role.u8':'u1','leaf-actor.i32':'<i4','leaf-face-actor.i32':'<i4','leaf-inherited-model-pigment.f32':'<f4','leaf-real-vein-mask.f32':'<f4'};data={k:[ar(k,t)]for k,t in types.items()};pig=data['leaf-inherited-model-pigment.f32'][0].reshape(-1,4);off=len(data['leaf-vertices.f32'][0])//3;loff=len(data['leaf-loops.i32'][0]);groundmax=max(ar('grass-vertices.f32','<f4').reshape(-1,3)[:,2].max(),ar('litter-vertices.f32','<f4').reshape(-1,3)[:,2].max());sep=999
 for r in newrows:
  i=r['id'];assert i==len(rows);v=np.asarray(r['vertices'],'<f4');f=r['faces'];n,m=len(v),len(f);assert H(v.tobytes())==r['actual_source_world_f32_sha256'] and np.array_equal(W[r['actual_host_vertex']],np.asarray(r['actual_source_root']));sep=min(sep,float(v[:,2].min()-groundmax));t=np.asarray([len(z)for z in f],'<i4');s=(np.r_[0,np.cumsum(t[:-1],dtype='i4')]+loff).astype('<i4');l=np.asarray([j+off for z in f for j in z],'<i4');parent=B[r['actual_host_branchlet']]['host'];donor=min((x for x in rows[:1920] if x['actual_host_axis']==parent),key=lambda x:abs(x['source_day_offset']-r['source_day_offset']));field=pig[donor['first_vertex']:donor['first_vertex']+donor['vertices']].mean(0);vals=[v.ravel(),l,s,t,1-np.asarray(r['actual_roles'],'u1'),np.full(n,i,'<i4'),np.full(m,i,'<i4'),np.repeat(field[None,:],n,axis=0).astype('<f4').ravel(),np.asarray(r['actual_vein_mask'],'<f4')];assert len(vals)==len(types)
  for k,a in zip(types,vals):data[k].append(a)
  rows.append(dict(id=i,actual_host_vertex=r['actual_host_vertex'],actual_host_axis=r['actual_host_branchlet'],actual_original_juvenile_donor_id=r['actual_original_juvenile_donor_id'],actual_original_donor_id=donor['id'],source_birth_age=r['actual_source_birth_age'],source_day_offset=r['source_day_offset'],first_vertex=off,vertices=n,faces=m,source_vertex_sha256=r['actual_source_world_f32_sha256'],material_exposure='actual parent host old source inherited modeled field; independent new whole crown exposure pending'));off+=n;loff+=len(l)
 assert len(rows)==4268 and sep>.25
 out.mkdir(exist_ok=False);files={}
 for k in P['source_files']:
  b=get(k)
  if k in data:
   z=np.concatenate(data[k]).tobytes();assert z.startswith(b)
  elif k=='leaf-actor-records.json':z=raw(rows);assert json.loads(b)==rows[:3880]
  else:z=b
  (out/k).write_bytes(z);assert H((out/k).read_bytes())==H(z);files[k]=dict(bytes=len(z),sha256=H(z))
 q=dict(P);q.update(scope='Exact V240 mature woodland geometry and existing 3880 modeled leaves plus V234 new 388 local physical small leaf actors on actual source fine nodes. Prior material only unchanged and inherited for new; new whole-crown exposure pending. Full optical/global lifecycle hold retained.',actual_prior_V240_payload_sha256=H(p),actual_prior_V234_source_sha256=H(d),actual_total_leaves=len(rows),actual_new_leaves=854,actual_new_V234_source_actors=388,actual_old_V240_geometry_and_records_exact=True,actual_leaf_vertices=off,actual_leaf_faces=len(np.concatenate(data['leaf-polygon-total.i32'])),actual_current_source_full_crown_exposure_pending=True,actual_new_woodland_grass_litter_separation_m=sep,source_files=files);q.pop('actual_source_full_crown_exposure_actor_count',None);(out/'maple-coherent-mature-payload-v245-proof.json').write_bytes(raw(q));print({k:q[k]for k in ('actual_total_leaves','actual_new_V234_source_actors','actual_old_V240_geometry_and_records_exact','actual_new_woodland_grass_litter_separation_m')})
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','fine','new','out')];a=p.parse_args();main(a.prior,a.fine,a.new,a.out)
