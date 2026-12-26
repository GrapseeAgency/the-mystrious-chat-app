"""Independent local regeneration of published Spruce D6 source geometry.
No historical native readback/stock or binaries are presumed available.
"""
import argparse,hashlib,json,platform,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;SRC=BASE/'colorado-blue-spruce/revision-d6'
def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(out):
    assert not out.exists();manifest=json.loads((SRC/'checks/source-checkpoint.json').read_bytes());pins={}
    for r in manifest['paths']:
        if r['path'].startswith('Source/'):
            p=SRC/r['path'];z=p.read_bytes();assert not p.is_symlink()and len(z)==r['bytes']and H(z)==r['sha256'];pins[p.name]=r['sha256']
    assert len(pins)==10
    sys.path.insert(0,str(SRC/'Source'));sys.dont_write_bytecode=True
    from architecture import build
    import continuity_wood as W
    import root_ground as G
    import spruce_juvenile_d6 as Y
    P=build('spruce');B=W.blueprint(P,'spruce');assert len(P.axes)==3110 and len(P.main)==32
    branches={}
    for b in P.axes:
        if W.integrated_support(P,b):branches[b.id]=W.branch_geometry(P,'spruce',B,b,branches.get(b.parent))
    # D6 original juvenile functions expect the exact mapping from support axis to geometry.
    rows=Y.prepare(P,B,W.branch_geometry); juvenile=Y.pure_proof(P,B,W.branch_geometry,rows)
    soil=G.terrain_blueprint(P,'spruce');soil['root_geo']={b.id:branches[b.id]for b in P.axes if b.role=='root'}
    contact=G.contact_proof(P,'spruce',soil)
    doc=dict(scope='New pure-source recomputation, no historical native recovery',pins=pins,runtime=dict(python=platform.python_version(),numpy=np.__version__),blueprint=B,branches=branches,terrain=soil,source_contact_proof=contact,source_ledger=P.ledger())
    raw=js(doc);out.mkdir(mode=0o700);(out/'source-expectations.json').write_bytes(raw)
    proof=dict(scope=doc['scope'],runtime=doc['runtime'],source_git_commit='feec6fed69040ee585a6f072eb1e638821e55fb1',pins=pins,actual_axes=len(P.axes),actual_roots=[b.id for b in P.axes if b.role=='root'],actual_rings=len(B['rings']),actual_supports=len(branches),source_geometry=B['report'],actual_juvenile_proof=juvenile,source_contact_proof=contact,local_cache_sha256=H(raw),local_cache_bytes=len(raw))
    (out/'replay-proof.json').write_bytes(js(proof));print(json.dumps(proof,indent=2),flush=True)
if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('out',type=Path);main(arg.parse_args().out)
