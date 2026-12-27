"""Additive V173 sparse root crown keys; preserve all old literal V141 keys."""
import hashlib,json
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def read(source):
    p=json.loads((source/'source-proof.json').read_bytes());ix=(source/'actual_sparse_original_indices.json').read_bytes();raw=(source/'early-basal-crown-sparse-targets.f32').read_bytes()
    assert p['actual_candidate_ready'] and H(ix)==p['actual_sparse_original_source_indices_sha256'] and H(raw)==p['actual_new_sparse_target_sha256']
    ids=np.array(json.loads(ix));keys=np.frombuffer(raw,'<f4').reshape(len(p['actual_key_age_rows']),len(ids),3);return p,ids,keys
def data(k):
    a=np.empty(len(k.data)*3,'f4');k.data.foreach_get('co',a);return a.reshape(-1,3)
def install(ob,clock,source):
    p,ids,targets=read(source);kb=ob.data.shape_keys.key_blocks;old=[H(data(k).tobytes())for k in kb];assert len(old)==325
    basis=data(kb[0]);ages=[r['age']for r in p['actual_key_age_rows']];assert np.array_equal(targets[-1],basis[ids]);assert ages[-1]==4.7
    for i,a in enumerate(ages[:-1]):
        k=ob.shape_key_add(name=f'V173 sparse young cambium {a:.12g}',from_mix=False);x=basis.copy();x[ids]=targets[i];k.data.foreach_set('co',x.ravel())
        assert np.array_equal(data(k),x)
        fc=k.driver_add('value');d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["Years"]'
        u=f'({ages[i+1]:.17g}-a)/{ages[i+1]-a:.17g}';d.expression=f'max(0,min(1,{u}))'if not i else f'max(0,min(1,{u},(a-{ages[i-1]:.17g})/{a-ages[i-1]:.17g}))';assert d.is_simple_expression
    assert old==[H(data(k).tobytes())for k in list(kb)[:325]]
    ob['actual_v173_sparse_source_proof_sha256']=H((source/'source-proof.json').read_bytes())
def stock(ob,source):
    p,ids,targets=read(source);kb=ob.data.shape_keys.key_blocks;basis=data(kb[0]);assert len(kb)==325+len(targets)-1
    out=[]
    for k,target,r in zip(list(kb)[325:],targets[:-1],p['actual_key_age_rows'][:-1]):
        x=basis.copy();x[ids]=target;a=data(k);assert H(a[ids].tobytes())==r['actual_sparse_key_sha256'] and np.array_equal(a,x);out.append(H(a.tobytes()))
    assert ob['actual_v173_sparse_source_proof_sha256']==H((source/'source-proof.json').read_bytes())
    return dict(actual_native_v173_sparse_key_hashes=out,actual_v173_source_noneligible_coordinates_exact=True,actual_v173_original_325_keys_separately_exact=True)
