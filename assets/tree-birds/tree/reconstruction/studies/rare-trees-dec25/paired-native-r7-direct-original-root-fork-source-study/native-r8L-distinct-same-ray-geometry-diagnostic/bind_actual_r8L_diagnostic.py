#!/usr/bin/env python3
"""Bind exact actual native source, prior failed optical receipt and earlier real camera pixels; no native."""
from pathlib import Path
import hashlib,json,ast,sys
Q=Path(__file__).resolve().parent;P=Q.parent;B=P.parent
ACT={'sweetgum':{'pre':'american-sweetgum-v41r8L-direct-lateral-root-native','master':(47842315,'46d0b9c66021b3422f35726df83eb720ea9fc4a9ca2b8db4dacf960933746821'),'author':(14702,'0a1358fef0785c8e2d9297a8bb2c7961964c9d2b1361f36a8ebf8642f0a87048'),'author_guard_sha':'ef86c1356f5cbf025f19ec5eb75e11a1c72a01f79de926b48943f71d0aab69a6','stock':(40715,'0387e13656f9e1dcf2e03f63700df214edf96e92f0858803fa85f8940ce5a4c4'),'stock_guard_sha':'46e4a9d2277dda533cd142ffb1b75487793736d1c1bebae2e95d72316f39101f','projection':(4034,'6e075b37ed5bb3a5d77659104458699e1cc6d4ce4fdaeb4a9ee99af042c8b4a2'),'failure_sha':'c71edf070fd80b0bf1f5536949b20a8255ac0bbd9da93e558c0c9f1a482bce1c'}}
def info(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return {'bytes':p.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
def tup(q):return {'bytes':q[0],'sha256':q[1]}
def bind(k,v):
 m=json.loads((P/'source-manifest.json').read_bytes());p=m['species'][k];R=B/'paired-native-r7-broad-root-foot-matched-optical-source';a=B/(v['pre']+'-author-first');r=B/(v['pre']+'-reopen-first');rn='Direct-Lateral-Root-Native-Guard-Receipt.json';old=ast.parse((R/k/'r7_broad_foot_optical_guard.py').read_text());c=next(ast.literal_eval(x.value)for x in old.body if isinstance(x,ast.Assign)and any(isinstance(z,ast.Name)and z.id=='CFG'for z in x.targets))[k];files={}
 def put(n,path,w):
  actual=info(path);assert actual==w,(n,actual,w);files[n]={'path':str(path.relative_to(B)),'pin':w}
 def sh(n,path,h):return put(n,path,{'bytes':path.stat().st_size,'sha256':h})
 put('source_manifest',P/'source-manifest.json',{'bytes':35726,'sha256':'02e5395ea8e31a03656febaba2554598c64f5e754ed22dfe0cf45fbad25d6288'});put('master',a/p['new_master_name'],tup(v['master']));put('author',a/p['new_master_name'].replace('.blend','.author.json'),tup(v['author']));sh('author_guard',Path(str(a)+'-state')/rn,v['author_guard_sha']);put('stock',r/'Native-Lifecycle-Readback.json',tup(v['stock']));sh('stock_guard',Path(str(r)+'-state')/rn,v['stock_guard_sha']);put('projection',P/f'{k}-Actual-R8L-Direct-Lateral-Root-Same-Ray-Diagnostic-Source-Plan.json',tup(v['projection']));put('geometry_proof',P/p['geometry_proof'],m['files'][p['geometry_proof']]);put('plan',B/c['plan_rel'],tup(c['plan']));put('previous_receipt',B/c['previous_receipt_rel'],tup(c['prevw']));put('previous_png',B/c['previous_png_rel'],tup(c['prevpng']));failure=R/('sweetgum/Actual-R7-Prior-Original-Ray-Crop-Wall-Failure-Safe.json'if k=='sweetgum'else'ginkgo-tighter-original-ray-crop/Actual-R7-Prior-Matched-Crop-Wall-Failure-Safe.json');sh('prior_failure',failure,v['failure_sha']);oldhelper=R/k/'r7_broad_foot_optical_renderer.py';put('old_helper',oldhelper,info(oldhelper))
 d={'schema':'anuxeve.rare-tree.r8L-distinct-root-geometry-optical-bound-inputs.v1','species':k,'input_files':files,'renderer':info(Q/'r8l_geometry_diagnostic.py'),'scope':'Actual post-R8L distinct eight native sample root geometry only. Earlier failed R7 not rerun. Same exact physical rays and held author/stock native evidence; lower OIDN stochastic quality and border context explicit.'};cfile=Q/f'{k}-actual-R8L-diagnostic-config.json'
 with cfile.open('x')as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
 s=Q/f'root-run-{k}-r8L-distinct-geometry-diagnostic-local.sh';op=v['pre']+'-root-geometry-diagnostic-f0506-first';script=f'''#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
Q="$B/{Q.relative_to(B)}"
O="$B/{op}";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$Q/r8l_geometry_diagnostic_guard.py" --config "$Q/{cfile.name}" --config-sha {info(cfile)['sha256']} --authorization rare-r8L-distinct-new-root-geometry-one-optical-diagnostic-v1 --base "$B" --out "$O" --state "$T"
'''
 with s.open('x')as f:f.write(script)
 print(cfile.name,info(cfile),s.name,info(s));return cfile,s
if __name__=='__main__':bind(sys.argv[1],ACT[sys.argv[1]])
