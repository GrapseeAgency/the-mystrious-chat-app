"""Recompute a *new local pure-source* E5 geometry cache after workspace loss.
This is not historical E5/E9 native recovery and never enters Blender.
Original historical guard, exact source and art holds remain unmodified.
"""
import argparse,hashlib,json,sys,platform
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
E5=BASE/'rainbow-eucalyptus/revision-e5'

def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(a): return (json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def immutable_sources():
    manifest=json.loads((E5/'checks/source-checkpoint.json').read_bytes())
    actual={}
    for x in manifest['paths']:
        if not x['path'].startswith('Source/'):continue
        p=E5/x['path'];assert p.is_file() and not p.is_symlink(),p
        raw=p.read_bytes();assert len(raw)==x['bytes'] and digest(raw)==x['sha256'],p
        actual[p.name]=x['sha256']
    assert len(actual)==12
    sys.path.insert(0,str(E5/'Source'))
    sys.dont_write_bytecode=True
    return actual

def main(out):
    assert not out.exists()
    actual=immutable_sources()
    from architecture import build
    import continuity_wood as W
    import root_ground as G
    from root_plate_e5 import grade_lower
    P=build('eucalyptus');assert len(P.axes)==1336 and len(P.main)==26
    B=W.blueprint(P,'eucalyptus');assert len(B['full'])==22913 and len(B['faces'])==22721 and len(B['ribbons'])==48
    branch={}
    for b in P.axes:
        if W.integrated_support(P,b):branch[b.id]=W.branch_geometry(P,'eucalyptus',B,b,branch.get(b.parent))
    assert len(branch)==122
    terrain=G.terrain_blueprint(P,'eucalyptus');terrain['root_geo']={i:branch[i] for i in range(26,34)}
    contact=G.contact_proof(P,'eucalyptus',terrain)
    raw0=B['bark_field']['tex'].tobytes();raw1=B['bark_field']['tex2'].tobytes();h=B['bark_field']['proof']
    assert digest(raw0)==h['primary_atlas_bytes_sha256'] and digest(raw1)==h['neighbour_atlas_bytes_sha256']
    # Factual compact comparison to the published source receipt, only if
    # that text has been rehydrated. Its historical runtime is not assumed.
    prior=E5/'checks/structural-source-proof.json'
    prior_comp=None
    if prior.is_file():
        q=json.loads(prior.read_bytes());prior_comp=dict(historical_receipt_sha256=digest(prior.read_bytes()),geometry_digest_equal=q['actual_closed_wood']['geometry_sha256']==B['report']['geometry_sha256'],primary_atlas_digest_equal=q['local_primary_atlas_sha256']==digest(raw0),neighbor_atlas_digest_equal=q['local_neighbor_atlas_sha256']==digest(raw1))
    B['bark_field']={'proof':h}
    cache=dict(scope='Fresh pure-source replay, not historical native recovery',source_git_commit='feec6fed69040ee585a6f072eb1e638821e55fb1',source_pins=actual,runtime=dict(python=platform.python_version(),numpy=np.__version__),blueprint=B,branches=branch,terrain=terrain,source_contact_proof=contact,source_ledger=P.ledger())
    raw=canonical(cache)
    out.mkdir(mode=0o700)
    for n,blob in [('source-expectations.json',raw),('phase-primary.raw',raw0),('phase-neighbor.raw',raw1)]:
        p=out/n;p.write_bytes(blob);assert digest(p.read_bytes())==digest(blob)
    proof=dict(scope='Regenerated pure source only; no native master, Blender output, or recovered binary claimed',source_git_commit=cache['source_git_commit'],runtime=cache['runtime'],actual_source_pins=actual,actual_source_axes=len(P.axes),actual_integrated_supports=len(branch),actual_rings=len(B['rings']),actual_vertices=len(B['full']),actual_faces=len(B['faces']),actual_physical_old_laminae=len(B['ribbons']),actual_root_axis_ids=list(range(26,34)),geometry_sha256=B['report']['geometry_sha256'],actual_cache_sha256=digest(raw),actual_cache_bytes=len(raw),primary_atlas_sha256=digest(raw0),neighbor_atlas_sha256=digest(raw1),historical_source_comparison=prior_comp)
    (out/'replay-proof.json').write_bytes(canonical(proof));print(json.dumps(proof,indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('out',type=Path);q=a.parse_args();main(q.out)
