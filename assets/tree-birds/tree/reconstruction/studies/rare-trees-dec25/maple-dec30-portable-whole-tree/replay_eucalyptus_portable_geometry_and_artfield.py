"""Fresh source-only E5 geometry plus independently generated broader art atlas.

The previous exact *old* atlas replay reached its bounded runtime. This new
route avoids regenerating that unavailable old atlas: geometry still calls
the original blueprint with the original seed plan/classify/physical sheets,
and verifies its actual geometry digest against the published E5 source.
The new atlas is a distinct material candidate, not an old-atlas recovery.
No Blender import, network, rendering or native file generation.
"""
import argparse, hashlib, json, platform, sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; BASE=HERE.parent; E5=BASE/'rainbow-eucalyptus/revision-e5'; SRC=E5/'Source'
sys.path.insert(0,str(HERE));sys.path.insert(0,str(SRC));sys.dont_write_bytecode=True
import eucalyptus_portable_broad_age_field as A
from architecture import build
import continuity_wood as W
import root_ground as G
import bark_field_e5 as BF

def H(b):return hashlib.sha256(b).hexdigest()
def canon(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def main(cache,art):
    assert not cache.exists() and not art.exists()
    original=json.loads((E5/'checks/structural-source-proof.json').read_bytes())
    manifest=json.loads((E5/'checks/source-checkpoint.json').read_bytes());source={}
    for row in manifest['paths']:
        if not row['path'].startswith('Source/'):continue
        p=E5/row['path'];b=p.read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'];source[p.name]=H(b)
    assert len(source)==12
    expected=json.loads((BASE/'eucalyptus-github-reconstruction-r1/e5-source-replay-proof.json').read_bytes())
    assert source==expected['actual_source_pins']
    P=build('eucalyptus');assert len(P.axes)==1336 and len(P.main)==26
    old_atlas=BF.atlas4;old_proof=BF.field_proof;fact={}
    def art_atlas(length,seeds,sheets):
        # Only image generation is replaced. All original sheet footprints
        # and source classes used by geometry are still the original ones.
        assert [(x['patch_id'],x['phase'])for x in sheets]==[(x['patch_id'],x['phase'])for x in A.original_sheet_plan(length)]
        a,b,p=A.field(length,sheets);fact.update(a=a,b=b,p=p);return a,b,None,{}
    def art_proof(length,seeds,sheets,a,b,ids,stat):
        p=fact['p'];assert H(a.tobytes())==p['primary_atlas_bytes_sha256'] and H(b.tobytes())==p['neighbour_atlas_bytes_sha256'];return p
    BF.atlas4=art_atlas;BF.field_proof=art_proof
    try:B=W.blueprint(P,'eucalyptus')
    finally:BF.atlas4=old_atlas;BF.field_proof=old_proof
    assert len(B['full'])==22913 and len(B['faces'])==22721 and len(B['ribbons'])==48
    # This is the prior literal historical source geometry digest, not the
    # old material hash. Any difference is held, not passed as old geometry.
    assert B['report']['geometry_sha256']==original['actual_closed_wood']['geometry_sha256']==expected['geometry_sha256'],B['report']['geometry_sha256']
    branch={}
    for b in P.axes:
        if W.integrated_support(P,b):branch[b.id]=W.branch_geometry(P,'eucalyptus',B,b,branch.get(b.parent))
    assert len(branch)==122
    terrain=G.terrain_blueprint(P,'eucalyptus');terrain['root_geo']={i:branch[i] for i in range(26,34)};contact=G.contact_proof(P,'eucalyptus',terrain)
    B['bark_field']={'proof':fact['p']}
    q=dict(scope='Fresh exact historical E5 source geometry replay with distinct broader art material atlas; no old atlas or native bytes recovered',source_git_commit='47deeecf44a86363aab8ff0331b9b2e54276dae0',source_pins=source,runtime=dict(python=platform.python_version(),numpy=np.__version__),blueprint=B,branches=branch,terrain=terrain,source_contact_proof=contact,source_ledger=P.ledger())
    raw=canon(q);cache.mkdir(mode=0o700);(cache/'source-expectations.json').write_bytes(raw)
    p=fact['p'];p.update(original_replay_cache_sha256=H(raw),original_geometry_sha256=B['report']['geometry_sha256'],original_source_reference='47deeecf44a86363aab8ff0331b9b2e54276dae0 E5 readable source')
    art.mkdir(mode=0o700);(art/'phase-primary.raw').write_bytes(fact['a'].tobytes());(art/'phase-neighbor.raw').write_bytes(fact['b'].tobytes());(art/'artfield-proof.json').write_bytes(canon(p))
    proof=dict(scope=q['scope'],fresh_material_atlas_only=True,source_git_commit=q['source_git_commit'],runtime=q['runtime'],actual_source_pins=source,actual_source_axes=len(P.axes),actual_integrated_supports=len(branch),actual_rings=len(B['rings']),actual_vertices=len(B['full']),actual_faces=len(B['faces']),actual_physical_old_laminae=len(B['ribbons']),actual_root_axis_ids=list(range(26,34)),geometry_sha256=B['report']['geometry_sha256'],actual_cache_sha256=H(raw),actual_cache_bytes=len(raw),actual_historical_geometry_digest_equal=True,actual_old_atlas_regenerated=False,actual_artfield_proof_sha256=H((art/'artfield-proof.json').read_bytes()),actual_old_source_receipt_sha256=H((E5/'checks/structural-source-proof.json').read_bytes()))
    (cache/'replay-proof.json').write_bytes(canon(proof));print(json.dumps(proof,sort_keys=True),flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('art',type=Path);p=a.parse_args();main(p.cache,p.art)
