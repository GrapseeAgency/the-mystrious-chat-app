"""Embed a portable portrait copy using Blender's own ID remapping.
The original portrait appended a Verge library, already self-contained but retaining
weak pointers to the authoring computer. Re-own those datablocks in this portrait,
keeping the mesh positions, placements, material identities and hierarchy intact.
Run on a fresh First Branches portrait pass with -- output.blend (different from input).
"""
import bpy,sys,hashlib,json
from pathlib import Path
import numpy as np
S=bpy.context.scene;D=bpy.data
target=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert target!=Path(D.filepath).resolve() and target.suffix=='.blend'
assert S['previous_hash']=='e6f9c998fe5c83b4982f7cb1e275a549159e732e1c7eb480f71f34fb36255e6d'
assert not D.libraries
def garden():
 bpy.context.view_layer.update()
 root=D.objects['Verge | placement only']
 result=hashlib.sha256()
 def tap(x):result.update(json.dumps(x,separators=(',',':')).encode())
 for o in sorted(root.children_recursive,key=lambda item:item.name):
  m=o.data
  tap([o.name,o.parent.name,sorted(c.name for c in o.users_collection),o.hide_render,[list(r)for r in o.matrix_world]])
  if o.type!='MESH':continue
  tap([m.name,len(m.vertices),len(m.loops),len(m.polygons),[k.name if k else '' for k in m.materials]])
  for seq,key,n,t in [(m.vertices,'co',3,'f'),(m.loops,'vertex_index',1,'i'),(m.polygons,'material_index',1,'i')]:
   a=np.empty(n*len(seq),t);seq.foreach_get(key,a);result.update(a.tobytes())
 return result.hexdigest()
before=garden();n=0
for group in (D.collections,D.meshes,D.materials):
 for item in list(group):
  ref=item.library_weak_reference
  if not ref:continue
  assert Path(ref.filepath).name=='Anuxeve-Verge-Front.blend'
  local=item.copy();name=item.name
  assert not local.library_weak_reference
  item.user_remap(local)
  group.remove(item)
  local.name=name
  n+=1
assert n==36 and before==garden()
S['verge_geometry_binding']=before
S.render.filepath='//Profile/Yoshino-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
S=bpy.context.scene;D=bpy.data
assert not D.libraries and before==garden()
print('Portable portrait: verified',n,'local data blocks and geometry',before)
