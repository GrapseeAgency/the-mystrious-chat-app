"""Build one-species source-only visual plan from exact existing masters and verified stock readback.
No Blender, render, metadata change, or writes to any master. Root materializes output in fresh directory."""
import argparse,hashlib,json
from pathlib import Path
BASE=Path('/workspace/shared/rare-trees-dec25')
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def file(base,s,w=None):
    q=Path(s);assert not q.is_absolute()and '..'not in q.parts;p=base/q;assert p.is_file()and not p.is_symlink()
    if w is not None:assert sha(p)==w,(str(q),sha(p),w)
    return p
def rel(base,p):return p.relative_to(base).as_posix()
def make(kind,base,folder,clean_reopen,clean=None,metadata=None,original_reopen=None,expected=None):
    b=base;source={};provenance={}
    def pin(s,w=None):
        p=file(b,s,w);provenance[s]=sha(p);return p
    pin('eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py','bd636bc8dc12916bcdd62019162728bdc0271cd308f24ba50338922bb94a8a43')
    pin('eucalyptus-d-grounded-film-first-v1/safe_native_png.py','62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941')
    pin('no_network_official_blender_432_exec.py','63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd')
    code={}
    names=['render_structural_scout.py','archive_structural_scout.py','guarded_structural_scout.sh']
    if kind=='eucalyptus':names.append('e3_optical_gate.py')
    for n in names:
        p=folder/n;assert p.is_file()and not p.is_symlink();code[n]=sha(p)
    if kind=='maple':
        original='japanese-maple/native-author-guarded-structural-v7/Japanese-Maple-Structural-V7.blend';original_sha='82b6ba14f833f56345fb3bb968dce31ccfe1d9481ae746d5f74d1fd5a369c09f'
        clean='japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend';metadata='japanese-maple/native-author-structural-v7-neutral/metadata-only.json';source_file=pin(clean,'89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96')
        meta=read(pin(metadata,'95308d9b279ee15f61ab607a95553ca6afe157aec1c3bb664981e97172f26217'));assert meta['source_sha256']==original_sha and meta['derived_sha256']==sha(source_file) and meta['all_other_decoded_bytes_identical'] and meta['decoded_compressed_roundtrip_exact']
        pin(original,original_sha);pin('japanese-maple/Maple-Through-Its-Years-Final-Garden.blend','fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012')
        original_reopen='japanese-maple/native-author-guarded-structural-v7/reopen-proof.json';o=read(pin(original_reopen,'769b72bb361268b76d8bfd23d2a3bbf4538317eb2e841f8b6d15876488f87f2d'))
        pin('japanese-maple/native-author-guarded-structural-v7/author-proof.json','e7e5b77c13c8eb40a6149c447808d065f8f1221a3834fb5744443d78b23a55ca')
        pin('japanese-maple/native-author-guarded-structural-v7/forensic-source-audit.json','ff3aca72fe0730de063c41f4b18c4f15905f5c7eb855d4807c5f1d030021f81a')
        pin('japanese-maple-structural-v7/author_structural_maple.py','275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2')
        pin('japanese-maple/maple-native-author-input.json','d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b')
        a=read(pin(clean_reopen));assert a['independent_reopen'] and a['native_sha256']==sha(source_file)and a['native_bytes']==source_file.stat().st_size
        assert o['native_sha256']==original_sha and o['independent_reopen'];assert {k:v for k,v in a.items()if k not in ('native_sha256','native_bytes')}=={k:v for k,v in o.items()if k not in ('native_sha256','native_bytes')}
        assert a['stable_axes']==1040 and a['untouched_v4_fan_axes']==60 and a['untouched_v4_pose_sha256']=='4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2'
        source=dict(native_path=clean,native_sha256=sha(source_file),native_bytes=source_file.stat().st_size,independent_reopen=clean_reopen,metadata=metadata,original_independent_reopen=original_reopen)
        shots={'root-adult':dict(frame=366,width=432,height=432,priority=1),'juvenile-whole':dict(frame=112,width=390,height=844,priority=2),'seedling-whole':dict(frame=40,width=390,height=844,priority=3),'root-young':dict(frame=112,width=432,height=432,priority=4),'branch-before':dict(frame=78,width=432,height=432,priority=5),'branch-middle':dict(frame=83,width=432,height=432,priority=6),'branch-after':dict(frame=90,width=432,height=432,priority=7),'branch-summer':dict(frame=484,width=432,height=432,priority=8)}
        settings=dict(source_timeline=[1,720,24],source_raster=[390,844,100],source_exposure_ev=.37,scout_exposure_ev=.37,source_view_transform='AgX',source_look='None')
        output_root='japanese-maple/native-structural-scout-v7'
    elif kind=='eucalyptus':
        assert all((clean,metadata,original_reopen,expected));source_file=pin(clean);meta=read(pin(metadata));o=read(pin(original_reopen));a=read(pin(clean_reopen));ex=read(pin(expected))
        assert meta['source_sha256']==o['sha256'] and meta['target_sha256']==sha(source_file) and meta['all_other_decoded_bytes_equal'] and meta['decoded_compressed_roundtrip_equal']
        assert o['verified'] and a['verified'] and a['sha256']==sha(source_file)and a['exact_bytes']==source_file.stat().st_size
        assert {k:v for k,v in o.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}
        m='rainbow-eucalyptus/revision-e3/checks/source-checkpoint.json';mf=pin(m,'84f6ee2d73319f1da36600e9483e55abcbb36507c81f5600054335568c4be1d3')
        z=read(mf);assert len(z['paths'])==12
        for row in z['paths']:
            p=mf.parent.parent/row['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==row['bytes']and sha(p)==row['sha256'];provenance[rel(b,p)]=row['sha256']
        exsha='a130bae565b5edb54b47b98a8b6dc51d8bcce237a7cc950a43f223384b7b4f9c';auth=a['bark_ribbon_visibility']['static_blueprint']
        assert ex['source_manifest_sha256']==sha(mf) and ex['source_atlas_sha256']==auth['irregular_bark_field']['atlas_bytes_sha256']==exsha and ex['source_stock_geometry_sha256']==auth['geometry_sha256']=='fd2e55c3579bfb96404ceb7307b36bf3d233819e209f5b9515727572ac3980a9'
        assert ex['native_expected_trunk']=='925a2443d111d393b54a5da2f5b76dc9cef81b8a0355b762653700fabee6c59c' and len(ex['native_expected_peels'])==48 and len(ex['native_expected_branches'])==122
        r='rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl';rr=pin(r,'d1f52c93be5698743c74ba34027f71bfa7c8f93b01113f3bf97677029ea8c0bb')
        z=[json.loads(x)for x in rr.read_text().splitlines()];assert len(z)==3 and z[1]['source_frame']==261 and z[0]['samples']==16 and z[0]['film_only_exposure_ev']==.95
        source=dict(native_path=clean,native_sha256=sha(source_file),native_bytes=source_file.stat().st_size,independent_reopen=clean_reopen,metadata=metadata,original_independent_reopen=original_reopen,source_manifest=m,source_manifest_sha256=sha(mf),expected_geometry=expected,e2_reference_receipt=r)
        shots={'matched-bark-root-f261':dict(frame=261,width=432,height=832,priority=1)};settings=dict(source_timeline=[1,696,24],source_raster=[540,1040,100],source_exposure_ev=.40,scout_exposure_ev=.95,source_view_transform='AgX',source_look='AgX - Medium High Contrast')
        output_root='rainbow-eucalyptus/native-structural-scout-e3'
    else:raise ValueError(kind)
    settings.update(samples=16,native_seed=579,denoising='OPENIMAGEDENOISE CPU',source_geometry_material_lights_and_clocks_untouched=True)
    rt=dict(version='4.3.2',build_hash='32f5fdce0a0a',binary_sha256='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4',oidn={'lib/libOpenImageDenoise.so.2.3.0':'008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8','lib/libOpenImageDenoise_core.so.2.3.0':'09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64','lib/libOpenImageDenoise_device_cpu.so.2.3.0':'5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c'})
    return dict(kind=kind,scope='One freshly root-assigned independent native scout. Exact source master unchanged. Native frames only, no visual acceptance yet.',source=source,provenance=provenance,code=code,official_runtime=rt,settings=settings,shots=shots,output_root=output_root,guard=dict(one_shot_only=True,no_retry=True,threads=2,max_virtual_bytes=7516192768,wall_seconds_per_slot=120,minimum_host_memavailable_kib=4900000,min_disk_bytes=4000000000,lock_wait_seconds=260),archive=dict(metadata_safe_per_slot_zip_max_bytes=8000000))
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('kind',choices=('maple','eucalyptus'));q.add_argument('clean_reopen');q.add_argument('folder',type=Path);q.add_argument('--clean');q.add_argument('--metadata');q.add_argument('--original-reopen');q.add_argument('--expected');q.add_argument('--write',action='store_true');a=q.parse_args()
    assert a.folder.parent.resolve()==BASE and a.folder.is_dir()and not a.folder.is_symlink()
    plan=make(a.kind,BASE,a.folder,a.clean_reopen,a.clean,a.metadata,a.original_reopen,a.expected);out=(json.dumps(plan,indent=2,sort_keys=True)+'\n').encode()
    if a.write:
        with(a.folder/'visual-plan.json').open('xb')as f:f.write(out)
    print(hashlib.sha256(out).hexdigest(),len(out),len(plan['provenance']),flush=True)
