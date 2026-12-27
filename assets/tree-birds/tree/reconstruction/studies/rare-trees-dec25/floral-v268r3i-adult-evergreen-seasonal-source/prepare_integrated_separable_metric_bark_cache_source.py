"""General exact precompute adapter for combined adult + physical bark
source. Both original core and independent shell shape arrays are locally
precomputed from exact double source and rendered native as full editable
float32 shape keys. No native output dependency or cap increase."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','cache-engine','cache-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());cm=json.loads(a.cache_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items()) and sha(a.cache_engine/'native_metric_source_cache.py')==cm['prepared_source_sha256']['native_metric_source_cache.py']
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'native_metric_source_cache.py';s=(a.cache_engine/'native_metric_source_cache.py').read_text()
old=" count=len(skin.descriptors);frame_hash={}"
new=""" count=len(skin.descriptors);frame_hash={}
 from physical_bark_flakes import FlakePlan
 plan=FlakePlan(skin,skin.rho);bark_frames=sorted(set(frames)|{(x+y)/2 for x,y in zip(frames,frames[1:])if y>=230 and y-x>=2})
 bark_hash={};bark_count=14*len(plan.flakes);previous_pts=None;previous_date=None
 write_json(out/'bark-shell-topology.json',dict(faces=plan.shell_faces,actual_flake_count=len(plan.flakes)))
 def bark_write(b,date,points):
  q,_=plan.positions(points,date);v=array.array('f',(x for t in q for x in t));assert len(v)==3*bark_count
  raw=v.tobytes();b.write(raw);bark_hash[str(date)]=hashlib.sha256(raw).hexdigest()"""
assert s.count(old)==1;s=s.replace(old,new)
old=""" with (out/'wood-shape-f32le.bin').open('wb') as f:
  for date in frames:
   q=array.array('f',(x for v in skin.positions(date)for x in v));assert len(q)==3*count and q.itemsize==4
   raw=q.tobytes();f.write(raw);frame_hash[str(date)]=hashlib.sha256(raw).hexdigest()
   if len(frame_hash)%10==0:print('SOURCE_CACHE_SHAPE',slug,len(frame_hash),flush=True)
 names=['metric-proof.json','owner-tracks.json','wood-shape-f32le.bin']"""
new=""" with (out/'wood-shape-f32le.bin').open('wb') as f,(out/'bark-shape-f32le.bin').open('wb') as b:
  for date in frames:
   points=skin.positions(date);q=array.array('f',(x for v in points for x in v));assert len(q)==3*count and q.itemsize==4
   raw=q.tobytes();f.write(raw);frame_hash[str(date)]=hashlib.sha256(raw).hexdigest()
   if previous_date is not None:
    mid=(previous_date+date)/2
    if mid in bark_frames and mid!=date and mid!=previous_date:
     avg=[tuple((x+y)*.5 for x,y in zip(u,v))for u,v in zip(previous_pts,points)]
     bark_write(b,mid,avg)
   bark_write(b,date,points);previous_date=date;previous_pts=points
   if len(frame_hash)%10==0:print('SOURCE_CACHE_SHAPE_AND_BARK',slug,len(frame_hash),flush=True)
 names=['metric-proof.json','owner-tracks.json','wood-shape-f32le.bin','bark-shape-f32le.bin','bark-shell-topology.json']"""
assert s.count(old)==1;s=s.replace(old,new)
old="graph_text_proof=gp,files=files,scope=";new="graph_text_proof=gp,bark_source_frames=bark_frames,bark_vertex_count=bark_count,bark_frame_f32_sha256=bark_hash,files=files,scope=";assert s.count(old)==1;s=s.replace(old,new)
old="  self.proof=json.loads((self.path/'metric-proof.json').read_text())"
new="""  self.bark_count=d['bark_vertex_count'];self.bark_stride=12*self.bark_count
  assert d['files']['bark-shape-f32le.bin']['bytes']==self.bark_stride*len(d['bark_source_frames'])
  self.bark_topology=json.loads((self.path/'bark-shell-topology.json').read_text())
  self.proof=json.loads((self.path/'metric-proof.json').read_text())"""
assert s.count(old)==1;s=s.replace(old,new)
old="if __name__=='__main__':";new=""" def bark_shape(self,f):
  i=self.doc['bark_source_frames'].index(f);key=str(self.doc['bark_source_frames'][i])
  with (self.path/'bark-shape-f32le.bin').open('rb')as b:
   b.seek(i*self.bark_stride);raw=b.read(self.bark_stride)
  assert len(raw)==self.bark_stride and hashlib.sha256(raw).hexdigest()==self.doc['bark_frame_f32_sha256'][key]
  q=array.array('f');q.frombytes(raw);return q
if __name__=='__main__':"""
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'native_anatomy.py';s=f.read_text()
old='def make_connected_wood(bpy,skin,materials,material_index,obj,collection,stage,flake_material_index=None):'
new='def make_connected_wood(bpy,skin,materials,material_index,obj,collection,stage,flake_material_index=None,metric_cache=None):';assert s.count(old)==1;s=s.replace(old,new)
old=' frames=shape_frames();first=skin.positions(frames[0]);flake=None;plan=None';new=""" frames=shape_frames();flake=None;plan=None
 if metric_cache is None:first=skin.positions(frames[0])
 else:
  q=metric_cache.shape(frames[0]);first=list(zip(q[0::3],q[1::3],q[2::3]))""";assert s.count(old)==1;s=s.replace(old,new)
old="""  from physical_bark_flakes import FlakePlan
  plan=FlakePlan(skin,skin.rho);p,_=plan.positions(first,frames[0])
  fm=bpy.data.meshes.new('Actual thin attached mature bark shell plates');fm.from_pydata(p,[],plan.shell_faces);fm.update()
  fm.materials.append(materials[flake_material_index]);fm.polygons.foreach_set('use_smooth',[False]*len(fm.polygons))
  flake=obj('Real small species bark flakes | attached cambial shell',fm,collection)
  flake['actual_species_flake_count']=len(plan.flakes);flake['physical_juvenile_mature_shell']=True"""
new="""  if metric_cache is None:
   from physical_bark_flakes import FlakePlan
   plan=FlakePlan(skin,skin.rho);p,_=plan.positions(first,frames[0]);faces=plan.shell_faces;flake_count=len(plan.flakes)
  else:
   q=metric_cache.bark_shape(frames[0]);p=list(zip(q[0::3],q[1::3],q[2::3]));faces=metric_cache.bark_topology['faces'];flake_count=metric_cache.bark_topology['actual_flake_count']
  fm=bpy.data.meshes.new('Actual thin attached mature bark shell plates');fm.from_pydata(p,[],faces);fm.update()
  fm.materials.append(materials[flake_material_index]);fm.polygons.foreach_set('use_smooth',[False]*len(fm.polygons))
  flake=obj('Real small species bark flakes | attached cambial shell',fm,collection)
  flake['actual_species_flake_count']=flake_count;flake['physical_juvenile_mature_shell']=True"""
assert s.count(old)==1;s=s.replace(old,new)
old="""   q,_=plan.positions(points,date);fb=flake.shape_key_add(name='Actual bark shell growth frame %07.2f'%date,from_mix=False)
   fb.data.foreach_set('co',array('f',(x for v in q for x in v)));i=ff.index(date)"""
new="""   if metric_cache is None:
    q,_=plan.positions(points,date);raw=array('f',(x for v in q for x in v))
   else:raw=metric_cache.bark_shape(date)
   fb=flake.shape_key_add(name='Actual bark shell growth frame %07.2f'%date,from_mix=False)
   fb.data.foreach_set('co',raw);i=ff.index(date)"""
assert s.count(old)==1;s=s.replace(old,new)
old="""  b=o.shape_key_add(name='Cambial tissue growth frame %04d'%f,from_mix=False);pts=skin.positions(f)
  b.data.foreach_set('co',array('f',(x for v in pts for x in v)))"""
new="""  b=o.shape_key_add(name='Cambial tissue growth frame %04d'%f,from_mix=False)
  if metric_cache is None:
   pts=skin.positions(f);raw=array('f',(x for v in pts for x in v))
  else:pts=None;raw=metric_cache.shape(f)
  b.data.foreach_set('co',raw)"""
assert s.count(old)==1;s=s.replace(old,new)
old="midpts=[tuple((x+y)*.5 for x,y in zip(u,v))for u,v in zip(lastpts,pts)]";new="midpts=[tuple((x+y)*.5 for x,y in zip(u,v))for u,v in zip(lastpts,pts)] if metric_cache is None else None";assert s.count(old)==1;s=s.replace(old,new)
s=s.replace("actual_flakes=len(plan.flakes)","actual_flakes=flake_count")
f.write_text(s)
f=a.output/'author.py';s=f.read_text();s=s.replace('from graph_text_codec import encode_graph,check_stored_graph','from graph_text_codec import encode_graph,check_stored_graph\nfrom native_metric_source_cache import Cache',1)
old='p.add_argument("--output",required=True)';new=old+';p.add_argument("--metric-cache",required=True,type=Path);p.add_argument("--metric-cache-sha256",required=True)';assert s.count(old)==1;s=s.replace(old,new)
old='cfg,axes,sites=graph(slug);proof=validate(slug);rho=slug.startswith("rhodo");rng=random.Random(cfg["seed"]+503)'
new='metric_cache=Cache(slug,args.metric_cache,args.metric_cache_sha256)\ncfg,axes,sites=graph(slug);proof=metric_cache.proof;rho=slug.startswith("rhodo");rng=random.Random(cfg["seed"]+503)';assert s.count(old)==1;s=s.replace(old,new)
old='skin=Skin(cfg,axes,slug)\nstage("metric_graph_validated"';new='skin=Skin(cfg,axes,slug)\nprecomputed_graph_doc,precomputed_graph_text_proof=metric_cache.bind(cfg,axes,sites,skin)\nstage("metric_graph_validated"';assert s.count(old)==1;s=s.replace(old,new)
old="core=make_connected_wood(bpy,skin,materials,M['rho_bark' if rho else 'cam_bark'],obj,wood,stage,M['actual_species_bark_flake'])";new=old[:-1]+',metric_cache)';assert s.count(old)==1;s=s.replace(old,new)
old='living_owner_tracks=source_mounted_tracks(skin,axes,sites,slug,shape_frames())';new='living_owner_tracks=metric_cache.owners\nassert set(living_owner_tracks)=={i for i,s in enumerate(sites)if living_mount_site(s)}';assert s.count(old)==1;s=s.replace(old,new)
old='document,graph_text_proof=encode_graph(cfg,axes,sites)';assert s.count(old)==1;s=s.replace(old,'document,graph_text_proof=precomputed_graph_doc,precomputed_graph_text_proof')
s=s.replace('"physical_bark_flakes.py"))','"physical_bark_flakes.py","native_metric_source_cache.py"))').replace('"physical_bark_flakes.py","author.py")','"physical_bark_flakes.py","native_metric_source_cache.py","author.py")')
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact separable core/bark metric source cache, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s)
s=s.replace('proof.update(dict(blender_version=','proof.update(dict(actual_metric_source_cache_sha256=metric_cache.manifest_sha256,blender_version=',1)
f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),cache_adapter_manifest_sha256=sha(a.cache_manifest),prepared_source_sha256={f.name:sha(f)for f in sorted(a.output.glob('*.py'))},scope='Exact combined adult/core/bark ordinary source, pure precompute native author input; all full native shape and actor keys preserved. Actual native/optic pending.'),indent=2,sort_keys=True)+'\n')
