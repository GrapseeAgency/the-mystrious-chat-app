"""Coherent actual mature source: V254 exact habitat and 4268 leaf stock,
V247 additional real branchlets, V2551 qualified true collar interiors,
V2511 178 new true larger leaves. Current local changed-collar/new-leaf
separation checked; whole new exposure pending, no native/art claim."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,oldwood,branch,collar,leaf,orig,out):
 p=(prior/'maple-coherent-mature-payload-v254-proof.json').read_bytes();assert H(p)=='27cb89626c3e6f3bc7d4aba046770e470760af3d9c1d9c5be48f031ad8d4cc18';P=json.loads(p)
 def get(k):b=(prior/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return b
 def ar(k,t):return np.frombuffer(get(k),t)
 w=(branch/'maple-v247-wood.f64').read_bytes();f=(branch/'maple-v247-wood-faces.json').read_bytes();assert H(w)=='ca8269dde59691b8db099e386ba9b2938ce229f9cee91fb81357da92c6d3e03b' and H(f)=='1f1ddc5d95dac264175f81ca9d34a572d731d1aa99ad8d8e8f3f0207158c0a28';W0=np.frombuffer(w,'<f8').reshape(-1,3);F=json.loads(f);b=(branch/'maple-actual-interstitial-secondary-renewal-v247-source.json').read_bytes();assert H(b)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644';B={r['id']:r for r in json.loads(b)['actual_fine_branchlets']}
 cw=(collar/'maple-v2551-wood.f64').read_bytes();assert H(cw)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';W=np.frombuffer(cw,'<f8').reshape(-1,3);c=(collar/'maple-actual-soft-cambial-collar-v2551-source.json').read_bytes();assert H(c)=='a83bd592f15627a09fa3d73f9494034ecdd7c30345ac1e8917041ea05e7b6465';C=json.loads(c);change=set(k for r in C for k in r['actual_mutable_vertex_ids']);assert len(change)==168 and set(np.flatnonzero(np.any(W!=W0,axis=1)))==change
 V0=np.fromfile(oldwood/'maple-v210-wood.f64','<f8').reshape(-1,3);n0=len(V0);assert np.array_equal(V0,W0[:n0]) and np.array_equal(V0.astype('<f4'),ar('wood-vertices.f32','<f4').reshape(-1,3));owner=ar('wood-owner.i32','<i4').tolist();age=ar('wood-age.f32','<f4').tolist();radius=ar('wood-radius.f32','<f4').tolist()
 for r in C:
  assert len(r['actual_mutable_vertex_ids'])==24
  for k,v in zip(r['actual_mutable_vertex_ids'],np.asarray(r['actual_new_radii_m'])[1:-1].ravel()):radius[k]=float(v)
 for r in B.values():
  v=np.asarray(r['actual_vertices'],'f8')[4:].reshape(-1,8,3);ids=r['actual_global_vertex_ids'];assert ids[4:]==list(range(len(owner),len(owner)+len(v)*8)) and np.array_equal(W[ids],np.asarray(r['actual_vertices']));center=v.mean(1)
  for j in range(len(v)):
   q=np.linalg.norm(v[j]-center[j],axis=1);owner.extend([r['id']]*8);age.extend([max(.02,27.5-r['actual_birth_age']-j/len(v)*.24)]*8);radius.extend(q.tolist())
 assert len(owner)==len(age)==len(radius)==len(W)
 changedfaces=np.array([i for i,f in enumerate(F)if any(k in change for k in f)]);lo=np.asarray([W[F[i]].min(0)for i in changedfaces]);hi=np.asarray([W[F[i]].max(0)for i in changedfaces])
 # Source old and new leaf arrays per actor; larger source branches are real
 # physical secondary axes, their true original offspring supply old pigment.
 rows=json.loads(get('leaf-actor-records.json'));assert len(rows)==4268;d=(leaf/'maple-actual-gap-directed-renewal-foliage-v251-source.json').read_bytes();assert H(d)=='6ec6693dba2478ed28226fbb215aa7d1457d7aa83a7d6d4834627222d4e53d04';newrows=json.loads(d);assert len(newrows)==178
 b0=(orig/'source-geometry-plan.json').read_bytes();assert H(b0)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';AX=json.loads(b0)['axis_records'];types={'leaf-vertices.f32':'<f4','leaf-loops.i32':'<i4','leaf-polygon-start.i32':'<i4','leaf-polygon-total.i32':'<i4','leaf-role.u8':'u1','leaf-actor.i32':'<i4','leaf-face-actor.i32':'<i4','leaf-inherited-model-pigment.f32':'<f4','leaf-real-vein-mask.f32':'<f4'};data={k:[ar(k,t)]for k,t in types.items()};pig=data['leaf-inherited-model-pigment.f32'][0].reshape(-1,4);off=len(data['leaf-vertices.f32'][0])//3;loff=len(data['leaf-loops.i32'][0]);sep=999
 for r in newrows:
  i=r['id'];assert i==len(rows);v=np.asarray(r['vertices'],'<f4');v64=np.asarray(r['vertices'],'f8');f=r['faces'];n,m=len(v),len(f);assert H(v.tobytes())==r['actual_source_world_f32_sha256'] and np.array_equal(W[r['actual_host_vertex']],np.asarray(r['actual_source_root']))
  a,b=v64.min(0),v64.max(0);dist=np.linalg.norm(np.maximum(0,np.maximum(lo-b,a-hi)),axis=1);assert dist.min()>1e-10;sep=min(sep,float(dist.min()));t=np.asarray([len(z)for z in f],'<i4');s=(np.r_[0,np.cumsum(t[:-1],dtype='i4')]+loff).astype('<i4');l=np.asarray([j+off for z in f for j in z],'<i4');parent=B[r['actual_host_branchlet']]['host'];desc=set(AX[parent]['children']);donor=min((x for x in rows[:1920]if x['actual_host_axis']in desc),key=lambda x:abs(x['source_day_offset']-r['source_day_offset']));field=pig[donor['first_vertex']:donor['first_vertex']+donor['vertices']].mean(0);vals=[v.ravel(),l,s,t,1-np.asarray(r['actual_roles'],'u1'),np.full(n,i,'<i4'),np.full(m,i,'<i4'),np.repeat(field[None,:],n,axis=0).astype('<f4').ravel(),np.asarray(r['actual_vein_mask'],'<f4')]
  for k,a in zip(types,vals):data[k].append(a)
  rows.append(dict(id=i,actual_host_vertex=r['actual_host_vertex'],actual_host_axis=r['actual_host_branchlet'],actual_original_juvenile_donor_id=r['actual_original_juvenile_donor_id'],actual_original_donor_id=donor['id'],source_birth_age=r['actual_source_birth_age'],source_day_offset=r['source_day_offset'],first_vertex=off,vertices=n,faces=m,source_vertex_sha256=r['actual_source_world_f32_sha256'],material_exposure='actual parent host original offspring inherited modeled field; independent whole new crown exposure pending'));off+=n;loff+=len(l)
 assert len(rows)==4446
 T=np.asarray([len(f)for f in F],'<i4');S=np.r_[0,np.cumsum(T[:-1],dtype='i4')].astype('<i4');L=np.asarray([i for f in F for i in f],'<i4');replace={'wood-vertices.f32':W.astype('<f4').tobytes(),'wood-owner.i32':np.asarray(owner,'<i4').tobytes(),'wood-age.f32':np.asarray(age,'<f4').tobytes(),'wood-radius.f32':np.asarray(radius,'<f4').tobytes(),'wood-loops.i32':L.tobytes(),'wood-polygon-start.i32':S.tobytes(),'wood-polygon-total.i32':T.tobytes(),'leaf-actor-records.json':raw(rows)}
 for k,v in data.items():z=np.concatenate(v).tobytes();assert z.startswith(get(k));replace[k]=z
 assert json.loads(get('leaf-actor-records.json'))==rows[:4268];out.mkdir(exist_ok=False);files={}
 for k in P['source_files']:
  b=get(k);z=replace.get(k,b);(out/k).write_bytes(z);assert H((out/k).read_bytes())==H(z);files[k]=dict(bytes=len(z),sha256=H(z))
 q=dict(P);q.update(scope='Exact V254 current woodland source, 50 new physically welded interstitial branchlets, 7 qualified old primary collar interiors only, actual 178 new larger opposite leaves. All prior habitat and 4268 source leaf arrays exact, all new leaf bodies strictly separated from modified collar faces. Whole current exposure pending, no native/art claim.',actual_prior_V254_payload_sha256=H(p),actual_V247_source_sha256='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644',actual_V2551_wood_sha256=H(cw),actual_V2511_source_sha256=H(d),actual_total_leaves=len(rows),actual_new_leaves=1032,actual_new_V2511_source_actors=178,actual_total_fine_branchlet_count=430,actual_new_interstitial_branchlets=50,actual_collar_changed_vertices=168,actual_new_leaf_collar_min_AABB_separation_m=sep,actual_old_V254_leaf_geometry_exact=True,actual_old_V254_habitat_exact=True,actual_wood_vertices=len(W),actual_wood_faces=len(F),actual_leaf_vertices=off,actual_leaf_faces=len(np.concatenate(data['leaf-polygon-total.i32'])),actual_current_source_full_crown_exposure_pending=True,source_files=files);q.pop('actual_source_full_crown_exposure_actor_count',None);(out/'maple-coherent-mature-payload-v257-proof.json').write_bytes(raw(q));print({k:q[k]for k in ('actual_total_leaves','actual_total_fine_branchlet_count','actual_collar_changed_vertices','actual_new_leaf_collar_min_AABB_separation_m')})
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','oldwood','branch','collar','leaf','orig','out')];a=p.parse_args();main(a.prior,a.oldwood,a.branch,a.collar,a.leaf,a.orig,a.out)
