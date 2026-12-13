"""Read the persisted Blender file, its actual dependency graph and source geometry."""
from pathlib import Path
import bpy,json,hashlib,numpy as np,collections
ROOT=Path(__file__).resolve().parents[1]
S=bpy.context.scene
G=bpy.context.evaluated_depsgraph_get()
W={o.name:o for o in bpy.data.collections['01 Woody organs'].objects}
def geo(o):
 m=o.evaluated_get(G).data
 v=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
def meshhash(d):
 h=hashlib.sha256()
 for n,v in sorted(d.items()):h.update(n.encode('utf8')+b'\0');h.update(v.astype('<f4').tobytes())
 return h.hexdigest()
def crop(d):
 pts=np.concatenate(list(d.values()));lo=pts.min(0);hi=pts.max(0)
 return [round(float(x),5) for x in [*lo,*hi]]
def active(a):
 return float(np.ptp(a,axis=0).max())>1.e-6
ages={int(f):a for f,a in json.loads(S['growth_samples']).items()}
info={'scene':S.name,'commit':S['source_commit'],'file':Path(bpy.data.filepath).name,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'Blender':bpy.app.version_string,'wood_ids':len(W),'members_with_timeline':sum(o.data.shape_keys!=None for o in W.values()),'external_libraries':[l.name for l in bpy.data.libraries],'animated_shape_keys':len(bpy.data.shape_keys),'nodes':len(bpy.data.node_groups),'sampled_wood':[],'instances':[]}
assert len(W)==1503 and not bpy.data.libraries and info['members_with_timeline']==1503
assert all(o['persistent_id']==n for n,o in W.items())
# Compare only directly comparable topology. A different ring count, graft flare and
# juvenile shoulder mapping are separate from these equal-topology comparisons.
for f,a in ages.items():
 S.frame_set(f);G.update()
 with np.load(ROOT/'cache'/('pose-'+str(a)+'.npz'))as z:
  src=dict(z)
 now={n:geo(o)for n,o in W.items()}
 assert all(np.isfinite(v).all()for v in now.values())
 live={n:v for n,v in now.items()if active(v)}
 common={n for n in src if len(src[n])==len(now[n])}
 worst=max((float(np.abs(src[n]-now[n]).max())for n in common),default=0)
 row={'frame':f,'synthetic_age':a,'active_source_members':len(src),'active_playback_members':len(live),'comparable_meshes':len(common),'max_component_error_m':worst,'remapped':len(src)-len(common),'bounds_of_active_wood':crop(live),'id_mismatches':sorted(set(src)^set(live))}
 print('CHECK',row,flush=True)
 assert set(src)==set(live);assert worst<.000003
 info['sampled_wood'].append(row)
 if a==62.6:
  info['mature_source_positions_sha256']=meshhash(src);info['mature_saved_positions_sha256']=meshhash(live)
  info['bit_exact_mature_positions']=meshhash(src)==meshhash(live)
for f in [1,13,37,85,111,157,195,222,331,373,385,403,421,440,461,481,514,557,580,598,625]:
 S.frame_set(f);G.update()
 counts=collections.Counter();flowercount=0
 for inst in G.object_instances:
  if not inst.is_instance:continue
  name=inst.object.name
  counts[name.split()[0]]+=1
  if name.startswith('Cluster'):flowercount+=int(name.split('|')[1].strip().split()[0])
 row={'frame':f,'instances':dict(counts),'flowers':flowercount}
 info['instances'].append(row);print('VISIBLE',row,flush=True)
info['scope']='Saved file reloaded with auto-execution disabled. Source wood ID membership, sampled vertex coordinates where topology agrees; counts from dependency graph, not visibility percentages. New crown contacts and unsampled poses are not mathematically certified.'
assert info['instances'][13]['flowers'] and info['instances'][16]['instances']['Blade']>=20000
(ROOT/'deliver/Readback.json').write_text(json.dumps(info,indent=2,ensure_ascii=False))
