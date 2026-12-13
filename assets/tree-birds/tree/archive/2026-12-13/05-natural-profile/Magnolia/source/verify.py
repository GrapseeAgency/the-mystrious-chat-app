"""Read-only check on a freshly reopened Magnolia-Saucer.blend; no external input is needed."""
import bpy, json, math, hashlib, sys, numpy as np
from pathlib import Path
from collections import Counter,defaultdict
from mathutils import Vector as V
base=Path(bpy.data.filepath).resolve().parent
s=bpy.context.scene
assert s.name.startswith('01 ') and s.frame_current==492 and s.camera.name.startswith('Anuxeve') and s.frame_end==961
assert not bpy.data.libraries and not [im for im in bpy.data.images if im.filepath]
assert len(bpy.data.scenes)==4
old=next(sc for sc in bpy.data.scenes if sc.name.startswith('02 '));library=next(sc for sc in bpy.data.scenes if sc.name.startswith('03 '))
assert len(old.objects)==611 and len(library.objects)==39
items={o.name:o for o in s.objects if o.get('V67 ID')}
assert len(items)==1016
assert all(o.get('support')=='soil' or o.parent.name==o.get('support') for o in items.values())
assert all(o.data.shape_keys and not o.data.shape_keys.use_relative for o in items.values())
meta=json.loads(bpy.data.texts['Station index • JSON'].as_string())
assert len(meta['Leaf'])==len(set(meta['Leaf']))==23643
assert len(meta['Flower and bud'])==len(set(meta['Flower and bud']))==1796
profiles=json.loads((base/'views.json').read_text())['profiles']
reference=np.array(s.camera.matrix_world.inverted())[:2,:3]
for cam in profiles:
    cc=s.objects[cam['camera']]
    assert np.allclose(reference,np.array(cc.matrix_world.inverted())[:2,:3])
    assert cc.data.type=='ORTHO' and cc.data.sensor_fit=='VERTICAL'
assert (s.render.pixel_aspect_x,s.render.pixel_aspect_y)==(1.,1.)
def positions(me):
    v=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def sample(frame):
    s.frame_set(frame);d=bpy.context.evaluated_depsgraph_get()
    groups=defaultdict(list);mats=defaultdict(list);verts={}
    for inst in d.object_instances:
        if not inst.is_instance:continue
        ob=inst.object;key=ob.name;k=key.split()[0]
        xyz=inst.matrix_world.translation.copy()
        groups[k].append(xyz)
        if key not in verts:verts[key]=positions(ob.data)
        mats[key].append(np.array(inst.matrix_world))
    lo=np.array([np.inf,np.inf]);hi=-lo
    for k,mat in mats.items():
        p=verts[k].T
        for start in range(0,len(mat),128):
            m=reference@np.stack(mat[start:start+128])[:,:3,:]
            xy=m[:,:,:3]@p+m[:,:,3,None]
            lo=np.minimum(lo,xy.min((0,2)));hi=np.maximum(hi,xy.max((0,2)))
    for o in s.objects:
        if not (o.get('V67 ID') or o.name.startswith(('Root flare ','Healed •'))):continue
        if o.get('first sampled age',2)>2+(frame-1)/10:continue
        e=o.evaluated_get(d);m=reference@np.array(e.matrix_world)[:3]
        xy=m[:,:3]@positions(e.data).T + m[:,3,None]
        lo=np.minimum(lo,xy.min(1));hi=np.maximum(hi,xy.max(1))
    assert np.isfinite(lo).all() and np.isfinite(hi).all()
    result={}
    for prof in profiles:
        w,h=prof['width'],prof['height'];cam=s.objects[prof['camera']]
        q=h/cam.data.ortho_scale;off=reference@np.array(cam.location)
        l,t=w/2+q*(lo[0]-off[0]),h/2-q*(hi[1]-off[1])
        r,b=w/2+q*(hi[0]-off[0]),h/2-q*(lo[1]-off[1])
        result[w]={'leftTopRightBottom':[round(z,2)for z in [l,t,r,b]],'controlClearancePx':[round(z,2)for z in [t-prof['header'],h-prof['footer']-b]],'occupiedHeightPct':round((b-t)/h*100,2)}
    return groups,result
report={'blender':bpy.app.version_string,'opened':Path(bpy.data.filepath).name,'SHA256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'originalSceneObjects':len(old.objects),'templateMeshes':len(library.objects),'persistentWoodObjects':len(items),'namedParents':sum(o['support']!='soil' for o in items.values()),'linkedLibraries':len(bpy.data.libraries),'evaluatedInstances':{}}
report['pixelBounds']={}
report['previousNativeSHA256']=s['Previous native SHA256']
report['pixelScope']='Viewport-evaluated mesh and instance vertices at the stated frames, including root flares below the floor and falling tissue. No shadows or backgrounds. Reserves are illustrative, not app measurements.'
report['detachableLeafSites']=sum(a.value>0 for a in s.objects['Leaf • living calendar'].data.attributes['airborne'].data)
report['tepalSites']=len(s.objects['Falling tepals • spring'].data.vertices)
frame_data={}
for fr in [1,31,71,111,151,191,231,338,399,414,471,485,492,512,530,551,596,704,714,764,779,857,915,961]:
    result,bounds=sample(fr);report['pixelBounds'][fr]=bounds;counts={k:len(v) for k,v in result.items()}
    if fr in [399,764]:
        # The longer ground linger means early winter can retain leaf litter,
        # but no leaf may remain at canopy height. Check world-space positions.
        heights=[z.z for z in result.get('Blade',[])]
        report.setdefault('winterResidue',{})[fr]={'count':len(heights),'highestLeafOriginM':round(max(heights,default=0.),5)}
        assert max(heights,default=0.)<.04
    report['evaluatedInstances'][fr]=counts
    print('EVALUATED',fr,counts,bounds[390],flush=True)
r=report['evaluatedInstances']
assert r[1]=={'Blade':8} and r[231]==r[596]==r[961]=={'Blade':22759} and r[492]==r[857] and r[492]['Cup']>1000 and r[764]==r[399] and r[764]['Bud']==1796 and r[414]==r[779]=={'Bud':1796}
assert r[1]['Blade']<r[31]['Blade']<r[71]['Blade']<r[111]['Blade']<r[151]['Blade']<r[191]['Blade']<r[231]['Blade']
# Root-to-parent check follows the exact pre-subdivision annual control geometry.
# Blender evaluates each complete annual pose and every half-year in between.
# It also examines every active leaf station, before the seasonal GN offsets.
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
report['scope']='Native evaluated instance counts. Pre-subdivision woody centerlines, leaves eligible by emergence/retirement, mature cup and bud stations. Excludes contact between smoothed surfaces and falling objects.'
(base/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
