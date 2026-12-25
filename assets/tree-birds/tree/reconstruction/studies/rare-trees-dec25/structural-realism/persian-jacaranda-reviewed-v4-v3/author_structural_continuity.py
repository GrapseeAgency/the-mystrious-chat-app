"""Additive native author for two exact rare-tree masters, retaining all original identities.
Run only under root-reviewed Blender slot. No scene reset, no network, no render.
"""
from pathlib import Path
import bpy,sys,hashlib,json,math
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import living_structural_axes as K
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write_json(p,x):
 with Path(p).open('x')as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
PIN={
 'persian-silk-tree':dict(master='846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3',author='cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583',clean='b171f75cbf4094c015bda3b2b47139631f88f1f3e299ab8493bb2132366188a1',reopen='dd10cc5eca36ecdd421842f5115d4e28e8098b2a20d929e907eaf9db3976c55b',taper='d895deaa7026584710fe01fb6870b691f2cfdd5e5afdfbdf508e0b792faec877',counts=[576,3081,1290,236],species='Albizia julibrissin Durazz.',bed='Silk V3 • seamless planted bed',revision='V4 Living junctions and rooted seasonal continuity'),
 'cerrado-jacaranda-study':dict(master='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7',author='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3',clean='d13609d639b20ea4113fc0583e5069ec0b6f434259168ef423a1c5393a18c924',reopen='3cade01935f8f150a3db804b770d493437197fb2f9d884ffb60f9e5efb880e5a',taper='37956da7d582173bdee2207e7255f244396746df26655d876a2d17d2caed36e4',counts=[802,6128,2644,320],species='Jacaranda cuspidifolia Mart.',bed='Jacaranda V2 • seamless planted bed',revision='V3 Provisional rooted cambial crown and gradual dry tropical phenology')
}
assert sha(Path(__file__).with_name('living_structural_axes.py'))=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4 and args[0] in PIN
slug=args[0];OUT=Path(args[1]);PRE=Path(args[2]);PRE_SHA=args[3];pin=PIN[slug];silk=slug=='persian-silk-tree'
# Root pins the exact off-lane generated structural geometry receipt, not a
# generic solver cache. The native process verifies every actual input key.
assert len(PRE_SHA)==64 and PRE.is_file()and not PRE.is_symlink()and sha(PRE)==PRE_SHA
pre=read(PRE);assert pre['slug']==slug and pre['source_master_sha256']==pin['master'] and pre['source_author_sha256']==pin['author']
assert pre['source_kernel_sha256']=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
assert pre['precompute_script_sha256']=='965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a'
assert pre['array_archive_filename']=='corrected-native-ring-arrays.npz'
ARRAYS=PRE.parent/pre['array_archive_filename']
assert ARRAYS.is_file()and not ARRAYS.is_symlink()and ARRAYS.stat().st_size==pre['array_archive_bytes'] and sha(ARRAYS)==pre['array_archive_sha256']
D=bpy.data;S=bpy.context.scene;P=Path(D.filepath);Apath=P.with_suffix('.author.json')
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.with_suffix('.author.json').exists()and P.resolve()!=OUT.resolve()
assert sha(P)==pin['master'] and sha(Apath)==pin['author']
assert sha(P.parent/'neutral-factory-ui-identity-proof.json')==pin['clean']
assert sha(P.parent/'independent-stock-reopen-v1/native-reopen.json')==pin['reopen']
assert sha(P.parent/'independent-stock-reopen-v1/actual-live-taper-and-bed.json')==pin['taper']
A=read(Apath);assert A['sha256']==pin['master'] and A['species']==pin['species']
if not silk:assert 'Provisional' in A['status']
assert not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==A['full_profile_camera'];ENTRY=S.frame_current
F=np.array(A['physical_pose_frames'],dtype='i4');assert len(F)==55 and F[0]==1 and F[-1]==840
W=A['stable_axis_history'];L=A['leaf_anchor_witnesses'];B=A['flower_anchor_witnesses'];R=A['fruit_anchor_witnesses']
assert [len(W),len(L),len(B),len(R)]==pin['counts']
assert len({v['name']for a in (L,B,R)for v in a})==len(L)+len(B)+len(R)
def actual(n):o=D.objects.get(n);assert o is not None;return o
def cols(coll,attr,width):
 a=np.empty(len(coll)*width,dtype='f4');coll.foreach_get(attr,a);return a.reshape(len(coll),width)
def coords(fc):return cols(fc.keyframe_points,'co',2)
def action(o):assert o.animation_data and o.animation_data.action;return o.animation_data.action
def fcget(o,path,i):
 x=action(o).fcurves.find(path,index=i);assert x is not None;return x
def read3(o,path):
 rows=[]
 for i in range(3):
  fc=fcget(o,path,i);v=coords(fc);assert np.array_equal(v[:,0],F) and all(k.interpolation=='LINEAR'for k in fc.keyframe_points)
  rows.append(v[:,1].astype('f8'))
 return np.column_stack(rows)
def write3(o,path,values,readback=False):
 assert values.shape==(len(F),3) and np.isfinite(values).all()
 stored=[]
 for i in range(3):
  fc=fcget(o,path,i);v=coords(fc);assert np.array_equal(v[:,0],F)
  v[:,1]=values[:,i];fc.keyframe_points.foreach_set('co',v.reshape(-1));fc.update()
  if readback:stored.append(coords(fc)[:,1].astype('f8'))
 if readback:return np.column_stack(stored)
def visibility(o):
 fc=action(o).fcurves.find('hide_render',index=0)
 return np.ones(len(F),dtype=bool)if fc is None else np.asarray([fc.evaluate(float(f))<.5 for f in F],dtype=bool)
def visibility_from_continuous_scale(o,scales):
 # Switch a native actor only at zero-size hinge dates. The following linear
 # scale segment always grows/shrinks continuously; no finite-scale visibility pop.
 live=np.max(scales,axis=1)>0;on=live|np.r_[live[1:],False]
 transitions=[(int(F[0]),not bool(on[0]))]+[(int(F[i]),not bool(on[i]))for i in range(1,len(F))if on[i]!=on[i-1]]
 for i in range(1,len(F)):
  if on[i]!=on[i-1]:
   assert np.max(scales[i])==0. or (not live[i-1] and not on[i-1]), (o.name,int(F[i]))
 for path in ('hide_render','hide_viewport'):
  act=action(o);old=act.fcurves.find(path,index=0)
  if old is not None:act.fcurves.remove(old)
  q=act.fcurves.new(path,index=0);q.keyframe_points.add(len(transitions))
  q.keyframe_points.foreach_set('co',np.asarray([(f,float(v))for f,v in transitions],dtype='f4').reshape(-1))
  for k in q.keyframe_points:k.interpolation='CONSTANT'
  q.update()
 return len(transitions)
def mesh_snapshot(o):
 if o.type!='MESH':return None
 return (o.data.name,len(o.data.vertices),len(o.data.edges),len(o.data.polygons),tuple(m.name for m in o.data.materials if m))
def camera_signature():
 rows=[]
 for o in sorted((x for x in S.objects if x.type=='CAMERA'),key=lambda o:o.name):
  vals=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for fc in sorted(ac.fcurves,key=lambda fc:(fc.data_path,fc.array_index)):
     vals.append((fc.data_path,fc.array_index,coords(fc).tobytes().hex(),tuple(k.interpolation for k in fc.keyframe_points)))
  rows.append((o.name,o.data.name,tuple(vals)))
 return hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()
camera_before=camera_signature();objects_before={o.name for o in S.objects};assert len([o for o in S.objects if o.type=='CAMERA'])==6
actor_identity={x['name']:mesh_snapshot(actual(x['name']))for x in L+B+R}
nodes={};oldkeys={};shape_objects={}
for i,v in enumerate(W):
 assert v['id']==i and (v['parent']is None if i==0 else 0<=v['parent']<i)
 o=actual(v['native_object']);assert o.type=='MESH'and o.data.shape_keys and not o.data.shape_keys.use_relative and not o.modifiers
 assert abs(float(o['Fixed parent material station'])-float(v['parent_station']))<2.e-7 and int(o['Parent axis ID'])==(v['parent']if v['parent']is not None else -1)
 assert np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-np.eye(4)))<1.e-6
 d=0 if i==0 else nodes[v['parent']]['depth']+1
 n=13 if d<=2 else 9;k=11 if d<=1 else 7
 assert len(o.data.vertices)==n*k
 kb=o.data.shape_keys.key_blocks;frames=[];poses=[]
 for j,block in enumerate(kb):
  f=1 if j==0 else int(block.name.rsplit(' ',1)[-1])
  if j==0:assert block.name=='Persistent topology • seed frame'
  else:assert block.name.startswith('Native continuity | ') and block.interpolation=='KEY_LINEAR'
  assert f in F and (not frames or f>frames[-1]);frames.append(f)
  poses.append(cols(block.data,'co',3).reshape(n,k,3))
 fc=o.data.shape_keys.animation_data.action.fcurves.find('eval_time')
 v0=coords(fc);assert np.array_equal(v0[:,0],frames)and all(t.interpolation=='LINEAR'for t in fc.keyframe_points)
 assert np.max(np.abs(v0[:,1]-np.asarray([b.frame for b in kb])))<.0001
 nodes[i]=dict(id=i,parent=v['parent'],parent_station=float(v['parent_station']),born=int(v['born']),root='root toe' in o.name,depth=d)
 oldkeys[i]=(np.asarray(frames,dtype='i4'),np.asarray(poses,dtype='f4'));shape_objects[i]=o
assert sum(v['root']for v in nodes.values())==6
print('ACTUAL SOURCE RING IDENTITIES',len(nodes),sum(len(x[0])for x in oldkeys.values()),flush=True)
# Independently compare every original native float32 KeyBlock payload
# and ordered source date to its exact off-lane binary extraction pin,
# then read the already computed actual topology-preserving correction.
def bytesha(v,dtype):return hashlib.sha256(np.asarray(v,dtype=dtype).tobytes()).hexdigest()
newkeys={};edited=0
assert pre['original_axes']==len(nodes) and pre['original_stored_key_blocks']==sum(len(x[0])for x in oldkeys.values())
assert len(pre['axes'])==len(nodes)
with np.load(ARRAYS,allow_pickle=False)as arrays:
 assert set(arrays.files)=={k for i in nodes for k in ('axis_%04d_dates'%i,'axis_%04d_rings'%i)}
 for i,r in enumerate(pre['axes']):
  assert r['axis']==i and r['native_object']==shape_objects[i].name and r['parent']==nodes[i]['parent'] and abs(r['station']-nodes[i]['parent_station'])<1.e-10
  OF,OV=oldkeys[i];F0=arrays['axis_%04d_dates'%i];V0=arrays['axis_%04d_rings'%i]
  assert np.array_equal(OF,F0)and r['frames']==OF.tolist()and V0.shape==OV.shape and r['shape']==list(OV.shape)
  assert bytesha(OF,'<i4')==r['date_bytes_sha256'] and bytesha(OV,'<f4')==r['exact_old_coordinate_bytes_sha256']
  assert bytesha(V0,'<f4')==r['corrected_coordinate_bytes_sha256'] and V0.dtype==np.float32 and np.isfinite(V0).all()
  newkeys[i]=(F0.copy(),V0.copy());edited+=len(F0)
assert set(newkeys)==set(oldkeys) and edited==pre['original_stored_key_blocks']
# Key-space validation on actual source and corrected geometry before any save.
metrics={};max_gap=0.;max_ratio=0.;root_exposed=0;root_buried=0;major_shift=0.
check_frames=[1,30,175,380,534 if silk else 510,738 if silk else 774,822]
for f in check_frames:
 a=K.sample(newkeys[0],f);old=K.sample(oldkeys[0],f);rr=K.radii(a);r0=K.radii(old)
 d=dict(base_diameter_mm=2000*float(rr[0]),original_base_diameter_mm=2000*float(r0[0]),stem_foot_z_m=float(K.centers(a)[0,2]),terminal_z_m=float(K.centers(a)[-1,2]),active_axes_checked=0,max_supported_seat_gap_m=0.)
 assert np.all(np.isfinite(a)) and np.linalg.norm(K.centers(a)[-1]-K.centers(old)[-1])<2.e-5
 for i,n in nodes.items():
  if i==0 or f<n['born']:continue
  x=K.sample(newkeys[i],f);c=K.centers(x);arc=K.arc(c)[1]
  if arc<.001:continue
  q=K.sample(newkeys[n['parent']],f);station=0. if n['root'] else n['parent_station'];seat,pr,_=K.seat(q,station)
  dist=float(np.linalg.norm(c[0]-seat));gap=max(0.,dist-pr)
  d['active_axes_checked']+=1;d['max_supported_seat_gap_m']=max(d['max_supported_seat_gap_m'],gap);max_gap=max(max_gap,gap)
  ratio=float(K.radii(x)[0])/max(1.e-7,pr);max_ratio=max(max_ratio,ratio)
  if n['depth']==1 and not n['root'] and f>=451:
   prior_c=K.centers(K.sample(oldkeys[i],f))
   major_shift=max(major_shift,float(np.max(np.linalg.norm(c-prior_c,axis=1))))
  if n['root'] and f in (534 if silk else 510,):
   tops=x[:,:,2].max(axis=1)
   ground=np.array([K.ground_z(z[0],z[1])for z in c])
   root_exposed+=int(np.max(tops[2:-3]-ground[2:-3])>.002)
   root_buried+=int(tops[-1]<ground[-1]-.006)
 assert d['max_supported_seat_gap_m']<.035
 metrics[str(f)]=d
assert metrics['30']['base_diameter_mm']<18 and metrics['30']['base_diameter_mm']>1
assert metrics['175']['base_diameter_mm']>metrics['30']['base_diameter_mm']
adult=str(534 if silk else 510);assert metrics[adult]['base_diameter_mm']>1.18*metrics[adult]['original_base_diameter_mm']
assert metrics[adult]['stem_foot_z_m']<-.015 and root_exposed>=4 and root_buried>=5
assert max_gap<.035 and major_shift<.65
for i,o in shape_objects.items():
 oldF,old=oldkeys[i];newF,new=newkeys[i]
 assert np.array_equal(oldF,newF)and old.shape==new.shape and np.isfinite(new).all()
 for j,b in enumerate(o.data.shape_keys.key_blocks):b.data.foreach_set('co',new[j].reshape(-1))
 o.data.vertices.foreach_set('co',new[0].reshape(-1));o.data.update()
 # Same identifiers/station; receipt now distinguishes previous quiet nominal
 # values from actual new evaluated-key measurements.
 w=W[i];w['prior_native_mature_tip_and_base']=[w['wood_mature_axis_tip'],w['mature_base_diameter_m']]
 mature=K.sample(newkeys[i],451);w['wood_mature_axis_tip']=K.centers(mature)[-1].tolist();w['mature_base_diameter_m']=2*float(K.radii(mature)[0])
print('ACTUAL KEY-SPACE ROOT AND JUNCTION GATES',edited,root_exposed,root_buried,max_gap,major_shift,flush=True)
# Reseat all existing native organ actor actions at the exact same material
# stations of the corrected real wood. No replacement leaves/flower meshes.
prepared={};phase_counts={};max_seat_residual=0.;early_postures=0
# Once per actual axis/date, cache only its verified corrected native ring
# centres. All actor seats derive from these exact arrays without per-actor
# repeated shape-key evaluation or an unrelated analytic plant.
centerlines={i:np.asarray([K.centers(K.sample(k,int(f)))for f in F],dtype='f8')for i,k in newkeys.items()}
def actual_stations(i,station):
 c=centerlines[i];t=K.clamp(station)*(c.shape[1]-1);j=min(c.shape[1]-2,int(t))
 return c[:,j,:]*(1-(t-j))+c[:,j+1,:]*(t-j)
for kind,rows in [('leaf',L),('flower',B),('fruit',R)]:
 for ordinal,w in enumerate(rows):
  o=actual(w['name']);assert o.type=='MESH' and o.parent is None and not o.modifiers and not o.constraints
  i=int(w['axis']);station=float(w['station']);assert i in newkeys and 0<=station<=1.
  pos=actual_stations(i,station);oldscale=read3(o,'scale');visible=visibility(o)
  newscale=K.organ_scales(kind,silk,F,oldscale,visible,int(w.get('first',nodes[i]['born'])),ordinal)
  assert np.isfinite(newscale).all()and np.min(newscale)>=0.
  # Dry/green mature cohorts are the retained original actual biological action timing.
  prepared[w['name']]=(kind,w,o,pos,newscale,ordinal)
# Prevent the separately retained green/dry paired mesh actors from both
# becoming full size at their pigment handoff while preserving each real pod.
pairs={}
for w in R:
 pair=pairs.setdefault((w['axis'],round(w['station'],8)),{});assert bool(w['dry']) not in pair;pair[bool(w['dry'])]=w['name']
for item,pair in pairs.items():
 if set(pair)!={False,True}:continue
 gn,dn=pair[False],pair[True];g=prepared[gn][4];d=prepared[dn][4]
 peak_g=max(.001,float(np.max(g)));peak_d=max(.001,float(np.max(d)))
 total=np.max(g,axis=1)/peak_g+np.max(d,axis=1)/peak_d
 factor=np.maximum(1.,total)
 g[:]/=factor[:,None];d[:]/=factor[:,None]
for name,(kind,w,o,pos,scale,ordinal) in prepared.items():
 stored_pos=write3(o,'location',pos,readback=True);write3(o,'scale',scale)
 max_seat_residual=max(max_seat_residual,float(np.max(np.linalg.norm(stored_pos-pos,axis=1))))
 phase_counts[kind]=phase_counts.get(kind,0)+visibility_from_continuous_scale(o,scale)
 if kind=='leaf' and int(w.get('first',999))<75:
  # True first compound leaves unfurl out of compact folded posture and
  # retain their actual previously authored spatial gust motion.
  rot=read3(o,'rotation_euler');growth=K.ramp(F,int(w['first'])-1,int(w['first'])+30)
  fade=1-K.ramp(F,110,175);sign=-1. if ordinal%2 else 1.
  rot[:,0]+=fade*(.31*(1-growth)+.12)*sign;rot[:,1]+=fade*.15*(1-growth)*math.sin(ordinal*1.618)
  write3(o,'rotation_euler',rot);early_postures+=1
assert max_seat_residual<2.5e-6
print('NATIVE ORGAN ACTIONS RESEATED',len(prepared),'max authored station residual',max_seat_residual,flush=True)
# Existing grass/pebbles and soil bed remain actual old meshes. A new native
# relative shape channel shortens young grass around real emerging roots;
# pebbles and blade nodes remain in exactly their original positions.
grass=actual('Native uneven grass and shallow pebbles');gm=grass.data;assert not gm.shape_keys
g0=cols(gm.vertices,'co',3);mature_g=g0.copy();young_g=g0.copy();blade_count=0;each=set()
for poly in gm.polygons:
 if poly.material_index!=0:continue
 ids=list(poly.vertices);assert len(ids)==5 and not each.intersection(ids);each.update(ids)
 base=g0[ids[:2]].mean(axis=0);rad=float(np.linalg.norm(base[:2]));mf=.57+.27*float(K.ramp(rad,.75,2.3));yf=mf*(.49 if silk else .57)
 for target,factor in [(mature_g,mf),(young_g,yf)]:
  target[ids,2]=base[2]+(g0[ids,2]-base[2])*factor
 blade_count+=1
assert blade_count>100
gm.vertices.foreach_set('co',mature_g.reshape(-1));gm.update();grass.shape_key_add(name='Rooted grass living texture • mature')
sk=grass.shape_key_add(name='Short first-year understory beside the living stem');sk.data.foreach_set('co',young_g.reshape(-1))
for f,val in [(1,1.),(108,.86),(245,.55),(451,0.),(840,0.)]:sk.value=val;sk.keyframe_insert('value',frame=f)
for fc in gm.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
# Existing soil mesh gains subtle local root-pressure relief, naturally emerging
# as the actual woody lateral feet thicken; no floating platform or new slab.
bed=actual(pin['bed']);bm=bed.data;assert not bm.shape_keys
z0=cols(bm.vertices,'co',3);z1=z0.copy();relief=np.zeros(len(z0),dtype='f8')
for i,n in nodes.items():
 if not n['root']:continue
 c=K.centers(K.sample(newkeys[i],451))[2:-3]
 for pt in c:
  dst=np.linalg.norm(z0[:,:2]-pt[:2],axis=1)
  relief=np.maximum(relief,.006* np.exp(-((dst-.09)/.070)**2)*np.exp(-((np.linalg.norm(z0[:,:2],axis=1)-.45)/.65)**2))
z1[:,2]+=relief.astype('f4');assert np.max(relief)<=.00601
bed.shape_key_add(name='Original native planted loam');press=bed.shape_key_add(name='Gradual soil relief beside expanding true roots')
press.data.foreach_set('co',z1.reshape(-1))
for f,val in [(1,0.),(175,.22),(315,.64),(451,1.),(840,1.)]:press.value=val;press.keyframe_insert('value',frame=f)
for fc in bm.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
S.frame_set(ENTRY);bpy.context.view_layer.update()
assert camera_signature()==camera_before and set(o.name for o in S.objects)==objects_before and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24) and S.camera.name==A['full_profile_camera']
assert all(mesh_snapshot(actual(n))==s for n,s in actor_identity.items())
assert sha(P)==pin['master'] and sha(PRE)==PRE_SHA and sha(ARRAYS)==pre['array_archive_sha256']
rev=dict(revision=pin['revision'],exact_prior_native_master_sha256=pin['master'],exact_prior_native_author_sha256=pin['author'],exact_offline_full_stored_key_precompute_receipt_sha256=PRE_SHA,exact_offline_corrected_array_archive_sha256=pre['array_archive_sha256'],
 original_actor_identities_unchanged=True,existing_wood_axes_retained=len(W),existing_absolute_key_blocks_structurally_corrected=edited,all_existing_mesh_topology_counts_and_source_cameras_retained=True,camera_native_action_sha256=camera_before,
 key_space_geometry_dates=metrics,maximum_supported_parent_seat_gap_m=max_gap,maximum_child_base_to_parent_rms_radius_ratio=max_ratio,maximum_primary_branch_center_displacement_from_prior_m=major_shift,
 root_toes_with_actual_visible_middle_top= root_exposed,root_toes_with_buried_distal_tip=root_buried,existing_leaf_flower_and_fruit_actors_reseated=len(prepared),authored_node_seat_max_key_residual_m=max_seat_residual,
 early_compound_leaf_posture_actions_adjusted=early_postures,native_zero_size_visibility_hinge_counts=phase_counts,existing_understory_blades_height_adjusted=blade_count,maximum_actual_soil_key_relief_m=float(np.max(relief)),
 documented_morphology_and_clock='Albizia open spreading deciduous umbrella, bipinnate leaves, asynchronous fine pink filament heads, legume retention through cool-season rest.'if silk else 'Provisional Jacaranda cuspidifolia reference interpretation only, seasonally dry tropical bipinnate crown and violet tubular panicles on mostly bare branches, green then woody capsules. Not photo accession identification.',
 botanical_reference_links=['https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200011875','https://ask.ifas.ufl.edu/publication/ST068','https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A109795-1','https://extension.wsu.edu/pnw-gardeners-handbook/chapter-23-pruning-woody-landscape-plants/'],
 scope='Authored actual prior native shape-key geometry and organ action correction, not a scientific measured organism, proof of pollen transfer, exact physical branch mechanics, photographic realism, whole-scene collision certification or app runtime. Independent guarded native stock reopen, visual rooted macro and whole-life scout still required.')
A['structural_living_junction_revision']=rev;A['status']=A['status']+' '+pin['revision'];A['master']=OUT.name
D.texts.new('Living junction, cambium and gradual organ provenance').write(json.dumps(rev,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
write_json(OUT.with_suffix('.author.json'),A)
print('EXACT ADDITIVE STRUCTURAL NATIVE AUTHOR',slug,A['sha256'],A['nbytes'],json.dumps(rev,ensure_ascii=False),flush=True)
