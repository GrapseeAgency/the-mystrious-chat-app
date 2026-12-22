"""Read exact pinned capture parts and create a new standalone ZIP; no overwrite."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

TOTAL=20832595
SHA='d7bcafe0f4809748dde9a17fa31728ff1cfb74348a615cb62de697e7b727cc74'
ROOT=Path(__file__).resolve().parent
if len(sys.argv)!=2 or not sys.argv[1]:
    raise SystemExit('usage: python join_capture.py NEW_OUTPUT.meshzip')
manifest=json.loads((ROOT/'manifest.json').read_text())
entries=manifest['parts']
assert manifest['schema']=='magnolia-profile-exact-capture-parts-v1'
assert len(entries)==17
combined=bytearray()
for i, item in enumerate(entries):
    sha=item['sha256']
    assert len(sha)==64 and all(c in '0123456789abcdef' for c in sha)
    name=f'{i:02d}-{sha}.part'
    p=ROOT/name
    size=p.stat().st_size
    assert (name, len(combined))==(item['name'],item['offset'])
    assert 0<size<=1228800 and size==item['bytes']
    data=p.read_bytes()
    assert len(data)==size and sha256(data).hexdigest()==sha
    combined.extend(data)
assert len(combined)==TOTAL and sha256(combined).hexdigest()==SHA
with ZipFile(BytesIO(combined)) as pack:
    assert sum(x.file_size for x in pack.infolist())==71867186 and pack.testzip() is None
    source=json.loads(pack.read('stage.json'))
    assert (source['source_sha256'],source['frame'],source['depsgraph'])==(
        '9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7',9615,'VIEWPORT')
with Path(sys.argv[1]).open('xb') as output:
    output.write(combined)
print(TOTAL,SHA)
