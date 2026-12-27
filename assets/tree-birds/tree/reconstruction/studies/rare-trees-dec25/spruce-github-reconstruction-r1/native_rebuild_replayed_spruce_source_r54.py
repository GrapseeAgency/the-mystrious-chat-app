"""Root-only fresh D6 exact source author with proven new juvenile root and
needle source, not historical D9/D10 recovery. No render. Original exact
source code retained, native author substitutes new source direction rows
and adds bounded local root relative keys using proven adjacent time weights.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE));BASE=HERE.parent;SRC=BASE/'colorado-blue-spruce/revision-d6/Source'
def H(x):return hashlib.sha256(x).hexdigest()
def sha(p):return H(Path(p).read_bytes())
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def saved(x):return np.asarray(x,dtype='<f4').tobytes()
def points(k):
    a=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',a);return a.tobytes()
def load(a):
    cache=json.loads((a.cache/'replay-proof.json').read_bytes());raw=(a.cache/'source-expectations.json').read_bytes();assert H(raw)==cache['local_cache_sha256'];D=json.loads(raw);S=SRC.parent/'checks/source-checkpoint.json';m=json.loads(S.read_bytes());pins={}
    for x in m['paths']:
        if x['path'].startswith('Source/'):
            p=SRC.parent/x['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==x['bytes']and sha(p)==x['sha256'];pins[p.name]=x['sha256']
    assert pins==cache['pins'] and len(pins)==10
    r=json.loads((a.root/'source-proof.json').read_bytes());delta=(a.root/'root-delta-pose-cache.f32').read_bytes();proof=json.loads((a.relative/'source-proof.json').read_bytes());assert r['actual_candidate_ready']and r['source_cache_sha256']==H(raw)and H(delta)==r['actual_candidate_local_sha256']and proof['actual_candidate_ready'] and proof['actual_source_delta_cache_sha256']==H(delta)and proof['actual_root_candidate_receipt_sha256']==sha(a.root/'source-proof.json')and proof['actual_source_interpolated_sample_count']==4095
    n=json.loads((a.needles/'source-proof.json').read_bytes());nr=(a.needles/'source-needle-orientation.json').read_bytes();assert n['actual_candidate_local_sha256']==H(nr)and n['actual_original_needle_source_sha256']==cache['actual_juvenile_proof']['source_sites_sha256'] and n['actual_needle_count']==744
    rows={int(k):v for k,v in json.loads(nr).items()};assert sum(map(len,rows.values()))==744
    return D,r,delta,rows,dict(actual_replay_source_sha=sha(a.cache/'replay-proof.json'),actual_relative_key_source_gate_sha=sha(a.relative/'source-proof.json'),actual_root_source_gate_sha=sha(a.root/'source-proof.json'),actual_needle_source_gate_sha=sha(a.needles/'source-proof.json'))
def merge_needle(old,new):
    assert sorted(old)==sorted(new)
    for k in old:
        assert len(old[k])==len(new[k]);
        for a,b in zip(old[k],new[k]):assert all(a[f]==b[f]for f in a if f!='direction')
    return new

def rootkeys(bpy,D,S,driver,VA,expected,rr,delta,receipts):
    dates=rr['actual_key_age_years'];assert len(dates)==196 and dates[0]>=.73 and dates[-1]==34.2 and all(b>a for a,b in zip(dates,dates[1:]))
    off=0;rows=[]
    for i in range(32,39):
        q=expected['branches'][str(i)];o=D.objects[f'Wood seamless proximal support {i:04d}'];K=o.data.shape_keys.key_blocks;assert len(K)==2 and points(K[0])==saved(q['thin'])and points(K[1])==saved(q['full']);basis=K[0];n=len(q['thin']);size=12*len(dates)*n;A=np.frombuffer(delta[off:off+size],'<f4').reshape(len(dates),n,3).astype('f8');off+=size;B=np.asarray(q['thin'],'f8');actual=[]
        for j in range(1,len(dates)-1):
            if not np.any(A[j]):continue
            lo,cur,hi=dates[j-1:j+2];assert hi>cur>lo;v=f'max(0,min(1,(a-{lo:.12f})/{cur-lo:.12f},({hi:.12f}-a)/{hi-cur:.12f}))';assert len(v)<256;shape=o.shape_key_add(name=f'Fresh replay young root physical age row {j:03d}');shape.relative_key=basis;raw=saved(B+A[j]);shape.data.foreach_set('co',np.frombuffer(raw,'<f4'));driver(shape,'value',v,VA);assert points(shape)==raw;actual.append(dict(age_index=j,actual_key_data_sha256=H(raw)))
        assert all(f.driver.is_simple_expression for f in o.data.shape_keys.animation_data.drivers)and points(K[0])==saved(q['thin'])and points(K[1])==saved(q['full']);rows.append(dict(root_axis=i,actual_literal_added_rows=actual))
    assert off==len(delta);S.name='Colorado Blue Spruce | fresh exact D6 source with rooted juvenile shoulders and direct needle sweep';S['historical_D9_D10_native_recovered']=False;S['fresh_source_candidate_only']=True
    p=dict(scope='Fresh D6 exact source native author and original 7 root donor keys preserved, native independent scope and art not accepted.',actual_root_source_rows=rows,source_receipts=receipts,actual_old_direct_needle_rows_replaced_only_direction_source=True)
    D.texts.new('Fresh D6 local root and direct-needle source receipt').write(json.dumps(p,sort_keys=True));S.frame_set(43);return p

def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('cache',type=Path);p.add_argument('root',type=Path);p.add_argument('relative',type=Path);p.add_argument('needles',type=Path);p.add_argument('interwhorl',type=Path);p.add_argument('diagnostic',type=Path);p.add_argument('flush',type=Path);p.add_argument('taper',type=Path);p.add_argument('taperwitness',type=Path);p.add_argument('socket',type=Path);p.add_argument('packedproof',type=Path);p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_COORDINATED_FRESH_D6_REPLAY_SOURCE_ONLY_AUTHOR'and not a.out.exists();import bpy;assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    from native_install_fresh_d6_interwhorl import install_interwhorl
    from native_spruce_r21_exact_authoritative_needle_merge import actual_merge
    from native_spruce_r51_accepted_first_flush import append_accepted
    from native_install_spruce_r54_packed_cambium_age_field import add_cambium
    mergefact={}
    def merge_r21(old,new):
        rows,fact=actual_merge(old,new,a.diagnostic);mergefact.update(fact);rows,flushfact=append_accepted(rows,a.flush);mergefact['actual_first_flush_additive_source']=flushfact;return rows
    def install_all(*args):
        root=rootkeys(*args);bpy0,D,S,drv,VA,expected,rr,delta,receipts=args
        root['actual_new_interwhorl_author_source']=install_interwhorl(bpy0,D,S,drv,VA,a.interwhorl);root['actual_native_juvenile_cambium_and_edge_source']=add_cambium(bpy0,S,D,drv,VA,a.taper,a.taperwitness,a.socket,a.packedproof);root['actual_native_authoritative_needle_merge']=mergefact;D.texts.new('R21 actual native original station-preserving direction repair').write(json.dumps(mergefact,sort_keys=True))
        return root
    q,r,blob,new,fact=load(a);src=SRC/'build_tree.py';text=src.read_text();needle='assert K==\'spruce\';JUVENILE=JR.prepare(P,source_blueprint(P,K),source_branch_geometry);assert len(JUVENILE)>15';assert text.count(needle)==1;text=text.replace(needle,needle+'\nJUVENILE=MERGE_NEW_SOURCE_NEEDLE_ROWS(JUVENILE,EXACT_NEW_D6_NEEDLE_ROWS)')
    save='bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()),compress=True,check_existing=False)';assert text.count(save)==1;text=text.replace(save,'FRESH_D6_NATIVE_RECEIPT=INSTALL_NEW_ROOT_KEYS(bpy,D,S,driver,VA,EXACT_D6_SOURCE_CACHE,ROOT_SOURCE_RECEIPT,ROOT_DELTA_CACHE,SOURCE_RECEIPTS)\n'+save)
    sys.argv=[sys.argv[0],'--','spruce',str(a.out)];context=dict(__name__='__main__',__file__=str(src),MERGE_NEW_SOURCE_NEEDLE_ROWS=merge_r21,EXACT_NEW_D6_NEEDLE_ROWS=new,INSTALL_NEW_ROOT_KEYS=install_all,EXACT_D6_SOURCE_CACHE=q,ROOT_SOURCE_RECEIPT=r,ROOT_DELTA_CACHE=blob,SOURCE_RECEIPTS=fact);exec(compile(text,str(src),'exec'),context);actual=context['FRESH_D6_NATIVE_RECEIPT'];actual.update(actual_native_file_sha256=sha(a.out),actual_native_file_bytes=a.out.stat().st_size);print(json.dumps({k:v for k,v in actual.items()if k!='actual_root_source_rows'},sort_keys=True),flush=True)
if __name__=='__main__':main()
