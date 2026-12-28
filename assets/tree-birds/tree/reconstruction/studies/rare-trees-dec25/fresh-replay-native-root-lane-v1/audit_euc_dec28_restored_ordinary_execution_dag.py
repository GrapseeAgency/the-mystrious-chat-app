"""Read-only, fresh recovery audit. Does not invoke or replace the original
144-input contract gate. Missing historical provenance remains a hold.
Checks that all explicitly named stage executables, source arguments, and
static in-tree module imports are present at their original pinned bytes.
No runtime, generated-cache, native, or publication claim.
"""
import ast,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CONTRACT=ROOT/'fresh-replay-native-root-lane-v1/euc_v65_v67_exact_ordinary_source_replay_contract.json'
PIN='6838882becded1ef0c408a0233766ce3a55b0f8de1dcea8a6c86ff24df2975da'
MISSING={
'fresh-replay-native-root-lane-v1/cold_replay_euc_v49_pure_source_draft.py',
'fresh-replay-native-root-lane-v1/euc_v49_pure_cold_source_contract_draft.json'
}
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert H(CONTRACT)==PIN
    m=json.loads(CONTRACT.read_bytes());rows={x['path']:x for x in m['inputs']}
    assert len(rows)==144
    absent=set();bad=[];restored=set()
    for n,r in rows.items():
        p=ROOT/n
        if not p.is_file():absent.add(n);continue
        if p.is_symlink() or p.stat().st_size!=r['bytes'] or H(p)!=r['sha256']:bad.append(n)
        else:restored.add(n)
    assert absent==MISSING and not bad
    sources={s['script'] for s in m['steps']}
    actual_sources=set(sources)
    direct={arg[7:] for s in m['steps'] for arg in s['arguments'] if arg.startswith('source:')}
    actual_sources.update(direct);assert actual_sources<=restored
    assert not absent.intersection(actual_sources)
    expected={r['stage']+'/'+r['filename'] for r in m['generated_exact_expected']}
    labels=set();made=set();files=set()
    for s in m['steps']:
        assert s['label'] not in labels;labels.add(s['label'])
        out={x[6:] for x in s['expected_outputs']};create=s.get('created_directory');pre=s.get('precreate_directory')
        assert len(out)==len(s['expected_outputs']) and not out.intersection(files) and out<=expected
        for q in s['arguments']:
            kind,k=q.split(':',1)
            if kind=='cache':assert k==create or k in out or k in made or k in files,(s['label'],k)
            else:assert kind=='source' and k in restored
        for d in (create,pre):
            if d:assert d not in made;made.add(d)
        assert all(q.split('/')[0] in made for q in out);files.update(out)
    assert files==expected and len(labels)==33
    # Map in-tree named scripts to pinned paths. Conflicting names are
    # explicitly reported; no assumption that these are all runtime imports.
    bymod={}
    for n in rows:
        if n.endswith('.py'):bymod.setdefault(Path(n).stem,[]).append(n)
    seen=set();edges=[];ambiguities=[];hits=[];todo=list(sources)
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);assert n in restored
        text=(ROOT/n).read_text();tree=ast.parse(text)
        for missing in absent:
            if Path(missing).name in text:hits.append((n,missing))
        mods=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):mods.update(a.name.split('.')[0] for a in node.names)
            if isinstance(node,ast.ImportFrom) and node.module:mods.add(node.module.split('.')[0])
        for mod in sorted(mods):
            paths=bymod.get(mod,[])
            if not paths:continue
            if len(paths)>1:
                local=[p for p in paths if Path(p).parent==Path(n).parent]
                if len(local)==1:paths=local
                else:ambiguities.append((n,mod,paths))
            for p in paths:
                assert p in restored;edges.append((n,p));todo.append(p)
    assert not hits
    receipt={'scope':'Immutable Dec28 local recovery audit of original V65–V67 explicitly named execution DAG only; historical 144-input gate remains HELD.',
    'remote_pinned_main':'9c34115ae2722fca7a66640d63c0547e462189b1','original_contract_sha256':PIN,
    'original_required_inputs':len(rows),'restored_exact_original_inputs':len(restored),
    'actually_missing_original_provenance':[rows[x] for x in sorted(absent)],
    'actual_named_stage_count':len(labels),'actual_named_output_count':len(expected),
    'actual_named_stage_source_files':len(actual_sources),'actual_static_in_tree_module_files':len(seen),
    'actual_named_stage_inputs_all_exact':True,'actual_missing_named_execution_dependency':False,
    'actual_static_in_tree_module_edges':edges,'unresolved_static_module_name_ambiguities':ambiguities,
    'actual_in_tree_executable_missing_draft_reference_count':0,
    'original_exact_gate_passed':False,'new_source_replay_authorized_or_executed':False,
    'actual_any_native_execution':False,'native_eligible':False,
    'required_next':'Independent reviewed reconstruction contract from surviving complete stage DAG; no historical draft claim or exact old gate bypass.'}
    o=ROOT/'fresh-replay-native-root-lane-v1/euc-dec28-restored-ordinary-execution-dag-audit.json'
    o.write_text(json.dumps(receipt,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='actual_static_in_tree_module_edges'},sort_keys=True));print(H(o),o.stat().st_size)
if __name__=='__main__':main()
