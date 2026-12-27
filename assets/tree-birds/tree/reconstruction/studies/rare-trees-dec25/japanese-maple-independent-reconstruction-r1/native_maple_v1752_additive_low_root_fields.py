"""Actual new sparse low-root correction on exact V174 old 560 keys.
Old raw source geometry outside literal eligible vertices is unchanged."""
import json,hashlib
import numpy as np
from native_maple_v173_sparse_young_cambium_fields import read,data
def H(b):return hashlib.sha256(b).hexdigest()
def install(ob,clock,source):
 p,ids,targets=read(source);assert p['actual_parent_v174_native_sha256']=='cd3a56e50acc7ab2526b0f21afb18f0a6bc2caa529dfe47d0d6f68a62da09d7e';kb=ob.data.shape_keys.key_blocks;old=[H(data(k).tobytes())for k in kb];assert len(old)==560;basis=data(kb[0]);ages=[r['age']for r in p['actual_key_age_rows']];assert ages[-1]==2.6 and np.array_equal(targets[-1],basis[ids])
 for i,a in enumerate(ages[:-1]):
  k=ob.shape_key_add(name=f'V1752 exact small buried root crown {a:.12g}',from_mix=False);x=basis.copy();x[ids]=targets[i];k.data.foreach_set('co',x.ravel());assert np.array_equal(data(k),x);fc=k.driver_add('value');d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["Years"]';u=f'({ages[i+1]:.17g}-a)/{ages[i+1]-a:.17g}';d.expression=f'max(0,min(1,{u}))'if not i else f'max(0,min(1,{u},(a-{ages[i-1]:.17g})/{a-ages[i-1]:.17g}))';assert d.is_simple_expression
 assert old==[H(data(k).tobytes())for k in list(kb)[:560]];ob['actual_v1752_sparse_root_source_proof_sha256']=H((source/'source-proof.json').read_bytes())
 return old
def stock(ob,source,old_hashes):
 p,ids,targets=read(source);K=ob.data.shape_keys.key_blocks;basis=data(K[0]);assert len(old_hashes)==560 and [H(data(k).tobytes())for k in list(K)[:560]]==old_hashes and len(K)==560+len(targets)-1;out=[]
 for k,target,q in zip(list(K)[560:],targets[:-1],p['actual_key_age_rows'][:-1]):
  x=basis.copy();x[ids]=target;a=data(k);assert H(a[ids].tobytes())==q['actual_sparse_key_sha256'] and np.array_equal(a,x);out.append(H(a.tobytes()))
 assert ob['actual_v1752_sparse_root_source_proof_sha256']==H((source/'source-proof.json').read_bytes());assert all(f.driver.is_simple_expression and f.driver.is_valid for f in ob.data.shape_keys.animation_data.drivers)
 return dict(actual_v1752_all_old560_literal_native_keys_exact=True,actual_v1752_new_sparse_root_key_hashes=out,actual_v1752_noneligible_old_raw_source_vertices_exact=True)
