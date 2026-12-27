"""Actual H3 native graph log as observed, compare standalone bundled
Python exact graph digest and separate ordinary source interpreter digest.
Never invokes Blender or a native scene."""
import argparse,json,hashlib,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('engine','native-log','bundled-python','ordinary-python','output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
line=next(x for x in a.native_log.read_text().splitlines()if 'axial_graph_bounded_json_ready' in x)
native=json.loads(line.split('AUTHOR_STAGE ',1)[1])['canonical_graph_sha256']
code="""import json,sys
from plant_graph import graph
from graph_text_codec import encode_graph
cfg,axes,sites=graph('camellia-japonica');_,p=encode_graph(cfg,axes,sites)
print(json.dumps(dict(version=list(sys.version_info[:3]),graph_sha256=p['canonical_graph_sha256'])))"""
rows=[]
for exe in (a.bundled_python,a.ordinary_python):
 q=json.loads(subprocess.check_output([str(exe),'-c',code],cwd=a.engine,text=True));q['python_executable_sha256']=sha(exe);rows.append(q)
assert rows[0]['version']==[3,11,9] and rows[0]['graph_sha256']==native and rows[1]['graph_sha256']!=native
a.output.write_text(json.dumps(dict(scope='Actual observed Cam H3 native graph canonical digest exact to standalone bundled Python, ordinary other interpreter held. No native execution.',actual_h3_native_graph_sha256=native,actual_native_log_sha256=sha(a.native_log),bundled=rows[0],ordinary=rows[1]),indent=2,sort_keys=True)+'\n')
print(native,rows,flush=True)
