"""Rebuild an editable dated research scene without changing the app or inputs."""
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent
if len(sys.argv)!=3:raise SystemExit('Usage: python3 rebuild.py NEW_OUTPUT_DIRECTORY 1700|1777|1793')
out=Path(sys.argv[1]).resolve();day=sys.argv[2];manifest=json.loads((P/'manifest.json').read_text())
if day not in manifest['dates']:raise SystemExit('Only the three documented static dates are supported')
if out.exists():raise SystemExit('Use a new output directory; refusing to overwrite')
def digest(b):return hashlib.sha256(b).hexdigest()
for name,want in manifest['sourceFiles'].items():
 if digest((P/'source'/name).read_bytes())!=want:raise SystemExit('Changed source: '+name)
for rel,want in manifest['dependencies'].items():
 if digest((P/rel).read_bytes())!=want:raise SystemExit('Dependency does not match checkpoint: '+rel)
record=manifest['dates'][day];chunks=[]
for part in record['parts']:
 b=(P/'inputs'/part['file']).read_bytes()
 if len(b)!=part['bytes'] or digest(b)!=part['sha256']:raise SystemExit('Input part mismatch: '+part['file'])
 chunks.append(b)
compressed=b''.join(chunks)
if digest(compressed)!=record['gzipSHA256']:raise SystemExit('Compressed pose hash mismatch')
raw=gzip.decompress(compressed)
if digest(raw)!=record['rawSHA256']:raise SystemExit('Pose hash mismatch')
out.mkdir(parents=True);pose=out/'pose.json';pose.write_bytes(raw)
stage=(P/'../../Original-Garden-Stage.blend').resolve();prototypes=(P/'../../source').resolve()
def run(scene,script,args,label):
 cmd=['blender','-b','-t','2','--disable-autoexec',str(scene),'--python-exit-code','2','--python',str(P/'source'/script),'--',*map(str,args)]
 with (out/(label+'.log')).open('w') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
run(stage,'author_snapshot.py',[pose,prototypes,out/'raw.blend'],'author')
run(out/'raw.blend','station_policy.py',['apply',P/'source/extended-station-policy.json',out/'facing.blend'],'shared-facing')
run(out/'facing.blend','apply_stations.py',[P/'source',out/'editable.blend'],'shared-rest')
run(out/'editable.blend','check_snapshot_lamina.py',[out/'lamina.json'],'lamina')
run(out/'editable.blend','check_coplanar_lamina.py',[out/'coplanar.json'],'coplanar')
a=json.loads((out/'lamina.json').read_text());b=json.loads((out/'coplanar.json').read_text());receipt={'day':int(day),'inputSHA256':record['rawSHA256'],'positiveLeafBlades':a['positive_leaf_blades'],'laminaPairs':len(a['detected_lamina_crossings']),'coplanarNearPairs':len(b['detectedCoplanarOrNearContactPairs']),'scope':'This exact static lamina sample only. No wood, petiole, bird, continuous motion, species calibration or Profile readiness claim.'};(out/'receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
if receipt['laminaPairs'] or receipt['coplanarNearPairs']:raise SystemExit('This replay does not match the held static clearance result')
