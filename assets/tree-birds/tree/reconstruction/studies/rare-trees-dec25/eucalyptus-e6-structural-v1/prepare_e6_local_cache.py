"""E6 pure exact source cache, root-local only, no native operation/transfer.
Installs the exact pre-reviewed float32 crest and rind curl arrays and phase
weather bytes into one new local folder. Requires original proof equality.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import e6_surface as E
def H(b):return hashlib.sha256(b).hexdigest()
def build(cache,expected):
    S,g,root,curl,role,A,B,q=E.derive(cache);exp=json.loads(Path(expected).read_bytes())
    assert json.loads(json.dumps(q))==exp and E.disk(expected)=='e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57'
    payloads={'root-full.f32':E.f32(root),'rind-curls.f32':E.f32(curl),'phase-primary.raw':A.tobytes(),'phase-neighbor.raw':B.tobytes()}
    assert len(payloads['root-full.f32'])==22913*3*4 and len(payloads['rind-curls.f32'])==48*902*3*4
    assert H(payloads['root-full.f32'])==q['root']['new_root_full_sha256']
    assert [H(E.f32(x))for x in curl]==[z['actual_new_curl_key_sha256']for z in q['peels']]
    assert [H(payloads[k])for k in ('phase-primary.raw','phase-neighbor.raw')]==[q['pigment']['new_primary_sha256'],q['pigment']['new_neighbor_sha256']]
    receipt=dict(scope='Exact root-local E6 source cache, no native scene or transfer.',source_E5_cache_sha256=E.E5_CACHE,source_E6_pure_proof_sha256=E.disk(expected),files=[dict(name=n,bytes=len(b),sha256=H(b))for n,b in sorted(payloads.items())])
    return payloads,receipt
if __name__=='__main__':
    assert len(sys.argv)in (3,4);cache,proof=map(Path,sys.argv[1:3]);p,q=build(cache,proof);raw=(json.dumps(q,sort_keys=True,indent=2)+'\n').encode();print(raw.decode(),end='');print('receipt_sha256',H(raw))
    if len(sys.argv)==4:
        d=Path(sys.argv[3]);assert d.parent.is_dir()and not d.exists()and not d.is_symlink();d.mkdir(mode=0o700)
        for n,b in p.items():
            dest=d/n
            with dest.open('xb')as f:f.write(b)
            assert E.disk(dest)==H(b)
        with(d/'cache-receipt.json').open('xb')as f:f.write(raw)
        assert E.disk(d/'cache-receipt.json')==H(raw)
