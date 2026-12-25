"""Maple V9 exact pure source expected local float32 cache. Existing V9
forensic proof remains authority, no opaque transfer, no native operations.
Produces only one optional root-local deterministic 15-key coordinate cache.
"""
import sys,json,hashlib,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
import maple_v9_skin as S
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(base):
    base=Path(base);here=Path(__file__).resolve().parent;expected=here/'forensic-source-expected.json';assert disk(expected)=='f391748e56e5357bc31c615b03068472a9f7cb387ff63b46dcba74538d32685b'
    q=json.loads(expected.read_bytes());assert q['new_skin_vertices']==53373 and len(q['pose_observations'])==15 and q['new_skin_topology_sha256']=='24349e9fe9ffc3b32c4c2fb39937f05589440741712edf01aa1f56be345b4cc1'
    old=base/'japanese-maple-structural-v8-1/maple_v8_forensic.py';assert disk(old)=='878573ae6e91d39cb2587b438bb6d4c654ae6583edb1e9dcd47264644385d43b'
    F=runpy.run_path(str(old),run_name='maple_exact_old_forensic')
    paths=[base/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',base/'japanese-maple/maple-native-author-input.json',base/'maple-metadata-proof/clean_native_fileselect_metadata.py',base/'japanese-maple-structural-v7/author_structural_maple.py']
    d,anc,L,poses,T,F0,*_,api=F['load'](*paths);A=d['stems'];V=poses[-1][1];P=S.build_plan(L,A,anc,d['stations'],V,api['directions'](d));G=S.grade_function(T,F0)
    assert hashlib.sha256(json.dumps(P['faces'],separators=(',',':')).encode()).hexdigest()==q['new_skin_topology_sha256']
    parts=[];whole=hashlib.sha256();rows=[]
    for (nm,v),obs in zip(poses,q['pose_observations']):
        assert nm==obs['shape_key'];z,proof=S.pose(P,L,A,v,V,obs['frame'],G);raw=z.astype('<f4').tobytes();h=hashlib.sha256(raw).hexdigest()
        assert h==obs['exact_new_float32_sha256'];parts.append(raw);whole.update(nm.encode());whole.update(raw);rows.append(dict(frame=obs['frame'],pose_name=nm,bytes=len(raw),sha256=h))
    assert whole.hexdigest()==q['new_skin_all_15_pose_sha256'];blob=b''.join(parts);assert len(blob)==9607140
    return blob,dict(scope='Exact pure source float32 concatenated 15 keys, local deterministic source cache only.',bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),source_expected_sha256=disk(expected),whole_named_pose_sha256=whole.hexdigest(),rows=rows)
if __name__=='__main__':
    assert len(sys.argv) in (2,3)
    p,q=build(Path(sys.argv[1]));print(json.dumps(q,sort_keys=True,indent=2))
    if len(sys.argv)==3:
        dst=Path(sys.argv[2]);assert dst.parent.is_dir()and not dst.exists()and not dst.is_symlink()
        with dst.open('xb')as f:f.write(p)
        assert disk(dst)==q['sha256']
