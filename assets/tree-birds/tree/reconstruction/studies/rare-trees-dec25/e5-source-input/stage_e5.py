"""E5 additive exact E4 source artwork. Stage and local pure cache only.
Original E4 native, E4 actual held art image, old source and all native proof
remain immutable. No native launch, rendering or external binary transfer.
"""
import sys,hashlib,json,types,ast,dataclasses,math,argparse
from pathlib import Path
import numpy as np
BASE=Path('/workspace/shared/rare-trees-dec25');SRC=BASE/'rainbow-eucalyptus/revision-e4';OUT=BASE/'rainbow-eucalyptus/revision-e5'
CACHE=BASE/'rainbow-eucalyptus/e5-pure-expectations'
PIN='881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83'
PINS={'bark_field_e5.py':'7e980cfefdaae00dbecb5bc88328db7df696eb5e2408ab60e501c8cbee597737','root_plate_e5.py':'dfe91c4bfa6bfd7f66c888482eb0c1aa43d4605b9c226a4a6b990f89be642746','root_ground.py':'2af72e7246b562cacf7464d62f3c6dc989edf90cf317cb08f4e2b0a886b04221','continuity_wood.py':'15f120ffa1245d9f5abb190dfb236c898b6f55a1da6be327552270e5fa7c2179','load_e5_cache.py':'157a2cbd7a524c620b525472c6042baeaf4ee2aa254e43d299b66b54deada81f','build_tree.py':'b71212c0afa22dda6dd75beb627e0eb73657a6a476d567e74602622237819779','verify_continuity.py':'2bf88adbc3e8a53920eec1c934395adcdfdd3b62338498eabba3336c77ba002e','reopen_native.py':'b0097a52179eb8258c8479db8f2c901ae599a9296caf479a96d0040d9b69d932'}
def H(a):return hashlib.sha256(a).hexdigest()
def canonical(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def check(src):
    m=src/'checks/source-checkpoint.json';assert H(m.read_bytes())==PIN;q=json.loads(m.read_bytes());assert len(q['paths'])==13
    for r in q['paths']:
        p=src/r['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and H(p.read_bytes())==r['sha256']
    art=src.parent/'native-structural-scout-e4/matched-bark-root-f261/native-exposures.jsonl';assert H(art.read_bytes())=='9645e4525b92276fcf57e6e8661aef0ec88df9effe572f799b449327f403b913'
    assert H((art.parent/'matched-bark-root-f261-f0261.png').read_bytes())=='6ff52c23883a36dd7b01ab700e03527a1bba77a00e277f1872c2f037140ecc0a'
def derive(src,source_folder):
    check(src);f={p.name:p.read_text()for p in(src/'Source').glob('*.py')};assert len(f)==9
    for n,h in PINS.items():
        p=Path(source_folder)/n;assert p.is_file()and not p.is_symlink()and H(p.read_bytes())==h;f[n]=p.read_text()
    assert len(f)==12
    for n,s in f.items():ast.parse(s,n)
    return f
def module(n,s):
    m=types.ModuleType(n);sys.modules[n]=m;exec(compile(s,n+'.py','exec'),m.__dict__);return m
def prove(src,f):
    assert sys.version_info[:3]==(3,13,5)and np.__version__=='2.2.4'
    old={p.name:p.read_text()for p in(src/'Source').glob('*.py')}
    assert all(f[n]==old[n]for n in ('architecture.py','crown_modules.py','bark_field_e3.py','bark_field_e4.py'))
    module('bark_field_e3',old['bark_field_e3.py']);module('bark_field_e4',old['bark_field_e4.py'])
    module('root_ground',old['root_ground.py']);A0=module('old_architecture',old['architecture.py']);O=A0.build('eucalyptus')
    W0=module('old_wood',old['continuity_wood.py']);B0=W0.blueprint(O,'eucalyptus')
    G=module('root_ground',f['root_ground.py']);A=module('architecture',f['architecture.py']);P=A.build('eucalyptus')
    module('bark_field_e5',f['bark_field_e5.py']);RP=module('root_plate_e5',f['root_plate_e5.py']);W=module('continuity_wood',f['continuity_wood.py'])
    changed=[]
    for x,y in zip(O.axes,P.axes):
        a,b=dataclasses.asdict(x),dataclasses.asdict(y)
        if x.role=='root':
            assert all(a[k]==b[k]for k in a if k!='points')and [p[:2]for p in a['points']]==[p[:2]for p in b['points']];changed.append(x.id)
        else:assert a==b
    assert len(O.axes)==len(P.axes)==1336 and changed==list(range(26,34))and P.main==O.main
    B=W.blueprint(P,'eucalyptus');assert B['rings']==B0['rings'] and len(B['ribbons'])==48 and len(B['full'])==22913 and len(B['faces'])==22721
    assert [(r['patch_id'],r['phase'])for r in B0['ribbons']]==[(r['patch_id'],r['phase'])for r in B['ribbons']]
    p0={};p1={};q=G.terrain_blueprint(P,'eucalyptus');roots={}
    for b in P.axes:
        if not W.integrated_support(P,b):continue
        a=W0.branch_geometry(O,'eucalyptus',B0,O.axes[b.id],p0.get(b.parent));z=W.branch_geometry(P,'eucalyptus',B,b,p1.get(b.parent));p0[b.id]=a;p1[b.id]=z
        if b.role!='root':assert a['full']==z['full'] and a['thin']==z['thin']and a['faces']==z['faces']and a['world']==z['world']
        else:roots[b.id]=z
    assert len(p1)==122 and len(roots)==8
    q['root_geo']={b.id:W.branch_geometry(P,'eucalyptus',B,b)for b in P.axes if b.role=='root'};contact=G.contact_proof(P,'eucalyptus',q)
    soil=RP.grade_lower(G.grade);outside=[]
    for i,z in roots.items():
        n=z['sides'];k=math.ceil((z['rings']-1)*.36)*n;gap=max(p[2]-soil(p[0],p[1])for p in z['world'][k:]);assert gap<.006,(i,gap);outside.append(dict(root_id=i,actual_tail_vertices_after_36pct_highest_above_true_grade_m=gap))
    ledger=P.ledger();raw0=B['bark_field']['tex'].tobytes();raw1=B['bark_field']['tex2'].tobytes();s=B['bark_field']['proof']
    assert H(raw0)==s['primary_atlas_bytes_sha256'] and H(raw1)==s['neighbour_atlas_bytes_sha256']
    strip={k:v for k,v in B.items()if k!='bark_field'};strip['bark_field']={'proof':s}
    cache=dict(parent_source_manifest=PIN,stock_python='3.13.5',stock_numpy='2.2.4',source_code_hashes={n:H(v.encode())for n,v in f.items()},source_ledger_sha256=H(json.dumps(ledger,sort_keys=True,separators=(',',':')).encode()),blueprint=strip,branches=p1,terrain=q,source_contact_proof=contact)
    raw=canonical(cache);assert len(raw)<96*1024**2 and len(raw0)==len(raw1)==768*3072*4
    proof=dict(scope='E5 pure exact source and local deterministic author/readback cache only; no Blender or art acceptance.',parent_source_manifest=PIN,actual_E4_art_hold_receipt_sha256='9645e4525b92276fcf57e6e8661aef0ec88df9effe572f799b449327f403b913',actual_E4_held_raw_png_sha256='6ff52c23883a36dd7b01ab700e03527a1bba77a00e277f1872c2f037140ecc0a',all_1328_nonroot_axis_rows_exact=True,all_root_xy_radius_clock_identity_exact=True,changed_only_root_axial_z_ids=changed,unchanged_26_leader_centrelines=True,unchanged_114_nonroot_proximal_mesh_shapes=True,all_48_original_peel_local_offsets_exact=True,actual_closed_wood=B['report'],actual_root_tube_contact=contact,actual_root_tubes_buried_after_36pct=outside,ground_vertices=len(q['ground'][0]),grass_quads=len(q['grass'][1]),litter_quads=len(q['litter'][1]),local_expected_cache_bytes=len(raw),local_expected_cache_sha256=H(raw),local_primary_atlas_bytes=len(raw0),local_primary_atlas_sha256=H(raw0),local_neighbor_atlas_bytes=len(raw1),local_neighbor_atlas_sha256=H(raw1))
    return proof,ledger,raw,raw0,raw1
def stage(src,out,cache_dir,f,proof,ledger,raw,raw0,raw1):
    assert not out.exists()and not out.is_symlink()and not cache_dir.exists()and not cache_dir.is_symlink()
    out.mkdir(mode=0o700);(out/'Source').mkdir();(out/'checks').mkdir();cache_dir.mkdir(mode=0o700)
    def write(p,s):
        with (out/p).open('x')as z:z.write(s)
    for n,s in f.items():write('Source/'+n,s)
    write('checks/wood-genome-final.json',json.dumps(ledger,indent=1)+'\n')
    write('checks/structural-source-proof.json',json.dumps(proof,sort_keys=True,indent=2)+'\n')
    cp=json.loads((src/'checks/close-review-plan.json').read_text());cp['scope']='One actual E5 exact matched f261 native root/bark review only after clean independent native proof';cp['accept']='Natural overlapping torn pigment islands and narrower true age boundaries; toothless continuous fluted root skirt joins same actual bole rim and source-root extension; no isolated rock-like feet, no smooth candy wrapper, visible fine longitudinal color variation, organic humid soil.';cp['comparison']='Exact actual E4 f261 prior fixed camera/exposure, 432×832, 16 CPU OIDN .95 EV; inherited E2/E3 art holds preserved.'
    write('checks/close-review-plan.json',json.dumps(cp,sort_keys=True,indent=2)+'\n')
    write('README.md','# E5 Rainbow Eucalyptus — torn living cork and connected root plate\nActual E4 f261 art held: painterly vertical strips, leaf-shaped sheets and exposed stone-like toe roots. New persistent multiscale phase fields, actual torn asymmetric old-skin geometry and metric longitudinal grain. Same 48 local peeling clocks; minimal local overlap avoidance only. Actual oriented root plate replaces the lower cap and shares original basal leader ring3. Root extension follows true .8-year birth/3.6-year extension, same 8 root identities and xy/radii/clock, actual buried root continuations. Same nonroot axes and physical crown supports. Local source-generated expectations and two exact packed atlas inputs are not external transfers or native masters. No art approval until actual separately guarded Blender pixels. References: Singapore NParks Eucalyptus deglupta; Missouri Botanical Garden Plant Finder 282890, World Agroforestry species 770; FAO Southeast Asia tree description and Cernusak New Phytologist DOI 10.1111/nph.20459 Fig. 1 actual Cairns specimen. Original procedural artwork, no copied photo texture.\n')
    for n,r in [('source-expectations.json',raw),('phase-primary.raw',raw0),('phase-neighbor.raw',raw1)]:
        with(cache_dir/n).open('xb')as z:z.write(r)
        assert (cache_dir/n).read_bytes()==r
    # Cache lives outside published readable source closure, recreated exactly
    # from source on a reset; no upload/transport of these raw local atlas bytes.
    rows=[]
    for p in sorted(out.rglob('*')):
        if p.is_file():rows.append(dict(path=str(p.relative_to(out)),bytes=p.stat().st_size,sha256=H(p.read_bytes())))
    assert len(rows)==16
    m=json.dumps(dict(species='rainbow-eucalyptus',phase='revision-e5',parent_source_sha=PIN,scope='Additive E5 source and pure locally generated expected data; no native acceptance.',paths=rows),sort_keys=True,indent=2)+'\n';write('checks/source-checkpoint.json',m);return H(m.encode())
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source_folder',type=Path);a.add_argument('--stage',action='store_true');q=a.parse_args();sys.dont_write_bytecode=True;f=derive(SRC,q.source_folder);p,l,c,u,v=prove(SRC,f)
    if q.stage:print('STAGED',stage(SRC,OUT,CACHE,f,p,l,c,u,v))
    print(json.dumps(p,indent=2,sort_keys=True),flush=True)
