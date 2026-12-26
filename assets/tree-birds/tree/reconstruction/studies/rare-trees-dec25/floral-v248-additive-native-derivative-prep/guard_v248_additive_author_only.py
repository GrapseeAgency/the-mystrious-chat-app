#!/usr/bin/env python3
"""Root-controlled distinct additive native local shade understory author.
Exactly same reviewed V24731 native author supervisor, worker and limits;
full actual independently accepted previous local source custody required,
fresh output/state only, no reopen, render, retry, or transfer.
"""
import argparse,hashlib,json,sys,importlib.util,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
from v248_prior_exact_binding import actual_prior,NEW,NEW_NAME,sha,need
SUP=ROOT/'floral-v24731-native-author-prep/guard_v24731_author_only.py'
SUP_SHA='65262eb19bcff8ff65d1217921bf1260f4ce62b8c40bc174e9771c4982009023'
PERMITS={'camellia-japonica':'ROOT_COORDINATED_FLORAL_V248_CAMELLIA_ADDITIVE_AUTHOR_ONLY','rhododendron-arboreum':'ROOT_COORDINATED_FLORAL_V248_RHODODENDRON_ADDITIVE_AUTHOR_ONLY'}
SOURCE_PINS={'derive_v248_from_verified_native.py': 'ab21284911772cd33c7cf158282a209731311f0d3838bb2f433c18aed9b310ec', 'v248_prior_exact_binding.py': '1dd0439ff0bb5902e76c469e436c826947e75e7fb95076c123374b8ff1296b04', 'v248_actual_native_inventory.py': '0e781be6fa329a16046c2644210721ca24350b7e40b1962f111c1b280deaa434', 'verify_v248_from_verified_native.py': 'db838eb677dc5bde9d765006c86d687bb5497fc66f0d24dfca48b06a4e974475', '../floral-v248-actual-shade-understory-source/native_shade_understory_v248.py': '86893eed1a077c06f03c1b802a69badc1f7dfa4f424540ea4869e3ac4ce7cf01', '../floral-v248-actual-shade-understory-source/shade_sedge_source_v248.py': '3303749dbc6363dca3af19504d84a45cc49f4ca6b2e8889cbedfb3cbd1a3ec7c', '../floral-v248-actual-shade-understory-source/v248-groundcover-readable-source-closure.json': '3bf7a1b3da8f4f7962e1a4676ec860e69d04291a22588f04ca23c6ffc41fad29'}
def pins():
 need(sha(SUP)==SUP_SHA,'unchanged reviewed original native supervisor pin mismatch')
 for name,h in SOURCE_PINS.items():
  p=(HERE/name).resolve();need(p.is_relative_to(ROOT)and p.is_file()and sha(p)==h,'exact source closure changed: '+p.name)
 ground=ROOT/'floral-v248-actual-shade-understory-source';closure=ground/'v248-groundcover-readable-source-closure.json'
 for row in json.loads(closure.read_text())['source_files']:
  p=ground/row['path'];need(p.is_file()and not p.is_symlink()and p.stat().st_size==row['bytes']and sha(p)==row['sha256'],'exact source ground proof pin changed: '+p.name)
def supervisor():
 pins();spec=importlib.util.spec_from_file_location('reviewed_native_supervisor',SUP);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(m.AS==6*1024**3 and m.FILE==96*1024**2 and m.RSS==2800*1024 and m.FLOOR==4608*1024 and m.RAW==8*1024**2 and m.WALL=={'author':240,'reopen':150}and m.NATIVE_SHA=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4','reviewed exact original CPU/memory/file/resident/wall limits changed')
 m.pins(SUP.parent)
 return m
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['author'],required=True);p.add_argument('--permit',choices=sorted(PERMITS.values()),required=True);p.add_argument('--species',choices=sorted(PERMITS),required=True)
 for n in ('prior-master-sha256','prior-stock-sha256','prior-guard-sha256','output','state'):p.add_argument('--'+n,required=True)
 a=p.parse_args();slug=a.species;root=ROOT/slug
 need(a.permit==PERMITS[slug],'exact explicit one species root-only derivative author scope required')
 out=Path(a.output).absolute();state=Path(a.state).absolute();stem=NEW+'-author'
 need(out==root/stem and state==root/(stem+'-state')and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink()and out.parent.is_dir(),'fresh exact distinct additive source/state required')
 m=supervisor();need(m.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'original native host or output floor')
 prior,rp,gp,rr,gg=actual_prior(slug,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256)
 state.mkdir(mode=0o700)
 cmd=[str(m.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(HERE/'derive_v248_from_verified_native.py'),'--','--species',slug,'--prior-master-sha256',a.prior_master_sha256,'--prior-stock-sha256',a.prior_stock_sha256,'--prior-guard-sha256',a.prior_guard_sha256,'--output',str(out)]
 try:receipt,proof=m.run(cmd,'author',state)
 finally:
  pins();m.pins(SUP.parent)
 q=out/NEW_NAME[slug];r=out/'native-source-receipt.json';need(set(x.name for x in out.iterdir())=={q.name,r.name}and q.is_file()and r.is_file()and not q.is_symlink()and not r.is_symlink(),'actual native derivative author output file roster differs')
 need(json.loads(r.read_text())==receipt and receipt['species']==slug and receipt['file']==q.name and receipt['size_bytes']==q.stat().st_size and receipt['sha256']==sha(q) and 1000000<q.stat().st_size<m.FILE and receipt['local_only']is True and receipt['remote_readback_verified']is False,'actual native distinct local author source receipt/bytes differs')
 need(receipt['actual_v248_prior_verified_clean_source_sha256']==a.prior_master_sha256 and receipt['actual_v248_prior_stock_receipt_sha256']==a.prior_stock_sha256 and receipt['actual_v248_prior_stock_guard_receipt_sha256']==a.prior_guard_sha256 and receipt['actual_existing_original_source_bytes_unchanged']and receipt['actual_exact_original_native_inventory_unchanged']and receipt['actual_original_native_scene_inventory']==receipt['actual_original_native_inventory_after_excluding_new_object'],'actual original verified local source/scene changed')
 native=receipt['actual_v248_new_rooted_grass_source'];label='rhododendron'if slug.startswith('rho')else'camellia';contractp=ROOT/'floral-v248-actual-shade-understory-source'/(label+'-v248-exact-same-bundled-understory-contract.json');c=json.loads(contractp.read_text())
 need(native['actual_source_contract_sha256']==sha(contractp)and native['actual_native_source_shape_float32_byte_hashes']==c['source_native_full_float32_stage_key_hashes'] and len(native['actual_native_source_shape_float32_byte_hashes'])==6 and native['actual_native_new_true_blades']==c['source_actual_seeded_new_blade_count'] and native['actual_native_vertices']==c['source_native_vertex_count'] and native['actual_native_faces']==c['source_native_face_count']and native['actual_native_colony_count']==c['source_actual_irregular_colony_count']and native['actual_native_rooted_tuft_count']==c['source_actual_real_tuft_count']and native['actual_source_morphology_ledger_sha256']==c['same_runtime_exact_source_genome_sha256']and native['original_old_ground_objects_not_modified'],'actual six whole native shade ground mesh float32 shape/source actor identity differs')
 for name,h in receipt['source_pins'].items():
  matches=[v for n,v in SOURCE_PINS.items()if Path(n).name==name]
  need(matches==[h],'actual exact derivative native source closure mismatch: '+name)
 need(sha(prior)==a.prior_master_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_guard_sha256,'exact prior source/stock custody changed during author')
 result=dict(species=slug,mode='author',guard_proof=proof,native_binary_sha256=m.NATIVE_SHA,unchanged_native_supervisor_sha256=SUP_SHA,actual_v248_new_native_shape_key_count=6,actual_v248_new_real_blade_count=native['actual_native_new_true_blades'],actual_v248_original_native_scene_inventory_unchanged=True,original_stock_verified_local_source_sha256=a.prior_master_sha256,original_stock_receipt_sha256=a.prior_stock_sha256,original_stock_guard_sha256=a.prior_guard_sha256,source_pins=SOURCE_PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f)) for f in out.iterdir()if f.is_file()},local_only=True,remote_readback_verified=False,author_only_not_independent_stock_or_optical=True)
 (out/'guard-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_GUARDED_NEW_SOURCE '+json.dumps(result),flush=True)
if __name__=='__main__':main()
