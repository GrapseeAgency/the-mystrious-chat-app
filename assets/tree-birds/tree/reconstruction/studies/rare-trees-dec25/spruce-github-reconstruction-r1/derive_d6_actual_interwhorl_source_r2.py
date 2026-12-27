"""Fresh D6 exact source-only small interwhorl Picea shoots. Reuse surviving
D10 ordinary botanical geometry algorithm, not lost D9/D10 binaries or
native authority. 18 true small tapered twig meshes, actual quadrangular
needle source geometry derived from exact D6 build_tree.py formula, actual
host edge IDs. No Blender/native/optic claim."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'colorado-blue-spruce/revision-d6/Source'))
from architecture import build
sys.path.insert(0,str(BASE/'spruce-d10-interwhorl-source-v1'))
from spruce_d10_interwhorl_source import twig_plan,life
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,out):
    assert not out.exists();r=json.loads((cache/'replay-proof.json').read_bytes());p=(cache/'source-expectations.json').read_bytes();assert H(p)==r['local_cache_sha256'];B=json.loads(p)['blueprint']
    source=BASE/'colorado-blue-spruce/revision-d6';manifest=json.loads((source/'checks/source-checkpoint.json').read_bytes())
    pins={row['path'].split('/')[-1]:row['sha256']for row in manifest['paths']if row['path'].startswith('Source/')}
    assert pins==r['pins']
    for name,d in pins.items():assert H((source/'Source'/name).read_bytes())==d
    src=(source/'Source/build_tree.py').read_text()
    assert 's=j/(N-1);rad=.037*(1.-s)**.52+.0016' in src and 'th=.78+n*TAU/4;V.append((rad*math.cos(th),rad*.89*math.sin(th)+.076*s*s,s))' in src
    # Actual exact source formula, NOT claiming missing D9 native byte custody.
    prototype=[]
    for j in range(6):
        t=j/5;rad=.037*(1-t)**.52+.0016
        for k in range(4):
            a=.78+k*math.tau/4;prototype.append([rad*math.cos(a),rad*.89*math.sin(a)+.076*t*t,t])
    P=build('spruce');assert len(P.axes)==3110 and len(P.main)==32 and len(B['rings'])==306
    rows,protos=twig_plan(dict(P=P,B=B),np.asarray(prototype,'<f4').astype('f8'));dates=life(rows,protos)
    assert len(rows)==18 and len(protos)==18
    V=np.asarray(B['full'],'f8');old_juvenile=r['actual_juvenile_proof']
    # Actual source seat coincidence check, exact old mature/juvenile source
    # records untouched. Validate source twig bases and needle host ring IDs.
    for q,m in zip(rows,protos):
        i0=q['actual_original_surface_index0'];i1=q['actual_original_surface_index1'];t=q['actual_original_edge_fraction'];seat=V[i0]*(1-t)+V[i1]*t
        assert np.linalg.norm(seat-np.asarray(q['actual_original_source_surface_position_m']))<1e-12
        assert B['owner'][i0]==B['owner'][i1]==q['actual_original_host_axis']
        assert q['actual_twig_length_m']<.1 and q['actual_twig_base_radius_m']<.002 and len(m['actual_real_source_needle_sites'])==q['actual_needle_count']
    b=J(dict(actual_source_sites=rows,actual_individual_twig_meshes=protos));out.mkdir(mode=0o700);(out/'actual-interwhorl-shoot-meshes.json').write_bytes(b)
    proof=dict(scope='Fresh exact D6 source independent interwhorl minor shoots, no D9/D10 historic native recovery. Existing 3110 axes, 7 reconstructed source roots and 744 old direct needle sites unchanged; 18 new actual woody short shoots and quadrangular individually seated needles. Source only, no world/native/optic acceptance.',actual_parent_d6_cache_sha256=H(p),actual_original_source_prototype_formula_f32_sha256=H(np.asarray(prototype,'<f4').tobytes()),actual_original_source_juvenile_sha256=H(J(old_juvenile)),actual_new_shoot_count=len(rows),actual_new_individual_needle_count=sum(q['actual_needle_count']for q in rows),actual_new_mesh_source_sha256=H(b),actual_new_mesh_source_bytes=len(b),actual_source_phenology_rows=dates)
    (out/'source-proof.json').write_bytes(J(proof));print(json.dumps({k:v for k,v in proof.items()if k!='actual_source_phenology_rows'},indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.cache,q.out)
