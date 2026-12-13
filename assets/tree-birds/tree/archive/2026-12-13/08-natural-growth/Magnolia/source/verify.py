"""Native Blender readback, run in a new process. See REPRODUCE.md."""
from pathlib import Path
import bpy,sys,hashlib,json,collections,numpy as np
D=Path(sys.argv[sys.argv.index('--')+1])
def ar(v):
 a=np.empty(len(v)*3,dtype='f');v.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def width(m,z=.12):
 v=ar(m.vertices)
 idx=np.empty(len(m.edges)*2,dtype='i');m.edges.foreach_get('vertices',idx)
 a,b=v[idx.reshape(-1,2)].transpose(1,0,2)
 use=(a[:,2]>=z)!=(b[:,2]>=z)
 a=a[use];b=b[use]
 sec=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
 assert len(sec)>3
 return round(float(np.ptp(sec[:,:2],axis=0).mean()*1000),2)
def read_json(n):return json.loads(bpy.data.texts[n].as_string())
def report(s):
 bpy.context.window.scene=s
 field=s.name.startswith('01')
 ob={o['V67 ID']:o for o in s.objects if o.get('V67 ID')};assert len(ob)==1016
 prefix='Field / 'if field else 'Profile / '
 spp=read_json(prefix+'Spur index')
 feathers=read_json(prefix+'Feather history')
 # Measure insertion stations across the keyed rings without measuring a shadow,
 # cambial displacement or the silhouette of an oblique limb.
 fork={}
 for k,o in sorted(ob.items()):
  assert (k=='trunk' or ob[o['support']]['first sampled age']<=o['first sampled age'])
  if o['support']!='trunk':continue
  age=o['first sampled age']
  z=np.array([ar(q.data)[:(28,16,11,8,6)[o['branch order']]].mean(0)[2] for q in o.data.shape_keys.key_blocks if int(q.name[-2:])>=age])
  fork[k]=dict(age=age,at_birth_m=round(float(z[0]),4),at_25_m=round(float(z[-1]),4),vertical_range_mm=round(float(np.ptp(z))*1000,5))
  assert np.ptp(z)<.001
 assert len(fork)==10
 assert all(z[3]>=ob[z[1]]['first sampled age']for z in spp if z[1]in ob)
 foliage=s.objects[prefix+'Soft terminal leaves'];shoots=s.objects[prefix+'Spur wood']
 def prop(k):
  d=foliage.data.attributes[k].data;a=np.empty(len(d),dtype='f');d.foreach_get('value',a);return a
 i=prop('segment').astype(int);u=prop('knot fraction')[:,None]
 max_dev=0.
 for q,z in zip(foliage.data.shape_keys.key_blocks,shoots.data.shape_keys.key_blocks):
  w=ar(z.data);v=ar(q.data)
  max_dev=max(float(np.linalg.norm(v-(w[i]*(1-u)+w[i+1]*u),axis=1).max()),max_dev)
 assert max_dev<.00001
 Y=[*ob.values(),shoots,s.objects[prefix+'Feather shoots']]
 ages=[];calendar={}
 for f in [*range(1,232,10),338,399,414,471,485,492,512,530,551,596,704,714,764,779,857,915,961]:
  s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();count=collections.Counter()
  top=-100.
  for inst in g.object_instances:
   if not inst.is_instance:continue
   kind=inst.object.name.split()[0];count[kind]+=1
   if kind=='Blade' and f in (399,764):top=max(top,inst.matrix_world.translation.z)
  if f>231:
   if f in (399,764):assert top<=.05
   calendar[str(f)]=dict(count);continue
  y=2+(f-1)//10
  H=max(float(np.max(v[:,2]))for o in Y if o.get('first sampled age',2)<=y and len(v:=ar(o.evaluated_get(g).data.vertices)))
  d=width(ob['trunk'].evaluated_get(g).data)
  entry=dict(year=y,frame=f,wood_height_m=round(H,3),stem_diameter_mm_at_12cm=d,permanent_main_arms=sum(z['age']<=y for z in fork.values()),permanent_axes_incl_spurs=sum(o['first sampled age']<=y for o in ob.values())+sum(z[3]<=y for z in spp),temporary_shoots=sum(z[2]<=y and z[3]>y for z in feathers),leaves=count['Blade'],buds=count['Bud'])
  ages.append(entry)
  print(s.name[:2],entry,flush=True)
 print('CHECK',s.name,calendar,flush=True)
 assert ages[0]['temporary_shoots']==2 and ages[0]['permanent_main_arms']==0
 assert ages[-1]['permanent_main_arms']==10 and ages[-1]['temporary_shoots']==0
 assert all(x['stem_diameter_mm_at_12cm']<z['stem_diameter_mm_at_12cm'] for x,z in zip(ages,ages[1:]))
 assert calendar['492']['Cup']==calendar['857']['Cup']==(7288 if field else 3403)
 assert ages[-1]['leaves']==calendar['596']['Blade']==(45624 if field else 29570)
 assert set(calendar['779'])=={'Bud'}
 return dict(original_axes=len(ob),spurs=len(spp),temporary_shoots_over_lifetime=len(feathers),soft_leaf_count=len(i),max_soft_leaf_attachment_error_on_annual_cages_mm=round(1000*max_dev,5),main_forks=fork,summer=ages,seasonal_instances=calendar)
images={x.name:hashlib.sha256(x.packed_file.data).hexdigest() for x in bpy.data.images if x.packed_file}
assert len(images)==7 and len(bpy.data.scenes)==4 and not bpy.data.libraries
proof={'Blender':bpy.app.version_string,'fileSHA256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'packed':images,'scenes':[s.name for s in bpy.data.scenes],'method':'Summer measurements at 24 annual frames. Height: evaluated woody mesh, not foliage. Diameter: average X/Y span of the evaluated trunk mesh at z = 0.12 m, excludes root flares. Fork: mean of its first annual control ring. Counts at sampled frames only. No collision or botanical calibration claim.'}
for s in bpy.data.scenes:
 if s.name.startswith(('01','04')):proof[s.name[:2]]=report(s)
(D/'verification.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
