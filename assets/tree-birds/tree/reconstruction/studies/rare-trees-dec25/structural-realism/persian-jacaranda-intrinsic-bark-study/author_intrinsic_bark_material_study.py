"""Separate additive species-specific local bark material study.
Actual active wood materials and native FCurve/mesh census of Persian V4.2 and
provisional Jacaranda V3.1 revealed inactive-material and alpha-edit problems in
the historic draft. This source only copies the genuinely assigned materials,
binds stationary curved ring material coordinates, retains original pigments
and existing RGB age actions, and reduces coarse virtual bump on living tissue.
No geometry, source action, camera, seasonal or parent change; no image claim.
"""
from pathlib import Path
from collections import Counter
import bpy,hashlib,json,sys,math
import numpy as np
PIN={
'persian-silk-tree':dict(master='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',author='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',identity='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4',census='82e2017f78ad89bb1a5d98553a0ee2c7014d1061822c9f8acd73154cb51c571a',species='Albizia julibrissin Durazz.',wood=576,organs=4607,objects=5203,keys=22731,mature=534,version='v42',name='Silk V3 • sappy cambium to mature bark',bark_axes=54,twig_axes=522,tag='Silk V4.2',first='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'),
'cerrado-jacaranda-study':dict(master='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb',author='f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e',identity='3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb',census='6b11513342a05bccf085459abc4cba9d578544fdb71ad64482bf08cc0b890d88',species='Jacaranda cuspidifolia Mart.',wood=802,organs=9092,objects=9914,keys=31427,mature=510,version='v31',name='Jacaranda V2 • green-grey live shoot to pale mature bark',bark_axes=62,twig_axes=740,tag='Provisional Jac V3.1',first='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cj(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def hs(b):return hashlib.sha256(b).hexdigest()
def cols(c,prop,width,dtype='f4'):
 a=np.empty(len(c)*width,dtype=dtype);c.foreach_get(prop,a);return a.reshape(len(c),width)
def smooth(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def action_sig(data):
 ad=data.animation_data
 if not ad:return None
 rows=[];drivers=[]
 if ad.action:
  for f in sorted(ad.action.fcurves,key=lambda v:(v.data_path,v.array_index)):
   rows.append((f.data_path,f.array_index,cols(f.keyframe_points,'co',2).tobytes().hex(),tuple(k.interpolation for k in f.keyframe_points),bool(f.mute)))
 for f in sorted(ad.drivers,key=lambda v:(v.data_path,v.array_index)):
  d=f.driver;vars=[]
  for v in d.variables:
   vars.append((v.name,v.type,tuple((t.id.name if t.id else None,t.data_path,t.bone_target,t.transform_type,t.transform_space)for t in v.targets)))
  drivers.append((f.data_path,f.array_index,d.type,d.expression,vars,bool(f.mute)))
 return hs(cj([ad.action.name if ad.action else None,rows,drivers]))
def camera_sig(S):
 return hs(cj([(o.name,o.data.name,action_sig(o),action_sig(o.data))for o in sorted((o for o in S.objects if o.type=='CAMERA'),key=lambda x:x.name)]))
def geometry_sig(m):
 h=hashlib.sha256()
 h.update(cj([len(m.vertices),len(m.edges),len(m.loops),len(m.polygons)]))
 h.update(cols(m.vertices,'co',3).tobytes());h.update(cols(m.edges,'vertices',2,'i4').tobytes());h.update(cols(m.loops,'vertex_index',1,'i4').tobytes())
 for q in ('loop_start','loop_total','material_index'):h.update(cols(m.polygons,q,1,'i4').tobytes())
 h.update(cols(m.polygons,'use_smooth',1,'?').tobytes())
 assert m.shape_keys and not m.shape_keys.use_relative
 for b in m.shape_keys.key_blocks:h.update(cj([b.name,b.frame,b.interpolation]));h.update(cols(b.data,'co',3).tobytes())
 h.update(cj(action_sig(m.shape_keys)))
 return h.hexdigest()
def simple_obj(o):
 return (o.name,(o.data.name,o.data.as_pointer())if o.data else None,o.parent.name if o.parent else None,tuple(m.material.name if m.material else None for m in o.material_slots),tuple(tuple(x)for x in o.matrix_parent_inverse),tuple(o.color),action_sig(o))
def graph_sig(m):
 N=m.node_tree.nodes;L=m.node_tree.links
 rows=[]
 for n in N:
  vals=[]
  for j,x in enumerate(n.inputs):
   if hasattr(x,'default_value'):
    v=x.default_value
    try:v=tuple(v)
    except TypeError:pass
    if not isinstance(v,(int,float,str,bool,tuple)):continue
    vals.append((j,x.name,v))
  extra={k:getattr(n,k)for k in ('operation','blend_type','distribution','noise_dimensions','clamp')if hasattr(n,k)}
  if hasattr(n,'color_ramp'):extra['ramp']=[n.color_ramp.interpolation,[(e.position,tuple(e.color))for e in n.color_ramp.elements]]
  rows.append((n.name,n.bl_idname,vals,extra))
 return hs(cj([rows,[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name)for l in L]]))
def add(N,t,label):
 q=N.new(t);q.label=label;return q
def multiply(N,L,a,b,label):
 q=add(N,'ShaderNodeMath',label);q.operation='MULTIPLY';L.new(a,q.inputs[0])
 if isinstance(b,(float,int)):q.inputs[1].default_value=b
 else:L.new(b,q.inputs[1])
 return q.outputs[0]
def noise(N,L,v,scale,label,detail,rough):
 t=add(N,'ShaderNodeVectorMath',label+' physical station scale');t.operation='MULTIPLY';t.inputs[1].default_value=scale;L.new(v,t.inputs[0])
 q=add(N,'ShaderNodeTexNoise',label);q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;L.new(t.outputs[0],q.inputs['Vector'])
 return q.outputs['Fac']
def ramp(N,L,f,label,l,r,c,d):
 q=add(N,'ShaderNodeValToRGB',label);e=q.color_ramp.elements;e[0].position=l;e[0].color=(*c,1.);e[1].position=r;e[1].color=(*d,1.);L.new(f,q.inputs[0]);return q.outputs[0]
def ring_pose(o,n,k,frame):
 keys=o.data.shape_keys.key_blocks;f=[1 if j==0 else int(b.name.rsplit(' ',1)[-1])for j,b in enumerate(keys)]
 assert f[0]==1 and all(a<b for a,b in zip(f,f[1:]))
 j=int(np.searchsorted(f,frame,side='right'))
 if j==0:return cols(keys[0].data,'co',3).reshape(n,k,3).astype('f8')
 if j==len(f):return cols(keys[-1].data,'co',3).reshape(n,k,3).astype('f8')
 t=(frame-f[j-1])/(f[j]-f[j-1]);return (1-t)*cols(keys[j-1].data,'co',3).reshape(n,k,3).astype('f8')+t*cols(keys[j].data,'co',3).reshape(n,k,3).astype('f8')
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==7
slug,outname,census_arg,kh,yh,eh,sh=args;pin=PIN[slug];silk=slug=='persian-silk-tree'
D=bpy.data;S=bpy.context.scene;P=Path(D.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json';OUT=Path(outname)
assert sha(P)==pin['master'] and sha(AP)==pin['author'] and sha(IP)==pin['identity']
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.is_symlink()and not OUT.with_suffix('.author.json').exists()
census=Path(census_arg);assert sha(census)==pin['census'];C=read(census);assert C['source_master_sha256']==pin['master'] and C['source_author_sha256']==pin['author']
A=read(AP);assert A['species']==pin['species'] and A['sha256']==pin['master'] and len(S.objects)==pin['objects'] and not D.libraries
if not silk:assert 'Provisional'in A['status']
stock={}
for phase,hv in zip(('keys','young','emergence','season'),(kh,yh,eh,sh)):
 p=P.parent/('independent-stock-'+pin['version']+'-'+phase+'-attempt1')/('native-'+pin['version']+'-'+phase+'-reopen.json')
 assert sha(p)==hv;r=read(p);assert r['phase']==phase and r['native_master_sha256']==pin['master'] and r['native_author_sha256']==pin['author'] and r['neutral_identity_sha256']==pin['identity']
 assert r['native_wood_axes']==pin['wood'] and r['actual_native_organ_parents']==pin['organs'] and r['original_absolute_wood_key_count']==pin['keys']
 if phase=='keys':assert r['actual_all_'+str(pin['keys'])+'_reopened_stored_wood_key_payloads_byte_equal']
 else:assert len(r['actual_reopened_native_pose_checks'])==5
 stock[phase]=hv
v=A['supported_juvenile_emergence_revision'];assert v['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==pin['keys'] and v['actual_organ_native_parent_bindings']==pin['organs'] and v['maximum_actual_adult_world_matrix_difference']==0.
assert S.camera.name==A['full_profile_camera']and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
W=A['stable_axis_history'];assert len(W)==pin['wood'];woods={w['native_object']:D.objects[w['native_object']]for w in W}
orig_names=set(o.name for o in S.objects);camera0=camera_sig(S);entry=S.frame_current
original_nonwood={o.name:simple_obj(o)for o in S.objects if o.name not in woods}
assert len({o.data.as_pointer()for o in woods.values()})==len(W)
for o in woods.values():assert o.type=='MESH'and o.parent is None and not o.modifiers and not o.constraints and o.data.users==1 and o.animation_data and not o.animation_data.drivers and len(o.data.materials)==1 and o.material_slots[0].link=='DATA'
counts=Counter(o.data.materials[0].name for o in woods.values());expected={pin['name']:pin['bark_axes'],'Native green-gray current twig':pin['twig_axes']}
assert dict(counts)==expected==C['actual_wood_material_assignments']
COORD='Cambial intrinsic material station';RAD='Cambial intrinsic mature radius response'
assert all(COORD not in o.data.attributes and RAD not in o.data.attributes for o in woods.values())
oldm={n:D.materials[n]for n in expected};oldmat_hash={n:graph_sig(m)for n,m in oldm.items()}
newm={}
for j,(n,m)in enumerate(oldm.items()):
 is_bark=n==pin['name']
 name=pin['tag']+(' • directional stable bark study'if is_bark else ' • smooth stable current twig study')
 assert name not in D.materials and m.use_nodes
 nm=m.copy();nm.name=name;N=nm.node_tree.nodes;L=nm.node_tree.links;pr=N.get('Principled BSDF')
 oldb=N.get('Bump');vm=N.get('Vector Math');tex=N.get('Texture Coordinate')
 assert pr and oldb and vm and tex and oldb.bl_idname=='ShaderNodeBump' and vm.bl_idname=='ShaderNodeVectorMath'
 assert abs(oldb.inputs['Distance'].default_value-.018)<2.e-7 and abs(oldb.inputs['Strength'].default_value-.27)<2.e-7
 assert pr.inputs['Normal'].is_linked and pr.inputs['Normal'].links[0].from_node==oldb and vm.inputs[0].is_linked and vm.inputs[0].links[0].from_node==tex
 assert vm.inputs[0].links[0].from_socket.name=='Object' and pr.inputs['Base Color'].is_linked
 # The exact original material is not modified. The copied shader's coarse
 # pigment is reanchored to curved physical material station coordinates.
 attrs=add(N,'ShaderNodeAttribute','Actual curved native material station');attrs.attribute_name=COORD;attrs.attribute_type='GEOMETRY'
 radius=add(N,'ShaderNodeAttribute','Actual mature local ring radius response');radius.attribute_name=RAD;radius.attribute_type='GEOMETRY'
 vv=attrs.outputs['Vector'];L.remove(vm.inputs[0].links[0]);L.new(vv,vm.inputs[0])
 if is_bark:
  age=N.get('Separate Color');info=N.get('Object Info')
  assert age and info and age.inputs[0].is_linked and age.inputs[0].links[0].from_node==info
  assert age.inputs[0].links[0].from_socket.name=='Color'
  assert pr.inputs['Base Color'].links[0].from_node.bl_idname=='ShaderNodeMixRGB'
  growth=multiply(N,L,radius.outputs['Fac'],age.outputs[0],'Original native RGB maturity, not alpha animation')
 else:growth=radius.outputs['Fac']
 oldb.inputs['Distance'].default_value=(.0035 if silk else .0045)if is_bark else .0008
 L.new(multiply(N,L,growth,.17 if is_bark else .09,'Bounded coarse bark normal amplitude'),oldb.inputs['Strength'])
 base=pr.inputs['Base Color'].links[0].from_socket;oldnormal=pr.inputs['Normal'].links[0].from_socket
 L.remove(pr.inputs['Base Color'].links[0]);L.remove(pr.inputs['Normal'].links[0])
 grain=noise(N,L,vv,(72.,72.,5.5)if silk else(58.,58.,8.5),'Longitudinal shallow direction',3.,.63)
 tone=ramp(N,L,grain,'Restrained native bark pigment grain',.28,.70,(.76,.74,.71),(1.,.99,.975))
 mix=add(N,'ShaderNodeMixRGB','Retained original age pigment with fine grain');mix.blend_type='MULTIPLY'
 L.new(multiply(N,L,growth,.24 if is_bark else .08,'Bark/twig grain only at meaningful local radius'),mix.inputs[0]);L.new(base,mix.inputs[1]);L.new(tone,mix.inputs[2])
 spots=noise(N,L,vv,(170.,170.,390.)if silk else(135.,135.,275.),'Sparse fine transverse lenticel pattern',2.,.60)
 sp=add(N,'ShaderNodeMapRange','Sparse lenticels');sp.clamp=True;sp.inputs['From Min'].default_value=.70;sp.inputs['From Max'].default_value=.83;L.new(spots,sp.inputs['Value'])
 strength=multiply(N,L,growth,sp.outputs['Result'],'Lenticels follow existing age and local mature radius')
 cm=add(N,'ShaderNodeMixRGB','Subtle lenticel pigment only');cm.blend_type='MIX';L.new(multiply(N,L,strength,.18 if is_bark else .045,'Bounded pigment strength'),cm.inputs[0]);L.new(mix.outputs[0],cm.inputs[1])
 cm.inputs[2].default_value=(.065,.045,.028,1.)if silk else(.105,.071,.047,1.);L.new(cm.outputs[0],pr.inputs['Base Color'])
 bump=add(N,'ShaderNodeBump','Shallow longitudinal bark normals');bump.inputs['Distance'].default_value=(.0012 if silk else .0018)*(1. if is_bark else .35)
 L.new(multiply(N,L,growth,.22 if is_bark else .08,'Radius and age bounded shallow relief'),bump.inputs['Strength']);L.new(grain,bump.inputs['Height']);L.new(oldnormal,bump.inputs['Normal'])
 micro=add(N,'ShaderNodeBump','Fine bark pores, virtual shading only');micro.inputs['Distance'].default_value=.00035 if is_bark else .00012
 L.new(multiply(N,L,growth,.10 if is_bark else .035,'Quiet pores'),micro.inputs['Strength']);L.new(spots,micro.inputs['Height']);L.new(bump.outputs['Normal'],micro.inputs['Normal']);L.new(micro.outputs['Normal'],pr.inputs['Normal'])
 assert not pr.inputs['Roughness'].is_linked;pr.inputs['Roughness'].default_value=.78 if is_bark else .69
 newm[n]=nm
depth={};before={};coord_hashes={};total_keys=0
for i,w in enumerate(W):
 o=woods[w['native_object']];m=o.data;depth[i]=0 if i==0 else depth[w['parent']]+1
 n=13 if depth[i]<=2 else 9;k=11 if depth[i]<=1 else 7
 assert len(m.vertices)==n*k
 original_mat=m.materials[0].name;before[o.name]=(geometry_sig(m),action_sig(o),o.parent.name if o.parent else None,tuple(tuple(x)for x in o.matrix_parent_inverse),tuple(o.color))
 pose=ring_pose(o,n,k,pin['mature']);center=pose.mean(axis=1);rad=np.sqrt(np.mean(np.sum((pose-center[:,None,:])**2,axis=2),axis=1))
 length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
 theta=np.arange(k)*2.*math.pi/k;vec=np.empty((n,k,3),dtype='f4')
 vec[:,:,0]=rad[:,None]*np.cos(theta)[None,:];vec[:,:,1]=rad[:,None]*np.sin(theta)[None,:];vec[:,:,2]=length[:,None]
 rr=np.broadcast_to((.03+.97*smooth((rad-.006)/.095))[:,None],(n,k)).astype('f4').copy()
 assert np.isfinite(vec).all()and np.isfinite(rr).all()and np.min(rr)>=0. and np.max(rr)<=1.
 attr=m.attributes.new(COORD,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',vec.reshape(-1))
 attr2=m.attributes.new(RAD,'FLOAT','POINT');attr2.data.foreach_set('value',rr.reshape(-1))
 assert np.array_equal(cols(attr.data,'vector',3),vec.reshape(-1,3))and np.array_equal(cols(attr2.data,'value',1).reshape(-1),rr.reshape(-1))
 coord_hashes[o.name]=hs(vec.tobytes()+rr.tobytes());total_keys+=len(m.shape_keys.key_blocks)
 m.materials[0]=newm[original_mat]
 assert geometry_sig(m)==before[o.name][0] and action_sig(o)==before[o.name][1] and tuple(o.color)==before[o.name][4]
assert total_keys==pin['keys']
S.frame_set(entry);bpy.context.view_layer.update()
assert set(o.name for o in S.objects)==orig_names and camera_sig(S)==camera0 and len(S.objects)==pin['objects']
assert all((geometry_sig(o.data),action_sig(o),o.parent.name if o.parent else None,tuple(tuple(x)for x in o.matrix_parent_inverse),tuple(o.color))==before[n]for n,o in woods.items())
assert {o.name:simple_obj(o)for o in S.objects if o.name not in woods}==original_nonwood
assert {n:graph_sig(m)for n,m in oldm.items()}==oldmat_hash
assert sha(P)==pin['master'] and sha(AP)==pin['author'] and sha(IP)==pin['identity']
r=dict(scope='Separate native material-only study: exact existing wood geometry and all object/key source actions/clock/cameras unchanged, actual source bark material copied only for actual wood axes. Intrinsic curved coordinate and radius field, original RGB maturity/soil/organ states preserved; virtual normal/pigment refinement, not measured bark morphology, native visual or new support certification. Future matched optical review necessary.',
 exact_parent_master_sha256=pin['master'],exact_parent_author_sha256=pin['author'],exact_parent_neutral_sha256=pin['identity'],exact_actual_source_stock_receipts=stock,exact_actual_bark_census_sha256=pin['census'],actual_wood_material_assignments=dict(counts),new_actual_wood_materials={k:m.name for k,m in newm.items()},
 exact_unchanged_native_wood_key_payloads=total_keys,exact_unchanged_wood_actions_and_scene_actor_ids=True,all_existing_nonwood_actors_and_material_assignments_preserved=True,all_original_material_graphs_unchanged=True,all_existing_older_camera_actions_and_source_clock_unchanged=True,actual_curved_material_coordinate_meshes=len(coord_hashes),actual_stable_coordinate_payload_hash=hs(cj(coord_hashes)),original_native_age_RGB_curve_unchanged=True,original_color_alpha_fcurves_unchanged=True,
 original_nominal_coarse_bump_distance=.018,copied_bark_coarse_virtual_distance=.0035 if silk else .0045,copied_twig_coarse_virtual_distance=.0008,copied_bark_fine_virtual_distance=.0012 if silk else .0018,mature_material_station_reference_frame=pin['mature'],
 species_scope='Illustrative living Persian silk gray-brown shallow grain and small lenticels.'if silk else'Provisional Jacaranda cuspidifolia pale gray-cinnamon shallow directional bark interpretation only; exact photo species not established.')
A['intrinsic_bark_material_study_revision']=r;A['status']+=' Separate native intrinsic bark material study';A['master']=OUT.name
D.texts.new('Exact parent-retained intrinsic bark material study').write(json.dumps(r,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE MATERIAL-ONLY STUDY',slug,A['sha256'],A['nbytes'],flush=True)
