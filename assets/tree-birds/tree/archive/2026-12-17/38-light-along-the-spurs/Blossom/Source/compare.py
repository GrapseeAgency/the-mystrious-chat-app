"""Independently reopen both native bodies and compare exact original assets and registered opening."""
import bpy,sys,json,hashlib,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
D=bpy.data;S=bpy.context.scene
TARGET='Light Along the Spurs | same return sites'
ATTR='light_along_the_spurs_pocket'
BANKS={'03 • Axillary clusters','Fan | clustered flowers','02 • Imbricate buds','Fan | dormant buds'}
FLOWER={'03 • Axillary clusters','Fan | clustered flowers'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ar(items,k,n=1,dt='f'):
 a=np.empty(len(items)*n,dtype=dt);items.foreach_get(k,a);return a.tobytes()
def m(h,*z):
 for a in z:
  if not isinstance(a,bytes):a=repr(a).encode()
  h.update(struct.pack('<I',len(a)));h.update(a)
def curves(h,id):
 if not(id.animation_data and id.animation_data.action):return
 g=id.animation_data.action;m(h,g.name)
 for c in sorted(g.fcurves,key=lambda q:(q.data_path,q.array_index)):
  m(h,c.data_path,c.array_index)
  for k in ('co','handle_right','handle_left'):m(h,ar(c.keyframe_points,k,2))
def native_links(current):
 result={}
 for fl,bu in [('03 • Axillary clusters','02 • Imbricate buds'),('Fan | clustered flowers','Fan | dormant buds')]:
  for n in fl,bu:
   g=next(q.node_group for q in D.objects[n].modifiers if q.type=='NODES' and q.node_group)
   changes={'Map Range.001','Map Range.002'}if n==bu else {'Map Range.001'}
   old_name=g.name
   if current:
    assert g.name.startswith(TARGET)
    old_name=g['light_along_the_spurs_original']
   stable={}
   original_stage_nodes=('Map Range.001','Map Range.002','Map Range.003')if n==bu else ('Map Range.001','Map Range.002','Map Range.003','Map Range.004')
   if n==bu:
    assert ('Map Range.004'in g.nodes)==current
    if current:assert g.nodes['Map Range.004'].label=='The same established return begins unaltered'
   for q in original_stage_nodes:
    if q not in g.nodes:
     assert q not in changes
     continue
    links=g.nodes[q].inputs['Value'].links
    if q in changes:
     assert len(links)==1
     token=links[0].from_node.label if current else links[0].from_node.name
     assert token==('The same bud opens into its own corymb' if current else 'Math.001')
    else:
     stable[q]=[(k.from_node.name,k.from_socket.identifier)for k in links]
   result[n]=dict(original_group=old_name,unchanged_link_sources=stable)
 return result

def native_added_fields():
 result={}
 for fl,bu in [('03 • Axillary clusters','02 • Imbricate buds'),('Fan | clustered flowers','Fan | dormant buds')]:
  am,bm=(D.objects[k].data for k in (fl,bu))
  field,paired=(o.attributes[ATTR] for o in (am,bm))
  for att in field,paired:assert att.domain=='POINT' and att.data_type=='FLOAT'
  a,b=(ar(o.data,'value')for o in (field,paired));assert a==b
  first=np.frombuffer(a,dtype='f');assert len(first)==len(am.vertices) and np.all(np.isfinite(first))
  assert -1.00001<=float(first.min())<-.60<.60<float(first.max())<=1.00001
  tag=am.attributes.get('flight_socket');protected=[]
  if tag:
   ids=np.frombuffer(ar(tag.data,'value',1,'i'),dtype='i')
   protected=np.flatnonzero(ids>0).tolist();assert protected==[450,464,513]
   assert bool(np.all(first[protected]==0.))
  result[fl]=dict(the_same_bud_bank=bu,paired_native_station_count=len(first),float_field_sha256=hashlib.sha256(a).hexdigest(),exact_protected_ids=protected)
 return result
def raw():
 cage,keys,cams,annual=(hashlib.sha256()for _ in range(4))
 n=0;j=0
 for o in sorted(D.objects,key=lambda a:a.name):
  m(cage,o.name,o.type,o.parent.name if o.parent else '',sorted(v.name for v in o.users_collection),o.hide_render)
  if o.type=='CAMERA':
   v=o.data;m(cams,o.name,v.type,v.lens,v.sensor_width,v.sensor_height,v.shift_x,v.shift_y,
      v.dof.use_dof,v.dof.focus_distance,v.dof.aperture_fstop,np.asarray(o.matrix_basis,'f').tobytes())
   curves(cams,o);curves(cams,v)
  if o.type!='MESH':continue
  z=o.data;n+=len(z.vertices)
  m(cage,z.name,ar(z.vertices,'co',3),ar(z.loops,'vertex_index',1,'i'),ar(z.polygons,'material_index',1,'i'),[a.name if a else ''for a in z.materials])
  for a in sorted(z.attributes,key=lambda a:a.name):
   if a.name==ATTR:
    assert o.name in BANKS
    continue
   e={'FLOAT':('value',1,'f'),'FLOAT2':('vector',2,'f'),'FLOAT_VECTOR':('vector',3,'f'),'INT':('value',1,'i')}.get(a.data_type)
   m(cage,a.name,a.domain,a.data_type,len(a.data),ar(a.data,*e)if e else b'')
  for q in o.modifiers:
   m(cage,q.name,q.type,q.show_render,q.show_viewport)
   if q.type=='NODES' and q.node_group:
    g=q.node_group
    x=g['light_along_the_spurs_original'] if g.name.startswith(TARGET) else g.name
    m(cage,x)
    curves(annual,g)
   if q.type=='LATTICE':m(cage,q.object.name,q.strength)
  if z.shape_keys:
   k=z.shape_keys;curves(keys,k)
   for a in k.key_blocks:
    j+=1;m(keys,a.name,a.frame,a.interpolation,ar(a.data,'co',3))
 m(cams,S.camera.name,S.render.resolution_x,S.render.resolution_y,S.render.fps,S.frame_start,S.frame_end,
   [(l.frame,l.name,l.camera.name if l.camera else '')for l in S.timeline_markers])
 return dict(cage=cage.hexdigest(),shape_keys=keys.hexdigest(),cameras=cams.hexdigest(),
             unchanged_annual_clocks=annual.hexdigest(),vertex_count=n,shape_key_count=j)
def sit(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 before=[];eligible=defaultdict(dict);wood=hashlib.sha256();metrics={}
 fruit=set()
 for z in FLOWER:
  for f in D.objects[z].modifiers:
   if f.type!='NODES' or not f.node_group:continue
   g=f.node_group.nodes.get('Collection Info.001')
   if g:
    src=g.inputs['Collection'].default_value
    fruit.update(o.name for o in src.all_objects)
 for name in ['TRUNK','Scion | extending apical tip','Yoshino | first leader integration','B01','B03','B05','B08','Renewal | wood retained over winter','Nurse wood | annual extension and release','Fan | clustered flowers','Original young autumn leaves | Under the Young Wood']:
  o=D.objects[name].evaluated_get(dg)
  m(wood,name,ar(o.data.vertices,'co',3),ar(o.data.loops,'vertex_index',1,'i'),np.asarray(o.matrix_world,'f').tobytes())
 for q in dg.object_instances:
  if not q.parent or not q.is_instance:continue
  n=q.parent.original.name
  v=q.matrix_world.copy()
  if abs(v.to_3x3().determinant())<=1.e-12:continue
  obj=q.object.original.name
  b=np.asarray(v,'f').tobytes()
  if n not in BANKS or obj in fruit:
   before.append((n,obj,b));continue
  p=tuple(float(u)for u in v.translation);scale=float(v.to_scale().length)
  k=(obj,*(round(a,6)for a in p))
  h=dict(scale=scale,rot=tuple(float(a)for a in v.to_quaternion()),world=b,pos=p)
  eligible[n].setdefault(k,[]).append(h)
 a=hashlib.sha256()
 for x in sorted(before):m(a,*x)
 for k,inst in eligible.items():
  q=[a['scale']**2 for s in inst.values()for a in s]
  sectors=[0.,0.]
  for y in inst.values():
   for x in y:
    p=x['pos'];i=int(.74*p[0]-.58*p[1]>0.)
    sectors[i]+=x['scale']**2
  metrics[k]=dict(n=len(q),scale2=sum(q),shade_facing_proxy=sectors[0],exposure_facing_proxy=sectors[1])
 return dict(frame=f,wood=wood.hexdigest(),others=a.hexdigest(),fields=eligible,metrics=metrics)
a=sys.argv[sys.argv.index('--')+1:]
original,build,out,chapter=Path(a[0]),Path(a[1]),Path(a[2]),a[3]
c=json.loads(build.read_text());champ=Path(D.filepath);assert c['input_sha256']==sha(original)and c['output_sha256']==sha(champ)
group={'growth':[1,22,58,78,181,233,442,547,843,1282,1327,1354,1358,1374,1382,1403],
       'opening':[1570,1571,1574,1578,1582,1586,1590,1591,1594,1597,1599,1602,1606,1610,1614,1618,1619,1620],
       'seasons':[1456,1480,1522,1545,1567,1623,1632,1644,1656,1676,1688,1702]}
dates=group[chapter]
cur=raw()
field_proof=native_added_fields()
links=native_links(True)
a={f:sit(f)for f in dates}
bpy.ops.wm.open_mainfile(filepath=str(original.resolve()),load_ui=False,use_scripts=False)
D=bpy.data;S=bpy.context.scene;b=raw()
assert cur==b,(cur,b)
assert links==native_links(False),(links,native_links(False))
z={f:sit(f)for f in dates}
rows=[]
for f in dates:
 x=z[f];y=a[f]
 assert x['wood']==y['wood'],(f,'original wood, realized tagged corymb/flight, or young settled layer changed')
 assert x['others']==y['others'],(f,'an untouched flower, petal, leaf, fruit, branch or litter instance changed')
 active=1571<f<1619
 checks={};ds=[]
 for n in BANKS:
  p=x['fields'].get(n,{});q=y['fields'].get(n,{})
  if not active:
   assert p==q,(n,f,'inactive control has a different pose')
  rot=0.;common=set(p)&set(q);changes=0;pos=0.
  for k in common:
   if not(len(p[k])==len(q[k])==1):continue
   u,v=p[k][0],q[k][0]
   G=u['rot'];H=v['rot']
   rot=max(rot,min(max(abs(x-y)for x,y in zip(G,H)),max(abs(x+y)for x,y in zip(G,H))))
   pos=max(pos,max(abs(x-y)for x,y in zip(u['pos'],v['pos'])))
   if abs(u['scale']-v['scale'])>1e-5:changes+=1
  assert rot<3e-5 and pos<=2e-6,(n,f,rot,pos)
  checks[n]=dict(common_native_station_pose_points=len(common),scale_changed_on_common=changes,
    largest_anchor_displacement_m=pos,rotation_quaternion_element_delta=rot,
    prior=x['metrics'].get(n,{}),current=y['metrics'].get(n,{}))
  if n in FLOWER:ds.append(changes)
 if f in (1586,1590,1591,1594,1597,1599,1602):
  assert sum(ds)>1100,(f,ds,'not enough real stage changes')
 rows.append(dict(frame=f,wood_and_protected_realized_and_other_instances_exact=True,
              altered_opening_window=active,banks=checks))
 print('SPURS EXACT',chapter,f,'changed common corymbs',sum(ds),flush=True)
out.write_text(json.dumps(dict(prior_sha=c['input_sha256'],current_sha=c['output_sha256'],chapter=chapter,
  unchanged_archived_data=cur,paired_return_field=field_proof,retained_prior_native_links=links,rows=rows,scope='Native scale and anchor proxies, protected original geometry, not botanical simulation.'),ensure_ascii=False,indent=2)+'\n')
print('SPURS PASS',chapter,len(rows),flush=True)
