"""Native Blender readback, run in a new process. See README.md."""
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
 assert calendar['492']['Cup']==calendar['857']['Cup'] >= (7288 if field else 3403)
 assert calendar['492']['Tepal']>6*calendar['492']['Cup']
 assert ages[-1]['leaves']==calendar['596']['Blade']==(45624 if field else 29570)
 assert set(calendar['779'])=={'Bud'}
 return dict(original_axes=len(ob),spurs=len(spp),temporary_shoots_over_lifetime=len(feathers),soft_leaf_count=len(i),max_soft_leaf_attachment_error_on_annual_cages_mm=round(1000*max_dev,5),main_forks=fork,summer=ages,seasonal_instances=calendar)
images={x.name:hashlib.sha256(x.packed_file.data).hexdigest() for x in bpy.data.images if x.packed_file}
assert len(images)==7 and len(bpy.data.scenes)==4 and not bpy.data.libraries
proof={'Blender':bpy.app.version_string,'fileSHA256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'packed':images,'scenes':[s.name for s in bpy.data.scenes],'method':'Summer measurements at 24 annual frames. Height: evaluated woody mesh, not foliage. Diameter: average X/Y span of the evaluated trunk mesh at z = 0.12 m, excludes root flares. Fork: mean of its first annual control ring. Cup counts are living receptacles, not a proxy for open petals. Tepal counts include attached, airborne and fallen tissue. Stamen counts refer to rings. Counts at sampled frames only. No collision or botanical calibration claim.'}
# Inspect the combined calendar from Blender's evaluated graph, not the
# schedule generated at authoring time. These are samples, not every frame.
def calendar(year,day):return 1144+(year-2)*365+day
def att(o,k):
 data=o.data.attributes[k].data;q=np.zeros(len(data),dtype='f');data.foreach_get('value',q);return q
def nursery_readback(s):
 field=s.name.startswith('01');pre='Field / ' if field else 'Profile / ';stem='' if field else 'P / '
 nursery=s.objects[pre+'Nursery flush'];base=s.objects[stem+'trunk'];stats={};positions=[]
 # In year two, at full summer, even leaves from the older main station
 # group participate in this autumn's flight. Test on the raw attributes.
 for o in (nursery,s.objects[stem+'Leaf • living calendar'],s.objects[pre+'Soft terminal leaves']):
  flags=att(o,'airborne');short=att(o,'born')<9.05
  assert np.all(flags[short]==1.)
 assert np.all(att(nursery,'airborne')==1.)
 days=[1,78,92,99,103,106,111,115,119,124,126,128,130,134,137,144,150,155,160,166,177,182,187,192,197,202,207,215,252,270,277,281,285,289,293,297,301,305,309,313,317,321,325,329,333,337,341,345,349,353,360,365]
 for d in days:
  s.frame_set(calendar(2,d));dg=bpy.context.evaluated_depsgraph_get()
  blades=[];cases=[];tilts=[];ext=[]
  for inst in dg.object_instances:
   if not inst.is_instance:continue
   if inst.object.name.startswith('Blade '):
    m=inst.matrix_world;blades.append(list(m.translation))
    if inst.parent.name.endswith('Nursery flush'):
     tilts.append(float(m.to_3x3().col[0].normalized()[2]))
     ext.append(float(m.to_3x3().col[0].length))
   elif inst.parent==nursery or inst.parent.name==nursery.name:cases.append(list(inst.matrix_world.translation))
  xyz=np.array(blades);z=np.array([o[2] for o in blades]);wood=ar(base.evaluated_get(dg).data.vertices)
  vals=dict(frame=calendar(2,d),blades=len(z),paired_sheaths=len(cases)//2,at_rest_under_5cm=int((z<=.05).sum()),highest_petiole_mm=round(float(1000*z.max()),2) if len(z) else None)
  feather=ar(s.objects[pre+'Feather shoots'].evaluated_get(dg).data.vertices)
  assert len(feather)>0 and len(feather)%280==0,(d,len(feather))
  sides=feather.reshape(-1,28,10,3).mean(axis=2)
  values=tuple(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()*1000 for q in sides)
  vals.update(leader_tip_mm=round(float(1000*wood[:,2].max()),3),diameter_mm=width(base.evaluated_get(dg).data),shoot_count=len(sides),shoot_heels_mm=(1000*sides[:,0,2]).round(3).tolist(),lateral_arc_lengths_mm=np.array(values).round(3).tolist())
  if len(tilts):
   vals.update(mean_leaf_elevation_sine=round(float(np.mean(tilts)),4),mean_leaf_scale=round(float(np.mean(ext)),4))
  if d in (182,187,192,197,202,207,215):
   tip=wood[wood[:,2].argmax()]
   fixed=wood[wood[:,2]<.12].mean(0)
   positions.append(np.stack([tip,fixed]))
  stats[d]=vals
 assert stats[1]['blades']==0 and stats[1]['paired_sheaths']>0
 assert 0<stats[124]['blades']<=stats[182]['blades']==18
 assert stats[182]['paired_sheaths']==0 and stats[182]['at_rest_under_5cm']==0
 assert stats[124]['mean_leaf_elevation_sine']>stats[182]['mean_leaf_elevation_sine']+.12
 assert stats[124]['mean_leaf_scale']<stats[182]['mean_leaf_scale']*.66
 assert 0<stats[337]['blades']==stats[337]['at_rest_under_5cm']
 assert stats[365]['blades']==0 and stats[365]['paired_sheaths']>0
 assert stats[365]['paired_sheaths']>stats[1]['paired_sheaths']
 for d in (1,106,124,130,144,166,182,333):print('SAMPLED',d,stats[d],flush=True)
 assert stats[1]['shoot_count']==1 and stats[124]['shoot_count']==1 and stats[144]['shoot_count']==2
 assert stats[1]['leader_tip_mm']+135<stats[166]['leader_tip_mm']
 assert stats[166]['diameter_mm']<stats[182]['diameter_mm']
 assert stats[1]['diameter_mm']+2.<stats[182]['diameter_mm']
 assert stats[124]['leader_tip_mm']<stats[134]['leader_tip_mm']
 assert stats[182]['lateral_arc_lengths_mm'][0]>stats[1]['lateral_arc_lengths_mm'][0]+34.
 assert max(abs(q['shoot_heels_mm'][0] - 218.) for q in stats.values())<1.5
 assert max(abs(q['shoot_heels_mm'][1] - 343.) for q in stats.values() if q['shoot_count']>1)<1.8
 move=np.ptp(np.array(positions),axis=0)*1000
 assert np.linalg.norm(move[0])>4. and np.linalg.norm(move[1])<.02
 print("SEEDLING",s.name[:2],move,stats[124],stats[182],stats[337],flush=True)
 return dict(days=stats,motion_frames=[calendar(2,d) for d in (182,187,192,197,202,207,215)],tip_span_mm=move[0].round(4).tolist(),collar_span_mm=move[1].round(4).tolist(),all_nursery_stations_enabled_for_flight=True)
def calendar_proof(s,summer):
 field=s.name.startswith('01');prefix='Field / 'if field else 'Profile / ';stem='' if field else 'P / '
 bpy.context.window.scene=s;scope=s.objects
 assert s.frame_end==calendar(25,365)
 assert s['Previous native SHA256']=='5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312'
 assert s['Git source']=='4f372f8914c75181a2326bf12fa5aa86d859424a'
 tests=[];trunk=scope[stem+'trunk']
 axes=[o for o in scope if o.get('V67 ID')]
 assert all((o.modifiers[-1].name=='Union • contact with trunk' and o.modifiers[-2].node_group.name=='Wind • through the crown') if o['support']=='trunk' else (o.modifiers[-1].name=='Axil • bearing the weight' and o.modifiers[-2].node_group.name=='Wind • through the crown') if o['V67 ID']=='trunk' else o.modifiers[-1].node_group.name=='Wind • through the crown' for o in axes)
 # Verify each spring flower, each young flower and fruit on the underlying
 # bud cages for every summer. The records are not stand-alone mesh copies.
 def check(a,b,k=None):
  x=scope[a];y=scope[b];index=att(x,k).astype('i') if k else np.arange(len(x.data.vertices))
  error=[]
  for j in range(24):
   p=ar(x.data.shape_keys.key_blocks[j].data)
   q=ar(y.data.shape_keys.key_blocks[j].data)[index]
   error.append(np.linalg.norm(p-q,axis=1).max())
  assert max(error)<.00001
  return dict(stations=len(index),max_mm=round(max(error)*1000,6))
 attachments={'primary':check(stem+'Flower • before leaves',stem+'Bud • winter casing'),
  'spur':check(prefix+'Side flowers',prefix+'Spur casings'),
  'juvenile':check(prefix+'Early cups',prefix+'Young tips','young tip'),
  'fruit':check(prefix+'Fruit set',stem+'Flower • before leaves','terminal index')}
 # Check last summer's casing, spring bloom and shed material have
 # exactly the same terminal history, including the fruit-set subset.
 matches={}
 for j,(fkey,bkey,dkey)in enumerate([(stem+'Flower • before leaves',stem+'Bud • winter casing',stem+'Falling tepals • spring'),
        (prefix+'Side flowers',prefix+'Spur casings',prefix+'Outermost tepals'),
        (prefix+'Early cups',prefix+'Young tips',prefix+'First fallen tepals')]):
  F=scope[fkey];B=scope[bkey];D=scope.get(dkey)
  code=att(F,'rest seasons').astype('i8');mask=att(B,'rest seasons').astype('i8')
  slot=att(F,'young tip').astype(int)if j==2 else np.arange(len(code))
  assert np.array_equal(code,mask[slot])
  shots=0
  if D:
   ids=att(D,'source index').astype('i8')
   assert np.array_equal(att(D,'rest seasons').astype('i8'),code[ids]);shots=len(ids)
  if j==0:
   fruit=scope[prefix+'Fruit set'];ff=att(fruit,'rest seasons').astype('i8')
   assert np.all((code[att(fruit,'terminal index').astype('i8')]&~ff)==0)
  matches[fkey]=dict(encoded_springs=24,terminals=len(slot),archived_tepal_stations=shots,matched=True)
 positions={};heights={};daybook=[]
 for y in range(2,26):
  dates={}
  for d in [1,78,182,287,365]:
   f=calendar(y,d);s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
   cnt=collections.Counter()
   for inst in dg.object_instances:
    if not inst.is_instance:continue
    k=inst.object.name.split()[0]
    if k not in ('Cup','Bud','Blade','Fruit','Tepal','Stamen'):
     k='leaf sheath' if inst.parent.name.endswith('Nursery flush') else 'released tepal'
    cnt[k]+=1
   if d in (1,365):
    assert set(cnt)<={'Bud','leaf sheath'} and cnt['Bud'],(y,d,cnt)
   if d==78:
    assert not cnt['Blade'] and not cnt['Fruit'],(y,d,cnt)
    if y>=8:assert cnt['Cup']>0,(y,d,cnt)
   delta={}
   if d==182:
    assert cnt['Blade']==summer[y-2]['leaves'],(y,d,cnt,summer[y-2])
    diameter=width(trunk.evaluated_get(dg).data)
    delta['stem_diameter_mm_at_12cm']=diameter
    delta['summer_reprise_abs_difference_mm']=round(abs(diameter-summer[y-2]['stem_diameter_mm_at_12cm']),3)
    assert delta['summer_reprise_abs_difference_mm']<.1
   fd=scope[prefix+'Feather shoots'].modifiers['First laterals'].node_group.nodes['Advance • shoot years'].outputs[0].default_value
   assert abs(fd-1-trunk.data.shape_keys.eval_time)<.001
   for group in [scope[prefix+'Young tips'].modifiers['New wood'].node_group,scope[prefix+'Fruit set'].modifiers[0].node_group,scope[stem+'Leaf • living calendar'].modifiers[0].node_group,scope[stem+'Flower • before leaves'].modifiers[0].node_group]:
    a=np.array(read_json('Year timings')['clock'][str(y)])
    true=float(np.interp(d,a[:,1],a[:,0]))
    assert abs(group.nodes['Season • day of year'].outputs[0].default_value-true)<.001,(y,d,group.name,true)
   cup=scope[stem+'Flower • before leaves'].modifiers[0].node_group
   bud=scope[stem+'Bud • winter casing'].modifiers[0].node_group
   clock=lambda t: t.nodes['Bud record • year'].outputs[0].default_value
   assert clock(cup)==2.**(2-y),(y,d,clock(cup))
   assert clock(bud)==2.**(2-min(y+int(d>=139),25)),(y,d,clock(bud))
   if d==182:
    expected=int(((ff&(1<<(y-2)))==0).sum())
    assert expected==cnt['Fruit'],(y,expected,cnt['Fruit'])
   dates[str(d)]=dict(frame=f,plant_day=round(true,3),**delta,**dict(cnt))
  daybook.append(dict(year=y,days=dates))
  print('YEAR',s.name[:2],y,dates['78'].get('Cup',0),dates['182'].get('Blade',0),flush=True)
 # Measurable motion on the same two growth rings without moving the camera.
 # The root collar is below the displacement threshold. A mature upper stem
 # at otherwise identical growth is free to sway.
 a=sorted(axes,key=lambda x:np.max(ar(x.data.shape_keys.key_blocks[-1].data)[:,2]))[-1]
 movement=[];collar=[]
 for f in [571,577,583,589,595,601,607,613,619]:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  tip=ar(a.evaluated_get(dg).data.vertices);base=ar(trunk.evaluated_get(dg).data.vertices)
  movement.append(tip[tip[:,2].argmax()]);collar.append(base[base[:,2]<.12].mean(axis=0))
 flex=np.ptp(movement,axis=0)*1000;fixed=np.ptp(collar,axis=0)*1000
 assert np.linalg.norm(flex)>5 and np.linalg.norm(fixed)<.02
 return dict(spring_attachment_cages=attachments,bud_links=matches,calendar=daybook,
  motion=dict(frames=list(range(571,620,6)),axis=a.name,tip_span_mm=np.round(flex,4).tolist(),base_span_mm=np.round(fixed,6).tolist()))
poses=[v for v in sys.argv[sys.argv.index('--')+2:] if v in ('01','04')]
for s in bpy.data.scenes:
 if s.name.startswith(tuple(poses or ['01','04'])):
  key=s.name[:2];proof[key]=report(s);proof[key]['first_year']=nursery_readback(s);proof[key]['almanac']=calendar_proof(s,proof[key]['summer'])
proof['calendar_note']='Sampled 5 days of every year, in two poses. Motion is the measured XYZ span of a tip and an average collar position at nine summer frames. Source stations tested on stored control cages; not a per-pixel collision, collision-clearance or performance audit.'
(D/('verification'+('-'+poses[0]if len(poses)==1 else '')+'.json')).write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')






