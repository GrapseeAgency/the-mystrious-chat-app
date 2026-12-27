"""Exact active-schedule source half-date chunk from held and passing focal v2.
The original proof logic is unchanged. Substitute only the exact focal date
list using a pinned AST assignment to request consecutive half-dates. Entire
integer/halfdate coverage to be sealed from exact result roster; no native or
continuous-between-sample claim. Each chunk is independent, bounded, new file.
"""
from pathlib import Path
import ast,json,hashlib,sys,io,contextlib
import numpy as np
PIN="ad3f7ff45f58551e9e1564788e5c506b149c7f23482525fd29376cea32909a87"
FOCAL="fa087b15f2794bdb22c10eb7c40acf25c72d004757bf8518813a07da0ed47586"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,start,stop,out):
    d=Path(__file__).resolve().parent
    p=d/'verify_actual_recovered_lateral_socket_and_old_wood_focal_v2.py'
    ref=d/'actual-silk-root3-rounded-focal-whole-wood-v2.json'
    assert sha(p)==PIN and sha(ref)==FOCAL and json.loads(ref.read_bytes())['actual_focal_full_old_wood_and_host_contact_pass']
    assert 0<=start<=stop<1241 and stop-start+1<=160
    assert not out.exists()
    dates=np.arange(start,stop+1,dtype='f8')*.5+220.
    tree=ast.parse(p.read_bytes());match=0
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='dates':
            assert ast.unparse(n.value)=="np.array([220, 221, 223, 244.5, 245, 245.5, 270, 338, 401, 451, 474, 506, 570, 690, 738, 840], dtype='f8')"
            n.value=ast.Name(id="BOUND_DATES",ctx=ast.Load());match+=1
    assert match==1
    ns=dict(__file__=str(p),__name__='exact_focal_source_halfdate_replay',BOUND_DATES=dates)
    exec(compile(ast.fix_missing_locations(tree),str(p),'exec'),ns)
    stream=io.StringIO();rc=0
    with contextlib.redirect_stdout(stream):
        try:ns['verify'](base,'silk',3,'separate_crest_and_cap_source')
        except SystemExit as e:rc=int(e.code)
    r=json.loads(stream.getvalue());assert [x['frame']for x in r['rows']]==dates.tolist()
    assert r['actual_source_landmark_count']==len(dates)
    r.update(scope='Actual recovered Silk active lateral whole host and all actual old wood exact source collision proof on bounded consecutive half-dates, old 8-sided stock before buried f245 switch and rounded thereafter. No native optics or between-sample contact certification.',
       source_focal_v2_sha256=PIN,source_focal_proof_sha256=FOCAL,actual_halfdate_index_range=[start,stop],actual_halfdate_range=[float(dates[0]),float(dates[-1])],actual_halfdate_count=len(dates),
       exact_active_halfdate_chunk_all_pass=rc==0 and r['actual_focal_full_old_wood_and_host_contact_pass'])
    out.write_text(json.dumps(r,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in r.items()if k!='rows'}),flush=True)
    if not r['exact_active_halfdate_chunk_all_pass']:raise SystemExit(3)
if __name__=='__main__':
    base,s,e,out=sys.argv[1:]
    main(Path(base).resolve(),int(s),int(e),Path(out).resolve())
