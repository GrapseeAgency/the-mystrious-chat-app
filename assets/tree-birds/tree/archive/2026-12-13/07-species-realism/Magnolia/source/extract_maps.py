"""Extract only the seven packed CC0 textures for a source rebuild, into a new folder."""
import bpy,sys,hashlib,json
from pathlib import Path
output=Path(sys.argv[sys.argv.index('--')+1]).resolve()
output.mkdir(parents=True,exist_ok=False)
meta=json.loads(Path(bpy.data.filepath).with_name('verification.json').read_text())
for im in bpy.data.images:
 if not im.packed_file:continue
 assert Path(im.name).name==im.name and im.name in meta['packed']
 data=im.packed_file.data
 assert hashlib.sha256(data).hexdigest()==meta['packed'][im.name]
 (output/im.name).write_bytes(data)
assert len(list(output.iterdir()))==7
