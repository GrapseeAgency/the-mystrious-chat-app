"""One exact local D5.1 f43 juvenile-root optical plan after successful clean
stock reopen. Existing scene source, no native launch, no binary transfer.
"""
import sys,json,hashlib
from pathlib import Path
BASE=Path('/workspace/shared/rare-trees-dec25')
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def make(folder,clean_proof_sha):
    b=BASE;folder=Path(folder);assert folder.parent.resolve()==b and folder.is_dir()and not folder.is_symlink()
    prov={}
    def pin(s,h):
        q=Path(s);assert not q.is_absolute()and '..'not in q.parts
        p=b/q;assert p.is_file()and not p.is_symlink()and H(p)==h;prov[s]=h;return p
    code={}
    for n,h in [('render_structural_scout.py','1567c6b86a8d869295656118abdbb69d52da1aac07e9420af124d76abb2c8cbd'),('guarded_structural_scout.sh','fc512c1e0c70f012b746209f6c361892915b41039a7e7afd703eeda591c048ae'),('archive_structural_scout.py','d481991288c8e6762c7397bdb847a6af61f34a837c21bbcdf5fa2950960fa16a'),('spruce_d51_optics.py','131aeb75c07a26916ecb6fbba2455731a1f4007bad6481c573de5d41458aea2f')]:
        p=folder/n;assert p.is_file()and not p.is_symlink()and H(p)==h;code[n]=h
    pin('eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py','bd636bc8dc12916bcdd62019162728bdc0271cd308f24ba50338922bb94a8a43')
    pin('eucalyptus-d-grounded-film-first-v1/safe_native_png.py','62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941')
    pin('no_network_official_blender_432_exec.py','63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd')
    clean='colorado-blue-spruce/clean-derivative-d5-1/Colorado-Blue-Spruce-Native-D5-1.blend';cs='ca6a77d83f63a0509f719192b825d6027e07dfd3284691b430a63143587f5240';assert pin(clean,cs).stat().st_size==24209925
    original='colorado-blue-spruce/native-author-guarded-d5-1/Colorado-Blue-Spruce-Native-D5-1.blend';os='e49b3e6f26aa4664650d5c880183b21e404370d015106aa229f032aaf3528875';assert pin(original,os).stat().st_size==24210876
    metadata='colorado-blue-spruce/clean-derivative-d5-1/metadata-derivative-receipt.json';m=json.loads(pin(metadata,'8f83107ee0c31b7ed698c920264ff588e4a7061bb0f6735321cb91b9a6ade3c4').read_bytes())
    assert m['source_sha256']==os and m['target_sha256']==cs and m['all_other_decoded_bytes_equal']and m['all_other_151_compressed_frames_equal']and m['original_verified_unchanged']
    original_reopen='colorado-blue-spruce/native-author-guarded-d5-1/native-reopen.json';o=json.loads(pin(original_reopen,'b0255ed1b030fde0a557ba6a2c5248c56e875c7a3317899c9f33660ee877a1eb').read_bytes())
    clean_reopen='colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/reopen-clean.json';a=json.loads(pin(clean_reopen,clean_proof_sha).read_bytes())
    assert a['verified']and a['sha256']==cs and a['exact_bytes']==24209925 and o['verified']and o['sha256']==os
    assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in o.items()if k not in ('sha256','exact_bytes')}
    mf='colorado-blue-spruce/revision-d5-1/checks/source-checkpoint.json';ms='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98';p=pin(mf,ms);x=json.loads(p.read_bytes());assert len(x['paths'])==12
    for q in x['paths']:
        f=p.parent.parent/q['path'];assert pin(f.relative_to(b).as_posix(),q['sha256']).stat().st_size==q['bytes']
    expected=(folder/'d51-expected-geometry.json').relative_to(b).as_posix();ex=json.loads(pin(expected,'1f50b1db1604204a359ab865ac429d2de5bcb8c4e41657851e1d2c8a3717076d').read_bytes())
    assert ex['source_manifest_sha256']==ms and ex['source_stock_geometry_sha256']==a['structural_realism']['static_blueprint']['geometry_sha256'] and len(ex['native_expected_bark_fields']['supports'])==281
    assert a['structural_realism']['local_skin_age_and_radius']['actual_fine_wood_meshes_checked']==2829 and a['linked_distal_shoot_objects']==5488
    ref='colorado-blue-spruce/native-official-film-first-d2-v1/film-0203-0001/native-exposures.jsonl';pin(ref,'e159c7da058e5bafc5b9dc8baf93185332615e88eb08d4ed6a8ae3b635870775')
    src=dict(native_path=clean,native_sha256=cs,native_bytes=24209925,independent_reopen=clean_reopen,metadata=metadata,original_independent_reopen=original_reopen,source_manifest=mf,source_manifest_sha256=ms,expected_geometry=expected,d2_reference_receipt=ref)
    cfg=dict(source_timeline=[1,696,24],source_raster=[540,1040,100],source_exposure_ev=.56,scout_exposure_ev=.56,source_view_transform='AgX',source_look='AgX - Medium High Contrast',samples=16,denoising='OPENIMAGEDENOISE CPU',native_seed=579,source_geometry_material_lights_and_clocks_untouched=True)
    rt=dict(version='4.3.2',build_hash='32f5fdce0a0a',binary_sha256='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4',oidn={'lib/libOpenImageDenoise.so.2.3.0':'008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8','lib/libOpenImageDenoise_core.so.2.3.0':'09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64','lib/libOpenImageDenoise_device_cpu.so.2.3.0':'5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c'})
    return dict(kind='spruce',scope='One actual local D5.1 f43 young bark/root check after exact clean independent native proof; mature comparison separately, no art approval.',source=src,provenance=prov,code=code,official_runtime=rt,settings=cfg,shots={'root-young':dict(frame=43,width=432,height=432,priority=1)},output_root='colorado-blue-spruce/native-structural-scout-d5-1',guard=dict(one_shot_only=True,no_retry=True,threads=2,max_virtual_bytes=7516192768,wall_seconds_per_slot=120,minimum_host_memavailable_kib=4900000,min_disk_bytes=4000000000,lock_wait_seconds=260),archive=dict(metadata_safe_per_slot_zip_max_bytes=8000000))
if __name__=='__main__':
    assert len(sys.argv)==3;folder=Path(sys.argv[1]);h=sys.argv[2];assert len(h)==64 and all(c in '0123456789abcdef'for c in h)
    data=(json.dumps(make(folder,h),sort_keys=True,indent=2)+'\n').encode();p=folder/'visual-plan.json';assert not p.exists()
    with p.open('xb')as f:f.write(data)
    assert p.read_bytes()==data;print(len(data),hashlib.sha256(data).hexdigest())
