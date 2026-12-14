"""Follow the young leaves in evaluated native geometry after reopening Kasaneiro."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
D=bpy.data;s=bpy.context.scene
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
stem=D.objects['A · stem'];ext=D.objects['Leader · extension 0'];arms=[D.objects['Training lateral • %02d'%i] for i in range(8)]
leaves=[o for o in plant.all_objects if 'Ibuki attachment intervals' in o]
tips=[o for o in plant.all_objects if o.name.startswith('Hooked apex')]
assert len(leaves)==77 and len(arms)==8 and len(tips)==4
# Keep the exact evaluated youth objects; discard unrelated adult data in this read-only process.
axils=[o for o in plant.all_objects if 'Mizue • leaf' in o]
assert len(axils)==77
buderr=[];buddepth=[];radial=[]
neck=D.objects['Collar • growing apex'];tipcheck=[];measurements=[]
keep=set(leaves+tips+arms+[stem,ext,neck]+axils);assert all(o.parent is None for o in keep)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
result={'master':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'checked_pose_range':[1,398],'source':s['Source commit'],'source_blob':s['Source Git blob'],'scope':'After reopening the exact master. All 398 whole frames through the last training cut. Distances in world mm between evaluated control-ring centres, except bud pivots (origins), offsets down the stem to the lowest knuckle ring, and that ring’s distance to the stem polyline; subframe movement and surface collisions not assessed. The one legacy adult stem leaf n4 retains its previous release and is excluded.'}
def xyz(o,n):
 q=o.evaluated_get(dep);m=np.array(q.matrix_world)
 arr=np.empty(len(q.data.vertices)*3,'f')
 q.data.vertices.foreach_get('co',arr)
 return (arr.reshape(-1,3)@m[:3,:3].T+m[:3,3])[:n] if n else arr.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def point(line,z):
 i=np.nonzero(line[:,2]>=z-1.e-6)[0]
 if not len(i):return line[-1]
 k=i[0]
 if k==0:return line[0]
 u=np.clip((z-line[k-1,2])/max(1.e-8,line[k,2]-line[k-1,2]),0,1)
 return line[k-1]+u*(line[k]-line[k-1])
def error(a,b):return float(np.linalg.norm(b-a)*1000.)
def measure(A):
 return {'checks':len(A),'max_world_mm':max(A),'mean_world_mm':float(np.mean(A))}
leafs=[];buds=[];stems=[];landings=[];lo=100.;per=[];offsets=[]
for f in range(1,399):
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 line=xyz(stem,0).reshape(-1,24,3).mean(1)
 if not ext.hide_render:line=np.concatenate([line,xyz(ext,0).reshape(-1,18,3).mean(1)[1:]])
 if not neck.hide_render:
  co=xyz(neck,0).reshape(-1,12,3);spine=co.mean(1)
  start=point(line,line[-1,2]-.011)
  tipcheck.extend([error(spine[0],start),error(spine[5],line[-1])])
  if f==1:measurements=(np.linalg.norm(co-spine[:,None,:],axis=2).mean(1)*2000.).tolist()
 for tip in tips:
  if not tip.hide_render:buds.append(error(xyz(tip,7).mean(0),line[-1]))
 structure={}
 for i,o in enumerate(arms):
  if o.hide_render or o['Head back']<=f:continue
  structure[i]=xyz(o,0).reshape(-1,9,3).mean(1)
  stems.append(error(structure[i][0],point(line,o['Attachment height (m)'])))
 for bud in axils:
  if bud.hide_render:continue
  o=D.objects[bud['Mizue • leaf']]
  if 'On lateral' in o:
   line1=structure[o['On lateral']];t=o['Ibuki station']*(len(line1)-1);j=int(t)
   loc=line1[j]+(t-j)*(line1[j+1]-line1[j])
  else:loc=point(line,o['Ibuki stem height'])
  # The origin is at the leaf insertion point. Unlike a leaf, the knuckle
  # spans both sides of that plane. The lowest ring intentionally touches
  # the stem a little below the leaf. Also report its distance to the axis.
  origins=np.array(bud.evaluated_get(dep).matrix_world)[:3,3]
  heel=xyz(bud,9).mean(0)
  buderr.append(error(origins,loc));buddepth.append(error(heel,loc))
  axis=line1 if 'On lateral' in o else line
  steps=np.diff(axis,axis=0);ds=heel-axis[:-1]
  t=np.clip((ds*steps).sum(axis=1)/np.maximum((steps*steps).sum(axis=1),1.e-16),0,1)
  radial.append(float(np.linalg.norm(ds-t[:,None]*steps,axis=1).min())*1000)
 count=0;falling=0;rest=0
 for o in leaves:
  if o.hide_render:continue
  if any(low<=f<=high for low,high in json.loads(o['Ibuki attachment intervals'])):
   count+=1
   if 'On lateral' in o:
    line1=structure[o['On lateral']];t=o['Ibuki station']*(len(line1)-1);j=int(t)
    loc=line1[j]+(t-j)*(line1[j+1]-line1[j])
   else:loc=point(line,o['Ibuki stem height'])
   a=error(xyz(o,5).mean(0),loc);leafs.append(a)
   if a>.02:print('offset',o.name,f,round(a,6))
  elif 'Ibuki release' in o and f>=o['Ibuki contact']:
   rest+=1;z=xyz(o,0)[:,2].min();lo=min(lo,float(z))
   if f==o['Ibuki contact']:landings.append((o.name,f,float(z)))
  else:falling+=1
 per.append((f,count,falling,rest))
print('checks',measure(leafs),measure(stems),measure(buds),'landings',len(landings),lo)
result.update(apex_neck_contacts=measure(tipcheck),neck_first_pose_diameters_mm=measurements,bud_pivots=measure(buderr),bud_heel_to_insertion=measure(buddepth),bud_heel_to_nearest_stem_axis=measure(radial),sockets=measure(leafs),apex=measure(buds),laterals=measure(stems),contact_leaves=len(landings),lowest_landed_tip_m=lo,plane_m=.018,landings=landings,counts_frame_attached_cast_litter=per)
Path('cutting-checks.json').write_text(json.dumps(result,indent=2))
assert max(tipcheck)<.03 and min(measurements)>1.2, (measure(tipcheck),measurements)
assert max(buddepth)<2.2,measure(buddepth)
assert max(buderr)<.03 and max(stems)<.03 and max(buds)<.03 and max(leafs)<.03
assert len(landings)==len([o for o in leaves if 'Ibuki contact' in o]) and lo>=.01799
