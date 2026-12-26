"""Future root-only distinct additive local V248 native source derivative.
Starts only from the exact fully independently accepted V24731 local clean
native source. Adds a single genuine physically rooted animated shade grass
mesh; all actual older objects, cameras and original root/tissue retained.
No render, no source overwrite, no transfer. Root guard required.
"""
import sys,argparse,json,hashlib,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;GROUND=ROOT/'floral-v248-actual-shade-understory-source';ENGINE=ROOT/'floral-pair-engine-v2.3-root-ribs'
sys.path.insert(0,str(ENGINE));sys.path.insert(0,str(GROUND));sys.path.insert(0,str(HERE))
from v248_prior_exact_binding import actual_prior,NEW,NEW_NAME,sha,need
from v248_actual_native_inventory import actual_old_inventory
from plant_graph import graph,SPECIES
from native_shade_understory_v248 import make_native_understory,source_contract,OBJECT
import bpy
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=SPECIES);p.add_argument('--prior-master-sha256',required=True);p.add_argument('--prior-stock-sha256',required=True);p.add_argument('--prior-guard-sha256',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);slug=a.species
out=Path(a.output).absolute();expected_out=ROOT/slug/(NEW+'-author')
need(out==expected_out and out.parent.is_dir() and not out.exists()and not out.is_symlink(),'exact fresh separate V248 local author output path required')
prior,rp,gp,rr,gg=actual_prior(slug,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256)
t0=time.monotonic()
def stage(name,**metrics):
 print('AUTHOR_STAGE '+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-t0,3),**metrics)),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(prior),load_ui=False,use_scripts=False)
s=bpy.context.scene;cfg,axes,sites=graph(slug);need(s['taxon']==cfg['taxon'] and str(s['revision']).startswith('V2.4.7.3.1 actual coupled living juvenile cambium and source owner continuity candidate')and s['v24731_actual_native_body_all_shape_keys_exact_source']and not s.objects.get(OBJECT),'exact previous source scene and fresh additive candidate expected')
s.frame_set(s.frame_current,subframe=s.frame_subframe);old=actual_old_inventory(s);existing_names=set(o.name for o in s.objects);existing_materials=set(m.name for m in bpy.data.materials);environment=s.collection.children['04 • rooted garden floor']
doc=source_contract(slug);need(doc['source_actual_seeded_new_blade_count']==(9400 if slug.startswith('rho')else 8200),'exact new real source botanical population differs')
def add_obj(name,data,coll):
 o=bpy.data.objects.new(name,data);coll.objects.link(o);return o
stage('exact_prior_fully_verified_local_scene_loaded',original_objects=old['original_objects'])
grass,proof=make_native_understory(bpy,cfg,axes,slug,add_obj,environment,stage)
# Evaluate old existing scene at exactly original stored frame only. It
# restores the new true grass clock to the existing saved season without
# changing any former source object, original camera, timing or geometry.
s.frame_set(old['original_frame_current'],subframe=old['original_frame_subframe'])
after=actual_old_inventory(s,OBJECT)
need(after==old and set(o.name for o in s.objects)==existing_names|{OBJECT}and existing_materials.issubset(set(m.name for m in bpy.data.materials))and len(bpy.data.materials)==len(existing_materials)+3 and grass.name==OBJECT,'existing original native scene inventory changed rather than a single additive real plant mesh')
s['v248_actual_additive_groundcover_source']=True;s['v248_actual_prior_verified_clean_source_sha256']=a.prior_master_sha256;s['v248_actual_prior_stock_receipt_sha256']=a.prior_stock_sha256;s['v248_actual_prior_stock_guard_receipt_sha256']=a.prior_guard_sha256
s['v248_exact_original_native_object_roster_sha256']=old['actual_object_roster_sha256'];s['v248_actual_new_rooted_grass_source_contract_sha256']=proof['actual_source_contract_sha256'];s['v248_actual_new_rooted_grass_blade_count']=proof['actual_native_new_true_blades'];s['v248_actual_original_root_soil_grass_camera_preserved']=True
s['v248_habitat_scope']='Native editable genuine low individually rooted shade graminoid surfaces, asynchronous developmental/partial seasonal senescence; no old root/soil/grass, tree, camera, exterior or flower modification. No optical/app acceptance.'
stage('exact_original_scene_inventory_plus_single_new_native_plant',original_objects=old['original_objects'],new_mesh_vertices=proof['actual_native_vertices'])
need(sha(prior)==a.prior_master_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_guard_sha256,'prior immutable local source custody changed before save')
out.mkdir(mode=0o700);target=out/NEW_NAME[slug];need(not target.exists(),'fresh distinct native derivative only')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True)
need(target.is_file()and target.stat().st_size>1000000 and sha(prior)==a.prior_master_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_guard_sha256,'new local derivative save or original custody changed')
receipt=dict(species=slug,taxon=cfg['taxon'],scope='Actual local native editable derivative source only. Same exact prior independently read back body receipt; new true grass geometry independently stock/pixel result still pending. No remote transfer.',file=target.name,size_bytes=target.stat().st_size,sha256=sha(target),actual_v248_prior_verified_clean_source_sha256=a.prior_master_sha256,actual_v248_prior_stock_receipt_sha256=a.prior_stock_sha256,actual_v248_prior_stock_guard_receipt_sha256=a.prior_guard_sha256,actual_original_native_scene_inventory=old,actual_original_native_inventory_after_excluding_new_object=after,actual_exact_original_native_inventory_unchanged=True,actual_v248_new_rooted_grass_source=proof,actual_existing_original_source_bytes_unchanged=True,source_pins={q.name:sha(q)for q in (Path(__file__),HERE/'v248_prior_exact_binding.py',HERE/'v248_actual_native_inventory.py',GROUND/'native_shade_understory_v248.py',GROUND/'shade_sedge_source_v248.py',GROUND/'v248-groundcover-readable-source-closure.json')},local_only=True,remote_readback_verified=False)
(out/'native-source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SEALED_EDITABLE_NATIVE_SOURCE '+json.dumps(receipt,separators=(',',':')),flush=True)
