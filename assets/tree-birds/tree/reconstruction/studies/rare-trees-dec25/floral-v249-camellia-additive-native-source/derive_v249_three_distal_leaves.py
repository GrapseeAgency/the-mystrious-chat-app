"""Future root-only additive real three Cam young distal leaf source.
Exact local accepted original V248 whole body and actual grounded shade
understory, no existing edits, old 56 body keys and all old physical
source remain exact. Genuine new fixed branch leaves with finite
source and abscission on same terrain, no opaque transfer or render.
"""
import argparse,sys,json,hashlib,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for p in ('floral-pair-engine-v2.3-root-ribs','floral-v24-juvenile-persistence','floral-v241-juvenile-surface-seats','floral-v2421-apical-runtime-source','floral-v244-apical-evaluated-skin-source','floral-v244-integrated-physical-candidate','floral-v245-young-branch-anatomy-source','floral-v246-mature-cambial-union-source','floral-v248-additive-native-derivative-prep'):sys.path.insert(0,str(ROOT/p))
sys.path.insert(0,str(D))
from v249_actual_prior_camellia import current_accepted,SPECIES,NEW_NAME,NEW_STEM,CLEAN,STOCK,SG,sha,need
from v248_actual_native_inventory import actual_old_inventory
from native_distal_leaf_actors_v249 import source,add_native_distal_nodes,NODE_SHA,PHYS_SHA
from plant_graph import graph
from sealed_cambial_skin_v246 import SealedSkinV246
from root_refinement import RootTerrain
from surface_floor import MeshGrade
import bpy
from mathutils import Matrix,Vector,Quaternion
class SceneSubset:
 def __init__(self,s,names):self.s=s;self.names=set(names)
 @property
 def objects(self):return [o for o in self.s.objects if o.name not in self.names]
 def __getattr__(self,k):return getattr(self.s,k)
p=argparse.ArgumentParser();p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output).absolute()
need(out==ROOT/SPECIES/(NEW_STEM+'-author')and out.parent.is_dir()and not out.exists()and not out.is_symlink(),'fresh exact distinct new young native source output only')
src,rp,gp,rr,gg=current_accepted(verify_decoded=False);t0=time.monotonic()
def stage(name,**v):print('AUTHOR_STAGE '+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-t0,3),**v)),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);s=bpy.context.scene;cfg,axes,sites=graph(SPECIES);skin=SealedSkinV246(cfg,axes,SPECIES)
need(s['v248_actual_additive_groundcover_source']and s['v24731_actual_native_body_all_shape_keys_exact_source']and s['v248_actual_new_rooted_grass_blade_count']==8200 and s['taxon']==cfg['taxon'],'exact previously independently accepted current actual native scene missing')
core=s.objects['Connected cambial wood | roots and scaffold'];soil=s.objects['Rooted terrain • shade soil'];need(len(core.data.polygons)==len(skin.faces)and all(tuple(p.vertices)==f for p,f in zip(core.data.polygons,skin.faces)),'actual complete rooted body source topology differs')
s.frame_set(s.frame_current,subframe=s.frame_subframe);older=actual_old_inventory(s);old_names=set(o.name for o in s.objects);old_materials=set(m.name for m in bpy.data.materials);old_actions=set(a.name for a in bpy.data.actions)
nodes,phys=source();terrain=RootTerrain(cfg,axes);grid=terrain.grid();need(len(soil.data.vertices)==len(grid)**2,'actual native same exact soil grade grid absent')
grade=MeshGrade(grid,[tuple(v.co)for v in soil.data.vertices]);leafc=s.collection.children['02 • evergreen distal organs'];environment=s.collection.children['04 • rooted garden floor']
new=add_native_distal_nodes(bpy,s,core,cfg,axes,nodes,leafc,environment,grade,terrain,Matrix,Vector,Quaternion,skin)
newnames=sorted(o.name for o in new['supports']+new['attached']+new['fallen']);need(len(newnames)==9 and not set(newnames)&old_names,'actual distinct source actor roster differs')
s.frame_set(older['original_frame_current'],subframe=older['original_frame_subframe']);after=actual_old_inventory(SceneSubset(s,newnames))
need(after==older and set(o.name for o in s.objects)==old_names|set(newnames)and {m.name for m in bpy.data.materials}==old_materials and old_actions.issubset({a.name for a in bpy.data.actions}),'actual original whole source scene/material/animation inventory changed')
keys=sum(v['source_support_samples']for v in new['physical_limit_surface_track_proof'].values());need(keys==546,'actual independently source-proved new fixed branch key count differs')
d=dict(species=SPECIES,nodes=nodes,source_existing_branch_axes=sorted({n['source_axis']for n in nodes}));canon=json.dumps(d,sort_keys=True,separators=(',',':'));ledgerhash=hashlib.sha256(canon.encode()).hexdigest()
txt=bpy.data.texts.new('V249 true distal leaf node ledger.json');txt.use_module=False;txt.from_string(json.dumps(d,indent=1,sort_keys=True));need(json.dumps(json.loads(txt.as_string()),sort_keys=True,separators=(',',':'))==canon,'actual new fixed anatomical source JSON Text differs')
s['v249_actual_selective_distal_leaf_source']=True;s['v249_actual_prior_source_sha256']=CLEAN;s['v249_actual_prior_stock_sha256']=STOCK;s['v249_actual_prior_stock_guard_sha256']=SG;s['v249_actual_new_distal_node_count']=3;s['v249_actual_new_distal_support_sample_count']=keys;s['v249_actual_new_distal_ledger_sha256']=ledgerhash;s['v249_actual_node_source_sha256']=NODE_SHA;s['v249_actual_prior_physical_source_sha256']=PHYS_SHA
s['v249_actual_original_whole_scene_inventory_sha256']=older['actual_object_roster_sha256']
stage('new_three_true_native_existing_branch_seats_and_leaf_falls',actual_new_leaf_nodes=3,actual_new_distinct_actors=9,actual_real_support_key_rows=keys,actual_original_scene_objects=older['original_objects'])
need(sha(src)==CLEAN and sha(rp)==STOCK and sha(gp)==SG,'actual accepted previous source changed')
out.mkdir(mode=0o700);target=out/NEW_NAME;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True)
need(target.is_file()and sha(src)==CLEAN and sha(rp)==STOCK and sha(gp)==SG,'actual native distinct source absent or old custody changed')
receipt=dict(species=SPECIES,scope='Actual local editable V249 three selective physically fixed young branch leaves only. Original actual V248 tree/grass/material/action inventory retained, future native independent new leaf/optical source still pending.',file=target.name,size_bytes=target.stat().st_size,sha256=sha(target),actual_prior_full_native_master_sha256=CLEAN,actual_prior_native_stock_sha256=STOCK,actual_prior_native_stock_guard_sha256=SG,actual_original_native_inventory=older,actual_original_native_inventory_after_excluding_nine_new_actors=after,actual_original_whole_native_inventory_unchanged=True,actual_new_distal_actor_names=newnames,actual_new_distal_individual_leaf_count=3,actual_new_distal_support_sample_count=keys,actual_new_distal_finite_donor_vertex_counts=[len(o.data.vertices)for o in new['attached']],actual_new_distal_exact_node_ledger_sha256=ledgerhash,actual_new_distal_source_node_sha256=NODE_SHA,actual_new_distal_source_physical_candidate_sha256=PHYS_SHA,actual_existing_original_source_bytes_unchanged=True,local_only=True,remote_readback_verified=False)
(out/'native-source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SEALED_EDITABLE_NATIVE_SOURCE '+json.dumps(receipt,separators=(',',':')),flush=True)
