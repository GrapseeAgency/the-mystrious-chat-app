"""AP full metric source cache preflight/seal only; never launches producer.
Root runs the exact printed native-Python source command separately when
fair lane permits. No Blender, no native or art acceptance, no cache rebind.
"""
import argparse,hashlib,json,pathlib,math,shutil,shlex
D=pathlib.Path(__file__).resolve().parent
PY_NATIVE=pathlib.Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/4.3/python/bin/python3.11')
PY_SHA='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
AP_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
DELIVERY_SHA='7276ccdf26c243eff03c864cfd86c6261a855e01cb2fd6d36b63bed81cada611'
PROVENANCE_SHA='12c45e4662835b9fd77586685c68960f50309227002145a4a0d5524a7b957bf0'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,msg):
 if not v:raise RuntimeError(msg)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact source mismatch '+str(p))
p=argparse.ArgumentParser();p.add_argument('--mode',choices=('preflight','seal'),required=True);p.add_argument('--permit',required=True);p.add_argument('--species',required=True,choices=('camellia-japonica','rhododendron-arboreum'))
for n in ('engine','manifest','delivery','provenance','cache','output'):p.add_argument('--'+n,type=pathlib.Path,required=True)
p.add_argument('--cache-sha256')
a=p.parse_args()
need(a.permit==('ROOT_GRANTED_FLORAL_AP3_FULL_METRIC_PREFLIGHT_ONLY'if a.mode=='preflight'else 'ROOT_GRANTED_FLORAL_AP3_FULL_METRIC_SEAL_ONLY'),'root permit only')
need(not a.output.exists()and a.output.parent.is_dir(),'new receipt path required')
engine=a.engine.resolve(strict=True);cache=a.cache.absolute()
need(engine!=cache and engine not in cache.parents and cache not in engine.parents and engine not in a.output.absolute().parents and cache not in a.output.absolute().parents,'disjoint source/cache/receipt')
def check():
 pin(a.manifest,AP_SHA);pin(a.delivery,DELIVERY_SHA);pin(a.provenance,PROVENANCE_SHA);pin(PY_NATIVE,PY_SHA)
 m=json.loads(a.manifest.read_text());d=json.loads(a.delivery.read_text());q=json.loads(a.provenance.read_text());src=m['prepared_source_sha256']
 need(len(src)==33 and set(src)=={p.name for p in engine.glob('*.py')},'complete AP ordinary source closure')
 need(d['AP3_engine_manifest_sha256']==AP_SHA and q['AP_manifest_sha256']==AP_SHA and q['AP_ordinary_delivery_sha256']==DELIVERY_SHA and q['prepared_source_sha256']==src,'dependency provenance mismatch')
 need(q['pure_source_interpreter_version']==[3,11,9]and q['pure_source_interpreter_sha256']==PY_SHA and not q['heavy_cache_producer_executed']and not q['blender_runtime_launched'],'exact native Python static provenance only')
 for n,v in src.items():
  pin(engine/n,v);need(d['ordinary_source_modules'][n]['sha256']==v and d['ordinary_source_modules'][n]['bytes']==(engine/n).stat().st_size,'ordinary source delivery mismatch')
 for n,v in m['support_sha256'].items():pin(a.manifest.parent/n,v)
 return m,q
m,q=check();spec=q['per_species'][a.species]
if a.mode=='preflight':
 need(a.cache_sha256 is None and not cache.exists()and cache.parent.is_dir(),'fresh unexecuted producer destination')
 need(shutil.disk_usage(cache.parent).free>=400*1024**2,'original output disk floor')
 # Source producer is CPU work; root owns scheduling. Printed command
 # explicitly takes the same nonblocking shared lane lock as native author.
 # This preflight does not start the process or acquire a native slot.
 cmd=['flock','-n','/tmp/anuxeve-native.lock',str(PY_NATIVE),str(engine/'native_metric_source_cache.py'),'--species',a.species,'--manifest',str(a.manifest.resolve()),'--output',str(cache)]
 r={'revision':'V268R3ap3','species':a.species,'source_manifest_sha256':AP_SHA,'dependency_provenance_sha256':PROVENANCE_SHA,'ordinary_delivery_sha256':DELIVERY_SHA,'producer_python_sha256':PY_SHA,'cache_producer_has_not_launched':True,'exact_root_command_argv':cmd,'exact_root_shell_command':shlex.join(cmd),'expected_source_frames':q['exact_source_frames'],'expected_bark_source_frames':q['exact_bark_source_frames'],'native_art_acceptance':False}
else:
 need(cache.is_dir()and a.cache_sha256,'fresh actual completed cache manifest digest required')
 cm=cache/'source-cache-manifest.json';pin(cm,a.cache_sha256);c=json.loads(cm.read_text())
 need('previous_metric_cache_manifest_sha256'not in c and 'exact_cache_rebind_changed_nonmetric_source_files'not in c,'no stale R2 metric cache rebind')
 need(c['source_manifest_sha256']==AP_SHA and c['source_sha256']==m['prepared_source_sha256']and c['species']==a.species,'fresh AP exact producer lineage')
 need(c['producer_python_sha256']==PY_SHA and c['producer_python_version']==[3,11,9],'exact native Python arithmetic')
 need(c['source_frames']==q['exact_source_frames']and c['bark_source_frames']==q['exact_bark_source_frames'],'complete actual 61 wood /82 bark shape dates')
 need(c['graph_text_proof']==spec['graph_text_proof']and c['topology']==spec['actual_core_topology'],'current actual graph/topology mismatch')
 need(c['vertex_count']==spec['actual_core_topology']['vertices'],'vertex count mismatch')
 expected={'metric-proof.json','owner-tracks.json','wood-shape-f32le.bin','bark-shape-f32le.bin','bark-shell-topology.json'}
 need(set(c['files'])==expected and set(p.name for p in cache.iterdir())==expected|{'source-cache-manifest.json'},'cache missing or unrelated files')
 for n,v in c['files'].items():pin(cache/n,v['sha256']);need((cache/n).stat().st_size==v['bytes'],'exact cache byte length')
 metric=json.loads((cache/'metric-proof.json').read_text())
 need(metric['axes']==spec['axes']and metric['sites']==spec['sites']and metric['cambial_clocks_monotonic']and metric['original_axis_and_site_identity_preserved'],'actual source graph validation')
 owner=json.loads((cache/'owner-tracks.json').read_text())
 need(sorted(map(int,owner))==spec['actual_owner_site_ids'],'actual owner IDs')
 for n,rows in owner.items():
  need([x[0]for x in rows]==c['source_frames'],'actual per-owner date closure')
  need(all(len(x[1])==3 and all(math.isfinite(v)for v in x[1])for x in rows),'finite owner coordinates')
 bark=json.loads((cache/'bark-shell-topology.json').read_text())
 need(c['bark_vertex_count']==14*bark['actual_flake_count']and all(0<=v<c['bark_vertex_count']for f in bark['faces']for v in f),'actual physical bark-shell topology')
 def frames(file,dates,count,hashes):
  stride=12*count
  need((cache/file).stat().st_size==stride*len(dates)and set(hashes)=={str(x)for x in dates},'actual frame length/key closure '+file)
  with (cache/file).open('rb')as f:
   for date in dates:
    raw=f.read(stride);need(len(raw)==stride and hashlib.sha256(raw).hexdigest()==hashes[str(date)],'actual frame byte hash mismatch '+str(date))
   need(f.read(1)==b'','extra cache data')
 frames('wood-shape-f32le.bin',c['source_frames'],c['vertex_count'],c['frame_f32_sha256'])
 frames('bark-shape-f32le.bin',c['bark_source_frames'],c['bark_vertex_count'],c['bark_frame_f32_sha256'])
 check();pin(cm,a.cache_sha256)
 r={'revision':'V268R3ap3','species':a.species,'source_manifest_sha256':AP_SHA,'dependency_provenance_sha256':PROVENANCE_SHA,'ordinary_delivery_sha256':DELIVERY_SHA,'actual_fresh_metric_cache_manifest_sha256':a.cache_sha256,'actual_producer_python_sha256':PY_SHA,'actual_frame_byte_verification':{'wood':len(c['source_frames']),'bark':len(c['bark_source_frames']),'owner_scalar_samples':spec['actual_owner_scalar_sample_count']},'actual_full_cache_files':c['files'],'actual_graph_text_proof':c['graph_text_proof'],'actual_core_topology':c['topology'],'native_art_acceptance':False,'full_native_author_not_launched':True}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('SEALED_AP3_FULL_METRIC_'+a.mode.upper(),sha(a.output),json.dumps(r),flush=True)
