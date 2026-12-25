"""D6 additive source-only early direct needle seat correction from exact D5.1.
No Blender, render or opaque transfer. Root materializes new source/manifest.
"""
import sys,json,hashlib,math,types,ast,argparse,dataclasses
from pathlib import Path
import numpy as np
BASE=Path('/workspace/shared/rare-trees-dec25');SRC=BASE/'colorado-blue-spruce/revision-d5-1';OUT=BASE/'colorado-blue-spruce/revision-d6'
PIN='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98'
PINS={'build_tree.py':'e2ac1a8df183d4dd3597652533c79e566eec7ce68d4b47e0bdfc4ae365df8cb0','spruce_juvenile_d6.py':'c5d05fadd847f739824ce6cc3a2c08ea1c3c96d92af0fd07a5e3e43b4f205ffd','root_ground.py':'c897061fc3bcff1bab0091c928b89222aa902300a7d7cf2585c5bf430897d888','verify_juvenile_native.py':'c9b17fcc6429a68f44bc28fa389c90bf0f6a98f55cd5cdcec951838a41c6cd14'}
def H(b):return hashlib.sha256(b).hexdigest()
def check(src):
    m=src/'checks/source-checkpoint.json';assert H(m.read_bytes())==PIN;q=json.loads(m.read_bytes());assert len(q['paths'])==12
    for x in q['paths']:
        p=src/x['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==x['bytes']and H(p.read_bytes())==x['sha256']
    prior=src.parent/'native-reopen-clean-d5-1-cached-v1/reopen-clean.json';assert H(prior.read_bytes())=='93af14f3dd5303cf39d8fef2c88fb89c2acbac4d351defa320e859f8cb553c9d'
    art=src.parent/'native-structural-scout-d5-1/root-young/native-exposures.jsonl';assert H(art.read_bytes())=='aaf39a2e9f2e8a67dc00ff5b70833162fdcd7d01dcb129ac3aacbf788cdbbf1f' and H((art.parent/'root-young-f0043.png').read_bytes())=='08de5b1c4c711ea8ae1ed019105bd018543155ed542b413d509f0e58ecc9615a'
    return json.loads(prior.read_bytes())
def derive(src,folder):
    check(src);f={p.name:p.read_text()for p in(src/'Source').glob('*.py')};assert len(f)==8
    for n,h in PINS.items():
        p=Path(folder)/n;assert p.is_file()and not p.is_symlink()and H(p.read_bytes())==h;f[n]=p.read_text()
    assert len(f)==10
    for n,s in f.items():ast.parse(s,n)
    return f
def module(n,s):
    m=types.ModuleType(n);sys.modules[n]=m;exec(compile(s,n+'.py','exec'),m.__dict__);return m
def prove(src,f):
    prior=check(src);assert sys.version_info[:3]==(3,13,5)and np.__version__=='2.2.4'
    old={p.name:p.read_text()for p in(src/'Source').glob('*.py')}
    for n in ('architecture.py','continuity_wood.py','crown_modules.py','reopen_native.py','verify_continuity.py','spruce_bark_maturity.py'):assert f[n]==old[n]
    # Original global RNG-dependent direct organ loop is retained verbatim
    # before replacing only selected early actual seats with independent RNG.
    original=old['build_tree.py'].split('def populate(b,base):',1)[1].split(" o=mesh('Native organs",1)[0]
    new=f['build_tree.py'].split('def populate(b,base):',1)[1].split(" o=mesh('Native organs",1)[0]
    assert new.startswith(original)and 'early=JUVENILE.get(b.id)'in new
    assert f['build_tree.py'].count('populate_distal(b,q)')==old['build_tree.py'].count('populate_distal(b,q)')==1
    sb=module('spruce_bark_maturity',old['spruce_bark_maturity.py']);old_ground=module('root_ground',old['root_ground.py']);A0=module('old_architecture',old['architecture.py']);O=A0.build('spruce');Q0=old_ground.terrain_blueprint(O,'spruce')
    G=module('root_ground',f['root_ground.py']);A=module('architecture',f['architecture.py']);P=A.build('spruce');Q=G.terrain_blueprint(P,'spruce')
    assert all(dataclasses.asdict(a)==dataclasses.asdict(b)for a,b in zip(O.axes,P.axes))and len(P.axes)==3110 and O.main==P.main and Q0==Q
    W=module('continuity_wood',f['continuity_wood.py']);B=W.blueprint(P,'spruce');assert B['report']['geometry_sha256']=='65421a994fa57605676a74f84980d86cf3ec974c4e7f773517891e816e90cd5f'
    JR=module('spruce_juvenile_d6',f['spruce_juvenile_d6.py']);plan=JR.prepare(P,B,W.branch_geometry);proof=JR.pure_proof(P,B,W.branch_geometry,plan)
    # Old direct needle loop length formula unchanged and consumed. No
    # added adult spray geometry. Confirm float32 source path-length rounding
    # gives same discrete old count as double for every selected real axis.
    count=0
    for i in plan:
        b=P.axes[i];v=np.asarray(b.points,dtype='f4');d=np.asarray(b.points,dtype='f8')
        lo=sum(float(np.linalg.norm(z))for z in np.diff(v,axis=0));hi=sum(float(np.linalg.norm(z))for z in np.diff(d,axis=0))
        a=max(9,min(98,int(lo/.009)));k=max(9,min(98,int(hi/.009)));assert a==k,(i,a,k);count+=a
    added=proof['source_new_actual_single_needle_sites']-count;assert added>0
    ledger=P.ledger();assert json.loads(json.dumps(ledger))==json.loads((src/'checks/wood-genome-final.json').read_text())
    return dict(scope='D6 source-only actual juvenile surface seat and early single needle plan; no native or optical acceptance yet.',parent_source_manifest=PIN,actual_D51_held_root_young_receipt_sha256='aaf39a2e9f2e8a67dc00ff5b70833162fdcd7d01dcb129ac3aacbf788cdbbf1f',actual_old_3110_axis_source_rows_exact=True,actual_old_root_and_terrain_geometry_exact=True,actual_old_5488_linked_distal_sites_unchanged=True,all_original_later_direct_organs_rng_path_preserved=True,old_selected_direct_count=count,new_selected_direct_count=proof['source_new_actual_single_needle_sites'],additional_corrected_direct_needle_sites=added,expected_native_stored_organ_seats=prior['stored_organ_seats']+added,old_native_stored_organ_seats=prior['stored_organ_seats'],original_reproductive_objects_unchanged=prior['actual_reproductive_objects'],juvenile_actual_source_proof=proof,source_biology='Single scattered stiff 4-angled needles and woody peg attachment, first-year soft new needles, small real terminal vegetative scale buds; local 4.7–8.1year retention only on selected young shoots; mature evergreen old source unchanged.',source_clocks='f43/f239 local day=100 original; f241/f593 mature age=34.2 original; no new season or age driver.')
def stage(src,out,f,proof):
    assert not out.exists()and not out.is_symlink();out.mkdir(mode=0o700);(out/'Source').mkdir();(out/'checks').mkdir()
    def write(p,b):
        with(out/p).open('xb')as z:z.write(b.encode()if isinstance(b,str)else b)
    for n,s in f.items():write('Source/'+n,s)
    for n in ('wood-genome-final.json','structural-source-proof.json'):write('checks/'+n,(src/'checks'/n).read_bytes())
    write('checks/juvenile-source-proof.json',json.dumps(proof,sort_keys=True,indent=2)+'\n')
    q=json.loads((src/'checks/close-review-plan.json').read_text());q['scope']='D6 actual native early juvenile visible stem and needle review, separate mature preservation evidence; previous f43 root view art held.'
    q['accept']='Actual real surface attached 12–26.5 mm single glaucous needles on existing first leader and young whorls, visible tiny actual terminal vegetative bud, same authentic rooted taper. Fit only the living actual juvenile above soil plus nearby ground, not the 1.03m buried root extent. No fake adult spray padding or cosmetic concealment.'
    write('checks/close-review-plan.json',json.dumps(q,sort_keys=True,indent=2)+'\n')
    write('README.md','# D6 Colorado Blue Spruce — living first needle coats\nActual D5.1 f43 root scout left a nearly bare tiny gray post in a broad sand-like field; actual camera fit included 1.03m buried roots. The old source already had direct single needles, but leader stations at adult-radius × .008 and branch stations × .18 were hidden inside the actual growing cambium. D6 corrects only the early existing leading stems and first young whorl arms to real surface edges with the unchanged physical radial growth law; actual individual same-size four-angled needle geometry, spiral cohorts, tiny vegetative terminal scale buds. No enlarged adult spray templates. All 3110 woody axes, root geometry, actual terrain geometry, later original direct site RNG path and 5488 linked distal sites retained, mature age/day untouched. Dark shaded organic conifer soil material only. Source optical reference: USDA NRCS Picea pungens guide; Utah State Extension Blue Spruce; Harvard Arnold Arboretum Colorado Blue Spruce. Native independent realized needle proof and visual acceptance separately required.\n')
    rows=[]
    for q in sorted(out.rglob('*')):
        if q.is_file():rows.append(dict(path=str(q.relative_to(out)),bytes=q.stat().st_size,sha256=H(q.read_bytes())))
    assert len(rows)==15
    m=json.dumps(dict(species='colorado-blue-spruce',phase='revision-d6',parent_source_sha=PIN,scope='Additive pure juvenile needle surface source; native and optics separate.',paths=rows),sort_keys=True,indent=2)+'\n';write('checks/source-checkpoint.json',m);return H(m.encode())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--stage',action='store_true');a=p.parse_args();f=derive(SRC,a.folder);q=prove(SRC,f)
    if a.stage:print('STAGED',stage(SRC,OUT,f,q))
    print(json.dumps(q,sort_keys=True,indent=2),flush=True)
