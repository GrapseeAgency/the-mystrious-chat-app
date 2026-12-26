"""Future exact root-only V2521 additive native artist material author.
Only an actual successful independently verified V249 local source may
be used; all old geometry, actor actions/cameras/lighting and old shader
nodes exact. New native edited material only, requires independent own
stock + actual matched optical proof; no render or binary transfer here.
"""
import sys,argparse,json,hashlib,struct
from pathlib import Path
from array import array
D=Path(__file__).resolve().parent;ROOT=D.parent;M=ROOT/'floral-v2521-bark-exact-prior-editor-source';P=ROOT/'floral-v248-additive-native-derivative-prep';B=ROOT/'floral-v24731-coupled-collar-age-source';sys.path.insert(0,str(M));sys.path.insert(0,str(P));sys.path.insert(0,str(D))
from v2521_exact_prior_camellia_v249 import SPECIES,V2521_STEM,V2521_NAME,actual_prior,sha,need
from v248_actual_native_inventory import actual_old_inventory
from native_species_periderm_v2521 import add_native_species_periderm, native_previous_material_snapshot
import bpy

def float32_shape_hashes(mesh,keys):
 need(sys.byteorder=='little' and mesh.shape_keys and len(mesh.shape_keys.key_blocks)==len(keys),'exact actual old native shape key structure missing')
 blocks=mesh.shape_keys.key_blocks;h={}
 for f in keys:
  # Same native stock KeyBlock names and raw little-endian actual float32
  # coordinate byte identity. Geometry never modified by material adapter.
  k=blocks[0]if str(f)=='1'else blocks['Cambial tissue growth frame %04d'%int(f)];a=array('f',[0.])*(len(k.data)*3);k.data.foreach_get('co',a);h[str(f)]=hashlib.sha256(a.tobytes()).hexdigest()
 return h

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--species',choices=[SPECIES],required=True)
 for n in ('prior-original-sha256','prior-author-sha256','prior-author-guard-sha256','prior-clean-sha256','prior-metadata-sha256','prior-stock-sha256','prior-stock-guard-sha256','output'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output).absolute();need(out==ROOT/SPECIES/(V2521_STEM+'-author')and not out.exists()and not out.is_symlink(),'exact fresh distinct local bark material author output only')
 old,rp,gp,stock,guard=actual_prior(a.prior_original_sha256,a.prior_author_sha256,a.prior_author_guard_sha256,a.prior_clean_sha256,a.prior_metadata_sha256,a.prior_stock_sha256,a.prior_stock_guard_sha256,verify_decoded=False)
 bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False);s=bpy.context.scene;core=s.objects['Connected cambial wood | roots and scaffold'];need(s['v249_actual_selective_distal_leaf_source']and s['v249_actual_new_distal_node_count']==3 and s['v248_actual_additive_groundcover_source']and s['v248_actual_new_rooted_grass_blade_count']==8200 and s['v24731_actual_native_body_all_shape_keys_exact_source']and s['taxon']=='Camellia japonica L.','exact independently verified current cumulative private native tree source required')
 s.frame_set(s.frame_current,subframe=s.frame_subframe);inventory=actual_old_inventory(s);names=set(bpy.data.materials.keys());actions=set(bpy.data.actions.keys());oldmaterial=core.data.materials[0];snapshot=native_previous_material_snapshot(oldmaterial);body=stock['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified'];expected=body['actual_native_full_float32_body_key_hashes'];before=float32_shape_hashes(core.data,expected);need(before==expected and len(before)==56,'actual complete original native body shape bytes not equivalent to current accepted stock')
 # Pure local native actual old grass source mesh all6 keys, full raw body
 # key proof already independent. All old true ground source keys exact.
 grassobj=s.objects['Actual shade-sedge understory | rooted living blades'];gmesh=grassobj.data
 def grasskeys():
  q={}
  for k in gmesh.shape_keys.key_blocks:
   aa=array('f',[0.])*(len(k.data)*3);k.data.foreach_get('co',aa);q[k.name]=hashlib.sha256(aa.tobytes()).hexdigest()
  return q
 grass_before=grasskeys();need(len(grass_before)==6,'actual original 6 real ground shape keys absent')
 contract=add_native_species_periderm(s,SPECIES)
 s.frame_set(s.frame_current,subframe=s.frame_subframe);bpy.context.view_layer.update();after=float32_shape_hashes(core.data,expected)
 need(after==before and grasskeys()==grass_before and actual_old_inventory(s)==inventory and set(bpy.data.materials.keys())==names and set(bpy.data.actions.keys())==actions and core.data.materials[0]==oldmaterial and native_previous_material_snapshot(oldmaterial)==snapshot,'actual prior native body/grass shape bytes, scene/actions/material nodes altered outside explicit new bark chain')
 source_contract=json.dumps(contract,sort_keys=True,separators=(',',':'));contract_sha=hashlib.sha256(source_contract.encode()).hexdigest();need(oldmaterial['v252_periderm_source_contract_json']==source_contract,'actual new material source JSON scalar missing')
 s['v2521_actual_additive_periderm_source']=True;s['v2521_prior_native_master_sha256']=a.prior_clean_sha256;s['v2521_prior_native_stock_sha256']=a.prior_stock_sha256;s['v2521_prior_native_stock_guard_sha256']=a.prior_stock_guard_sha256;s['v2521_actual_native_material_source_contract_sha256']=contract_sha;s['v2521_actual_original_body_all_56_keys_and_ground_unchanged']=True
 need(sha(old)==a.prior_clean_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_stock_guard_sha256,'actual accepted prior cumulative native source custody changed')
 out.mkdir(mode=0o700);target=out/V2521_NAME;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True);need(target.is_file()and sha(old)==a.prior_clean_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_stock_guard_sha256,'new distinct native source save or exact old custody missing')
 rec=dict(species=SPECIES,file=target.name,size_bytes=target.stat().st_size,sha256=sha(target),actual_prior_native_clean_master_sha256=a.prior_clean_sha256,actual_prior_native_full_stock_sha256=a.prior_stock_sha256,actual_prior_native_stock_guard_sha256=a.prior_stock_guard_sha256,actual_native_all_56_old_body_keys_equal_current_accepted_prior=before==after==expected,actual_native_full_body_key_hashes=before,actual_native_original_ground_six_shape_key_hashes=grass_before,actual_native_original_whole_scene_inventory=inventory,actual_native_original_whole_scene_inventory_unchanged=True,actual_old_material_native_full_snapshot=snapshot,actual_new_native_periderm_shader_contract=contract,actual_new_native_periderm_source_contract_sha256=contract_sha,actual_native_original_source_bytes_preserved=True,local_only=True,remote_readback_verified=False,scope='Local distinct cumulative native Cam source bark author only. Original exact body, ground, three previous real distal leaves, old shader nodes/defaults/age curves and all object/action material inventory retained. Independent stock and actual film quality not yet proven.')
 (out/'native-source-receipt.json').write_text(json.dumps(rec,indent=2)+'\n');print('SEALED_EDITABLE_NATIVE_SOURCE '+json.dumps(rec,separators=(',',':')),flush=True)
if __name__=='__main__':main()
