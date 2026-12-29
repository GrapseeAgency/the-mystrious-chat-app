"""V192 bind actual V191 canopy pigment factors by original actor ID to compact
V190 source rows. Source-only compile; optional fail-closed native field writer.
Do not run native if prior V190 exact compact mesh isn't present. Geometry,
attachment, date, existing material, and leaf-local fields are immutable.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
FIELDS=('V192 actual local canopy chlorophyll capacity','V192 actual local canopy anthocyanin capacity','V192 actual local canopy carotenoid capacity','V192 actual local canopy cuticle roughness multiplier')
KEYS=('chlorophyll_intensity','anthocyanin_capacity','carotenoid_capacity','cuticle_roughness_scale')
VERTICES={'standard':'f5325b784ae8bc160d0a6af4160e109741cd082a689685e8f7c6534a93f3dc7c','shifted':'d58a8a7bac9cd773c03d61c3e0f7ba56c4d9d9a61f818abdb0392c5e00b888dd'}
COUNTS={'standard':730616,'shifted':3184}

def actor_table(exposure,record):
    raw0=exposure.read_bytes();raw1=record.read_bytes();assert H(raw0)=='71913d156ab04158888ff205373fbed8d9dc6362952c83eca62690831fd2432c' and H(raw1)=='8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b'
    q=json.loads(raw0);r=json.loads(raw1)[:1920];assert len(q)==len(r)==1920
    table=[];counts=[]
    for i,(a,b)in enumerate(zip(q,r)):
        assert a['actor']==b['id']==i and a['original_actor_sha256']==b['actual_original_actor_sha256'];n=2*b['actual_vertex_count']-24;assert n>24;counts.append(n);table.append([a['model_pigment_source_factors'][k]for k in KEYS])
    values=np.asarray(table,'<f4');count=np.asarray(counts,'i4');assert count[:8].sum()==3184 and count[8:].sum()==730616 and count.sum()==733800
    return values,count

def expected_ids(count,kind):
    a,b=(0,8) if kind=='shifted'else(8,1920);return np.repeat(np.arange(a,b,dtype='i4'),count[a:b])
def gather(ids,values,count,kind):
    ids=np.asarray(ids,'i4');a,b=(0,8)if kind=='shifted'else(8,1920);assert np.min(ids)==a and np.max(ids)==b-1 and len(ids)==COUNTS[kind]
    n=np.bincount(ids,minlength=1920);assert np.array_equal(n[a:b],count[a:b]) and n.sum()==n[a:b].sum()
    return np.asarray(values[ids],'<f4')

def install_native_fields_if_exact_v190(mesh,kind,values,count):
    """Optional root-owned later use only: does NOT create or launch scenes.
    Accept only literal source vertex bytes and actual point IDs, no guessing,
    no old fields replaced; if expected native mesh is unavailable, fail before
    mutation. Artist/material graph must bind these four separate source fields.
    """
    assert kind in COUNTS and len(mesh.vertices)==COUNTS[kind];v=np.empty(len(mesh.vertices)*3,'<f4');mesh.vertices.foreach_get('co',v);assert H(v.tobytes())==VERTICES[kind],('V190 exact compact native vertex mismatch',kind)
    id_attr=mesh.attributes.get('leaf_id');assert id_attr and id_attr.data_type=='INT' and id_attr.domain=='POINT';ids=np.empty(len(mesh.vertices),'i4');id_attr.data.foreach_get('value',ids);z=gather(ids,values,count,kind)
    assert all(mesh.attributes.get(n) is None for n in FIELDS)
    made=[]
    for i,name in enumerate(FIELDS):
        a=mesh.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',np.ascontiguousarray(z[:,i]));made.append(a)
    for i,a in enumerate(made):
        t=np.empty(len(ids),'<f4');a.data.foreach_get('value',t);assert np.array_equal(t,z[:,i])
    after=np.empty_like(v);mesh.vertices.foreach_get('co',after);assert np.array_equal(after,v)
    return dict(actual_vertex_sha256=VERTICES[kind],actual_material_field_sha256=[H(np.ascontiguousarray(z[:,i]).tobytes())for i in range(4)],actual_point_count=len(ids))

def main(exposure,record,out):
    values,count=actor_table(exposure,record);out.mkdir(exist_ok=False);res={}
    for kind in ('standard','shifted'):
        ids=expected_ids(count,kind);z=gather(ids,values,count,kind)
        for i,name in enumerate(FIELDS):(out/(kind+'-field-'+str(i)+'.f32')).write_bytes(np.ascontiguousarray(z[:,i]).tobytes())
        res[kind]=dict(actual_rows=len(ids),actual_unique_actor_count=len(np.unique(ids)),expected_actor_id_sha256=H(ids.astype('<i4').tobytes()),field_sha256={n:H(np.ascontiguousarray(z[:,i]).tobytes())for i,n in enumerate(FIELDS)},prior_expected_compact_local_vertex_sha256=VERTICES[kind],derived_source_rows_only=True)
    proof=dict(scope='Actual V191 source factors expanded to exact inferred compact V190 row counts from all actual V17 donor vertex counts. Native helper guarded but not run; no geometry or clock mutations, no native or optical claim.',actual_v191_source_sha256=H(exposure.read_bytes()),actual_v17_records_sha256=H(record.read_bytes()),actor_values_sha256=H(values.tobytes()),actual_source_actor_count=len(values),actual_compact_expected_rows=int(count.sum()),actual_compact_standard_expected_rows=int(count[8:].sum()),actual_compact_shifted_expected_rows=int(count[:8].sum()),chunks=res,old_geometry_and_clock_untouched=True)
    (out/'maple-actual-compact-material-fields-v192-proof.json').write_bytes(raw(proof));print(json.dumps(proof,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('exposure','record','out')];a=p.parse_args();main(a.exposure,a.record,a.out)
