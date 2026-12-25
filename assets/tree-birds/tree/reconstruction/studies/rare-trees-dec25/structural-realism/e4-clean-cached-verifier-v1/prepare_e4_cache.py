"""E4 precompute exact deterministic expected geometry outside native lane.
No Blender, no artwork edit, no render, no native reads; immutable source only.
This cache carries exactly original verifier's pure data; root must review and
invoke once in separate scratch. Original source and all assertions retained.
"""
import sys,hashlib,json
from pathlib import Path
import numpy as np
MANIFEST='881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83'
def H(x):return hashlib.sha256(x).hexdigest()
def expected(src):
    assert sys.version_info[:3]==(3,13,5) and np.__version__=='2.2.4'
    src=Path(src);m=src/'checks/source-checkpoint.json';assert H(m.read_bytes())==MANIFEST
    a=json.loads(m.read_bytes());assert len(a['paths'])==13
    for x in a['paths']:
        p=Path(x['path']);assert not p.is_absolute() and '..' not in p.parts
        q=src/p;assert q.is_file()and not q.is_symlink()and q.stat().st_size==x['bytes']and H(q.read_bytes())==x['sha256']
    sys.dont_write_bytecode=True;sys.path.insert(0,str(src/'Source'))
    from architecture import build
    from continuity_wood import blueprint,integrated_support,branch_geometry
    from root_ground import terrain_blueprint,contact_proof
    P=build('eucalyptus');B=blueprint(P,'eucalyptus');assert B['report']['geometry_sha256']=='a29f2ffe1c912eefee487c1bc321bb20b571506de313976113ab8abeca250c0d'
    assert B['bark_field']['proof']['primary_atlas_bytes_sha256']=='6793766c01cb860b33f39cc0f1b0d81dc9d0fd2bab72160e8b5f0449fc3ac99b'
    assert B['bark_field']['proof']['neighbour_atlas_bytes_sha256']=='c79744abf5851a72b09cfdcc6aa8dd089dfc22112ac48b76ce1d4a194c09bdbc'
    prior={}
    for b in P.axes:
        if integrated_support(P,b):prior[b.id]=branch_geometry(P,'eucalyptus',B,b,prior.get(b.parent))
    q=terrain_blueprint(P,'eucalyptus');q['root_geo']={b.id:branch_geometry(P,'eucalyptus',B,b)for b in P.axes if b.role=='root'};contact=contact_proof(P,'eucalyptus',q)
    assert len(prior)==122 and len(B['ribbons'])==48 and len(B['full'])==21504
    # The original native image verifier uses both exact atlas hashes, not
    # source pixel arrays; it still reads every pixel from both packed native images.
    # All other pure inputs are serialized losslessly in native Python double repr.
    z={k:v for k,v in B.items()if k!='bark_field'};z['bark_field']={'proof':B['bark_field']['proof']}
    cache=dict(source_manifest_sha256=MANIFEST,stock_python='3.13.5',stock_numpy='2.2.4',blueprint=z,branches=prior,terrain=q,source_contact_proof=contact)
    data=(json.dumps(cache,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    assert len(data)==22913334 and H(data)=='4e9a1d1b063d074e214de451b599db91f4c06110de3a4b09ee9725220ab62bf4'
    old=src.parent/'native-author-guarded-e4/native-reopen.json';assert H(old.read_bytes())=='8d50fd3b1af7297d9f783b81936e80cbf9105963080574d18f3e28a8e9693a04'
    proof=json.loads(old.read_bytes());assert proof['verified'] and contact==proof['bark_ribbon_visibility']['actual_reopened_root_terrain']['root_grade_contact']
    return data
if __name__=='__main__':
    assert len(sys.argv)==3;p=Path(sys.argv[2]);assert p.parent.is_dir()and not p.exists()
    b=expected(Path(sys.argv[1]));
    with p.open('xb')as f:f.write(b)
    assert p.read_bytes()==b;print(len(b),H(b))
