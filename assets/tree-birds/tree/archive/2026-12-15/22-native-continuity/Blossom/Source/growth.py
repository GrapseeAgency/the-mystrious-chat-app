"""One changing garden view. Direct Cycles exposures, no still holds or generated motion.
Usage in delivery: python3 Source/growth.py scratch/garden  OR  python3 Source/growth.py --verify
"""
from pathlib import Path
import hashlib,json,runpy,sys,struct,subprocess as sp
base=Path(__file__).resolve().parent.parent;proof=base/'Proof'
path=proof/'Yoshino-At-the-Garden-Wall.mp4';record=proof/'At-the-Garden-Wall.json'
shots=runpy.run_path(str(base/'Source'/'shots.py'));times=shots['garden_dates']
fps=6;wh=(500,600);name='Yoshino-A-Bud-Becomes-a-Branch.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
wall=read(proof/'Studio'/'wall.json')
def observations(d):
 assert wall['inputs']==d['inputs']=={name:sha(base/name)}
 rows={r['frame']:r for r in wall['frames']+d['frames']}
 assert len(rows)==len(wall['frames'])+len(d['frames'])
 assert [r['frame']for r in d['frames']]==[x[1]for x in shots['listings']('garden')]
 assert times==sorted(set(times)) and times[0]==1 and times[-1]==1702
 selected=[rows[t]for t in times]
 assert len(set(r['sha256']for r in selected))==len(selected)
 for t,r in zip(times,selected):
  assert r['frame']==r['actual']==t and r['kind']=='wall' and r['camera']==shots['cameras']['wall']
  assert (r['width'],r['height'])==wh and r['samples']==5
  assert r['file']==shots['still_name']('wall',t)
 return selected
def encode(d,folder):
 rows=observations(d);stills={r['frame']for r in wall['frames']}
 args=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','1','-f','image2pipe',
 '-framerate',str(fps),'-vcodec','png','-i','-','-an','-filter_threads','1','-c:v','libx264','-crf','13',
 '-threads','2','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
 with sp.Popen(args,stdin=sp.PIPE)as p:
  for r in rows:
   file=(proof/'Studio' if r['frame']in stills else folder)/r['file']
   png=file.read_bytes();assert sha(file)==r['sha256'] and struct.unpack('>II',png[16:24])==wh
   p.stdin.write(png)
  p.stdin.close()
  assert p.wait()==0
def check(d):
 rows=observations(d)
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
 'stream=codec_name,width,height,duration,nb_frames,r_frame_rate,pix_fmt','-of','json',str(path)]))['streams'][0]
 assert meta['codec_name']=='h264' and (meta['width'],meta['height'])==wh and meta['pix_fmt']=='yuv420p'
 assert meta['r_frame_rate']==f'{fps}/1' and int(meta['nb_frames'])==len(rows)
 assert abs(float(meta['duration'])-len(rows)/fps)<.001
 raw=sp.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(path),'-map','0:v','-an',
 '-threads','1','-f','framemd5','-']).decode()
 marks=[line.split(',')[-1].strip()for line in raw.splitlines() if not line.startswith('#')]
 assert len(marks)==len(set(marks))==len(rows)
 return dict(file=path.name,sha256=sha(path),metadata=meta,frames=times,decoded_yuv420p_md5=marks,
 source=d,shared_frames=[r['frame']for r in wall['frames'] if r['frame']in times],
 scope='The studio garden camera follows one tree. Native Cycles poses from the listed dates, neither interpolated nor held. Seven PNGs are shared with Studio/wall.json; other exposures are recorded here. Growth and seasons are time-compressed, not literal annual kinetics.')
if __name__=='__main__':
 assert len(sys.argv)==2
 if sys.argv[1]=='--verify':
  report=read(record)
  assert report==check(report['source'])
 else:
  folder=Path(sys.argv[1]);extra=read(folder/'garden.json');encode(extra,folder);report=check(extra)
  record.write_text(json.dumps(report,indent=2,ensure_ascii=False))
 print('PASS',path.name,len(times),'different frames,',report['metadata']['duration'],'seconds')
