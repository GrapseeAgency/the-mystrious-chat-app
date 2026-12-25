"""Actual native-SDNA ground and source portrait ray audit for two species.
Root, species jac/silk, exact kernel path or '-' stdin. Pure read-only 3GiB
cap. Jacaranda can produce opaque exterior continuation only if EVERY actual
source frame and existing matched f474 camera ray sample passes. Persian is
assessed separately, no candidate applied or native execution.
"""
from pathlib import Path
import ast,hashlib,json,struct,math,re,sys,resource,collections
import numpy as np
import zstandard as z
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
assert len(sys.argv)==4
root=Path(sys.argv[1]);slug=sys.argv[2];kernel_arg=sys.argv[3]
KPIN='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
kb=sys.stdin.buffer.read()if kernel_arg=='-'else Path(kernel_arg).read_bytes()
assert hashlib.sha256(kb).hexdigest()==KPIN
K={};exec(compile(kb,'opaque_continued_bed_kernel.py','exec'),K)
pins={'jac':('cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend','78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369','cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f','e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85','Jacaranda V2 • seamless planted bed','Jacaranda V2 • continuous ground mesh','Jacaranda V2 • seamless oxidized Cerrado ground',9914),
'silk':('persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.blend','032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4','Silk V3 • seamless planted bed','Silk V3 • continuous ground mesh','Silk V3 • rooted seamless loam',5203)}
path,M,A,I,ground,mesh_name,mat_name,actor_count=pins[slug];p=root/path;ap=p.with_suffix('.author.json')
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(a):return hashlib.sha256(a).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
assert sha(p)==M and sha(ap)==A and sha(p.parent/'neutral-factory-ui-identity-proof.json')==I
stock={}
if slug=='jac':
 q=p.parent/'independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json';d='e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e'
 assert sha(q)==d;r=json.loads(q.read_text());assert r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==I and r['actual_native_scene_objects']==9914
 assert r['actual_native_original_wood_absolute_key_payloads_byte_equal_count']==31427
 stock['leaf-wood']=d
else:
 stock=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
 for phase,d in stock.items():
  q=p.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
  assert sha(q)==d;r=json.loads(q.read_text());assert r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==I
helper=root/'neutral_factory_ui.py'
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
ns={'blocks','dnabytes','sdna','seek_unpack'};sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ns];assert len(sel)==4
exec(compile(ast.Module(body=sel,type_ignores=[]),'pinned-pure-sdna','exec'))
raw,_=seek_unpack(p.read_bytes());bs=blocks(raw);T={t['type']:t for t in sdna(dnabytes(raw,bs))};by={b['addr']:b for b in bs if b['addr']}
def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,raw,b['off']+shift+t['fields'][k]['offset'])[0]
def txt(b,t,k,shift=0):
 f=t['fields'][k];o=b['off']+shift+f['offset'];return raw[o:o+f['bytes']].split(b'\0',1)[0].decode('utf-8')
def ints(b,t,k,shift=0):
 tp=t['fields'][k]['ctype'];return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H','uchar':'<B'}[tp],shift)
def seq(first,t,nextkey='*next'):
 s=set()
 while first:
  assert first not in s;s.add(first);b=by[first];yield b;first=val(b,t,nextkey)
def floats(b,t,k,shift=0):
 r=t['fields'][k];assert r['ctype']=='float'
 return list(struct.unpack_from('<'+'f'*(r['bytes']//4),raw,b['off']+shift+r['offset']))
ID,OB,ME,MA,AD,AC,FC,CD,CL,NT,ND,SO,NL,CA,SC,RD,WO=(T[k]for k in ('ID','Object','Mesh','Material','AnimData','bAction','FCurve','CustomData','CustomDataLayer','bNodeTree','bNode','bNodeSocket','bNodeLink','Camera','Scene','RenderData','World'))
objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==OB['index']and b['code']==b'OB\0\0'};assert len(objs)==actor_count
auth=json.loads(ap.read_text());g=objs[ground];camera=objs[auth['full_profile_camera']];cam=by[val(camera,OB,'*data')]
assert not val(g,OB,'*parent')and not val(g,OB,'*adt') and not val(g,OB,'modifiers') and ints(g,OB,'restrictflag')==0
assert floats(g,OB,'loc[3]')==[0.]*3 and floats(g,OB,'rot[3]')==[0.]*3 and floats(g,OB,'size[3]')==[1.]*3
for o in (g,camera):
 assert floats(o,OB,'dloc[3]')==[0.]*3 and floats(o,OB,'drot[3]')==[0.]*3 and floats(o,OB,'dscale[3]')==[1.]*3 and not val(o,OB,'*parent')
assert floats(camera,OB,'size[3]')==[1.]*3 and ints(camera,OB,'rotmode')==1
assert ints(cam,CA,'type')==1 and ints(cam,CA,'sensor_fit')==0 and val(cam,CA,'shiftx','<f')==val(cam,CA,'shifty','<f')==0.
clip0=val(cam,CA,'clipsta','<f');clip1=val(cam,CA,'clipend','<f')
scenes=[b for b in bs if b['index']==SC['index']and b['code']==b'SC\0\0'];assert len(scenes)==1;sc=scenes[0]
assert val(sc,SC,'*camera')==camera['addr']
rs=SC['fields']['r']['offset'];dims=[ints(sc,RD,'xsch',rs),ints(sc,RD,'ysch',rs)]
assert dims==[540,920]and ints(sc,RD,'size',rs)==100 and val(sc,RD,'xasp','<f',rs)==val(sc,RD,'yasp','<f',rs)==1.
assert (ints(sc,RD,'sfra',rs),ints(sc,RD,'efra',rs),ints(sc,RD,'frs_sec',rs))==(1,840,24)
# The prior hidden ledge and environment floor must remain hidden. Only
# this one existing visible bed is eligible for a local opaque derivative.
hidden={}
for n in ('Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil'):
 assert n in objs;hidden[n]=ints(objs[n],OB,'restrictflag')
assert all(x!=0 for x in hidden.values())
m=by[val(g,OB,'*data')];assert txt(m,ID,'name[66]')[2:]==mesh_name and ints(m,ME,'totcol')==1 and val(m,ME,'*key')!=0
vcount,ecount,fcount,lcount=[ints(m,ME,k)for k in ('totvert','totedge','totpoly','totloop')]
def layer(dom,name,kind,dt,n):
 s=ME['fields'][dom]['offset'];q=by[val(m,CD,'*layers',shift=s)];rows=[]
 for j in range(ints(m,CD,'totlayer',s)):
  o=j*CL['sdna_size']
  if txt(q,CL,'name[68]',o)!=name:continue
  assert ints(q,CL,'type',o)==kind;b=by[val(q,CL,'*data',shift=o)]
  nr=n*np.dtype(dt).itemsize
  assert b['length']==(nr+3)//4*4
  rows.append(np.frombuffer(raw,dtype=dt,count=n,offset=b['off']))
 assert len(rows)==1;return rows[0]
v=layer('vdata','position',48,'<f4',3*vcount).reshape(-1,3)
e=layer('edata','.edge_verts',46,'<i4',2*ecount).reshape(-1,2)
l=layer('ldata','.corner_vert',11,'<i4',lcount)
b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==4*(fcount+1)
off=np.frombuffer(raw,dtype='<i4',count=fcount+1,offset=b['off'])
smooth=~layer('pdata','sharp_face',50,'?',fcount)
# The old ground is already a native animated relative mesh, not a flat
# replacement target. Read both exact keys and the native pressure clock.
KEY,KB=T['Key'],T['KeyBlock'];key=by[val(m,ME,'*key')]
assert ints(key,KEY,'type')==1 and ints(key,KEY,'totkey')==2
kbs=list(seq(val(key,KEY,'block'),KB));assert len(kbs)==2 and val(key,KEY,'*refkey')==kbs[0]['addr']
key_arrays=[];key_records=[]
for j,k in enumerate(kbs):
 n=ints(k,KB,'totelem');b=by[val(k,KB,'*data')];assert n==vcount and b['length']==n*12 and ints(k,KB,'relative')==0
 a=np.frombuffer(raw,dtype='<f4',count=n*3,offset=b['off']).reshape(n,3);key_arrays.append(a)
 key_records.append(dict(name=txt(k,KB,'name[64]'),positions_sha256=K['digest'](a),relative_to_basis=ints(k,KB,'relative'),native_slider_range=[val(k,KB,'slidermin','<f'),val(k,KB,'slidermax','<f')],vertex_count=n))
assert [k['name']for k in key_records]==['Original native planted loam','Gradual soil relief beside expanding true roots']
basis,pressure=key_arrays
assert np.array_equal(basis,v)and np.array_equal(pressure[:,:2],basis[:,:2])and np.array_equal(pressure[-96:],basis[-96:])
delta=pressure[:,2]-basis[:,2];assert np.min(delta)>=0. and .004<np.max(delta)<=.0061
act=by[val(by[val(key,KEY,'*adt')],AD,'*action')];fs=list(seq(val(act,AC,'curves'),FC));assert len(fs)==1
fc=fs[0];b=by[val(fc,FC,'*rna_path')];curve_path=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode()
assert curve_path=='key_blocks["Gradual soil relief beside expanding true roots"].value'and ints(fc,FC,'array_index')==0 and ints(fc,FC,'totvert')==5
dd=by[val(fc,FC,'*bezt')];assert dd['length']==360
kk=np.array([struct.unpack_from('<9f',raw,dd['off']+i*72)for i in range(5)],dtype='f8').reshape(5,3,3)
assert [raw[dd['off']+i*72+48]for i in range(5)]==[2]*5
assert kk[:,1,0].tolist()==[1.,175.,315.,451.,840.]
assert np.allclose(kk[:,1,1],[0.,.22,.64,1.,1.],atol=1.e-7,rtol=0)
relief_weight=K['eval_bezier'](kk,np.arange(1,841));assert np.min(relief_weight)>=-1.e-8 and np.max(relief_weight)<=1.+1.e-8
# At every date the seam remains mathematically identical because the old
# exact native relative key delta is zero at every outer boundary vertex.
seam0=basis[-96:];seam1=pressure[-96:]
assert np.array_equal(seam0,seam1)
soil_key_proof=dict(source_native_relative_shape_key_rows=key_records,source_native_relative_pressure_path=curve_path,source_native_pressure_curve_5_key_handle_coordinate_sha256=K['digest'](kk.astype('<f4')),source_native_pressure_curve_all_840_values_sha256=K['digest'](relief_weight),source_native_pressure_curve_key_center_values=kk[:,1,:2].tolist(),source_native_pressure_weight_selected_dates=[[f,float(relief_weight[f-1])]for f in (1,30,175,315,451,474,630,738,840)],actual_max_native_relative_soil_relief_m=float(np.max(delta)),actual_nonzero_soil_relief_vertex_count=int(np.count_nonzero(delta)),actual_source_boundary_96_vertices_both_keys_exact=True,actual_source_boundary_positions_sha256=K['digest'](seam0),actual_all_840_original_shape_key_boundary_coordinates_unchanged=True)
faces,outer,radii=K['old_topology'](v,e,l,off,smooth);geo0,_,_=K['disk_proof'](v,faces,e)
# Native material data: exact selected substantive values and links.
ptr=by[val(m,ME,'**mat')];ma=by[struct.unpack_from('<Q',raw,ptr['off'])[0]]
assert txt(ma,ID,'name[66]')[2:]==mat_name
bits=val(g,OB,'*matbits')
if bits:assert raw[by[bits]['off']]==0
nt=by[val(ma,MA,'*nodetree')];nodes={};sockets={};rows={};ramp=None
def in_value(sock):
 si=txt(sock,SO,'idname[64]');dp=val(sock,SO,'*default_value')
 dt=next((x for n,x in [('NodeSocketFloat','bNodeSocketValueFloat'),('NodeSocketVector','bNodeSocketValueVector'),('NodeSocketColor','bNodeSocketValueRGBA')]if si.startswith(n)),None)
 if dt and dp:
  st=T[dt];b=by[dp];key='value'if dt.endswith('Float')else('value[4]'if dt.endswith('RGBA')else'value[3]')
  r=floats(b,st,key);return r[0]if key=='value'else r
 return None
for node in seq(val(nt,NT,'nodes'),ND):
 name=txt(node,ND,'name[64]');kind=txt(node,ND,'idname[64]');nodes[node['addr']]=name
 ins={}
 for k in ('inputs','outputs'):
  for sock in seq(val(node,ND,k),SO):
   sid=txt(sock,SO,'identifier[64]');sockets[sock['addr']]=(name,sid)
   if k=='inputs':ins[sid]=in_value(sock)
 row=dict(type=kind,inputs=ins,custom1=ints(node,ND,'custom1'),custom2=ints(node,ND,'custom2'),external_id_bound=bool(val(node,ND,'*id')))
 if kind=='ShaderNodeValToRGB':
  q=by[val(node,ND,'*storage')];cb=T['ColorBand'];cd=T['CBData'];n=ints(q,cb,'tot');a=cb['fields']['data[32]']['offset']
  ramp=[dict(rgba=list(struct.unpack_from('<4f',raw,q['off']+a+j*cd['sdna_size'])),position=val(q,cd,'pos','<f',a+j*cd['sdna_size']))for j in range(n)]
  row['color_band']=ramp;row['color_interpolation_native']=ints(q,cb,'ipotype');row['color_mode_native']=ints(q,cb,'color_mode')
 if kind=='ShaderNodeMapRange':
  q=by[val(node,ND,'*storage')];t=T['NodeMapRange']
  row['map_range_native']=dict(data_type=ints(q,t,'data_type'),interpolation_type=ints(q,t,'interpolation_type'),clamp=ints(q,t,'clamp'))
 rows[name]=row
links=[]
for q in seq(val(nt,NT,'links'),NL):links.append([*sockets[val(q,NL,'*fromsock')],*sockets[val(q,NL,'*tosock')]])
expected=[
 ['Texture Coordinate','Object','Vector Math','Vector'],
 ['Vector Math','Vector','Noise Texture','Vector'],
 ['Noise Texture','Fac','Color Ramp','Fac'],
 ['Color Ramp','Color','Principled BSDF','Base Color'],
 ['Vector Math','Vector','Noise Texture.001','Vector'],
 ['Noise Texture.001','Fac','Bump','Height'],
 ['Bump','Normal','Principled BSDF','Normal'],
 ['Geometry','Position','Vector Math.001','Vector'],
 ['Vector Math.001','Vector','Vector Math.002','Vector'],
 ['Vector Math.002','Value','Map Range','Value'],
 ['Map Range','Result','Mix Shader','Fac'],
 ['Transparent BSDF','BSDF','Mix Shader','Shader'],
 ['Principled BSDF','BSDF','Mix Shader','Shader_001'],
 ['Mix Shader','Shader','Material Output','Surface']]
assert sorted(links)==sorted(expected)
assert rows['Texture Coordinate']['external_id_bound']is False and rows['Vector Math']['custom1']==rows['Vector Math.001']['custom1']==2 and rows['Vector Math.002']['custom1']==9
assert rows['Map Range']['map_range_native']==dict(data_type=10,interpolation_type=2,clamp=1)
mi=rows['Map Range']['inputs'];assert [mi[k]for k in ('From Min','From Max','To Min','To Max')]==[4.,10.,1.,0.]
pr=rows['Principled BSDF']['inputs'];assert pr['Alpha']==1. and pr['Transmission Weight']==0. and rows['Transparent BSDF']['type']=='ShaderNodeBsdfTransparent'
assert abs(rows['Bump']['inputs']['Strength']-.27)<1.e-7 and len(ramp)==2
world=by[val(sc,SC,'*world')];tree=by[val(world,WO,'*nodetree')]
wn=list(seq(val(tree,NT,'nodes'),ND));back=next(n for n in wn if txt(n,ND,'idname[64]')=='ShaderNodeBackground')
sky={txt(sock,SO,'identifier[64]'):in_value(sock)for sock in seq(val(back,ND,'inputs'),SO)}
assert sky['Color'][3]==1. and sky['Strength']>0.
# Actual 55-key camera and ortho-scale actions are native cubic Bezier.
BZ=T['BezTriple'];assert BZ['sdna_size']==72 and BZ['fields']['vec[3][3]']['offset']==0 and BZ['fields']['ipo']['offset']==48
def camera_curves(o,t):
 ad=by[val(o,t,'*adt')];act=by[val(ad,AD,'*action')];C={};sig=[]
 for fc in seq(val(act,AC,'curves'),FC):
  b=by[val(fc,FC,'*rna_path')];path=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode()
  n=ints(fc,FC,'totvert');d=by[val(fc,FC,'*bezt')];assert n==55 and d['length']==n*72
  ary=np.array([struct.unpack_from('<9f',raw,d['off']+j*72)for j in range(n)],dtype='f8').reshape(n,3,3)
  assert all(raw[d['off']+j*72+48]==2 for j in range(n))
  i=ints(fc,FC,'array_index');assert (path,i)not in C;C[path,i]=ary
  sig.append([path,i,h(ary.astype('<f4').tobytes())])
 return C,sorted(sig)
ob,obd=camera_curves(camera,OB);ca,cad=camera_curves(cam,CA)
assert set(ob)=={(k,i)for k in ('location','rotation_euler')for i in range(3)}and set(ca)=={('ortho_scale',0)}
dates=np.arange(1,841,dtype='i4')
loc=np.column_stack([K['eval_bezier'](ob['location',i],dates)for i in range(3)])
rot=np.column_stack([K['eval_bezier'](ob['rotation_euler',i],dates)for i in range(3)])
ortho=K['eval_bezier'](ca['ortho_scale',0],dates)
assert np.max(np.ptp(rot,axis=0))<1.e-7
# Verify actual source keys and shape against prior author life camera rows.
for r in auth['life_camera_rows']:
 f=r['frame'];assert abs(ortho[f-1]-r['ortho_scale_m'])<2.e-6
plane=float(outer[0,2])
projections=[K['projection'](loc[i],rot[i],ortho[i],*dims,clip0,clip1,plane)for i in range(840)]
for i,x in enumerate(projections):x['source_frame']=i+1
failed=[x['source_frame']for x in projections if not x['all_sample_rays_hit_plane_in_clip']]
below=[x['source_frame']for x in projections if x['any_sample_origin_below_plane']]
def compact_projection(x):
 return {k:v for k,v in x.items()if k not in ('samples',)}
out=dict(scope='Actual current native source bed geometry, material node graph and original animated profile-camera stored Bezier curve audit. Candidate exterior ground-ray math is not a native render, actual camera edit or landscape acceptance.',source_species=auth['species'],source_master_sha256=M,source_author_sha256=A,source_identity_sha256=I,source_stock_receipts=stock,source_kernel_sha256=KPIN,actual_source_actor_count=actor_count,actual_source_ground_actor=ground,actual_source_ground_mesh=mesh_name,actual_source_ground_material=mat_name,actual_source_ground_geometry=geo0,actual_source_native_relative_soil_shape_proof=soil_key_proof,actual_source_ground_vertex_sha256=K['digest'](v),actual_source_ground_edge_vertices_sha256=K['digest'](e),actual_source_ground_corner_vertices_sha256=K['digest'](l),actual_source_ground_face_offsets_sha256=K['digest'](off),actual_source_ground_smooth_face_sha256=K['digest'](smooth),actual_source_hidden_prior_floor_restrict_flags=hidden,actual_source_ground_original_radius_m=float(radii[-1].mean()),actual_source_ground_outer_plane_z_m=plane,actual_original_ground_material_nodes=rows,actual_original_ground_material_links=links,actual_original_ground_material_graph_sha256=h(canon([rows,links])),actual_source_world_sky_inputs=sky,actual_source_profile_camera_name=auth['full_profile_camera'],actual_source_camera_object_curve_sha256=h(canon(obd)),actual_source_camera_data_curve_sha256=h(canon(cad)),actual_source_camera_native_55_key_curves=True,actual_source_camera_frame_dimensions=dims,actual_source_camera_clip_m=[clip0,clip1],actual_source_all_840_integer_camera_profiles_sampled=True,actual_source_all_camera_ray_evaluations_sha256=h(canon(projections)),actual_source_camera_plane_hit_failed_frame_count=len(failed),actual_source_failed_source_frames=failed,actual_source_camera_origin_below_plane_frame_count=len(below),actual_source_below_plane_frames=below,actual_minimum_camera_ray_origin_z_m=min(x['minimum_origin_z_m']for x in projections),actual_max_all_source_profile_ground_plane_hit_radius_m=max(x['maximum_forward_plane_hit_radius_m']for x in projections),actual_selected_native_camera_pose_rows=[compact_projection(projections[i-1])for i in (1,30,175,350,451,474,534,594,630,702,738,774,840)])
if slug=='jac':
 fix=p.parent/'actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json'
 fix_sha='f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981'
 assert sha(fix)==fix_sha;f= json.loads(fix.read_text());assert f['native_source_sha256']==M and not f['common_wider_camera_review_required']
 actual=f['original_fixed_camera'];mx=np.asarray(actual['matrix_world']);pure0=np.asarray(projections[450]['matrix_world'])
 err=float(np.max(np.abs(mx-pure0)));assert err<3.e-6,(err,mx.tolist(),pure0.tolist())
 aperture_error=abs(ortho[450]-actual['ortho_scale_m']);assert aperture_error<3.e-6
 fc=f['fixed_camera'];q=K['matrix_projection'](fc['matrix_world'],fc['ortho_scale_m'],*fc['portrait_dimensions'],fc['clip_start_m'],fc['clip_end_m'],plane)
 q['source_frame']=474
 out.update(actual_source_v33_matched_fixed_camera_plan_sha256=fix_sha,actual_pure_native_camera_f451_matrix_error_mixed_units=err,actual_pure_native_camera_f451_ortho_error_m=aperture_error,actual_fixed_474_camera_ray_witness=q)
 if failed or not q['all_sample_rays_hit_plane_in_clip']:
  out['candidate_geometry_held']='At least one actual source camera ray misses the exterior plane. No opaque extension candidate auto-produced.'
 else:
  V,F,SM,proof=K['plan'](v,e,l,off,smooth,pressure,projections+[q])
  out['actual_opaque_bed_candidate_geometry_proof']=proof
  out['actual_opaque_material_candidate_proposal']=K['material_plan']([x['rgba']for x in ramp],sky['Color'])
else:
 out['persian_native_assessment']='Same explicit native radial Transparent BSDF halo. This assessment is independent of Jacaranda. No Persian geometry or material candidate created. Camera below-plane dates, if present, require separate user-scope camera/environment review, not forced opaque ground repair.'
print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n',end='')
