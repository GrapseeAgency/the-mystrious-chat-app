"""Recover exact original native coordinate *arrays* from published source recipes.

This is NOT a native saved scene, a substitute for missing original Blender
masters, or a bypass of exact original-input guards. The old artist author
scripts are NOT executed. Only pinned, pure mathematical source definitions
and the exact extra-branch generator AST are extracted. Source coordinates
are checked against every existing original per-axis float32 SHA-256 in the
published V3/V4 structural precompute receipts before any archive is saved.

Use the stock Blender mathutils implementation in a root-coordinated bounded
no-network slot because standalone Python has no mathutils; the script itself
does not import bpy, open or mutate a scene, render, or save a native file.
Probe mode only checks actual original seed-origin, six roots, five primary
branches, and up to six extra source axes. Full mode produces new local raw
readable provenance/coordinate archive only if ALL source old key hashes match.
A separate standalone pure correction stage must verify all V3/V4 corrected
array hashes. If mismatched, preserve a truthful receipt and hold recovery.
"""
from pathlib import Path
import ast,hashlib,json,sys,random,math,os,time
from math import sin,cos,pi,exp
import numpy as np

BASE_AUTHOR=("author_native_tree.py","7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837")
PINS={
"jac":{
    "recipe":("cerrado-jacaranda-study/v2-additive-source/existing_jacaranda_axis_recipe.py","299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5"),
    "adapt":("cerrado-jacaranda-study/v2-additive-source/author_jacaranda_dry_crown_v2_reviewed.py","ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2"),
    "author":("cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json","539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3"),
    "receipt":("structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/structural-precompute-receipt.json","a6bc4f3fa039b6a07222d037288b82edcb20cbf16b9f4e4ffca3c9ed9a74acf9"),
    "old_count":593,"total_axes":802,"total_keys":31427,
    "expected_ring_archive":"1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849",
},
"silk":{
    "recipe":("persian-silk-tree/v3-1-fruit-binding-source/existing_axis_recipe.py","0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81"),
    "adapt":("persian-silk-tree/v3-1-fruit-binding-source/author_living_crown_v3_1.py","6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d"),
    "author":("persian-silk-tree/v3-1-publish-source/persian-silk-tree-native-v3-1-living-crown.author.json","cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583"),
    "receipt":("structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/structural-precompute-receipt.json","820a36b788efb42574314b1ffb2bdcd46238b3643cdbbfa0e1be98dd165842b4"),
    "old_count":461,"total_axes":576,"total_keys":22731,
    "expected_ring_archive":"2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a",
}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def bound(root,spec):
    p=root/spec[0];assert sha(p)==spec[1],spec[0];return p
def compile_nodes(p,nodes,scope):
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),scope)
def select_def(tree,kind,n):
    a=[v for v in tree.body if isinstance(v,kind) and v.name==n]
    assert len(a)==1,n
    return a[0]
def source_modules(root,sp):
    P=PINS[sp]
    author=bound(root,BASE_AUTHOR)
    recipe=bound(root,P['recipe']);adapt=bound(root,P['adapt'])
    # Literal, reviewed frozen species axis recipe imports mathutils only and
    # does not import bpy. Reject unanticipated file/native scene operations.
    tree=ast.parse(recipe.read_bytes())
    allowed_import={"mathutils","math","bisect","random"}
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):assert all(x.name in allowed_import for x in n.names)
        elif isinstance(n,ast.ImportFrom):assert n.module in allowed_import
        if isinstance(n,ast.Name):assert n.id not in {"bpy","exec","eval","compile","open","__import__","__builtins__"}
    if "--preflight" in sys.argv:
        return None,None
    from mathutils import Vector
    class SourceNamespace: pass
    L=SourceNamespace()
    # Reciprocally execute only the known exact pure frozen axis construction.
    S={"__name__":"frozen_artist_axis_recipe"}
    exec(compile(tree,str(recipe),'exec'),S)
    for k,v in S.items():setattr(L,k,v)
    old=list(L.axes);assert len(old)==P['old_count']
    # Original native mesh class is extracted without invoking its bpy-dependent
    # mesh() method; only pure tube() and face() methods are used by woodmesh.
    T=ast.parse(author.read_bytes())
    C=select_def(T,ast.ClassDef,'G')
    # Remove only mesh() which was NEVER used for coordinate generation; actual
    # original constructor, face and tube methods remain byte-identical AST.
    usable=[x for x in C.body if isinstance(x,ast.FunctionDef) and x.name in ('__init__','face','tube')]
    assert [x.name for x in usable]==['__init__','face','tube']
    import copy
    cls=copy.deepcopy(C)
    cls.body=usable
    ast.copy_location(cls,C);ast.fix_missing_locations(cls)
    env=dict(__name__="exact_frozen_geometry",L=L,V=Vector,Z=L.Z,O=L.O,W=L.W,
      tr=L.tr,A=L.A,cos=cos,sin=sin,pi=pi,exp=exp,math=math,random=random,
      rng=random.Random(719651),old=old,axes={a.n:a for a in old})
    compile_nodes(author,[cls,select_def(T,ast.FunctionDef,'woodmesh')],env)
    U=ast.parse(adapt.read_bytes())
    definitions=[select_def(U,ast.FunctionDef,x) for x in ('radius','oldrad','heading','tube')]
    compile_nodes(adapt,definitions,env)
    # Exact extra branch source statement and loop directly from old author.
    matches=[i for i,x in enumerate(U.body) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='extra' for t in x.targets)]
    assert len(matches)==1
    i=matches[0]
    assert isinstance(U.body[i+1],ast.For) and isinstance(U.body[i+2],ast.Assert)
    assert ast.unparse(U.body[i])=='extra = []'
    assert ast.unparse(U.body[i+1].iter)=='old'
    for x in ast.walk(U.body[i+1]):
        if isinstance(x,ast.Name):assert x.id not in {"bpy","exec","eval","compile","open","__import__"}
    compile_nodes(adapt,U.body[i:i+3],env)
    assert len(L.axes)==len(env['axes'])==P['total_axes']
    return L,env

def preflight(root,sp):
    P=PINS[sp];base=bound(root,BASE_AUTHOR)
    for k in ('recipe','adapt','author','receipt'):bound(root,P[k])
    A=json.loads(bound(root,P['author']).read_bytes())
    R=json.loads(bound(root,P['receipt']).read_bytes())
    assert len(A['stable_axis_history'])==len(R['axes'])==P['total_axes']
    assert R['source_author_sha256']==P['author'][1] and R['source_master_sha256']==A['sha256']
    assert sum(len(x['frames']) for x in R['axes'])==P['total_keys']
    assert R['array_archive_sha256']==P['expected_ring_archive']
    assert all(r['axis']==a['id']==i and r['parent']==a['parent'] and r['station']==a['parent_station'] and r['native_object']==a['native_object'] for i,(r,a) in enumerate(zip(R['axes'],A['stable_axis_history'])))
    source_modules(root,sp) if "--preflight" in sys.argv else None
    return A,R

def reconstructed_input(L,E,ar,f,old_count):
    # In the exact original authored stock, every KeyBlock coordinate was
    # float32. Recreate first the exact frozen V1 source point arithmetic, then
    # replay the exact old artist radial correction vectorized identically.
    n=13 if ar.depth<=2 else 9;k=11 if ar.depth<=1 else 7
    if ar.n<old_count:
        age=L.age(f)
        native_v1=E['woodmesh'](ar,age,f)
        v=np.asarray(native_v1.p,dtype='f4').reshape(n,k,3).astype('f8')
        c=v.mean(axis=1,keepdims=True)
        rat=np.asarray([E['radius'](ar,j/(n-1),age)/E['oldrad'](ar,j/(n-1),age) for j in range(n)]).reshape(n,1,1)
        return (c+(v-c)*rat).astype('f4')
    # Exact source-added subordinate branch tube was authored with N=9,K=7.
    assert (n,k)==(9,7)
    coords,faces=E['tube'](ar,f)
    return np.asarray(coords,dtype='f4').reshape(n,k,3)

def execute(root,sp,mode,out):
    T=time.time();P=PINS[sp];A,R=preflight(root,sp)
    L,E=source_modules(root,sp)
    F=A['physical_pose_frames'];assert F==L.wind
    nodes=A['stable_axis_history'];arows=R['axes']
    all_old_ids=list(range(P['total_axes']))
    primary=[i for i,row in enumerate(nodes) if i>=7 and row['parent']==0][:5]
    # Include actual juvenile/terminal descendants and source-added axes.
    trial=[0,1,2,3,4,5,6,*primary]
    trial+=list(range(P['old_count'],min(P['old_count']+6,P['total_axes'])))
    ids=trial if mode=='probe' else all_old_ids
    assert len(ids)==len(set(ids))
    actor_proof=[]
    for ar,row in zip(L.axes,nodes):
        assert ar.n==row['id'] and (ar.par.n if ar.par else None)==row['parent'] and abs(ar.t-row['parent_station'])<1.e-10
        err=(ar.point_quiet(1,1.)-E['V'](row['wood_mature_axis_tip'])).length
        # Actual source old mature tip and old/source-added diameter identity.
        d=2*(ar.rad(0,1.) if ar.n<P['old_count'] else E['radius'](ar,0,1.))
        assert err<2.e-6 and abs(d-row['mature_base_diameter_m'])<2.e-6,(ar.n,err,d,row)
        born=next((f for f in range(1,471) if ar.e(L.age(f))>.005 and (not ar.par or ar.par.e(L.age(f))>ar.t-.03)),1) if ar.n<P['old_count'] else next((f for f in range(1,480) if ar.e(L.age(f))>.008 and ar.par.e(L.age(f))>ar.t-.025),451)
        assert born==row['born'], (ar.n,born,row['born'])
        actor_proof.append(float(err))
    rows=[];arrays={}
    for i in ids:
        ar=L.axes[i];expected=arows[i]
        dates=np.asarray([1]+[f for f in F[1:] if L.age(f)>ar.b-.035],dtype='<i4')
        assert dates.tolist()==expected['frames'] and hd(dates)==expected['date_bytes_sha256']
        xyz=np.asarray([reconstructed_input(L,E,ar,int(f),P['old_count']) for f in dates],dtype='<f4')
        assert list(xyz.shape)==expected['shape']
        actual=hd(xyz);match=actual==expected['exact_old_coordinate_bytes_sha256']
        rows.append(dict(axis=i,source_actor=expected['native_object'],actual_source_frames=len(dates),
          expected_original_raw_float32_sha256=expected['exact_old_coordinate_bytes_sha256'],
          reconstructed_raw_float32_sha256=actual,exact_coordinate_hash_match=match))
        if match and mode=='full':
            arrays[f"axis_{i:04d}_dates"]=dates;arrays[f"axis_{i:04d}_rings"]=xyz
    matches=sum(x['exact_coordinate_hash_match'] for x in rows);full=mode=='full' and matches==len(ids)==P['total_axes']
    result=dict(scope="Coordinate archive reconstruction from exact published pure native source recipe using stock mathutils. Does not restore original native file or app scene. No bpy scene or render execution.",
        species=sp,mode=mode,original_key_count=P['total_keys'],expected_total_axes=P['total_axes'],
        actual_source_owner_history_all_identity_checks=len(actor_proof),max_source_owner_tip_error_m=max(actor_proof),
        requested_coordinate_axes=len(rows),exact_coordinate_axes_matched=matches,all_requested_coordinate_axes_exact=matches==len(rows),
        full_original_input_coordinate_archive_reconstructed=full,exact_native_parent_binary_recovered=False,
        raw_original_coordinate_axis_results=rows,elapsed_seconds=round(time.time()-T,3))
    if full:
        assert len(arrays)==2*P['total_axes']
        dest=out/'reconstructed-original-coordinate-arrays.npz'
        with dest.open('xb')as f:np.savez(f,**arrays)
        with np.load(dest,allow_pickle=False)as zz:
            assert set(zz.files)==set(arrays)
            for k,x in arrays.items():assert np.array_equal(zz[k],x)
        result['raw_reconstruction_archive_local_sha256']=sha(dest)
        result['raw_reconstruction_archive_local_bytes']=dest.stat().st_size
    (out/'coordinate-reconstruction-receipt.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='raw_original_coordinate_axis_results'},ensure_ascii=False),flush=True)
    if matches!=len(rows):raise SystemExit(3)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    if args[0]=='--preflight':
        root=Path(args[1]).resolve()
        for sp in PINS:preflight(root,sp)
        print("PASS exact readable recipe and original author/coordinate receipt binding for both species; no mathutils native reconstruction run")
    else:
        mode,sp,dest=args;assert mode in ('probe','full') and sp in PINS
        root=Path(__file__).resolve().parents[2]
        out=Path(dest).resolve()
        assert out.is_dir() and not any(out.iterdir())
        execute(root,sp,mode,out)
