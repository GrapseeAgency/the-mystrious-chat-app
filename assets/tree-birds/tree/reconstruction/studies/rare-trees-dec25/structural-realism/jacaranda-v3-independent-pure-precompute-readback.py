from pathlib import Path
import hashlib,json,sys,zipfile,re
import numpy as np
base=Path(sys.argv[1]);stem=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'
out=stem/'jacaranda-v3-offline-precompute-attempt1'
pre=out/'structural-precompute-receipt.json';archive=out/'corrected-native-ring-arrays.npz';log=stem/'jacaranda-v3-offline-precompute-attempt1.supervised.log'
prior=base/'cerrado-jacaranda-study/v2-clean-native-source/cerrado-jacaranda-native-v2-dry-living-crown.blend'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
assert 'Pure offline precompute released' in log.read_text()
for p in (pre,archive,prior,prior.with_suffix('.author.json')):assert p.is_file()and not p.is_symlink()
r=json.loads(pre.read_text());a=json.loads(prior.with_suffix('.author.json').read_text())
assert r['slug']=='cerrado-jacaranda-study'
assert r['source_master_sha256']==sha(prior)=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert r['source_author_sha256']==sha(prior.with_suffix('.author.json'))=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
assert r['source_kernel_sha256']==sha(stem/'living_structural_axes.py')=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
assert r['precompute_script_sha256']==sha(stem/'precompute_structural_native_keys.py')=='965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a'
assert r['array_archive_filename']==archive.name and r['array_archive_sha256']==sha(archive) and r['array_archive_bytes']==archive.stat().st_size
assert r['original_axes']==802 and r['original_stored_key_blocks']==31427 and len(r['axes'])==802
W=a['stable_axis_history'];assert len(W)==802
z=zipfile.ZipFile(archive)
expected={f'axis_{i:04d}_{kind}'for i in range(802)for kind in ('dates','rings')}
assert len(z.namelist())==1604 and set(z.namelist())=={n+'.npy'for n in expected}
z.close()
maxv=0.;count=0;raw=0;depth={};coords=0
with np.load(archive,allow_pickle=False)as x:
 assert set(x.files)==expected
 for i,(q,w) in enumerate(zip(r['axes'],W)):
  assert q['axis']==i and q['native_object']==w['native_object'] and q['parent']==w['parent'] and q['station']==w['parent_station']
  d=0 if i==0 else depth[w['parent']]+1;depth[i]=d
  f=x[f'axis_{i:04d}_dates'];v=x[f'axis_{i:04d}_rings']
  assert f.dtype==np.dtype('<i4')and v.dtype==np.dtype('<f4')and f.ndim==1
  assert tuple(v.shape)==tuple(q['shape'])==(len(f),13 if d<=2 else 9,11 if d<=1 else 7,3)
  assert np.array_equal(f,q['frames'])and np.all(np.diff(f)>0)and f[0]==1 and f[-1]<=840
  assert h(f.tobytes())==q['date_bytes_sha256'] and h(v.tobytes())==q['corrected_coordinate_bytes_sha256']
  assert re.fullmatch('[0-9a-f]{64}',q['exact_old_coordinate_bytes_sha256'])
  assert np.isfinite(v).all()
  count+=len(f);raw+=f.nbytes+v.nbytes;coords+=v.size;maxv=max(maxv,float(np.abs(v).max()))
assert count==31427
g=r['key_space_geometry_checks']
assert g['root_middle_exposed']>=4 and g['root_distal_buried']>=5 and g['maximum_parent_surface_gap_m']<.035
print(json.dumps(dict(scope='Independent actual receipt and all 1604 exact NPZ member read-only check; no native launch, no visual claim.',receipt_sha256=sha(pre),receipt_bytes=pre.stat().st_size,archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,actual_axes=802,actual_key_blocks=count,all_1604_zip_members_exact=True,all_corrected_coordinate_and_date_hashes_match_receipt=True,all_ancestor_station_owner_names_match_actual_prior_author=True,active_source_keys_geometry_checks=g,total_raw_array_bytes=raw,total_float_coordinate_count=coords,maximum_coordinate_abs_m=maxv),indent=2),flush=True)
