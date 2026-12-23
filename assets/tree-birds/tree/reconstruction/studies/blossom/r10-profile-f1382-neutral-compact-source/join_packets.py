import hashlib, json, sys
from pathlib import Path
root=Path(__file__).resolve().parent
m=json.loads((root/'manifest.json').read_text())
assert m['schema']=='yoshino-f1382-neutral-source-parts-v1' and m['frame']==1382
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
for p in m['packets']:
    data=bytearray()
    for part in p['parts']:
        assert len(data)==part['offset']
        b=(root/part['name']).read_bytes()
        assert len(b)==part['bytes'] and hashlib.sha256(b).hexdigest()==part['sha256']
        data.extend(b)
    assert len(data)==p['bytes'] and hashlib.sha256(data).hexdigest()==p['sha256']
    with (out/p['name']).open('xb') as f: f.write(data)
    print(p['name'],len(data),p['sha256'])
