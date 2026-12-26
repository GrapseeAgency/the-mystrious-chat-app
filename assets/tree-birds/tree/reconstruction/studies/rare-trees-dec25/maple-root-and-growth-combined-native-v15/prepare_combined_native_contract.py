"""Exact read-only actual V12 old native stored mesh fields plus disjoint
V14/V23 geometry candidate. No native invocation or write to original.
"""
import sys,json,hashlib,runpy,collections,struct,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';A12='0012c9254b8eb28d90d691f54753a93748a61c471b39fc0a274db63cc9c548b6';S12='d1b9629f883de650a280bd88fe2dd9d4d3bb64c0ba0f6b54d9cfa7c437d95a65';C14='90c2b4597a218f131fe5c4b85de7c6cee87396b60e3f9b9aa8c2cd8f3a767e45';MERGE='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb';ROOT='8535f25739501d54c67120f4a1c93dcd3573ade493d10e025e312713f9c09935';W11='e85a6ff1911ed4d5c66164ad7ade0a96aa5691ad839552f4aa002604fa771a52';W='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(out):
    assert not out.exists()
    old=BASE/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed';master=old/'Japanese-Maple-Adult-Year-V12.blend';assert disk(master)==V12 and disk(old/'author-proof.json')==A12 and disk(old/'verify-source/proof.json')==S12
    c14=BASE/'maple-persistent-growth-native-v1/native-contract.json';assert disk(c14)==C14;cn=json.loads(c14.read_bytes());assert cn['source_V12_sha256']==V12
    m=BASE/'japanese-maple/root-and-growth-combined-source-v15-expectations';assert disk(m/'source-proof.json')==MERGE and disk(m/'root-and-persistent-growth-combined-wood-poses.f32')==W
    z=BASE/'japanese-maple/v13-curved-root-rib-v23-expectations';assert disk(z/'source-proof.json')==ROOT;rr=json.loads((z/'source-proof.json').read_bytes());assert rr['actual_source_curved_root_candidate_ready_for_native_review']
    rootcache={x['name']:x for x in rr['local_source_caches']}
    for n,x in rootcache.items():assert (z/n).stat().st_size==x['bytes']and disk(z/n)==x['sha256']
    w0=BASE/'japanese-maple/v11-native-expectations/wood-poses.f32';assert disk(w0)==W11;oldW=np.fromfile(w0,'<f4').reshape(15,53505,3);newW=np.fromfile(m/'root-and-persistent-growth-combined-wood-poses.f32','<f4').reshape(15,53505,3)
    r23=np.fromfile(z/'root-curved-poses.f32','<f4').reshape(15,53505,3);assert [H(x.tobytes())for x in oldW]==cn['actual_exact_original_wood_pose_hashes']
    ids=cn['actual_original_shared_root_vertex_ids'];assert len(ids)==8+22*64+1;bas=ids[:8];loops=[ids[8+i*64:8+(i+1)*64]for i in range(22)];bottom=ids[-1]
    assert all(np.array_equal(a[bas],b[bas])for a,b in zip(oldW,newW)) and np.array_equal(newW[:,ids],r23[:,ids])
    assert np.array_equal(newW[0,:51512],oldW[0,:51512])and np.array_equal(newW[-1,:51512],oldW[-1,:51512])
    pure=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';helper=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(pure)=='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f'and disk(helper)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
    P=load('v12_native_sdna_reader',pure);r=P.Reader.__new__(P.Reader);a=runpy.run_path(str(helper),run_name='verified_v15_exact_native_sdna');r.raw=a['decode'](master);r.blocks=list(a['blocks'](r.raw));d=next(k for k in r.blocks if k[0]==b'DNA1');r.N,r.T,r.S,r.SS=a['sdna'](r.raw[d[-2]:d[-1]]);r.index=collections.defaultdict(list)
    for b in r.blocks:
        if b[2]:r.index[b[2]].append(b)
    r.layout={};wood=r.obj('OB'+cn['actual_old_wood_object']);mesh,cnt=r.mesh(wood);assert cnt==(53505,99797,49971,199594)
    K,v=r.mesh_poses(mesh,cnt[0]);assert [H(a.tobytes())for a in v.values()]==cn['actual_exact_original_wood_pose_hashes']
    off=mesh[-2]+r.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',r.raw,off+r.fields('CustomData')['totlayer'][0])[0];lay=r.one(r.ptr(off),'CustomDataLayer');assert n==7;records={}
    for i in range(n):
        x=lay[-2]+i*120;name=r.raw[x+32:x+100].split(b'\0',1)[0].decode();ty=struct.unpack_from('<i',r.raw,x)[0]
        if ty in (10,48):
            w=3 if ty==48 else 1;raw=r.data(r.ptr(x+104),cnt[0]*w*4);records[name]=dict(actual_old_stored_f32_sha256=H(raw),rna_field='vector'if w==3 else'value',width=w,native_data_type='FLOAT_VECTOR'if w==3 else'FLOAT')
    expected={'position':H(oldW[0].tobytes()),'Maple V9 rest position':H(oldW[-1].tobytes()),'Maple V9 rest height above actual grade':'ebd4218372293e2f77f0bcc7d6a8b7b3ac65400bef43bb916a120f91ea15cd06','Maple V11 living metric axial and circular chart':'ab9bef6af781e45f19cb9bc8919eb02be07efe03fe4d0d2535929a141608c1a4','Maple V9 original birth':'350de0e9b8da6bf7e457ab464f442bebf4943d189cc23882a13e712821806925','Maple V9 adult local radius':'9586db0238b1089cffe01514978a106518ffc12625b132a8dd9215f07003ff42'}
    assert set(records)==set(expected)and all(records[n]['actual_old_stored_f32_sha256']==h for n,h in expected.items())
    new={'position':H(newW[0].tobytes()),'Maple V9 rest position':H(newW[-1].tobytes()),'Maple V9 rest height above actual grade':rootcache['root-rest-grade.f32']['sha256'],'Maple V11 living metric axial and circular chart':rootcache['root-rest-bark-chart.f32']['sha256']}
    for name,z in records.items():z['actual_new_stored_f32_sha256']=new.get(name,z['actual_old_stored_f32_sha256'])
    q=dict(scope='Exact native V12 stored full original body/shape and six scalar-vector source field pin; combined V14/V23 new first-life root/crown keys and only four declared exact source-coordinate/metric-root field replacements. No native run.',source_V12_native_sha256=V12,source_V12_author_sha256=A12,source_V12_static_sha256=S12,source_original_V14_native_contract_sha256=C14,source_V15_combined_exact_pure_sha256=MERGE,source_V23_root_exact_366_source_sha256=ROOT,actual_exact_original_wood_basis_position_sha256=H(oldW[0].tobytes()),actual_exact_candidate_wood_basis_position_sha256=H(newW[0].tobytes()),actual_exact_15_combined_wood_pose_hashes=[H(a.tobytes())for a in newW],actual_exact_15_root_candidate_subset_hashes=[H(a[ids].tobytes())for a in r23],actual_original_8_root_base_ids=bas,actual_real_22_64_root_loops=loops,actual_original_root_bottom_id=bottom,actual_exact_declared_native_source_fields=records,actual_only_four_declared_source_field_normalizations=sorted(new),actual_original_birth_radius_and_other_mesh_attributes_exact=True)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(out),out.stat().st_size)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
