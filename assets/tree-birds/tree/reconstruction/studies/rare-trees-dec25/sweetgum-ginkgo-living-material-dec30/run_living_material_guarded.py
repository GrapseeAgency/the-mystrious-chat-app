"""Root-only standalone native slot, reuses exact prior guard without weakening.
No network, no autoexec, two CPUs, unchanged author/reopen walls and RSS caps.
The sole root coordinator must own its shared native lane for the whole invocation.
Run author and independent reopen in distinct fresh output/state directories.
"""
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SPECIES={'sweetgum':'american-sweetgum-v4-cambial-crown','ginkgo':'autumn-gold-ginkgo-v5-cambial-crown'}
GUARD_SHA={'sweetgum':'47a241d21c7a787fae42c20b181927e33dce981403587a825b7aff8631937bb2','ginkgo':'f1a3777cd094003955805b47ff89b0f5ed6ca6e7d328c72fcdbf5182fa0dcb95'}
NEW_PINS={'living_material_crown.py':'328a655876a7485a604d4c7b11d61bc9293c9ce0eda42bdc48522abd5e617dc2',
          'native_living_material_nodes.py':'344858c932efa9608fe8f2351affd22b1080c81107438cd0f82c50a896dad380',
          'author_living_material_lifecycle.py':'00fecf5b7c5e61e23798519c7930faac4433377740e84c7cb6f3d5bb6de2255d',
          'reopen_living_material_lifecycle.py':'0dae1c5f2a8c0c1ee1bf608d1f25d06451b2f383c3beedc74db6b63145e78bec'}
AUDIT_SHA={'sweetgum':'60ea0d027fd7bb16587d424e4d4baa19231427c30b320a917c68d1d110ec48b8'}
MASTER={'sweetgum':'Sweetgum-Living-Material-Crown-Dec30.blend','ginkgo':'Ginkgo-Living-Material-Crown-Dec30.blend'}
AUDIT={'sweetgum':'Sweetgum-Dec30-Living-Material-Crown-Whole-Lifecycle-Source-Audit.json','ginkgo':'Ginkgo-Dec30-Living-Material-Crown-Whole-Lifecycle-Source-Audit.json'}
def need(x,m):
    if not x:raise RuntimeError(m)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,d):
    need(p.is_file() and not p.is_symlink() and sha(p)==d,'exact input mismatch: '+str(p))
def main():
    a=argparse.ArgumentParser();a.add_argument('--root-coordinated',required=True,choices=('owned-native-lane',))
    a.add_argument('--species',choices=SPECIES,required=True);a.add_argument('--mode',choices=('author','reopen'),required=True)
    a.add_argument('--out',required=True,type=Path);a.add_argument('--state',required=True,type=Path)
    a.add_argument('--master',type=Path);a.add_argument('--master-sha');a.add_argument('--author-receipt',type=Path);a.add_argument('--author-receipt-sha');z=a.parse_args();k=z.species
    need(k in AUDIT_SHA,'Ginkgo source frames currently held; no native launch')
    guardpath=ROOT/SPECIES[k]/'rare_tree_native_guard.py';check(guardpath,GUARD_SHA[k])
    spec=importlib.util.spec_from_file_location('prior_exact_guard',guardpath);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
    stage=guardpath.parent;out=g.path_dir(z.out,True);state=g.path_dir(z.state,True)
    dirs=(stage,HERE,out,state)
    need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),'fresh disjoint native output and state')
    need(int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2,'same 6 GiB native floor')
    need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,'same disk floor')
    check(g.S,g.NATIVE_SHA)
    pinned={guardpath:GUARD_SHA[k],HERE/AUDIT[k]:AUDIT_SHA[k],**{stage/n:x[1] for n,x in g.PINS_BY_SPECIES[k].items()},**{HERE/n:h for n,h in NEW_PINS.items()}}
    master_name=MASTER[k];receipt_name='Native-Living-Material-Readback.json'
    for p,d in pinned.items():check(p,d)
    source=json.loads((HERE/AUDIT[k]).read_text());need(source['all_visible_original_source_frames_valid'] and source['all_visible_attached_material_radial_dot_above_half'],'actual source cohort required')
    cmd=[str(g.S),'--background','--factory-startup','--disable-autoexec','-t','2']
    if z.mode=='author':
        need(all(v is None for v in (z.master,z.master_sha,z.author_receipt,z.author_receipt_sha)),'factory author never opens old file')
        cmd+=['--python-exit-code','17','--python',str(HERE/'author_living_material_lifecycle.py'),'--','--species',k,'--out',str(out/master_name)]
    else:
        m=g.safe_file(z.master);r=g.safe_file(z.author_receipt);check(m,z.master_sha);check(r,z.author_receipt_sha)
        ar=json.loads(r.read_text());need(m.name==master_name and ar['mode']=='author' and ar['species']==k and ar['source_pins']=={str(p.relative_to(ROOT)):h for p,h in pinned.items()} and ar['outputs'][m.name]['sha256']==z.master_sha and ar['outputs'][m.name]['bytes']==m.stat().st_size,'exact guarded author custody')
        pinned.update({m:z.master_sha,r:z.author_receipt_sha})
        cmd +=[str(m),'--python-exit-code','17','--python',str(HERE/'reopen_living_material_lifecycle.py'),'--','--species',k,'--master-sha',z.master_sha,'--source-audit',str(HERE/AUDIT[k]),'--out',str(out/receipt_name)]
    need(all(out not in p.parents and state not in p.parents for p in pinned),'all inputs outside outputs')
    failure=None
    try:log,t,rss=g.run(cmd,z.mode,state)
    except BaseException as ex:failure=ex
    for p,d in pinned.items():check(p,d)
    check(g.S,g.NATIVE_SHA)
    if failure is not None:raise failure
    if z.mode=='author':
        names=(master_name,Path(master_name).with_suffix('.author.json').name)
        need({p.name for p in out.iterdir()}==set(names),'exact fresh outputs only')
        m,j=(out/n for n in names);r=json.loads(j.read_text())
        need(1_000_000<m.stat().st_size<g.FILES['author'] and r['native_master_sha256']==sha(m) and r['native_master_bytes']==m.stat().st_size and r['original_sources']==source['source_hashes'] and r['original_leaf_actor_count']==source['original_leaf_actor_count'],'exact actual author master and provenance')
    else:
        names=(receipt_name,);need({p.name for p in out.iterdir()}==set(names),'only reopen receipt')
        r=json.loads((out/receipt_name).read_text());need(r['native_master_sha256']==z.master_sha and r['source_unchanged'] and r['source_audit_sha256']==AUDIT_SHA[k] and r['exact_donor_meshes'] and r['exact_original_roster_and_ring_refs'],'independent native custody')
    outputs={n:{'sha256':sha(out/n),'bytes':(out/n).stat().st_size} for n in names}
    source_pins={str(p.relative_to(ROOT)):h for p,h in pinned.items() if p.is_relative_to(ROOT) and (p.parent==HERE or p.parent==stage)}
    rec={'scope':'Guarded author or independent stock only; no visual/app completion','species':k,'mode':z.mode,'result':'success','blender_sha256':g.NATIVE_SHA,'source_pins':source_pins,'outputs':outputs,'guard':log.guard,'wall_seconds':t,'peak_rss_kib':rss}
    p=state/'Living-Material-Guard-Receipt.json'
    with p.open('x') as f:json.dump(rec,f,sort_keys=True,indent=2)
    print(json.dumps({'mode':z.mode,'species':k,'outputs':outputs,'receipt_sha256':sha(p)},sort_keys=True),flush=True)
if __name__=='__main__':main()
