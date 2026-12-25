"""D5.1 deterministic source cache; no native open/render/transfer.
Move only expensive pure geometry, terrain and exact bark-field reference rows
outside fixed 75s native slot. Separate exact source, earlier masters immutable.
"""
import sys,hashlib,json,time
from pathlib import Path
import numpy as np
MANIFEST='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98'
OLD='b0255ed1b030fde0a557ba6a2c5248c56e875c7a3317899c9f33660ee877a1eb'
def H(b):return hashlib.sha256(b).hexdigest()
def expected(src):
    assert sys.version_info[:3]==(3,13,5) and np.__version__=='2.2.4'
    src=Path(src);m=src/'checks/source-checkpoint.json';assert H(m.read_bytes())==MANIFEST
    a=json.loads(m.read_bytes());assert len(a['paths'])==12
    for x in a['paths']:
        p=Path(x['path']);assert not p.is_absolute()and '..'not in p.parts
        q=src/p;assert q.is_file()and not q.is_symlink()and q.stat().st_size==x['bytes']and H(q.read_bytes())==x['sha256']
    sys.dont_write_bytecode=True;sys.path.insert(0,str(src/'Source'))
    from architecture import build
    from continuity_wood import blueprint,integrated_support,branch_geometry
    from root_ground import terrain_blueprint,contact_proof
    import spruce_bark_maturity as SB
    P=build('spruce');B=blueprint(P,'spruce');assert len(P.axes)==3110 and B['report']['geometry_sha256']=='65421a994fa57605676a74f84980d86cf3ec974c4e7f773517891e816e90cd5f'
    prior={};bark={'trunk':SB.fields_trunk(P,B),'support':{}}
    for b in P.axes:
        if integrated_support(P,b):
            q=branch_geometry(P,'spruce',B,b,prior.get(b.parent));prior[b.id]=q
            bark['support'][b.id]=SB.fields_support(P,b,q,b.parent in prior)
    assert len(prior)==len(bark['support'])==281 and not B['ribbons']
    q=terrain_blueprint(P,'spruce');q['root_geo']={b.id:branch_geometry(P,'spruce',B,b)for b in P.axes if b.role=='root'}
    contact=contact_proof(P,'spruce',q)
    old=src.parent/'native-author-guarded-d5-1/native-reopen.json';assert H(old.read_bytes())==OLD
    proof=json.loads(old.read_bytes());assert proof['verified'] and contact==proof['structural_realism']['actual_reopened_root_terrain']['root_grade_contact']
    x=dict(source_manifest_sha256=MANIFEST,stock_python='3.13.5',stock_numpy='2.2.4',blueprint=B,branches=prior,terrain=q,source_contact_proof=contact,source_bark_fields=bark)
    data=(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    assert len(data)==23068128 and H(data)=='8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801'
    return data
if __name__=='__main__':
    assert len(sys.argv)==3;p=Path(sys.argv[2]);assert p.parent.is_dir()and not p.exists()
    z=expected(Path(sys.argv[1]));
    with p.open('xb')as f:f.write(z)
    assert p.read_bytes()==z;print(len(z),H(z))
