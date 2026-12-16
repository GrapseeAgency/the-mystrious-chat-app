# Optional resource-saving step: remove only non-rendering dormant objects from a transient copy.
import bpy
D=bpy.data
s=bpy.context.scene
s.frame_set(726)
hidden=set(next(c for c in D.collections if c.name.startswith('90  /')).all_objects)
hidden.update(o for o in s.objects if o.hide_render and o.type=='MESH')
print('Removed dormant objects',len(hidden),flush=True)
D.batch_remove(ids=list(hidden))
D.orphans_purge(do_recursive=True)
s.render.use_persistent_data=False
s.cycles.max_bounces=2
