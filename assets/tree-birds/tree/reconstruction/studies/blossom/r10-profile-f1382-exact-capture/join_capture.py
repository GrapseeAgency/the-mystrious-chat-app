"""Join the exact Yoshino original f1382 archive from verified adjacent parts."""
import hashlib,json,sys,zipfile
from pathlib import Path
from shutil import copyfileobj
root=Path(__file__).resolve().parent
if len(sys.argv)!=2:
    raise SystemExit("usage: python join_capture.py NEW_OUTPUT.meshzip")
m=json.loads((root/"manifest.json").read_text())
assert m["schema"]=="yoshino-r10-profile-stage-parts-v1" and m["frame"]==1382
assert m["bytes"]==86794357 and m["sha256"]=="d09c9958de19ba4842e87d24b9b72fe12c700fae1dacc66d70bdd464ef8e28bf"
dst=Path(sys.argv[1])
assert not dst.exists()
h=hashlib.sha256();total=0
with dst.open("xb") as out:
    for i,p in enumerate(m["parts"]):
        assert p["offset"]==total and p["name"]==f'{i:02d}-{p["sha256"]}.part'
        b=(root/p["name"]).read_bytes()
        assert len(b)==p["bytes"] and hashlib.sha256(b).hexdigest()==p["sha256"]
        assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==p["git_sha"]
        h.update(b);total+=len(b);out.write(b)
    assert total==m["bytes"] and h.hexdigest()==m["sha256"]
with zipfile.ZipFile(dst) as z: assert z.testzip() is None
print(total,h.hexdigest())
