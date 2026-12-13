"""Place native transparent tree frames behind the identical profile text.
Usage: python3 source/portrait_motion.py Profiles/Maple-390x844.svg raw-frames layout-frames"""
from pathlib import Path
import json,base64,sys,re,hashlib,struct,subprocess
layout,frames,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
out.mkdir(exist_ok=True,parents=True);seq=json.loads((frames/'timeline.json').read_text())
assert len(seq)==48
def sha(b):return hashlib.sha256(b).hexdigest()
svg=layout.read_bytes()
parts=re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',svg)
assert len(parts)==3 and parts[0]==parts[2]
tpl=svg.replace(parts[1],b'__RAW_CAMERA_FRAME__')
data=[]
for i,f in enumerate(seq):
    path=frames/('maple-%03d.png'%i);raw=path.read_bytes()
    assert struct.unpack('>II',raw[16:24])==(390,844) and raw[25]==6
    tmp=out/'frame.svg';tmp.write_bytes(tpl.replace(b'__RAW_CAMERA_FRAME__',base64.b64encode(raw)))
    target=out/path.name
    subprocess.run(['inkscape',str(tmp),'--export-width=390','--export-height=844','--export-filename='+str(target)],check=True)
    data.append(dict(index=i,blender_frame=f,rgba_camera_sha256=sha(raw),layout_frame_sha256=sha(target.read_bytes())))
assert len({v['rgba_camera_sha256']for v in data})==48
(out/'timeline.json').write_text(json.dumps(seq))
(out/'plate-checks.json').write_text(json.dumps(dict(layout_sha256=sha(svg),grass_sha256=sha(base64.b64decode(parts[0])),frames=data),indent=2))
