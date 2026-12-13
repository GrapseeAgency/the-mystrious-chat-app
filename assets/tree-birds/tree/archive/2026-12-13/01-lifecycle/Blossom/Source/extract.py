# Produce geometry caches from the exact original Blender meshes, never a prior derivative.
import bpy, numpy as np, sys, json, collections, time
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
src=root/'baseline'; cache=root/'cache'; cache.mkdir(exist_ok=True)
def geo(o):
 v=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',v)
 v=v.reshape(-1,3)
 m=np.array(o.matrix_world,dtype='f')
 return v@m[:3,:3].T + m[:3,3]
def openblend(b):
 bpy.ops.wm.open_mainfile(filepath=str(b.absolute()),load_ui=False,use_scripts=False)
 return {o.name:o for o in bpy.data.collections['01 Woody organs'].objects}
def woodcache():
 files={float(p.stem.replace('p','.')):p for p in (root/'samples').glob('*.blend')}
 files.update({float(p.name.split('-')[0].replace('p','.')):p for p in (src/'structural/older-structural/assets').glob('*-dormant.blend')})
 files[62.6]=src/'mature/study-broad-boughs-62p6-final-editable.blend'
 for age,b in sorted(files.items()):
  obs=openblend(b)
  print(f'SAMPLE {age} {len(obs)} trunk: {len(obs["TRUNK"].data.vertices)}, B01 {len(obs["B01"].data.vertices) if "B01" in obs else "-" }',flush=True)
  np.savez_compressed(cache/('pose-'+str(age)),**{k:geo(o)for k,o in obs.items()})
  if age==62.6:
   (cache/'tree.json').write_text(json.dumps({k:dict(o.items())for k,o in obs.items()},indent=2,default=str))
def flora():
 for label in ['leaf-out','bloom']:
  wood=openblend(src/f'mature/broad-boughs-masses-{label}-final-editable.blend')
  woody=np.load(cache/'pose-62.6.npz')
  print('Wood comparison',label,len(wood),max(np.abs(geo(o)-woody[k]).max() for k,o in wood.items()),flush=True)
  def serialize(o):
   return {'v':geo(o).tolist(),'f':[list(f.vertices) for f in o.data.polygons],'mat':[f.material_index for f in o.data.polygons]}
  if label=='leaf-out':
   l=bpy.data.collections['04 Alternate blades'].objects
   leaves=[o for o in l if not o.name.endswith('.petiole')]
   att=[(o.name,o['woody_branch_id'],geo(l[o.name+'.petiole'])[:5].mean(0).tolist(),geo(o)[56].tolist()) for o in leaves]
   originals=[(serialize(o),serialize(l[o.name+'.petiole'])) for o in leaves[::170]]
   (cache/'leaves.json').write_text(json.dumps({'sites':att,'variants':originals}))
  else:
   p=bpy.data.collections['02 Pedicels'].objects; f=bpy.data.collections['03 Single flowers'].objects
   cl=[o for o in p if o.name.endswith('.cluster')]; att=[];originals=[]
   groups=collections.defaultdict(list)
   for fo in f: groups[fo.name.rsplit('.',1)[0]].append(fo.name)
   print('Clusters, groups:',len(cl),len(groups),list(set(groups)-{o.name[:-8]for o in cl})[:4],flush=True)
   for i,o in enumerate(cl):
    nm=o.name[:-8];pts=geo(o)
    group=groups.get(nm) or [name for sid,names in groups.items() if sid.startswith(nm+':Y') for name in names]
    if not group: raise ValueError(nm)
    att.append((o.name,f[group[0]]['woody_branch_id'],pts[:5].mean(0).tolist(),pts[-5:].mean(0).tolist(),len(group)))
    if i%60==0: originals.append((serialize(o),[(serialize(f[n]),serialize(p[n+'.pedicel']),serialize(p[n+'.stamens']),serialize(p[n+'.calyx'])) for n in group]))
   (cache/'blooms.json').write_text(json.dumps({'sites':att,'variants':originals}))
if __name__=='__main__':
 woodcache()
 flora()
