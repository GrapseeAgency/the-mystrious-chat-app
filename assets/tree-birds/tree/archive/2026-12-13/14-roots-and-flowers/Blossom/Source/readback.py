"""Use Blender to measure the saved A Flower Opens tree and compare it with its predecessor.
Run on the new file, with -- <previous Bark and Wood .blend> <readback.json>. No project is saved."""
from pathlib import Path
import sys,hashlib,json,math
import numpy as np
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BV
args=sys.argv[sys.argv.index('--')+1:]
prior,dest=map(lambda a:Path(a).resolve(),args)
new=Path(bpy.data.filepath).resolve();D=bpy.data;S=bpy.context.scene
assert dest.suffix=='.json' and new!=prior
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert S['previous_hash']==sha(prior) and not D.libraries
report={'native':new.name,'sha256':sha(new),'prior':prior.name,'prior_sha256':sha(prior),'main':S['main_base'],'blender':bpy.app.version_string,'linked_projects':len(D.libraries),'timeline':[S.frame_start,S.frame_end,S.render.fps]}
W={o.name:o for o in D.collections['01 Woody organs'].objects}
arms=['B%02d'%i for i in range(1,9)]
fans=list(D.collections['06 | Sweeping lateral fans'].objects)
floor=set(o.name for o in D.collections['80 | Removable ground and forest litter'].objects)
rig=next(iter(D.collections['09 | Shared crown and wind controls'].objects))
assert len(W)==1503 and len(fans)==12
assert all(o['persistent_id']==n and tuple(o.scale)==(1,1,1) for n,o in W.items())
affected={o.name for o in S.objects if any(m.type=='LATTICE'and m.object==rig for m in o.modifiers)}
assert len(affected)==S['field_members']+S['collar_deformation_members']==1558 and set(W)<=affected
for ob in [o for o in S.objects if o.name in affected]:
 seq=[m.type for m in ob.modifiers]
 if 'NODES'in seq and ob.name!='Bole | living branch collars':assert seq.index('NODES')>seq.index('LATTICE')
report['deformation_field']={'member_objects':len(affected),'control_points':len(rig.data.points),'poses':[k.name for k in rig.data.shape_keys.key_blocks]}
# Test connected material islands after evaluation of the actual Blender subdivision.
# A collar intersecting its host by at least one triangle is a mechanical contact.
def pedicels():
 count=0;fail=[]
 probes=[]
 # Isolate the copies in a temporary scene with no crown instances. Each
 # retains its actual source mesh and all time curves; no replacement mesh.
 temp_scene=D.scenes.new('Check / pedicels');bpy.context.window.scene=temp_scene
 for template in D.collections['C | Pedicel and flower templates'].objects:
  temp=template.copy();temp_scene.collection.objects.link(temp)
  temp.hide_viewport=False;temp.hide_set(False)
  probes.append((template,temp))
 for level in (1,2):
  for _,temp in probes:temp.modifiers[0].levels=level
  for frame in (1362,1382,1393):
   temp_scene.frame_set(frame);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
   for source,temp in probes:
    m=temp.evaluated_get(g).data
    ind=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',ind)
    faces=[list(m.polygons[int(i)].vertices[:])for i in np.flatnonzero(ind==0)]
    links={}
    for face in faces:
     for j in face:links.setdefault(j,set()).update(face)
    comps=[]
    while links:
     todo={next(iter(links))};comp=set()
     while todo:
      cur=todo.pop();comp.add(cur)
      todo.update(links.pop(cur,set())-comp)
     remap={k:j for j,k in enumerate(comp)}
     vv=[m.vertices[k].co.copy()for k in comp]
     tree=BV.FromPolygons(vv,[[remap[j]for j in face]for face in faces if face[0]in comp])
     comps.append((min(x.length for x in vv),tree))
    assert len(comps)==1+int(source.name.split('|')[1].split()[0]),(source.name,len(comps))
    comps.sort(key=lambda b:b[0]);primary=comps[0][1]
    for j,(d,child) in enumerate(comps[1:]):
     count+=1
     if not primary.overlap(child):fail.append([source.name,frame,level,j])
 for source,temp in probes:bpy.data.objects.remove(temp,do_unlink=True)
 bpy.context.window.scene=S;D.scenes.remove(temp_scene)
 return {'sample_frames':[1362,1382,1393],'subdivision':[1,2],'triangle_contact_tests':count,'gaps':fail,'scope':'Pedicel-to-common-stalk contact on the 21 actual flower heads, not every nearby twig or every instance on the full tree.'}
report['cluster_support']=pedicels()
print('STALKS',report['cluster_support'],flush=True)
assert not report['cluster_support']['gaps']

def floral_test():
 # There are 21 working templates with 62 heads. Preserve every original
 # pedicel vertex in every shape key, then test actual subdivided connections.
 pool=D.collections['C | Pedicel and flower templates'].objects
 old=D.collections['I | Flower cages from Bark and Wood'].objects
 assert len(pool)==len(old)==21
 probes=[];forms=[];table={};inherited=0
 for o in sorted(pool,key=lambda o:o.name):
  ob=o.copy();S.collection.objects.link(ob);ob.hide_viewport=False;ob.hide_set(False)
  probes.append((o,ob));m=o.data;ks=m.shape_keys.key_blocks
  table[o.name]=data=json.loads(o['floret_map']);n=len(data)
  assert 2<=n<=4 and n==int(o.name.split('|')[1].split()[0])
  assert len(ks)==2*n+1 and len(m.shape_keys.animation_data.action.fcurves)==2*n
  cage=old[o['former_floret_control']].data
  ids=np.array([*range(15),*[k for j in range(n)for k in range(15+j*250,30+j*250)]])
  c=np.empty(3*len(cage.vertices),'f');cage.shape_keys.key_blocks[0].data.foreach_get('co',c);c=c.reshape(-1,3)[ids]
  buf=np.empty(3*len(m.vertices),'f')
  for k in ks:
   k.data.foreach_get('co',buf);assert np.isfinite(buf).all()
   assert np.array_equal(buf.reshape(-1,3)[:len(ids)],c)
   inherited+=len(ids)
  for b in data:
   assert len(b['petals'])==len(b['sepals'])==5 and len(b['anthers'])==32
   assert b['end']-b['begin']==228+5*81+5*30+32*64
  forms.append(dict(label=o.name,heads=n,verts=len(m.vertices),faces=len(m.polygons),keys=len(ks),phase_shift_frames=[round(x['delay'],4)for x in data]))
 # BV trees are built from the same surfaces that go to Cycles, not from
 # control cages. Contacts include overlap but not a promise of manifold topology.
 checks=0;misses=[];stalks=0;times=[1358,1362,1370,1382,1395];breaches=[];edges=0
 for f in times:
  S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  for ob,probe in probes:
   evaled=probe.evaluated_get(g);m=evaled.data
   assert probe.modifiers[0].levels==probe.modifiers[0].render_levels==1
   m.calc_loop_triangles()
   zone=np.empty(len(m.polygons),'i');m.attributes['floral_zone'].data.foreach_get('value',zone)
   tri=m.loop_triangles;fi=np.empty(len(tri),'i');tri.foreach_get('polygon_index',fi)
   faces=np.empty(len(tri)*3,'i');tri.foreach_get('vertices',faces)
   v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
   faces=faces.reshape(-1,3);labels=zone[fi]
   loc=np.argsort(labels,kind='stable');counts=np.bincount(labels);offsets=np.r_[0,np.cumsum(counts)]
   def surface(tag,span=1):
    patch=faces[loc[offsets[tag]:offsets[tag+span]]]
    ix,conn=np.unique(patch.ravel(),return_inverse=True)
    return BV.FromPolygons(v[ix].tolist(),conn.reshape(-1,3).tolist(),all_triangles=True)
   stalk=surface(0)
   for head in table[ob.name]:
    base=(head['head']+1)*100;cup=surface(base);blades=surface(base+1,5)
    stalks+=1
    if not cup.overlap(stalk):misses.append([ob.name,f,base,'stalk'])
    for zoneid in range(base+1,base+43):
     checks+=1
     island=surface(zoneid)
     if zoneid>=base+11:
      edges+=1
      if island.overlap(blades):breaches.append([ob.name,f,zoneid])
     if not island.overlap(cup):misses.append([ob.name,f,zoneid,'cup'])
  print('SKIRT',f,edges,len(breaches),breaches[-8:],flush=True)
  print('SEAT',f,stalks,checks,len(misses),misses[:10],flush=True)
 for _,ob in probes:D.objects.remove(ob,do_unlink=True)
 lenses=[o for o in D.objects if o.type=='CAMERA' and 'birth_site'in o]
 assert len(lenses)==4
 rows=[];maxerr=0.;maxseat=0.
 branch=D.objects['Fan | clustered flowers'];modifier=branch.modifiers[-1];assert modifier.show_viewport and modifier.type=='NODES'
 frames=[1358,1362,1366,1370,1374,1378,1382,1386,1390,1394,1398,1621]
 sockets={};modifier.show_viewport=False;bpy.context.view_layer.update()
 for f in frames:
  S.frame_set(f);g=bpy.context.evaluated_depsgraph_get();vv=branch.evaluated_get(g).data.vertices
  sockets[f]={o['birth_site']:np.array(vv[o['anchor_index']].co)for o in lenses}
 modifier.show_viewport=True;bpy.context.view_layer.update()
 # Read the field's actual carrier matrices and the independently saved optics.
 for f in frames:
  S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
  selected={json.loads(o['field_ids'])[str(f)]:o['birth_site']for o in lenses if str(f)in json.loads(o['field_ids'])};found={}
  for it in g.object_instances:
   if not it.is_instance or not it.parent or it.parent.name!='Fan | clustered flowers':continue
   i=it.persistent_id[0]
   if i not in selected or it.object.name not in table:continue
   found[selected[i]]=(it.object.name,np.array(it.matrix_world,dtype='d'))
   if len(found)==len(selected):break
  vals=[]
  for lens in lenses:
   site=lens['birth_site']
   if site not in found:continue
   name,a=found[site];o=D.objects[name];data=table[name];h=data[lens['floret']]
   assert lens['template']==name
   seat=float(1000*np.linalg.norm(a[:3,3]-sockets[f][site]));maxseat=max(maxseat,seat)
   center=np.array(h['tip']);z=np.array(h['axis'])
   target=a[:3,:3]@(center+lens['altitude']*z)+a[:3,3]
   pe=lens.matrix_world@V((0,0,-lens.data.dof.focus_distance))
   err=float(1000*np.linalg.norm(np.asarray(pe)-target));maxerr=max(maxerr,err)
   ks=o.data.shape_keys.key_blocks
   v=np.empty(len(o.data.vertices)*3,'f');ks[0].data.foreach_get('co',v)
   q=np.empty_like(v);orig=v.copy()
   for key in list(ks)[1:]:
    key.data.foreach_get('co',q);v+=(q-orig)*key.value
   v=v.reshape(-1,3)
   tips=v[[i+76 for i in h['petals']]]@a[:3,:3].T
   span=float(1000*np.linalg.norm(tips[:,None,:]-tips[None,:,:],axis=-1).max())
   vals.append(dict(lens=lens.name,site=site,socket=lens['anchor_index'],flower=h['head'],template=name,socket_error_mm=round(seat,6),focus_error_mm=round(err,6),widest_tip_chord_mm=round(span,3),fold=[round(k.value,5) for k in list(ks)[1::2]],reflex=[round(k.value,5)for k in list(ks)[2::2]]))
  rows.append(dict(frame=f,views=vals))
  print('OPEN',f,[(x['site'],x['widest_tip_chord_mm'],x['fold'][0],x['focus_error_mm'])for x in vals],flush=True)
 return dict(templates=forms,total_heads=sum(x['heads'] for x in forms),retained_support_key_positions=inherited,subdivided_contact_frames=times,flower_support_intersections_tested=stalks,organ_cup_intersections_tested=checks,missing_contacts=misses,corolla_clearance_tests=edges,stamen_petals_intersections=breaches,max_optic_error_mm=maxerr,maximum_station_error_mm=maxseat,field_observations=rows,scope='Contacts are triangle intersections on detached evaluations of the 21 working control meshes at subdivision 1, before the intact head is placed on the tree. The measurements below use the original Fan geometry instances; chord spans are the greatest distance between the five control-net edge centres in world space. They are not measured botanical specimens.')
report['flower']=floral_test()

def readkeys():
 d=bpy.data;w={o.name:o for o in d.collections['01 Woody organs'].objects}
 ids=hashlib.sha256();raw=hashlib.sha256();positions=0;count=0;axis={};stitched=0;gaps=[]
 for name,ob in sorted(w.items()):
  ks=ob.data.shape_keys.key_blocks
  ids.update(name.encode()+b'\0')
  for key in ks:
   v=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',v);assert np.all(np.isfinite(v))
   ids.update((key.name+'|'+str(len(key.data))).encode()+b'\0')
   count+=1;positions+=len(key.data)
   if name not in arms+['TRUNK']:raw.update(v.tobytes());continue
   n,r=(10,11)if name=='TRUNK'else(8,6)
   p=v.reshape(-1,3)[:n*r].reshape(n,r,3).astype('d')
   mids=p.mean(1);axis[name+'|'+key.name]=mids
   for j in range(1,n):
    if np.linalg.norm(mids[j]-mids[j-1])>=.00001:continue
    stitched+=1
    if np.max(np.abs(p[j]-p[j-1]))>.00001:gaps.append((name,key.name,j))
 cameras={}
 for w0,h in [(360,640),(390,844),(430,932)]:
  c=d.objects[f'Profile | {w0} × {h}']
  cameras[str(w0)]=[h,list(c.location),list(c.rotation_euler),c.data.ortho_scale,c['ground_scale'],c['yaw_deg']]
 return {'native_source_members':len(w),'keys':count,'keyed_positions':positions,'source_layout_sha256':ids.hexdigest(),'unchanged_1494_members_sha256':raw.hexdigest(),'profile_cameras':cameras,'dormant_pairs':stitched,'diverging_duplicate_rings':gaps},axis
report['source_structure'],current_axis=readkeys()
assert len(rig.data.shape_keys.key_blocks)==13
report['organ_edit']={
 'drupes':[o.name for o in D.collections['F | Early summer drupes'].objects],
 'petal_reflex':[o.name for o in D.collections['C | Pedicel and flower templates'].objects if 'Reflex | petals before fall' in o.data.shape_keys.key_blocks],
 'leaf_motion':[o.name for o in D.collections['D | Serrate blades with petiole'].objects if len(o.data.shape_keys.key_blocks)==5],
 'macro_focus':{o.name:o['focus_station'] for o in D.objects if 'focus_station' in o}}
q=report['organ_edit'];assert list(map(len,q.values()))==[5,21,22,3]

assert not report['source_structure']['diverging_duplicate_rings']
def positions(view):
 a=np.empty(len(view.data.vertices)*3,'f');view.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
# Verify that the limber blade carriers match their support rings at every authoring
# knot, with the identical continuous clock and identical deformation field.
def fan_tips():
 count=0;worst=0.;sites=0;checks=[]
 for o in D.collections['12 | First leaves on reaching boughs'].objects:
  master=D.objects[o['support_fan']];table=json.loads(master['axis_table'])
  meta={r[0]:r[1:3]for r in table}
  def attr(n):
   a=o.data.attributes[n];buf=np.empty(len(a.data),'i');a.data.foreach_get('value',buf);return buf
  ix,nodes=attr('fan_axis'),attr('internode');sites+=len(ix)
  a=master.data.shape_keys;b=o.data.shape_keys
  assert len(a.key_blocks)==len(b.key_blocks)
  def curve(k):
   c=k.animation_data.action.fcurves[0];assert c.data_path=='eval_time'
   return [tuple(p.co[:])for p in c.keyframe_points]
  assert curve(a)==curve(b)
  for x,y in zip(a.key_blocks,b.key_blocks):
   assert x.frame==y.frame and x.interpolation==y.interpolation=='KEY_LINEAR'
   def xyz(z):
    v=np.empty(len(z.data)*3,'f');z.data.foreach_get('co',v);return v.reshape(-1,3).astype('d')
   w=xyz(x);v=xyz(y)
   if x.name==a.key_blocks[0].name:
    widths=np.array([meta[q][1]for q in ix]);start=np.array([meta[q][0]for q in ix])+nodes*widths
   for width in np.unique(widths):
    ids=widths==width;centres=w[start[ids,None]+np.arange(width)[None,:]].mean(axis=1)
    worst=max(worst,float(np.linalg.norm(v[ids]-centres,axis=1).max()));count+=len(centres)
  gate=next(c for c in o.animation_data.action.fcurves if c.data_path=='hide_render')
  assert [round(gate.evaluate(f)) for f in (1,766,767,1317,1318,1702)]==[1,1,0,0,1,1]
  checks.append(master.name)
 assert len(checks)==12 and sites==S['pioneer_sites'] and worst<.000001
 return dict(supports=checks,sites=sites,ring_samples=count,worst_centroid_error_mm=worst*1000,render_window=[767,1317],scope='All keyed carrier stations on their parent wood before shared wind deformation, not final leaf-tip positions.')
report['pioneer_sites']=fan_tips()
print('TIP SITES',report['pioneer_sites'],flush=True)
wood=D.objects['Renewal | wood retained over winter']
organs=list(D.collections['13 | Shoots across two summers'].objects)
rows=json.loads(wood['ring_table'])
fans.sort(key=lambda o:o.name)
def ids(o,key):
 a=o.data.attributes[key];v=np.empty(len(a.data),'i');a.data.foreach_get('value',v);return v
def coords(k):
 a=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def sockets():
 md=0.;samples=0;sites=0;detail={}
 for ob in organs:
  if ob==wood:continue
  slot=ids(ob,'node_id');support=ids(ob,'shoot_id')
  basis=np.array([r[0]for r in rows])[support]+6*slot
  scan=basis[:,None]+np.arange(6)[None,:]
  ky=ob.data.shape_keys;ref=wood.data.shape_keys
  assert len(ky.key_blocks)==len(ref.key_blocks)
  def a(z):return list(tuple(pt.co[:])for pt in z.animation_data.action.fcurves[0].keyframe_points)
  assert a(ky)==a(ref)
  for x,y in zip(ky.key_blocks,ref.key_blocks):
   assert x.frame==y.frame and x.interpolation==y.interpolation=='KEY_LINEAR'
   d=np.linalg.norm(coords(x)-coords(y)[scan].mean(axis=1),axis=1);samples+=len(d);md=max(md,float(d.max()))
  sites+=len(slot);detail[ob.name]=len(slot)
 assert md<.000001
 return dict(all_slots=sites,stations_by_type=detail,keyed_samples=samples,max_error_mm=md*1000)
def renewal(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 faces=positions(wood.evaluated_get(g)).astype('d').reshape(-1,6,3).mean(1)
 support=[positions(o.evaluated_get(g)).astype('d')for o in fans]
 error=0.;long=0;ros=0;steps=[];second=[]
 for a,n,plant,ix,st,w,first,_,_ in rows:
  off=a//6;path=faces[off:off+n]
  if plant<0:match=faces[rows[ix][0]//6+st]
  else:match=support[plant][st:st+w].mean(0)
  error=max(error,float(np.linalg.norm(match-path[0])))
  arc=np.linalg.norm(np.diff(path,axis=0),axis=1)
  if plant==-1:ros+=int(arc.sum()>.0001)
  else:
   steps.append(arc[:first].sum());second.append(arc[first:].sum());long+=int(arc.sum()>.0001)
 focus={}
 for c in [o for o in S.objects if 'same_wood' in o]:
  lens=c.evaluated_get(g)
  center=positions(wood.evaluated_get(g))[json.loads(c['support_vertices'])].astype('d').mean(0)
  target=lens.matrix_world@V((0,0,-lens.data.dof.focus_distance))
  focus[c.name]=round(1000*float(np.linalg.norm(center-np.array(target))),6)
 carriers={}
 for t in g.object_instances:
  if not t.is_instance or not t.parent:continue
  p=t.parent.name
  if p.startswith('Renewal |'):carriers[p]=carriers.get(p,0)+1
 return dict(frame=f,year_one_m=round(float(sum(steps)),4),year_two_m=round(float(sum(second)),4),target_unit_one_mm=round(float(steps[0])*1e3,3),target_unit_two_mm=round(float(second[0])*1e3,3),long_axes=long,short_spurs=ros,worst_attached_ring_error_mm=round(error*1000,6),lens_distance_error_mm=focus,live_instances=carriers)
measure=dict(old_seats=json.loads(S['old_branch_seats']),new_growing_axes=S['retained_long_shoots'],rosettes=S['young_spurs'],sockets=sockets(),timeline=[])
print('CHECKED SOCKETS',measure['sockets'],flush=True)
for f in [1317,1327,1368,1382,1391,1403,1419,1437,1456,1499,1522,1547,1567,1598,1623,1640,1660,1683,1702]:
 row=renewal(f);measure['timeline'].append(row);print('RENEWAL',row,flush=True)
report['renewal']=measure

def envelope(view):
 return BV.FromPolygons([p.co.copy() for p in view.data.vertices],[tuple(p.vertices)for p in view.data.polygons])
# Inspect parent-child material contact in the evaluated mesh, including the animated lattice.
# An overlap is an actual BVH triangle intersection. For a buried tip the nearest normal is a heuristic.
def collar_test():
 p=D.objects['Bole | living branch collars'];records=json.loads(p['seat_history'])
 assert len(records)==12 and [md.type for md in p.modifiers]==['NODES','LATTICE','NODES']
 assert p.modifiers[-1].node_group is not None and p.modifiers[1].object==rig
 N=p['perimeter'];R=p['radial_rings'];stride=p['stride']
 pp=[tuple(f.vertices)for f in p.data.polygons if max(f.vertices)<stride]
 assert len(pp)==N*R and max(map(max,pp))==stride-2
 frames=sorted(set([1,22,72,78,81,86,94,118,139,178,202,230,260,347,442,470,485,490,501,505,514,526,541,559,578,610,638,664,705,753,834,902,908,917,922,951,977,1012,1048,1072,1117,1189,1265,1294,1382,1456,1567,1623,1702]+[int(r['cut'])+i for r in records for i in (-2,4)]))
 footage=[];gaps=[];hits=0;tests=0;faces=0;folds=0;retained=0;maxerr=0.;optics=0;inactive=0
 for f in frames:
  S.frame_set(f);g=bpy.context.evaluated_depsgraph_get();post=p.evaluated_get(g)
  points=positions(post).reshape(len(records),stride,3).astype('d')
  mask=np.array([q.value for q in post.data.attributes['on_bark'].data]).reshape(len(records),stride)
  lifts=np.array([q.value for q in post.data.attributes['rolled_lip'].data]).reshape(len(records),stride)
  # Follow the actual mesh's loop triangles. A freshly tessellated BVH on
  # non-planar cambium quads can swap the diagonal under an attached collar.
  stem=T.evaluated_get(g).data;stem.calc_loop_triangles()
  host=BV.FromPolygons([p.co.copy()for p in stem.vertices],[tuple(t.vertices)for t in stem.loop_triangles],all_triangles=True)
  post.data.calc_loop_triangles()
  pieces=[tuple(x.vertices)for x in post.data.loop_triangles]
  row={'frame':f,'views':[]}
  for h,site in enumerate(records):
   v=points[h];tag=site['site'];cut=site['cut']
   if f<cut-1:
    inactive+=1
    assert np.ptp(v[:-1],axis=0).max()<.00001,(f,tag,np.ptp(v[:-1],axis=0))
   if f<cut+2:continue
   ok=mask[h,:-1];hits+=int(ok.sum());tests+=len(ok)
   # The fan in each patch has N triangles, followed by N*(R-1) split quads.
   face_count=N*(2*R-1)
   own=np.array(pieces[h*face_count:(h+1)*face_count])-h*stride
   assert len(own)==face_count and own.min()==0 and own.max()==stride-2
   rim=BV.FromPolygons([V(a)for a in v[:-1]],own.tolist(),all_triangles=True)
   contact=bool(rim.overlap(host));retained+=int(contact)
   if not ok.all() or not contact:gaps.append((f,tag,int((~ok).sum()),contact))
   center=v[0];grad=np.asarray(site['axis']);tan=np.array([-grad[1],grad[0],0])
   a1,a2,a3=(v[own[:,k]] for k in range(3))
   det=np.cross(a2-a1,a3-a1)@grad
   backwards=int((det<=0.).sum())
   if backwards:print('FOLD',f,tag,backwards,float(det.min()),flush=True)
   folds+=backwards;faces+=len(det)
   w=np.ptp(v[1+4*N:1+5*N]@tan)*1000
   height=np.ptp(v[1+4*N:1+5*N,2])*1000
   # The crease bends across the face. Measure both its bounding width and its
   # width *through the centre* at the branch junction, in the tangent plane.
   ring=v[1+4*N:1+5*N]-center
   across=[]
   for a,b in zip(ring,np.roll(ring,-1,axis=0)):
    if (a[2]<0.)!=(b[2]<0.):
     hit=a+(b-a)*float(a[2]/(a[2]-b[2]))
     across.append(float(hit@tan))
   assert min(across)<0.<max(across),(f,tag,across)
   waist=(max(across)-min(across))*1000
   depth=float(lifts[h,1+7*N:1+8*N].max())*1000
   err=0.
   for j in (0,1,1+3*N,1+6*N,1+7*N+9,1+10*N+6,1+11*N+13):
    # Recast from 20 mm above the reverse-lifted probe. In particular
    # avoid find_nearest's single-precision edge classification on long,
    # very narrow stem triangles near the youngest sites.
    a=v[j]-lifts[h,j]*grad;hit=host.ray_cast(V(a+.02*grad),V(-grad),.03)
    assert hit[0] is not None,(f,tag,j)
    err=max(err,float(np.linalg.norm(np.asarray(hit[0])-a))*1000)
   if err>=.01 and err>maxerr:print("PROJECTION",f,tag,err,flush=True)
   maxerr=max(maxerr,err)
   row['views'].append(dict(site=tag,center_width_mm=round(float(waist),4),width_mm=round(float(w),4),height_mm=round(float(height),4),rim_height_mm=round(depth,4),contact=contact,attachment_error_mm=round(err,6),center=center.round(7).tolist()))
  for q in ['Yoshino | a low branch','Yoshino | the first cut','Yoshino | a larger shoulder']:
   ob=D.objects[q]
   site=next(s for s in records if s['site']==ob['site'])
   if f<site['cut']-4:continue
   camera=ob.evaluated_get(g);p0=camera.matrix_world.inverted()@V(points.reshape(-1,3)[ob['support_index']])
   assert max(abs(p0.x),abs(p0.y),abs(p0.z+camera.data.dof.focus_distance))<.00005,(q,f,p0)
   optics+=1
  footage.append(row)
 print('BARK',len(frames),tests,hits,retained,'max anchor error mm',maxerr,'gaps',gaps[:5],flush=True)
 print('AREA',faces,'nonpositive',folds,flush=True)
 assert folds==0 and not gaps and hits==tests and maxerr<.01 and optics>65 and inactive>60
 return dict(sites=[{k:t for k,t in r.items()if k!='gap_track'} for r in records],samples=footage,attachment_vertices_tested=tests,attachment_vertices_on_skin=hits,outward_triangles_checked=faces,nonpositive_triangles=folds,actual_triangle_contacts=retained,precut_collapsed=inactive,largest_skin_projection_error_mm=maxerr,lens_measurements=optics,gaps=gaps,width_notes='The fifth radial row gives the boundary of the opening. width_mm is its horizontal span. center_width_mm is the crossing at the height of the centre of the cut. Both are projected distances, not lengths along the rolled bark.',scope='Each sampled active patch intersects the deformed original stem. A separate check reverses signed height on seven points per active patch and fires a short independent ray at the evaluated stem triangles. These are viewport level 2 samples, not a watertight or all-frames guarantee.')
T=W['TRUNK']
report['woundwood']=collar_test()
def contact(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 meshes={};geo={};gaps=[];actual=0;buried=0;primary=[];crotches=[];fanrings=[];fan_tips=[]
 for name,ob in W.items():
  q=ob.evaluated_get(g)
  if max(q.dimensions[:])<=.00001:continue
  meshes[name]=envelope(q);geo[name]=q
 for name,q in geo.items():
  if name=='TRUNK':continue
  p=W[name]['parent_id']
  if p not in geo:gaps.append([name,'support not active']);continue
  surf=meshes[p]
  if meshes[name].overlap(surf):
   actual+=1
   if name in arms:primary.append(name)
   continue
  ds=[]
  for vert in q.data.vertices:
   pos=vert.co
   hit,n,_,diff=surf.find_nearest(pos)
   if hit is not None:ds.append(((pos-hit).dot(n),diff))
  if ds and (min(a for a,b in ds)<.00001 or min(b for a,b in ds)<.00001):buried+=1
  else:gaps.append([name,round(1000*min((x[1]for x in ds),default=0.),5)])
 maxring=0;paired=0
 for ob in fans:
  table=json.loads(ob['axis_table'])
  if np.interp(f,*json.loads(S["source_clock"]))<table[0][6]+3:continue
  evaluated=ob.evaluated_get(g);v=positions(evaluated).astype('d');initial=table[0][0]
  if envelope(evaluated).overlap(meshes[ob['parent_id']]):crotches.append(ob.name)
  for index,start,w,n,parent,slot,born,span in table:
   if parent<0 or np.interp(f,*json.loads(S["source_clock"]))<born+3:continue
   ref=table[parent-initial];ix=ref[1]+ref[2]*slot
   target=v[ix:ix+ref[2]].mean(0);ctr=v[start:start+w].mean(0);d=float(np.linalg.norm(target-ctr))
   maxring=max(maxring,d);paired+=1
  fan_tips.append(v[table[0][2]*(table[0][3]-1):table[0][2]*table[0][3]].mean(0))
 tip=fan_tips[0]if fan_tips else []
 return dict(frame=f,active=len(geo),triangle_intersections=actual,buried_or_shared=buried,gaps_mm=gaps,primary_intersections=len(primary),laterals_contact=len(crotches),laterals_checked=len(fan_tips),side_axes_checked=paired,maximum_lateral_centroid_error_mm=round(1000*maxring,6),west_projected_tip_m=[round(float(x),6)for x in tip])
# Shape, annual unfolding, socket continuity and actual on-ground pose.
def edges():
 out=[];g=D.collections['D | Serrate blades with petiole'].objects;history=D.collections['H | Source blades from Two Summers'].objects
 for o in g:
  k=o.data.shape_keys.key_blocks;control=history[o['source_cage']].data.shape_keys.key_blocks
  blade=o['blade_tip'];base=o['petiole_first'];t=o['tooth_pairs_each_side']
  assert blade==1+(6*t-1)*9 and len(k)==5
  path=coords(k[0]);station=path[1:blade].reshape(-1,9,3)
  assert np.isfinite(path).all()
  stems=0.;tips=0.
  for a,b in zip(k,control):
   assert a.name==b.name
   aa=coords(a);bb=coords(b);assert np.isfinite(aa).all()
   stems=max(stems,float(np.abs(aa[base:base+39]-bb[57:96]).max()))
   tips=max(tips,float(np.abs(aa[[0,blade]]-bb[[55,56]]).max()))
  assert stems<1e-8 and tips<1e-8
  young=coords(k[1])[1:blade].reshape(-1,9,3);dry=coords(k[-1])[1:blade].reshape(-1,9,3)
  curl=float(np.linalg.norm(dry[:,[0,-1]]-station[:,[0,-1]],axis=2).max())
  assert curl>.0001
  gland_faces=[p for p in o.data.polygons if p.material_index>=3]
  assert len(gland_faces)==58 and all(3<=len(p.vertices)<=9 for p in o.data.polygons)
  assert all(min(g.vertices)>=base+39 and max(g.vertices)<base+111 and (min(g.vertices)-base-39)//36==(max(g.vertices)-base-39)//36 for g in gland_faces)
  gland_span=max(np.linalg.norm(np.ptp(path[list(g.vertices)],axis=0))for g in gland_faces)
  assert gland_span<.003
  tc=0
  for side in [0,8]:
   w=np.linalg.norm(station[:,side]-station[:,4],axis=1)
   tc+=int(((w[1:-1]>w[2:])&(w[1:-1]>w[:-2])).sum())
  out.append(dict(name=o.name,vertices=len(path),faces=len(o.data.polygons),max_gland_face_box_mm=round(float(gland_span*1000),6),max_face_corners=max(len(p.vertices)for p in o.data.polygons),primary_intervals_per_side=t,edge_peaks_both_sides=tc,maximum_margin_curl_mm=round(1000*curl,4),petiole_or_midrib_error_mm=1000*stems,apex_or_heel_error_mm=1000*tips,open_width_mm=round(float(np.ptp(station[:,:,0]))*1000,3),folded_width_mm=round(float(np.ptp(young[:,:,0]))*1000,3)))
 return out
def blade_event(f):
 scene=bpy.context.scene;scene.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 axes=bpy.data.objects['Renewal | wood retained over winter'].evaluated_get(g)
 tip=positions(axes).reshape(-1,6,3).mean(1)
 ids=[];rolls=[];ground=[];all_leaves=0
 for t in g.object_instances:
  if not t.is_instance or not t.parent or not t.object.name.startswith('Blade '):continue
  all_leaves+=1;m=t.matrix_world;tag=t.object.name
  if m[2][3]<.047 and m.to_3x3().col[1].length>.1:
   rolls.append(abs(m.to_3x3().col[1].normalized().z));ground.append(m[2][3])
  if t.parent.name!='Renewal | petioles and blades' or t.persistent_id[0]not in (1,2,6):continue
  i=t.persistent_id[0]
  if int(tag.split()[1])!={1:6,2:10,6:16}[i]:continue
  pts=positions(t.object);shape=bpy.data.objects[tag]
  k=shape.get('blade_tip',56)
  ww=np.asarray(m);p=ww[:3,3];sampler=pts[:k+1]@ww[:3,:3].T+p
  col=ww[:3,:3]/np.maximum(np.linalg.norm(ww[:3,:3],axis=0),1.e-10)
  width=np.ptp((sampler-p)@col[:,0]);long=np.ptp((sampler-p)@col[:,2])
  ids.append(dict(site=i,node=i+1,template=tag,heel=p.tolist(),distance_from_support_mm=round(float(np.linalg.norm(p-tip[i+1]))*1000,4),normal_z=round(float(col[2,1]),6),visible_width_mm=round(float(width)*1000,5),visible_length_mm=round(float(long)*1000,5)))
 return dict(frame=f,instance_count=all_leaves,low_count=len(rolls),near_horizontal=sum(q>.97 for q in rolls),median_abs_normal_z=round(float(np.median(rolls)),5)if rolls else None,tracked=ids)
report['blade_detail']=edges()
report['blade_timeline']=[]
for t in (1428,1432,1435,1439,1445,1456,1499,1518,1525,1533,1536,1540,1542,1545,1547):
 row=blade_event(t);report['blade_timeline'].append(row)
 print('LEAVES',t,row['low_count'],row['near_horizontal'],[(l['site'],l['visible_width_mm'],round(l['heel'][2],3)) for l in row['tracked']],flush=True)

# Measure each young attachment on the evaluated mesh, with the lattice and cambium live.
shoot=D.objects['Nurse wood | annual extension and release']; table=json.loads(shoot['site_table'])
short=D.objects['Short shoots | nursery forks'];axes=json.loads(short['support_table'])
X,A=map(np.array,json.loads(S['annual_clock']))
def age(f):return float(np.interp(f,X,A))
report['annual_clock']={'axis_count':len(axes),'leaf_sites':S['short_shoot_leaf_sites'],'cluster_sites':S['short_shoot_corymb_sites'],'season_windows':json.loads(S['annual_windows'])}
def young(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 trunk=W['TRUNK'].evaluated_get(g);surf=envelope(trunk);v=positions(shoot.evaluated_get(g)).astype('d').reshape(-1,7,3)
 data=positions(trunk).astype('d')[:110].reshape(10,11,3);m=data.mean(1)
 t=positions(trunk);height=max(t[:,2]);width=np.linalg.norm(data[2]-m[2],axis=1).mean()*2000
 q1=[];q2=[];err=[];dmax=0.;contacts=0
 for i,(a,n,parent,slot,z,detach,birth,flushes) in enumerate(table):
  if age(f)<=birth or age(f)>detach:continue
  branch=v[a:a+n];p=branch[0].mean(0)
  if np.linalg.norm(branch[-1].mean(0)-p)<.00001:continue
  if parent>=0:
   q2.append(i);dmax=max(dmax,np.linalg.norm(p-v[table[parent][0]+slot].mean(0)))
   continue
  q1.append(i)
  # Closest point and normal on trunk, or an actual branch/flank crossing.
  hit,nor,_,d=surf.find_nearest(V(p))
  section=BV.FromPolygons([V(w)for w in branch.reshape(-1,3)],[(j*7+i,j*7+(i+1)%7,(j+1)*7+(i+1)%7,(j+1)*7+i)for j in range(n-1)for i in range(7)])
  if section.overlap(surf):contacts+=1
  elif hit is None or (V(p)-hit).dot(nor)>.00001:err.append([i,round(d*1000,4)])
 tips=positions(short.evaluated_get(g)).astype('d');active=0;errspur=0.;longest=0.
 for st,n,host,slot,birth,end,size in axes:
  if age(f)<=birth or age(f)>end:continue
  child=tips[st:st+n*5].reshape(n,5,3).mean(1)
  length=np.linalg.norm(child[0]-child[-1])
  if length<.00001:continue
  point=v[table[host][0]+slot].mean(0)
  active+=1;longest=max(longest,length)
  errspur=max(errspur,float(np.linalg.norm(child[0]-point)))
 return {'frame':f,'age':round(age(f),4),'short_shoots':active,'longest_chord_mm':round(float(longest*1000),2),'spur_error_mm':round(1000*errspur,6),'leader_height_m':round(float(height),4),'diameter_near_collar_mm':round(float(width),3),'active_nurse_laterals':len(q1),'touching_trunk':contacts,'nurse_subaxes':len(q2),'max_nurse_axis_error_mm':round(float(dmax*1000),6),'nurse_gaps_mm':err}
report['nursery']=[]
leaf=[22+i*105 for i in range(13)]
stops=[139+i*105 for i in range(12)]
checks=sorted(set([1,15,49,94,194,315,467,488,510,713,805,889,912,930,1013,1313,1327,1382,1403,1456,1522,1567,1623,1702]+leaf+stops))
for f in sorted(set([*range(1,951,11),*checks])):
 q=young(f);report['nursery'].append(q)
 print('NURSERY',f,q['nurse_gaps_mm'],q['max_nurse_axis_error_mm'],q['spur_error_mm'],flush=True)
report['contact']=[]
for f in checks:
 v=contact(f);report['contact'].append(v)
 print('CONTACT',f,v['active'],v['primary_intersections'],v['laterals_contact'],v['laterals_checked'],v['gaps_mm'][:3],flush=True)
S.frame_set(1382)
fan_ranges={o.name:json.loads(o['axis_table'])for o in fans}
wide=D.objects['Yoshino | whole specimen'];follow=D.objects['Yoshino | growing leader']
def season(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 clusters=buds=flowers=leaves=petals=fruit=crops=landed=0
 points=[];boxes={};instances=[]
 for inst in g.object_instances:
  k=inst.object;n=k.name
  if n in floor or (n.startswith('Renewal |') and f<1304):continue
  if not inst.is_instance:
   if k.type!='MESH' or not k.data.polygons or max(k.dimensions)<.00001:continue
   # A dormant fan is stored as hundreds of point-collapsed future axes, not a single
   # collapsed point. Whole-object boxes would falsely count their future positions.
   if n in fan_ranges:
    v=positions(k)
    for index,a,w,rows,*meta in fan_ranges[n]:
     axis=v[a:a+w*rows]
     if np.ptp(axis,axis=0).max()>.00001:points.append(axis)
    continue
   if n=='TRUNK' or n in arms or n==shoot.name or n==wood.name:
    points.append(positions(k));continue
   points.append(np.asarray(k.bound_box));continue
  if n.startswith('Cluster'):clusters+=1;flowers+=int(n.split('|')[1].split()[0])
  if n.startswith('Blade'):
   leaves+=1
   if inst.matrix_world.translation.z < .075:landed+=1
  if n.startswith('Drupe '):
   fruit+=int(n.split('|')[1].split()[0]);crops+=1
  if n.startswith('Closed'):buds+=1
  if n.startswith('Loose'):petals+=1
  if n not in boxes:
   box=np.array(k.bound_box);hi=box.max(0);lo=box.min(0);boxes[n]=(len(boxes),.5*(hi+lo),.5*(hi-lo))
  instances.append([boxes[n][0],*[x for row in list(inst.matrix_world)[:3]for x in row]])
 points=np.concatenate(points)
 if instances:
  t=np.asarray(instances);m=t[:,1:].reshape(-1,3,4);i=t[:,0].astype('i')
  centers=np.asarray([v[1]for v in boxes.values()])[i];radii=np.asarray([v[2]for v in boxes.values()])[i]
 limits=[]
 for c in [wide,follow,D.objects['Yoshino | at the garden wall']]:
  A=np.array(c.matrix_world.inverted(),dtype=float,copy=True);span=c.data.ortho_scale;A[1,3]-=c.data.shift_y*span;world=points@A[:3,:3].T+A[:3,3]
  lo=world.min(0);hi=world.max(0)
  if instances:
   trans=A[:3,:3]@m;trans[:,:,3]+=A[:3,3]
   mid=(trans[:,:,:3]*centers[:,None,:]).sum(axis=2)+trans[:,:,3]
   r=(np.abs(trans[:,:,:3])*radii[:,None,:]).sum(axis=2)
   lo=np.minimum(lo,(mid-r).min(0));hi=np.maximum(hi,(mid+r).max(0))
  limits.append([round(float(x),5)for x in [.5+lo[0]/span*6/5,.5-hi[1]/span,.5-hi[0]/span*6/5,.5+lo[1]/span]])
 return dict(frame=f,fruit_sprigs=crops,fruit=fruit,leaves_below_75mm=landed,clusters=clusters,flowers=flowers,leaf_instances=leaves,buds=buds,petals=petals,whole_ltrb=limits[0],tracked_ltrb=limits[1],wall_ltrb=limits[2])
report['season']=[]
for f in sorted(set(leaf+stops+[1,15,49,77,94,195,315,467,488,510,531,713,805,889,912,930,1013,1313,1327,1362,1374,1382,1388,1403,1423,1456,1499,1522,1540,1567,1623,1645,1702])):
 row=season(f);report['season'].append(row);print('SEASON',row,flush=True)
report['wall_min_margin']=min(min(x['wall_ltrb'])for x in report['season'])
report['whole_min_margin']=min(min(x['whole_ltrb'])for x in report['season'])
report['tracking_min_margin']=min(min(x['tracked_ltrb'])for x in report['season'])
bpy.ops.wm.open_mainfile(filepath=str(prior),load_ui=False,use_scripts=False)
report['prior_structure'],previous_axis=readkeys()
report['before_timeline']=[blade_event(f)for f in (1456,1518,1540,1542,1545,1547)]
def rest(timeline):
 q={x['frame']:x for x in timeline}
 p={f:next(l for l in q[f]['tracked']if l['site']==2)for f in (1542,1545,1547)}
 delta=np.asarray([p[f]['heel']for f in p])
 return {'site':2,'samples':list(p),'range_xy_mm':np.round(np.ptp(delta[:,:2],axis=0)*1000,6).tolist(),'path_xy_mm':float(np.linalg.norm(np.diff(delta[:,:2],axis=0),axis=1).sum()*1000),'minimum_abs_normal_z':min(abs(z['normal_z'])for z in p.values()),'maximum_heel_height_m':max(z['heel'][2]for z in p.values())}
report['resting_leaf']={'before':rest(report['before_timeline']),'after':rest(report['blade_timeline']),'scope':'Third leaf of the new terminal extension, while its petiole rests in the grass. Blade tissue can still flutter. Low-leaf counts are a height filter, not a collision test.'}
print('LITTER',report['resting_leaf'],flush=True)
assert set(previous_axis)==set(current_axis)
report['pith_radius_comparison']={'rings_compared':sum(len(k)for k in current_axis.values()),'max_pith_delta_mm':max(float(np.linalg.norm(a-previous_axis[k],axis=1).max()*1000)for k,a in current_axis.items())}
report['mature_pith_max_delta_mm']=max(float(np.linalg.norm(a-previous_axis[k],axis=1).max()*1000)for k,a in current_axis.items() if k.split('|')[1].startswith('Station') and int(k.split()[-1])>=73)
report['limits']='Counts are scene instances, not visible pixels. Comparison of original pith coordinates is before wind, smoothing and bark modifiers. All original pith and shape coordinates should match this particular parent exactly. Contacts are sampled, not an all-subframe or watertight guarantee. Parent-surface intersections, embedded tissue and ring offsets are distinct tests. Boxes include drifting material. They exclude point-collapsed axes below 10 micrometres, studio floor and grasses. The close profile view is deliberately cropped; no live-device or app test.'
dest.write_text(json.dumps(report,indent=2))
for k in ('native_source_members','keys','keyed_positions','source_layout_sha256','unchanged_1494_members_sha256','profile_cameras'):
 assert report['source_structure'][k]==report['prior_structure'][k],k
assert report['pith_radius_comparison']['max_pith_delta_mm']==0.
assert not any(v['nurse_gaps_mm'] or v['max_nurse_axis_error_mm']>.3 or v['spur_error_mm']>.3 for v in report['nursery'])
assert not any(v['gaps_mm']or v['laterals_contact']<v['laterals_checked'] for v in report['contact'])
assert report['wall_min_margin']>0 and report['tracking_min_margin']>0 and report['whole_min_margin']>0
assert all(q['worst_attached_ring_error_mm']<.08 for q in report['renewal']['timeline'])
assert sha(new)==report['sha256'] and sha(prior)==report['prior_sha256']
print('PASS',report['pith_radius_comparison'],report['whole_min_margin'],report['tracking_min_margin'])
