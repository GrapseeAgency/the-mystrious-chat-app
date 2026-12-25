"""Build exact E4 matched f261 source-only local scout plan after explicit
successful clean independent native proof, not before. No Blender or render.
Only root materializes plan in fresh source folder; no opaque transfer.
"""
import sys,json,hashlib
from pathlib import Path
BASE=Path('/workspace/shared/rare-trees-dec25')
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def make(folder,clean_reopen_sha):
    b=BASE;folder=Path(folder);assert folder.is_dir()and not folder.is_symlink()and folder.parent.resolve()==b
    prov={}
    def pin(s,h):
        q=Path(s);assert not q.is_absolute()and '..'not in q.parts
        p=b/q;assert p.is_file()and not p.is_symlink()and sha(p)==h,(s,)
        prov[s]=h;return p
    code={}
    for n,h in [('render_structural_scout.py','c36e758de97ebcd3ea6b28c10fb31500d0670901d0c803e9936d2282b13c3344'),('archive_structural_scout.py','0573fc7fa35f81d6ab8040ff81d00d246d0969d72ce3be6c35d1cd313a0061ad'),('guarded_structural_scout.sh','a42b7f348576662055489e88a26c3dd743ca2d774181cee2b03695f340849cf4'),('e4_optical_gate.py','e53476ce6549e9c4e015f6d7f86aedce6024e21630cdee2a6abb93283783f090')]:
        p=folder/n;assert p.is_file()and not p.is_symlink()and sha(p)==h;code[n]=h
    pin('eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py','bd636bc8dc12916bcdd62019162728bdc0271cd308f24ba50338922bb94a8a43')
    pin('eucalyptus-d-grounded-film-first-v1/safe_native_png.py','62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941')
    pin('no_network_official_blender_432_exec.py','63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd')
    clean='rainbow-eucalyptus/clean-derivative-e4/Rainbow-Eucalyptus-Native-E4.blend';clean_sha='5f9f03b8c5159fc613c63c1421d013d4d741b5747b66cd79cd5143b6662482d3'
    src=pin(clean,clean_sha);assert src.stat().st_size==14783845
    original='rainbow-eucalyptus/native-author-guarded-e4/Rainbow-Eucalyptus-Native-E4.blend';original_sha='12aee2af29cbb16e63ee8814f61e838e403a94d6d708e33fba6a29c835f98f2b';assert pin(original,original_sha).stat().st_size==15137671
    metadata='rainbow-eucalyptus/clean-derivative-e4/metadata-derivative-receipt.json';meta=json.loads(pin(metadata,'abed9268229b34ca285294fabf35b967af32361b3b6868f9e6d4ccdcd1842b5f').read_bytes())
    assert meta['source_sha256']==original_sha and meta['target_sha256']==clean_sha and meta['all_other_decoded_bytes_equal']and meta['decoded_compressed_roundtrip_equal'] and meta['original_verified_unchanged']
    original_reopen='rainbow-eucalyptus/native-author-guarded-e4/native-reopen.json';o=json.loads(pin(original_reopen,'8d50fd3b1af7297d9f783b81936e80cbf9105963080574d18f3e28a8e9693a04').read_bytes())
    clean_reopen='rainbow-eucalyptus/native-reopen-clean-e4-cached-v1/reopen-clean.json';a=json.loads(pin(clean_reopen,clean_reopen_sha).read_bytes())
    assert a['verified']and o['verified']and a['sha256']==clean_sha and a['exact_bytes']==14783845 and o['sha256']==original_sha
    assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in o.items()if k not in ('sha256','exact_bytes')}
    mf='rainbow-eucalyptus/revision-e4/checks/source-checkpoint.json';manifest_sha='881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83';m=pin(mf,manifest_sha)
    q=json.loads(m.read_bytes());assert len(q['paths'])==13
    for x in q['paths']:
        p=m.parent.parent/x['path'];assert pin(p.relative_to(b).as_posix(),x['sha256']).stat().st_size==x['bytes']
    expected=(folder/'e4-expected-geometry.json').relative_to(b).as_posix();ex=json.loads(pin(expected,'5e6071d4651f015fd0bdda27fe350dec09db5e47edc3b722e5d71adf56ad04bd').read_bytes());assert ex['source_manifest_sha256']==manifest_sha
    au=a['bark_ribbon_visibility'];report=au['static_blueprint'];z=report['irregular_bark_field'];assert au['actual_closed_native_mesh']and au['actual_replacement_proximal_tubes']==122 and report['geometry_sha256']==ex['source_stock_geometry_sha256'] and report['actual_peeling_mesh_count']==48
    assert ex['source_atlas_sha256']==[z['primary_atlas_bytes_sha256'],z['neighbour_atlas_bytes_sha256']]==['6793766c01cb860b33f39cc0f1b0d81dc9d0fd2bab72160e8b5f0449fc3ac99b','c79744abf5851a72b09cfdcc6aa8dd089dfc22112ac48b76ce1d4a194c09bdbc']
    ref='rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl';pin(ref,'d1f52c93be5698743c74ba34027f71bfa7c8f93b01113f3bf97677029ea8c0bb')
    held='rainbow-eucalyptus/native-structural-scout-e3/matched-bark-root-f261/native-exposures.jsonl';pin(held,'192d8e382dfc1d04250986a6e646ce15c8725f59bd07bbb4703c8d410ca84d95')
    # Retain old actual approved technical proof, including failed artistic
    # E3 look. This plan matches those optics; no geometry or camera edit.
    src=dict(native_path=clean,native_sha256=clean_sha,native_bytes=14783845,independent_reopen=clean_reopen,metadata=metadata,original_independent_reopen=original_reopen,source_manifest=mf,source_manifest_sha256=manifest_sha,expected_geometry=expected,e2_reference_receipt=ref,e3_art_hold_reference=held)
    cfg=dict(source_timeline=[1,696,24],source_raster=[540,1040,100],source_exposure_ev=.4,scout_exposure_ev=.95,source_view_transform='AgX',source_look='AgX - Medium High Contrast',samples=16,denoising='OPENIMAGEDENOISE CPU',native_seed=579,source_geometry_material_lights_and_clocks_untouched=True)
    rt=dict(version='4.3.2',build_hash='32f5fdce0a0a',binary_sha256='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4',oidn={'lib/libOpenImageDenoise.so.2.3.0':'008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8','lib/libOpenImageDenoise_core.so.2.3.0':'09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64','lib/libOpenImageDenoise_device_cpu.so.2.3.0':'5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c'})
    return dict(kind='eucalyptus',scope='One exact local E4 f261 matched root/bark optical check after genuine clean stock reopen; no export/transfer/visual acceptance claim.',source=src,provenance=prov,code=code,official_runtime=rt,settings=cfg,shots={'matched-bark-root-f261':dict(frame=261,width=432,height=832,priority=1)},output_root='rainbow-eucalyptus/native-structural-scout-e4',guard=dict(one_shot_only=True,no_retry=True,threads=2,max_virtual_bytes=7516192768,wall_seconds_per_slot=120,minimum_host_memavailable_kib=4900000,min_disk_bytes=4000000000,lock_wait_seconds=260),archive=dict(metadata_safe_per_slot_zip_max_bytes=8000000))
if __name__=='__main__':
    assert len(sys.argv)==3
    folder=Path(sys.argv[1]);h=sys.argv[2];assert len(h)==64 and all(c in '0123456789abcdef'for c in h)
    data=(json.dumps(make(folder,h),sort_keys=True,indent=2)+'\n').encode();out=folder/'visual-plan.json';assert not out.exists()
    with out.open('xb')as f:f.write(data)
    assert out.read_bytes()==data;print(len(data),hashlib.sha256(data).hexdigest())
