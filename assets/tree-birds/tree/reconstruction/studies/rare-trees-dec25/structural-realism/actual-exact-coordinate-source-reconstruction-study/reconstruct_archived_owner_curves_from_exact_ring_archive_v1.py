"""Exact owner transform array reconstruction after native ring archive recovery.

The old owner plan already independently checked native visibility keys against
the published actual author birth ledger and captured all native stored key
coordinates. This recovery DOES NOT repeat the missing physical .blend
readback or reconstruct any leaf/flower/fruit action. Extract only exact
published PURE wood algorithm after actual-original source provenance from
the authoritative existing owner proof; compare the new serialized array
archive's SHA and size against the original known archive. Distinct receipt
truthfully scopes the result to reconstructed numeric wood transforms.
"""
from pathlib import Path
import ast,hashlib,json,sys,time
import numpy as np
import reconstruct_archived_prior_wood_key_coordinates_v1 as source

PINS={
"jac":{
 "owner":("structural-realism/jacaranda-v31-supported-emergence/jacaranda_v31_growth_ownership_receipt_path_correction.py","44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638"),
 "author":("cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json","965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220"),
 "owner_archive_sha":"92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b","owner_archive_bytes":2325602,"owner_count":795,"mature":474},
"silk":{
 "owner":("structural-realism/persian-v41-supported-emergence/pure_supported_emergence.py","8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9"),
 "author":("persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json","0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe"),
 "owner_archive_sha":"8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486","owner_archive_bytes":1482394,"owner_count":569,"mature":451}}
def h(a):return hashlib.sha256(a).hexdigest()
def build(root,sp):
    p=PINS[sp]
    A=json.loads(source.bound(root,p['author']).read_bytes()); W=A['stable_axis_history']
    path=source.bound(root,p['owner']); content=path.read_text()
    T=ast.parse(content)
    defs=[source.select_def(T,ast.FunctionDef,n)for n in ('lerp','vec_interp','ring_interp','ring_metrics')]
    # Exact mathematical source owner block, beginning after the prior raw
    # native-key and visibility proof; ends BEFORE the missing organ action
    # raw readback. No arbitrary predecessor guard rewrite or full author call.
    start=content.index("C={};R={};L={}\n")
    end=content.index("# Existing real organ local action curves retain exact geometry")
    block=content[start:end]
    code=ast.parse(block)
    env=dict(__name__="exact_archive_owner_numeric_recursion",np=np,W=W,h=h,
             F=np.arange(1,841,dtype='f8'),MID=np.arange(1,840.01,.5,dtype='f8'))
    env["ACT"]=np.array([env["F"]>=w["born"]for w in W])
    if sp=="jac":env["END"]=474
    for n in ast.walk(code):
        if isinstance(n,ast.Name):assert n.id not in {"bpy","open","exec","compile","eval","__import__","raw","objs","allcurves","os","sys"},n.id
        if isinstance(n,ast.Import):raise AssertionError("unexpected import")
    source.compile_nodes(path,defs,env)
    return A,W,path,block,env

def preflight(root,sp):
    a,w,path,block,env=build(root,sp)
    P=source.PINS[sp]
    r=json.loads(source.bound(root,P['receipt']).read_bytes())
    assert len(w)==P["total_axes"] and len(w)==len(r['axes'])
    assert a['structural_living_junction_revision']['exact_offline_corrected_array_archive_sha256']==r['array_archive_sha256']==P['expected_ring_archive']
    assert all(x['id']==i==y['axis'] and x['native_object']==y['native_object'] and x['parent']==y['parent'] and x['parent_station']==y['station'] for i,(x,y)in enumerate(zip(w,r['axes'])))
    return dict(species=sp,actual_archived_source_owner_count=len(w),actual_source_pure_owner_block_bytes=len(block.encode()),actual_source_pure_owner_block_sha256=h(block.encode()),source_preflight_pass=True)

def main(root,sp,archive,out):
    prep=preflight(root,sp);A,W,path,block,env=build(root,sp)
    P=source.PINS[sp];p=PINS[sp]
    assert source.sha(archive)==P['expected_ring_archive']
    assert out.is_dir() and not any(out.iterdir())
    # Exact old corrected coordinate values and all native dates independently
    # compared with authoritative prior precompute receipts as additional check.
    r=json.loads(source.bound(root,P['receipt']).read_bytes())
    keys={}
    with np.load(archive,allow_pickle=False)as data:
        for i,x in enumerate(r['axes']):
            d=data[f"axis_{i:04d}_dates"];v=data[f"axis_{i:04d}_rings"]
            assert source.hd(d)==x['date_bytes_sha256'] and source.hd(v)==x['corrected_coordinate_bytes_sha256']
            keys[i]=(d,v)
    env['KEYS']=keys
    start=time.time()
    exec(compile(block,str(path)+'::exact-pure-owner-array-block','exec'),env)
    arrays=env['data_out'];rows=env['rows']
    assert len(rows)==p['owner_count'] and len(arrays)==3*p['owner_count']
    target=out/'owner-curve-archive-reconstruction-candidate.npz'
    with target.open('xb')as f:np.savez(f,**arrays)
    with np.load(target,allow_pickle=False)as check:assert set(check.files)==set(arrays) and all(np.array_equal(check[n],x)for n,x in arrays.items())
    digest=source.sha(target);size=target.stat().st_size
    ok=digest==p['owner_archive_sha'] and size==p['owner_archive_bytes']
    result=dict(prep,scope="Numerical owner transform reconstruction from byte-exact recovered original corrected-ring archive and authoritative actual original owner source/axis birth ledger. No old native scene or organ action readback repeated, no visual or native file claim.",
        original_native_scene_recovered=False,original_native_organ_action_curves_recovered=False,
        exact_corrected_native_ring_archive_sha256=source.sha(archive),
        exact_owner_source_sha256=source.sha(path),
        original_archive_sha256_expected=p['owner_archive_sha'],
        original_archive_bytes_expected=p['owner_archive_bytes'],
        reconstructed_archive_sha256=digest,reconstructed_archive_bytes=size,
        original_owner_transform_archive_exactly_reconstructed=ok,
        source_old_parent_missing_actor_rows=env['prior_bad'],source_integer_seat_proof=env['integer'],source_halfdate_seat_proof=env['half'],
        reconstructed_owner_rows=rows,elapsed_s=round(time.time()-start,3))
    (out/'owner-curve-archive-reconstruction-receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k not in ('reconstructed_owner_rows','source_old_parent_missing_actor_rows')},ensure_ascii=False),flush=True)
    if not ok:raise SystemExit(3)
if __name__=="__main__":
    root=Path(__file__).resolve().parents[2]
    if sys.argv[1:] == ['--preflight']:
        print(json.dumps([preflight(root,x)for x in PINS],indent=2))
    else:
        sp,archive,out=sys.argv[1:]
        main(root,sp,Path(archive).resolve(),Path(out).resolve())
