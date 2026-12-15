"""Verify original mature stock is excluded when the juvenile prelude is filmed."""
import bpy,hashlib,json,sys
from pathlib import Path
ledger,proof=(Path(q)for q in sys.argv[sys.argv.index('--')+1:])
d=json.loads(ledger.read_text())
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert sha==d['master_sha256']
out=[]
for pose,f in [('01',978),('04',989)]:
 s=next(c for c in bpy.data.scenes if c.name.startswith(pose))
 bpy.context.window.scene=s;s.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 picks=[r for r in d['records']if r['pose']==pose]
 hidden=[r['id']for r in picks if s.objects[r['name']].evaluated_get(g).hide_render]
 expected=[r['id']for r in picks]
 assert sorted(hidden)==sorted(expected),(pose,f,len(hidden),len(expected))
 out.append(dict(pose=pose,frame=f,selected_hidden_render=True,count=len(hidden),ids=sorted(hidden)))
proof.write_text(json.dumps(dict(master_SHA256=sha,frames=out,scope='First Wood has its own visible prelude meshes. Original mature stock is render-hidden here even if querying its unloaded mesh returns cached survey geometry.'),indent=2)+'\n')
print('Exact early render exclusion:',[(j['pose'],j['frame'],j['count'])for j in out],flush=True)
