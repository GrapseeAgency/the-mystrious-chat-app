"""New physically rooted living meadow on exact current R10C same original
scene. Build a separate actor with exact existing native wind material/clock,
not ground cover masking the root or a camera trick. Only future guarded
native author can call this. Original tree and all existing turf unchanged."""
import hashlib,inspect,json
import numpy as np
from current_meadow_stock224_replay import replay
from real_near_meadow_clumped_grass import mesh,witness

NAME='Living near meadow | established fine folded grass'
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def dig(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def protected(scene,wood,base,garden):
 src=inspect.getsource(base.protected_scene);pairs=(('def protected_scene(s,wood):','def protected_additional_meadow(s,wood):'),(' excluded={m.name for m in wood.data.materials}',' excluded={wood.data.materials[0].name,wood.data.materials[1].name}'),(' for o in sorted(s.objects,key=lambda q:q.name):',' for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name in MEADOWS:continue'))
 for a,b in pairs:need(src.count(a)==1,'exact original protected-scene source anchor');src=src.replace(a,b)
 ns=dict(vars(base),MEADOWS=(garden.OBJ,NAME));exec(compile(src,'original_R10C_plus_true_folded_native_meadow.py','exec'),ns);return ns['protected_additional_meadow'](scene,wood)
def protected_geo(scene,wood,base,garden,r4,grain):
 old=scene.objects[garden.OBJ];return {'protected_original_scene':protected(scene,wood,base,garden),'original_wood_key_positions':[dig(base.key_coords(q,len(wood.data.vertices)))for q in wood.data.shape_keys.key_blocks],'original_wood_topology':[dig(x)for x in base.topology(wood.data)],'old_exact_bark_fields':garden.bark_fields(wood),'old_exact_curvilinear_chart':r4.actual_chart(wood,garden,grain),'old_all_native_wood_material_graphs':{str(i):garden.graph_digest(m.node_tree)for i,m in enumerate(wood.data.materials)},'old_exact_native_grass':garden.meadow_witness(old),'old_exact_grass_rig_and_material':r4.grass_fixed_actor(old,base,garden)}
def apply(B,scene,spec,wood,base,garden,r4,grain,actual_readback,contactproof,stockproof):
 import bpy
 k=spec['kind'];need(np.__version__=='2.2.4'and NAME not in bpy.data.objects,'fresh additive physically rooted folded meadow')
 rows,ends=replay(B,k,spec,contactproof);need(stockproof['all_original_current_native_grass_reproduced']and stockproof['exact_new_native_mesh_witness']==witness(spec,rows,ends),'actual source physically folded meadow and earlier true root/turf envelope exact stock replay')
 old=scene.objects[garden.OBJ];state=protected_geo(scene,wood,base,garden,r4,grain);a=actual_readback;need(state['protected_original_scene']==a['original_exact_scene_state']['protected_scene']and state['original_wood_key_positions']==[q['sha256']for q in a['actual_new_native_keys']]and state['original_wood_topology']==a['original_exact_scene_state']['native_mesh_topology']and state['old_exact_bark_fields']==a['actual_native_bark_fields']and state['old_exact_curvilinear_chart']==a['actual_native_curvilinear_chart']and state['old_exact_native_grass']==a['actual_native_grass']and state['old_exact_grass_rig_and_material']==a['original_exact_scene_state']['old_meadow_fixed']and state['old_all_native_wood_material_graphs']=={n:v['graph']for n,v in a['actual_native_material_graphs'].items()},'actual current R10C root crowns/turf/materials/protection unchanged')
 V,F,C,SM,OR,E,NEAR=mesh(spec,rows,ends);m=bpy.data.meshes.new('Folded fine genuine living root-side grass R10C');m.from_pydata(V.tolist(),[],F);m.update()
 need(len(old.data.materials)==5 and len(old.modifiers)==1 and old.modifiers[0].type=='NODES','actual existing natural wind and grass material')
 for z in old.data.materials:m.materials.append(z)
 m.polygons.foreach_set('material_index',C);m.polygons.foreach_set('use_smooth',SM)
 for n,ty,v,t in ((garden.FLOW,'FLOAT_VECTOR',OR,'vector'),(garden.END,'FLOAT',E,'value'),(garden.NEAR,'FLOAT',NEAR,'value')):
  x=m.attributes.new(name=n,type=ty,domain='POINT');x.data.foreach_set(t,np.asarray(v,np.float32).reshape(-1))
 ob=old.copy();ob.name=NAME;ob.data=m
 for collection in old.users_collection:collection.objects.link(ob)
 scene.frame_set(scene.frame_current);bpy.context.view_layer.update();p=garden.meadow_witness(ob);fixed=r4.grass_fixed_actor(ob,base,garden);need(all(p[q]==v for q,v in stockproof['exact_new_native_mesh_witness'].items())and fixed==state['old_exact_grass_rig_and_material']and sorted(x.name for x in old.users_collection)==sorted(x.name for x in ob.users_collection),'actual exact new physically folded blade mesh, same native wind motion/material visibility')
 need(protected_geo(scene,wood,base,garden,r4,grain)==state,'every original actual R10C root, bark, canopy, camera/ground/turf source exact preserved')
 return {'actual_R10C_original_source_state':state,'actual_new_native_folded_meadow':{'actor':NAME,'native_mesh':p,'native_original_wind_and_material':fixed,'real_source_blade_count':len(rows),'adult_clear_source_blade_count':int(np.sum(ends>1.))},'scope':'Actual native additional true folded grass, individualized live near-root physical retirement. Old rooted shape/atlas and old turf untouched; actual independent reopen/optical proof still needed.'}
