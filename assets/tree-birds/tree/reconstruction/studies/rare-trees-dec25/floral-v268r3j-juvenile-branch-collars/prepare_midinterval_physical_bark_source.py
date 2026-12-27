"""Additional independent shell-only intermediate source keys where old
cambial normals twist between original dates. Core original 61 shape
dates unchanged; exact raw host linear interpolation used for new plates."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'native_anatomy.py';s=f.read_text()
old="  flake.shape_key_add(name='Basis | no juvenile exfoliation',from_mix=False)"
new="""  flake.shape_key_add(name='Basis | no juvenile exfoliation',from_mix=False)
  ff=sorted(set(frames)|{(x+y)/2 for x,y in zip(frames,frames[1:]) if y>=230 and y-x>=2})
  flake['actual_shell_shape_source_frames']=ff
  def add_flake_key(date,points):
   q,_=plan.positions(points,date);fb=flake.shape_key_add(name='Actual bark shell growth frame %07.2f'%date,from_mix=False)
   fb.data.foreach_set('co',array('f',(x for v in q for x in v)));i=ff.index(date)
   fb.value=0.;fb.keyframe_insert(data_path='value',frame=ff[i-1]);fb.value=1.;fb.keyframe_insert(data_path='value',frame=date)
   if i+1<len(ff):fb.value=0.;fb.keyframe_insert(data_path='value',frame=ff[i+1])
   fb.value=0. if i+1<len(ff) else 1."""
assert s.count(old)==1;s=s.replace(old,new)
old=" for i,f in enumerate(frames[1:],1):"
new=" lastpts=first\n for i,f in enumerate(frames[1:],1):"
assert s.count(old)==1;s=s.replace(old,new)
old="""  if flake is not None:
   q,_=plan.positions(pts,f);fb=flake.shape_key_add(name='Actual bark shell growth frame %04d'%f,from_mix=False)
   fb.data.foreach_set('co',array('f',(x for v in q for x in v)))
   fb.value=0.;fb.keyframe_insert(data_path='value',frame=frames[i-1]);fb.value=1.;fb.keyframe_insert(data_path='value',frame=f)
   if i+1<len(frames):fb.value=0.;fb.keyframe_insert(data_path='value',frame=frames[i+1])
   fb.value=0. if i+1<len(frames) else 1."""
new="""  if flake is not None:
   mid=(frames[i-1]+f)/2
   if mid in ff and mid!=f and mid!=frames[i-1]:
    midpts=[tuple((x+y)*.5 for x,y in zip(u,v))for u,v in zip(lastpts,pts)]
    add_flake_key(mid,midpts)
   add_flake_key(f,pts)
  lastpts=pts"""
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact original host interpolation and intermediate bark shell keys, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Original core 61 shape dates unchanged; bark shell separate midpoint keys on actual core linear interpolation; all quarter-date source proof pending.'),indent=2,sort_keys=True)+'\n')
