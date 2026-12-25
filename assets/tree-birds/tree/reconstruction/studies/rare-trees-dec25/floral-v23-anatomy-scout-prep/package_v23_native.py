"""Pure metadata-safe transport after an actual guarded V2.3 author success.
No Blender, native job, source mutation, network or PC/Library. The authored
master hash must be supplied from the exact actual parent-approved receipt.
"""
import argparse,ast,hashlib,json,subprocess,sys,re,io
from pathlib import Path
import zstandard as z
HERE=Path(__file__).resolve().parent;ENGINE=HERE.parent/'floral-pair-engine-v2.3-root-ribs'
GUARD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
CLEANER_SHA='7ac9097648fa343b19fb78a11d99e2ce915c06b2343d68dbab7ddcac7637f07b'
NATIVE_SHA='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
NAMES={'camellia-japonica':'Camellia-Japonica-Winter-Rose-v2.3-Root-Ribs.blend','rhododendron-arboreum':'Rhododendron-Arboreum-Crimson-Corymb-v2.3-Root-Ribs.blend'}
PART=6*1024**2;FILE=96*1024**2;RAW=256*1024**2
PRIVATE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def safe_json(p):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<1024*1024,'missing/oversize safe receipt');b=p.read_bytes();need(not any(x in b for x in PRIVATE),'private path marker in receipt');return json.loads(b)

def source_pins():
 p=ENGINE/'guard_native_author.py';need(sha(p)==GUARD_SHA and sha(ENGINE/'neutralize_factory_dir_v23.py')==CLEANER_SHA,'unreviewed guard or metadata cleaner')
 tree=ast.parse(p.read_text());rows=[ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in x.targets)];need(len(rows)==1,'exact guard source pins absent')
 for n,h in rows[0].items():need(sha(ENGINE/n)==h,'changed exact source file')
 return rows[0]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--species',choices=sorted(NAMES),required=True);p.add_argument('--workspace',type=Path,required=True);p.add_argument('--actual-author-sha',required=True);p.add_argument('--author-receipt-sha',required=True);p.add_argument('--author-guard-receipt-sha',required=True);a=p.parse_args()
 root=a.workspace;need(root.is_dir() and root.name==a.species and all(re.fullmatch('[0-9a-f]{64}',x) for x in (a.actual_author_sha,a.author_receipt_sha,a.author_guard_receipt_sha)),'exact species/actual author pins required')
 name=NAMES[a.species];origin=root/'native-v23-root-ribs';src=origin/name;rp=origin/'native-source-receipt.json';gp=origin/'guard-receipt.json';clean=root/'native-v23-root-ribs-clean';parts=root/'native-v23-root-ribs-clean-parts';manifest=root/'v23-native-portable-preservation-manifest.json';need(not any(x.exists() for x in (clean,parts,manifest)),'fresh outputs only; retain originals and partials')
 pins=source_pins();need(src.is_file() and not src.is_symlink() and 1000<src.stat().st_size<FILE and sha(src)==a.actual_author_sha,'exact native source absent or changed');need(sha(rp)==a.author_receipt_sha and sha(gp)==a.author_guard_receipt_sha,'exact actual receipts differed');r=safe_json(rp);g=safe_json(gp);proof=g['guard_proof'];w=proof['guard']
 need(r['file']==name and r['size_bytes']==src.stat().st_size and r['sha256']==a.actual_author_sha and r['root_contact_grid_nodes']==129*129 and r['v23_root_rib_source'] is True and r['grounded_litter_shells']>0 and r['curved_local_grass_blades']>0 and r['connected_cambial_skin']['boundary_edges']==0 and r['connected_cambial_skin']['connected_components']==1,'actual V2.3 author receipt identity mismatch')
 need(g['species']==a.species and g['mode']=='author' and g['native_binary_sha256']==NATIVE_SHA and g['source_pins']==pins and g['output_files'][name]=={'bytes':src.stat().st_size,'sha256':a.actual_author_sha} and g['output_files']['native-source-receipt.json']=={'bytes':rp.stat().st_size,'sha256':a.author_receipt_sha},'actual guard author provenance mismatch')
 need(proof['rc']==0 and 0<proof['seconds']<240 and proof['peak_rss_kib']<2800*1024 and proof['min_host_kib']>=4608*1024 and len(set(w['cpus']))==2 and w['as_bytes']==6*1024**3 and w['file_bytes']==FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual author guard bounds did not pass')
 # Exact previous strict neutralization of only verified factory UI dir value.
 subprocess.run([sys.executable,'-I','-B',str(ENGINE/'neutralize_factory_dir_v23.py'),'--input',str(src),'--sha256',a.actual_author_sha,'--output-dir',str(clean)],check=True)
 cp=clean/name;mp=clean/'metadata-neutralization-receipt.json';meta=safe_json(mp);need(meta['source_sha256']==a.actual_author_sha and meta['derivative_sha256']==sha(cp) and meta['derivative_bytes']==cp.stat().st_size and cp.stat().st_size<FILE and meta['raw_equal_outside_exact_value'] and meta['private_path_scan_clear'] and meta['original_retained'],'exact clean metadata-only output proof failed')
 parts.mkdir(mode=0o700);rows=[];reassembled=bytearray()
 with cp.open('rb') as f:
  for i in range(1,1+FILE//PART):
   chunk=f.read(PART)
   if not chunk:break
   p=parts/(name+'.part-%03d'%i)
   with p.open('xb') as o:o.write(chunk)
   b=p.read_bytes();need(b==chunk and len(b)<=PART,'ordered part exact readback mismatch');rows.append(dict(file=p.name,size_bytes=len(b),sha256=sha(p)));reassembled.extend(b)
  need(not f.read(1),'clean source exceeds transport bound')
 whole=hashlib.sha256(reassembled).hexdigest();need(len(reassembled)==cp.stat().st_size and whole==meta['derivative_sha256'] and bytes(reassembled)==cp.read_bytes(),'ordered source reassembly mismatch')
 h=hashlib.sha256();nr=0
 with z.ZstdDecompressor().stream_reader(io.BytesIO(reassembled)) as reader:
  while True:
   d=reader.read(1024*1024)
   if not d:break
   nr+=len(d);need(nr<=RAW,'decoded source cap');h.update(d)
 need(nr==meta['derivative_raw_bytes'] and h.hexdigest()==meta['derivative_raw_sha256'],'reassembled full decoded source mismatch')
 pm=parts/'scene-parts.manifest.json';pm.write_text(json.dumps(dict(species=a.species,format='consecutive raw bytes; concatenate in numeric order without decoding',file=name,size_bytes=len(reassembled),sha256=whole,parts=rows,local_reassembly_sha256=whole,reassembled_decoded_bytes=nr,reassembled_decoded_sha256=h.hexdigest(),reassembled_decode_matches_exact_clean_derivative=True,scope='Exact metadata-neutral editable Blender source parts; local full reassembly/decode verified, remote read-back and independent native reopen still pending.'),indent=2)+'\n')
 need(sha(src)==a.actual_author_sha and sha(rp)==a.author_receipt_sha and sha(gp)==a.author_guard_receipt_sha,'original native proof changed')
 safe=[rp,gp,mp,*sorted(parts.iterdir())];result=[dict(file=p.relative_to(root.parent).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in safe]
 manifest.write_text(json.dumps(dict(scope='Exact safe author receipts and ordered raw parts of metadata-neutral master, full local byte and decoded equality; no native reopen or render',files=result),indent=2)+'\n');print(json.dumps(dict(species=a.species,clean_file=name,clean_bytes=cp.stat().st_size,clean_sha256=whole,preservation_manifest=manifest.name,preservation_manifest_sha256=sha(manifest),parts=len(rows))))
if __name__=='__main__':main()
