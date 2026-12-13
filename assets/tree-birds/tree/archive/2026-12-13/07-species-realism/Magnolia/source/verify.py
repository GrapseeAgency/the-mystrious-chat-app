"""Read-only geometry and calendar checks on a freshly reopened Orchard file.
No project scripts run from Blender Text blocks. No app or device is exercised.
"""
from pathlib import Path
from collections import Counter
import json,bpy,hashlib,numpy as np
from mathutils import kdtree
s=bpy.context.scene;file=Path(bpy.data.filepath);base=file.resolve().parent
p=next(sc for sc in bpy.data.scenes if sc.name.startswith('04'))
assert s.name.startswith('01') and s.frame_current==485 and s.camera.name.startswith('Field') and s.frame_end==961
assert not bpy.data.libraries and len(bpy.data.scenes)==4
images={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.filepath}
assert len(images)==7
assert s['Previous native SHA256']=='a40471a6f9c77060ebdbb309f8ce0b28981d81c4f4ee2162ce9adfa77e67cffc'
assert s['Git source']=='0bdd2085697cd06e14362d120a20db9c0e9fc4ce'
assert p.camera.name.startswith('Mirror') and p.camera.data.type=='ORTHO'
assert (p.render.resolution_x,p.render.resolution_y)==(752,1482)
assert p.render.film_transparent
assert not [o for o in p.objects if o.name.startswith(('Hummock','Orchard floor','Field /'))]
meta=json.loads(bpy.data.texts['Station index • JSON'].as_string())
assert len(set(meta['Leaf']))==23643 and len(set(meta['Flower and bud']))==1796
report={'blender':bpy.app.version_string,'opened':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'previousNativeSHA256':s['Previous native SHA256'],'previousCommit':s['Git source'],'linkedLibraries':len(bpy.data.libraries),'packed':images,'profileCamera':{'name':p.camera.name,'location':p.camera.location[:],'euler':p.camera.rotation_euler[:],'ortho':p.camera.data.ortho_scale},'scenes':{sc.name:len(sc.objects)for sc in bpy.data.scenes},'evaluatedInstances':{}}
def positions(me):
 v=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',v);return v.reshape(-1,3)
def samples(sc,years):
 bpy.context.window.scene=sc
 prefix='Field / ' if sc==s else 'Profile / '
 r={}
 for fr in years:
  sc.frame_set(fr);d=bpy.context.evaluated_depsgraph_get();counts=Counter();h=0.
  for inst in d.object_instances:
   if not inst.is_instance:continue
   k=inst.object.name.split()[0];counts[k]+=1
   if k=='Blade' and fr in [399,764]:h=max(h,inst.matrix_world.translation.z)
  r[fr]=dict(counts)
  if fr in [399,764]:
   report.setdefault('winterMaxLeafOriginM',{}).setdefault(sc.name,{})[fr]=round(h,5)
   assert h<.041
  print('EVALUATED',sc.name,fr,r[fr],flush=True)
 assert r[1]=={'Blade':8} and r[231]==r[596]==r[961] and r[596]['Blade']>22759
 assert r[492]==r[857] and r[492]['Cup']>2000 and r[764]==r[399] and r[414]==r[779]
 assert r[414]=={'Bud':1796+len(sc.objects[prefix+'Spur casings'].data.vertices)}
 assert all(r[a]['Blade']<r[b]['Blade'] for a,b in zip([1,31,71,111,151,191],[31,71,111,151,191,231]))
 return r
for sc in [s,p]:
 report['evaluatedInstances'][sc.name]=samples(sc,[1,31,71,111,151,191,231,338,399,414,471,485,492,512,530,551,596,704,714,764,779,857,915,961])
def attr(o,n):
 a=o.data.attributes[n].data;v=np.empty(len(a),dtype='f');a.foreach_get('value',v);return v
def maxerr(coords,pts,idx):
 if len(idx)==0:return 0.
 best=0.
 for j in range(0,len(idx),2048):
  p=pts[j:j+2048];axes=coords[idx[j:j+2048]]
  d=axes[:,1:]-axes[:,:-1];delta=p[:,None]-axes[:,:-1]
  t=np.clip((d*delta).sum(2)/np.maximum(1.e-16,(d*d).sum(2)),0,1)
  e=delta-d*t[:,:,None]
  best=max(best,float(np.sqrt((e*e).sum(2).min(1).max())))
 return round(best*1000,6)
def examine(scene):
 bpy.context.window.scene=scene
 wood=sorted((o for o in scene.objects if o.get('V67 ID')),key=lambda o:o['branch order'])
 ids={o['V67 ID']:j for j,o in enumerate(wood)}
 assert len(ids)==1016 and wood[0]['V67 ID']=='trunk'
 births=np.array([o['first sampled age']for o in wood])
 parent=np.array([ids.get(o['support'],0)for o in wood])
 assert all(o.parent['V67 ID']==o['support'] for o in wood[1:])
 carriers=[next(o for o in scene.objects if o.name.endswith(n)) for n in ['Leaf • living calendar','Bud • winter casing','Flower • before leaves']]
 a,b,c=carriers
 assert len(a.data.vertices)==23643 and len(b.data.vertices)==len(c.data.vertices)==1796
 b0=attr(a,'born');b1=attr(a,'retire')
 names=np.array([ids[n.split(':')[0]]for n in meta['Leaf']])
 cups=np.array([ids[n.split(':')[0]]for n in meta['Flower and bud']])
 for o in wood+carriers:
  for mod in o.modifiers:mod.show_viewport=False
 for o in wood+[a]:
  assert all(k.interpolation=='KEY_LINEAR' for k in o.data.shape_keys.key_blocks)
 M=np.empty((len(wood),12,3),dtype='d');result={}
 for fr in list(range(1,232,5))+[4,8,28,43,67,99,132,145,149,194,228]:
  age=2+(fr-1)/10;scene.frame_set(fr);d=bpy.context.evaluated_depsgraph_get();live=np.where(births<age+1-1.e-6)[0]
  M.fill(0.)
  for i in live:
   o=wood[i];e=o.evaluated_get(d);sectors=(28,16,11,8,6)[o['branch order']]
   v=positions(e.data).astype('d').reshape(-1,sectors,3).mean(1)
   M[i,:len(v)]=v;M[i,len(v):]=v[-1]
  j=live[1:];anchor=positions(a.evaluated_get(d).data).astype('d');k=(b0<age)&(age<b1+.69)
  result[fr]={'axes':len(live),'tipHeightM':round(float(M[:,:,2].max()),5),'maxWoodOffsetMm':maxerr(M,M[j,0],parent[j]),'eligibleLeaves':int(k.sum()),'maxLeafOffsetMm':maxerr(M,anchor[k],names[k])}
  if fr==231:
   result[fr]['maxFlowerOffsetMm']=maxerr(M,positions(c.evaluated_get(d).data),cups)
   result[fr]['maxBudOffsetMm']=maxerr(M,positions(b.evaluated_get(d).data),cups)
   result[fr]['firstBranchM']=round(float(min(M[i,0,2] for i,o in enumerate(wood) if o['branch order']==1)),4)
 for field in ['maxWoodOffsetMm','maxLeafOffsetMm']:
  print(scene.name,field,max(z[field]for z in result.values()),flush=True)
 return result
report['controlGeometry']={scene.name:examine(scene)for scene in bpy.data.scenes if scene.name.startswith(('01','04'))}
# Check every extra branch against its specific recorded parent-segment coordinate.
def side(sc):
 prefix='Field / ' if sc==s else 'Profile / '
 rec=json.loads(bpy.data.texts[prefix+'Spur index'].as_string())
 wood=sc.objects[prefix+'Spur wood'];source={o['V67 ID']:o for o in sc.objects if o.get('V67 ID')}
 carrier=sc.objects[prefix+'Soft terminal leaves']
 offsets={name:k for name,parent,t,age,n,k in rec}
 idx={name:j for j,name in enumerate(source)}
 base=len(source)
 samples=np.empty((base*12,3),dtype='d')
 def pos(col):
  a=np.empty(len(col)*3,dtype='f');col.foreach_get('co',a);return a.reshape(-1,3).astype('d')
 def at(o,age):
  keys=o.data.shape_keys.key_blocks
  key=next((b for b in keys if int(b.name.split()[-1])==age),keys[0]);return pos(key.data)
 assert len(wood.data.shape_keys.key_blocks)==24 and len(carrier.data.shape_keys.key_blocks)==24
 istart=np.array([k for _,_,_,_,_,k in rec])
 aisle=np.array([offsets[parent]+base*12 if parent in offsets else idx[parent]*12 for _,parent,*_ in rec])
 t=np.array([r[2]for r in rec]);a=np.floor(t).astype(int);mix=(t-a)[:,None];i=aisle+a
 births=np.array([r[3]for r in rec])
 flowers=pos(sc.objects[prefix+'Side flowers'].data.vertices)
 casings=pos(sc.objects[prefix+'Spur casings'].data.vertices)
 assert np.allclose(casings,flowers)
 ends=np.array([k+n-1 for name,parent,t,age,n,k in rec if n==5])
 assert len(ends)>0
 full=at(wood,25);tips=full[ends];td=kdtree.KDTree(len(tips))
 for j,y in enumerate(tips):td.insert(y,j)
 td.balance()
 error=float(max(td.find(y)[2] for y in flowers))
 # Assign every new leaf origin to the closest mature segment, then check that
 # same segment and interpolation fraction over all 24 authored annual cages.
 blades=at(carrier,25)
 m=10;mid=kdtree.KDTree(len(ends)*4)
 start=(ends[:,None]-np.array([4,3,2,1])[None,:]).ravel()
 for k,v in enumerate((full[start]+full[start+1])/2):mid.insert(v,k)
 mid.balance()
 q=np.array([[start[w[1]]for w in mid.find_n(point,m)]for point in blades])
 seg=full[q+1]-full[q];d=blades[:,None]-full[q]
 tt=np.clip((d*seg).sum(2)/np.maximum(1.e-16,(seg*seg).sum(2)),0.,1.)
 distances=np.linalg.norm(d-seg*tt[:,:,None],axis=2);a=np.arange(len(blades));b=distances.argmin(1)
 anchor=q[a,b];u=tt[a,b,None]
 maxima={};born=attr(carrier,'born')
 for age in range(2,26):
  for j,o in enumerate(source.values()):
   axes=at(o,age).reshape(-1,(28,16,11,8,6)[o['branch order']],3).mean(1)
   samples[12*j:12*j+len(axes)]=axes
  branch=at(wood,age);allpos=np.concatenate([samples,branch])
  roots=allpos[i]*(1.-mix)+allpos[i+1]*mix
  live=(age>=births)
  e=np.linalg.norm(roots-branch[istart],axis=1)
  match=branch[anchor]*(1-u)+branch[anchor+1]*u
  z=np.linalg.norm(match-at(carrier,age),axis=1)
  maxima[age]={'active':int(live.sum()),'branchOffsetMm':round(float(e[live].max(initial=0))*1000.,6),'leafOffsetMm':round(float(z[age>born].max(initial=0))*1000.,6)}
 return {'additionalAxes':len(rec),'addedLeafSites':len(blades),'addedFlowerSites':len(flowers),'matureFlowerToTipMm':round(error*1000,6),'boundsM':[full.min(0).tolist(),full.max(0).tolist()],'annual':maxima}
report['supplementaryGeometry']={sc.name:side(sc) for sc in [s,p]}
report['scope']='Instance counts from Blender. Anchor offsets in mm on pre-subdivision controls. Added axes and their leaves are checked at 24 annual poses; inherited axes and eligible leaves at 58 growth times. Excludes surface collisions, denoising and any app integration.'
(base/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('Finished support checks',flush=True)
