"""Reuse only explicitly proven unaffected pixels and the separate Verge layer."""
from pathlib import Path
import hashlib,json,sys,shutil
D=Path(sys.argv[1])
P=Path(sys.argv[2])
H=Path(sys.argv[3])if len(sys.argv)>3 else D/'proof'
expected='061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'Magnolia-Forkline.blend')==expected
inputs=json.loads((D/'afterlight-authoring.json').read_text())
assert inputs['parent_SHA256']==expected
proof=json.loads(next(H.glob('readback-*.json')).read_text())
rest=json.loads((H/'rest-readback.json').read_text())['scenes']
assert proof['output_SHA256']==inputs['master_SHA256']
D0=D/'renders';D0.mkdir(exist_ok=True)
meta={}
for old,k,pose,f in [('Pioneer','Pioneer','01',978),('Autumn','Last-Autumn','01',9826),('Phone-Begin','Phone-first','04',989)]:
    if (D0/(k+'.png')).exists():raise RuntimeError('Expected empty destination for exact proof')
    matched=next(t for t in proof['native_cases']if t['pose']==pose and t['frame']==f)
    assert matched['visible_wood_hash'] and matched['instance_matrix_hash']
    s=next(v for n,v in inputs['scenes'].items()if n.startswith(pose))
    assert all(not (q['new_start']<=f<q['retire_frame'])for q in s['first_year'])
    assert all(not (q['start']<=f<q['retire'])for p in (D/'landings').glob('annual-'+pose+'-*.json')for q in json.loads(p.read_text())['stations'])
    q=P/'renders'/(old+'.png');out=D0/(k+'.png')
    shutil.copyfile(q,out)
    digest=sha(q);assert sha(out)==digest
    meta[k]=dict(PNG_SHA256=digest,source_master_SHA256=expected,scene_pose=pose,frame=f,
                 reason='Exact sealed Forkline reference pixels. New first and annual residue are inactive; original wood and reproduction/leaf placements match in reopened lineage at this pose.')
shutil.copyfile(P/'renders'/'Verge-Front.png',D0/'Verge-Front.png')
assert sha(D0/'Verge-Front.png')=='17760f309e28961a006dab7cf025970c35f5d3c008ae379e7f84dffc39ecffa2'
(D/'credited-plates.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('Reused exact unaffected parent plates:',sorted(meta))
