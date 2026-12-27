"""Read-only exact actual native runtime source needle preamble diagnostic.
No scene save/render and no repair. Compare all original non-direction
values at Python equality, canonical JSON and exact float32 representation."""
import argparse,collections,hashlib,json,platform,random,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
from native_rebuild_replayed_spruce_source_v41 import load,H,sha
def J(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def main():
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('root',type=Path);a.add_argument('relative',type=Path);a.add_argument('needles',type=Path);a.add_argument('out',type=Path);a.add_argument('--permit',required=True);u=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert u.permit=='ROOT_COORDINATED_D6_NATIVE_EXACT_NON_DIRECTION_DIAGNOSTIC_ONLY' and not u.out.exists()
    import bpy
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    q,r,delta,new,fact=load(u);src=HERE.parent/'colorado-blue-spruce/revision-d6/Source';sys.path.insert(0,str(src))
    # Exact old factory author source preamble before any scene reset.
    from architecture import build,e
    import spruce_bark_maturity as SB
    from continuity_wood import blueprint as source_blueprint,branch_geometry as source_branch_geometry
    import spruce_juvenile_d6 as JR
    from crown_modules import module as distal_template,stations as distal_stations,norm as module_norm
    P=build('spruce');LED=P.ledger();rng=random.Random(P.seed+111);B=source_blueprint(P,'spruce');old=JR.prepare(P,B,source_branch_geometry);assert len(old)>15 and sorted(old)==sorted(new)
    pure=JR.pure_proof(P,B,source_branch_geometry,old)
    counts=collections.Counter();f32_mismatches=collections.Counter();worst={};examples={};n=0;bad_fields=[]
    for axis,rows in old.items():
        assert len(rows)==len(new[axis])
        for a,b in zip(rows,new[axis]):
            assert set(a)==set(b)
            for k in a:
                if k=='direction':continue
                n+=1
                if a[k]==b[k]:continue
                counts[k]+=1
                A=np.asarray(a[k]);B=np.asarray(b[k]);same=A.shape==B.shape and np.array_equal(A.astype('<f4'),B.astype('<f4'))
                if not same:f32_mismatches[k]+=1
                difference=float(np.max(np.abs(A.astype('f8')-B.astype('f8'))))if A.shape==B.shape else None
                if difference is not None:worst[k]=max(worst.get(k,0.),difference)
                examples.setdefault(k,[]).append(dict(axis=axis,index=a['index'],old_native=a[k],local_external=b[k],actual_python_types=[type(a[k]).__name__,type(b[k]).__name__],canonical_json_equal=J(a[k])==J(b[k]),actual_float32_equal=bool(same),actual_max_difference=difference)) if len(examples.get(k,[]))<5 else None
                if k not in ('thin','full'):bad_fields.append([axis,a['index'],k])
    old0={str(k):v for k,v in old.items()};raw=J(old0)+b'\n'
    p=dict(scope='Actual independent official Blender native source preamble diagnostic: no native author, stock or repair. Every original non-direction field compared to exact external replay candidate.',actual_blender_version=bpy.app.version_string,native_python=platform.python_version(),native_numpy=np.__version__,actual_compared_non_direction_fields=n,actual_old_native_original_site_sha256=pure['source_sites_sha256'],actual_external_original_site_sha256=json.loads((u.needles/'source-proof.json').read_bytes())['actual_original_needle_source_sha256'],actual_mismatch_field_counts=dict(counts),actual_float32_mismatch_field_counts=dict(f32_mismatches),actual_max_abs_differences=worst,actual_examples=examples,actual_non_coordinate_mismatch_fields=bad_fields,actual_old_native_exact_rows_sha256=H(raw),actual_old_native_exact_rows_bytes=len(raw))
    u.out.mkdir(mode=0o700);(u.out/'actual-native-original-needle-rows.json').write_bytes(raw);(u.out/'receipt.json').write_bytes(J(p)+b'\n');print(json.dumps(p,sort_keys=True),flush=True)
if __name__=='__main__':main()
