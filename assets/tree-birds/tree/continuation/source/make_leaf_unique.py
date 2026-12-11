"""Blender text-editor utility: select leaf organ objects, Run Script.
Copies original mesh and shape keys per selected organ without changing appearance.
Editing one unique mesh afterward does not edit other leaf objects.
"""
import bpy
selected=[o for o in bpy.context.selected_objects if o.get("kind")=="source-leaf"]
for obj in selected:
 old=obj.data
 obj.data=old.copy()
 obj.data.name="Unique editable leaf "+obj["source_organ_id"]
 assert obj.data is not old
 if old.shape_keys:assert obj.data.shape_keys is not old.shape_keys
 obj["independent_mesh_editing"]=True
print("Made",len(selected),"leaf meshes individually editable; transforms/IDs unchanged")
