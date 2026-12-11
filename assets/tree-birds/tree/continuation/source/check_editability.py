import bpy,json,runpy,sys
from pathlib import Path
P=Path(sys.argv[sys.argv.index('--')+1])
leaves=[o for o in bpy.context.scene.objects if o.get('kind')=='source-leaf']
a=next(o for o in leaves if o.data.users>1);others=[o for o in leaves if o!=a and o.data==a.data];b=others[0]
old=a.data;vertex=b.data.vertices[0].co.copy();oldkeys=old.shape_keys
bpy.ops.object.select_all(action='DESELECT');a.select_set(True);bpy.context.view_layer.objects.active=a
runpy.run_path(str(P/'make_leaf_unique.py'))
assert a.data!=old and b.data==old and a.data.shape_keys!=oldkeys
a.data.vertices[0].co.x+=.001
assert (b.data.vertices[0].co-vertex).length==0
(P/'single-user-editability.json').write_text(json.dumps(dict(selectedLeaf=a['source_organ_id'],otherLeaf=b['source_organ_id'],meshIndependent=True,shapeKeysIndependent=True,otherLeafVertexUnchanged=True,scope='in-memory copy/edit proof only; did not alter saved candidate'),indent=2))
