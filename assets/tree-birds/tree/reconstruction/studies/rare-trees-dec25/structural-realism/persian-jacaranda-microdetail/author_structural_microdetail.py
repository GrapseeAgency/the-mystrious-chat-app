"""Optional separate native microdetail derivative after verified structural V4/V3.
No prior master overwrite, no camera or woody ring geometry changes.
"""
from pathlib import Path
import bpy,sys,hashlib,json,math
import numpy as np
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(coll,attr,w):
 a=np.empty(len(coll)*w,dtype='f4');coll.foreach_get(attr,a);return a.reshape(-1,w)
def smooth(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def unit(v,fallback=(0.,0.,1.)):
 n=float(np.linalg.norm(v));return v/n if n>1.e-9 else np.asarray(fallback,dtype='f8')
PINS={'persian-silk-tree':('846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3','V4 Living junctions and rooted seasonal continuity',576),
 'cerrado-jacaranda-study':('99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7','V3 Provisional rooted cambial crown and gradual dry tropical phenology',802)}
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
slug,outname,master_sha,author_sha=args;assert slug in PINS and all(len(v)==64 for v in (master_sha,author_sha))
OUT=Path(outname);D=bpy.data;S=bpy.context.scene;P=Path(D.filepath);AP=P.with_suffix('.author.json')
assert sha(P)==master_sha and sha(AP)==author_sha and OUT.parent.is_dir()and not OUT.exists()and not OUT.with_suffix('.author.json').exists()and OUT.resolve()!=P.resolve()
A=read(AP);prev,revision,count=PINS[slug];silk=slug=='persian-silk-tree'
rev0=A['structural_living_junction_revision'];assert rev0['exact_prior_native_master_sha256']==prev and rev0['revision']==revision and rev0['original_actor_identities_unchanged']is True
assert len(A['stable_axis_history'])==count and A['sha256']==master_sha and not D.libraries
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==A['full_profile_camera']
if not silk:assert 'Provisional' in A['status']
entry=S.frame_current
def actual(n):o=D.objects.get(n);assert o is not None;return o
def action_sig(camera):
 rows=[]
 for data in (camera,camera.data):
  ac=data.animation_data.action if data.animation_data else None
  if ac:
   for fc in sorted(ac.fcurves,key=lambda q:(q.data_path,q.array_index)):
    rows.append([fc.data_path,fc.array_index,hashlib.sha256(cols(fc.keyframe_points,'co',2).tobytes()).hexdigest()])
 return [camera.name,rows]
cams_before=[action_sig(o)for o in sorted(S.objects,key=lambda o:o.name)if o.type=='CAMERA']
all_before=set(o.name for o in S.objects)
wood=A['stable_axis_history'];depth={}
BARK='Native cambial material coordinate'
def ring_array(o,block,n,k):return cols(block.data,'co',3).reshape(n,k,3).astype('f8')
def wood_geom_sig(o):
 h=hashlib.sha256()
 for b in o.data.shape_keys.key_blocks:h.update(cols(b.data,'co',3).tobytes())
 h.update(cols(o.data.vertices,'co',3).tobytes())
 return h.hexdigest()
wood_hash={};age_curves=0
for w in wood:
 i=w['id'];o=actual(w['native_object']);assert o.data.shape_keys and not o.data.shape_keys.use_relative and not o.modifiers
 depth[i]=0 if w['parent']is None else depth[w['parent']]+1
 n=13 if depth[i]<=2 else 9;k=11 if depth[i]<=1 else 7
 assert len(o.data.vertices)==n*k and BARK not in o.data.attributes
 kb=o.data.shape_keys.key_blocks;assert 'Native continuity | 451' in kb
 mature=ring_array(o,kb['Native continuity | 451'],n,k);center=mature.mean(axis=1)
 radius=np.sqrt(np.mean(np.sum((mature-center[:,None,:])**2,axis=2),axis=1))
 length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
 # Stable material coordinates follow actual curved rings, never swim in world
 # space as the living wood elongates; continuous angular coordinates avoid a UV seam.
 theta=np.arange(k,dtype='f8')*(2*np.pi/k);v=np.empty((n,k,3),dtype='f4')
 v[:,:,0]=radius[:,None]*np.cos(theta)[None,:];v[:,:,1]=radius[:,None]*np.sin(theta)[None,:];v[:,:,2]=length[:,None]
 wood_hash[o.name]=wood_geom_sig(o)
 attr=o.data.attributes.new(BARK,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',v.reshape(-1))
 back=cols(attr.data,'vector',3);assert np.array_equal(back,v.reshape(-1,3))
 dates=[];values=[]
 for j,b in enumerate(kb):
  f=1 if j==0 else int(b.name.rsplit(' ',1)[-1])
  a=ring_array(o,b,n,k);c=a.mean(axis=1)
  r=float(np.sqrt(np.mean(np.sum((a[0]-c[0])**2,axis=1))))
  # Delicate young green bark remains almost smooth. Adult cambium gains the
  # detailed pattern only as its *actual shape-key width* grows.
  maturity=.065+.935*float(smooth((r-.006)/.105))
  dates.append(f);values.append(maturity)
 act=o.animation_data.action;assert act and act.fcurves.find('color',index=3)is None
 fc=act.fcurves.new('color',index=3);fc.keyframe_points.add(len(dates));fc.keyframe_points.foreach_set('co',np.column_stack((dates,values)).astype('f4').reshape(-1))
 for kk in fc.keyframe_points:kk.interpolation='LINEAR'
 fc.update();age_curves+=1
 assert wood_geom_sig(o)==wood_hash[o.name], 'Do not edit actual cambial ring positions while shading'
# Work only on the existing native wood materials. Preserve their original
# base colour provenance; add fine physical-coordinate directional shading.
def add(n,t,label):
 q=n.new(t);q.label=label;return q
def noise(N,L,v,scale,label,detail=3.,rough=.63):
 mult=add(N,'ShaderNodeVectorMath',label+' scale');mult.operation='MULTIPLY';mult.inputs[1].default_value=scale;L.new(v,mult.inputs[0])
 q=add(N,'ShaderNodeTexNoise',label);q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough
 L.new(mult.outputs[0],q.inputs['Vector']);return q.outputs['Fac']
def ramp(N,L,fac,label,left,right,lo,hi):
 q=add(N,'ShaderNodeValToRGB',label);r=q.color_ramp;r.elements[0].position=left;r.elements[0].color=(*lo,1.);r.elements[1].position=right;r.elements[1].color=(*hi,1.)
 L.new(fac,q.inputs[0]);return q.outputs[0]
def mul(N,L,a,b,label):
 q=add(N,'ShaderNodeMath',label);q.operation='MULTIPLY';L.new(a,q.inputs[0]);q.inputs[1].default_value=b;return q.outputs[0]
mat_names=['Mature lenticelled gray-brown bark'if silk else 'Thin pale gray-cinnamon bark and shallow scaling','Native green-gray current twig']
for j,mname in enumerate(mat_names):
 m=D.materials[mname];assert m.use_nodes;N=m.node_tree.nodes;L=m.node_tree.links;p=N.get('Principled BSDF');assert p and p.inputs['Base Color'].is_linked
 base_link=p.inputs['Base Color'].links[0];base=base_link.from_socket;L.remove(base_link)
 norm=None
 if p.inputs['Normal'].is_linked:
  link=p.inputs['Normal'].links[0];norm=link.from_socket;coarse=link.from_node
  assert coarse.type=='BUMP';coarse.inputs['Strength'].default_value=.17;coarse.inputs['Distance'].default_value=.0055
  L.remove(link)
 attrib=add(N,'ShaderNodeAttribute','Stable actual curved material station');attrib.attribute_name=BARK;attrib.attribute_type='GEOMETRY'
 age=add(N,'ShaderNodeObjectInfo','Actual native radius-linked bark maturity').outputs['Alpha'];v=attrib.outputs['Vector']
 # Fine elongated shallow fissures, not chunky stone cells. Albizia has
 # relatively smooth grey-brown mature bark with fine lenticels; provisional
 # Jacaranda has pale grey/cinnamon shallow scaling with a little stronger grain.
 grain=noise(N,L,v,(72.,72.,5.5)if silk else(58.,58.,8.5),'Longitudinal bark groove field',3.,.67)
 gray=ramp(N,L,grain,'Muted directional bark grain',.28,.70,(.72,.70,.67),(.99,.98,.965))
 mix=add(N,'ShaderNodeMixRGB','Subtle wood grain over original bark pigment');mix.blend_type='MULTIPLY'
 L.new(mul(N,L,age,.30 if j==0 else .13,'Age-limited grain strength'),mix.inputs[0]);L.new(base,mix.inputs[1]);L.new(gray,mix.inputs[2])
 spots=noise(N,L,v,(170.,170.,390.)if silk else(135.,135.,275.),'Fine transverse lenticel field',2.,.60)
 sp=add(N,'ShaderNodeMapRange','Sparse individual lenticels');sp.clamp=True;sp.inputs['From Min'].default_value=.67;sp.inputs['From Max'].default_value=.82
 L.new(spots,sp.inputs['Value'])
 spm=add(N,'ShaderNodeMath','Lenticels mature with bark');spm.operation='MULTIPLY';L.new(age,spm.inputs[0]);L.new(sp.outputs['Result'],spm.inputs[1])
 cm=add(N,'ShaderNodeMixRGB','Tiny bark lenticel pigment');cm.blend_type='MIX';L.new(mul(N,L,spm.outputs[0],.25 if j==0 else .09,'Bounded lenticel pigment'),cm.inputs[0]);L.new(mix.outputs[0],cm.inputs[1])
 cm.inputs[2].default_value=(.065,.045,.028,1.)if silk else(.105,.071,.047,1.);L.new(cm.outputs[0],p.inputs['Base Color'])
 bump=add(N,'ShaderNodeBump','Shallow longitudinal bark relief');bump.inputs['Distance'].default_value=(.0017 if silk else .0023)*(1 if j==0 else .42)
 L.new(mul(N,L,age,.28 if j==0 else .13,'Age-limited groove depth'),bump.inputs['Strength']);L.new(grain,bump.inputs['Height'])
 if norm is not None:L.new(norm,bump.inputs['Normal'])
 micro=add(N,'ShaderNodeBump','Unobtrusive millimetric bark pores');micro.inputs['Distance'].default_value=.00035
 L.new(mul(N,L,age,.15 if j==0 else .07,'Age-limited pore depth'),micro.inputs['Strength']);L.new(spots,micro.inputs['Height']);L.new(bump.outputs['Normal'],micro.inputs['Normal']);L.new(micro.outputs['Normal'],p.inputs['Normal'])
 if not p.inputs['Roughness'].is_linked:p.inputs['Roughness'].default_value=.77 if j==0 else .64
# Real existing blade geometry: refine the actual angular five-point blades into
# smooth curved ribbons with a modest raised centre line; exact original base,
# midpoint, tip and age curve. Keep original old grass actor, hidden in derivative.
old=actual('Native uneven grass and shallow pebbles');m=old.data
assert m.shape_keys and len(m.shape_keys.key_blocks)==2 and m.shape_keys.use_relative
kb=m.shape_keys.key_blocks;original0=cols(kb[0].data,'co',3).astype('f8');original1=cols(kb[1].data,'co',3).astype('f8')
v0=[];v1=[];faces=[];mat=[];smooth_flags=[];blade_count=0;max_end=0.;pebble_map={}
def blade(p):
 # 5 actual coordinates from existing native blade: two root edges,
 # two mid-flanks, terminal point. Quadratic path passes exact old midpoint.
 base=(p[0]+p[1])*.5;mid=(p[2]+p[4])*.5;tip=p[3];control=2*mid-.5*(base+tip)
 sd0=unit(p[0]-p[1]);sdm=unit(p[4]-p[2],sd0);w0=np.linalg.norm(p[0]-p[1])*.5;wm=np.linalg.norm(p[4]-p[2])*.5
 out=[]
 for t in (0.,.17,.34,.5,.67,.84):
  c=(1-t)**2*base+2*t*(1-t)*control+t*t*tip
  tangent=unit(2*(1-t)*(control-base)+2*t*(tip-control));d=unit((1-t)*sd0+t*sdm,sd0)
  if t==.5:d=sdm
  width= np.interp(t,[0.,.5,1.],[w0,wm,0.])
  rib=unit(np.cross(d,tangent),np.array([0.,0.,1.]))
  out.extend([c+width*d,c+rib*width*.075*math.sin(math.pi*t),c-width*d])
 out.append(tip.copy())
 arr=np.asarray(out,dtype='f8')
 err=max(np.linalg.norm(arr[0]-p[0]),np.linalg.norm(arr[2]-p[1]),np.linalg.norm(arr[9]-p[4]),np.linalg.norm(arr[11]-p[2]),np.linalg.norm(arr[-1]-p[3]))
 return arr,err
for poly in m.polygons:
 ids=list(poly.vertices)
 if poly.material_index==0:
  assert len(ids)==5;q0,e0=blade(original0[ids]);q1,e1=blade(original1[ids]);max_end=max(max_end,e0,e1)
  assert max(e0,e1)<1.e-6
  start=len(v0);v0.extend(q0.tolist());v1.extend(q1.tolist())
  for i in range(5):
   a=start+i*3;b=start+(i+1)*3
   faces.extend([(a,a+1,b+1,b),(a+1,a+2,b+2,b+1)]);mat.extend([0,0]);smooth_flags.extend([True,True])
  a=start+15;t=start+18;faces.extend([(a,a+1,t),(a+1,a+2,t)]);mat.extend([0,0]);smooth_flags.extend([True,True]);blade_count+=1
 else:
  assert poly.material_index==1;row=[]
  for q in ids:
   if q not in pebble_map:
    pebble_map[q]=len(v0);v0.append(original0[q].tolist());v1.append(original1[q].tolist())
   row.append(pebble_map[q])
  faces.append(tuple(row));mat.append(1);smooth_flags.append(poly.use_smooth)
assert blade_count>100 and max_end<1.e-6 and len(v0)==len(v1)
for q,j in pebble_map.items():assert np.array_equal(v0[j],original0[q])and np.array_equal(v1[j],original1[q])
mesh=D.meshes.new('Native refined curved blade ribbons with exact existing pebbles');mesh.from_pydata(v0,[],faces);mesh.update()
for ma in m.materials:mesh.materials.append(ma)
mesh.polygons.foreach_set('material_index',np.asarray(mat,dtype='i4'));mesh.polygons.foreach_set('use_smooth',np.asarray(smooth_flags,dtype=np.bool_))
new=D.objects.new('Native curved understory beside actual root collar',mesh)
for c in old.users_collection:c.objects.link(new)
new.matrix_world=old.matrix_world.copy()
new.shape_key_add(name=kb[0].name);young=new.shape_key_add(name=kb[1].name)
young.data.foreach_set('co',np.asarray(v1,dtype='f4').reshape(-1))
assert m.shape_keys.animation_data and m.shape_keys.animation_data.action
mesh.shape_keys.animation_data_create();mesh.shape_keys.animation_data.action=m.shape_keys.animation_data.action.copy()
old.hide_render=True;old.hide_viewport=True
S.frame_set(entry);bpy.context.view_layer.update()
assert all(wood_geom_sig(actual(n))==v for n,v in wood_hash.items())and set(o.name for o in S.objects)==all_before|{new.name}
assert [action_sig(o)for o in sorted(S.objects,key=lambda o:o.name)if o.type=='CAMERA']==cams_before
assert old.hide_render and old.hide_viewport and not new.hide_render
assert sha(P)==master_sha
revd=dict(exact_structural_parent_master_sha256=master_sha,exact_structural_parent_author_sha256=author_sha,scope='Native additive material and ground-blade presentation refinement. All exact corrected structural wood key coordinates, camera actions, living organs, parent/child material stations and biological clock remain unchanged. Directional stable native material coordinates and native radius-driven bark maturation; rendered close realism and full acceptance still require independently assigned native macro and lifecycle review.',wood_meshes_with_actual_cambial_coordinate=len(wood),wood_geometry_and_cameras_unchanged=True,age_curve_count=age_curves,refined_actual_existing_grass_blades=blade_count,exact_original_pebble_vertex_count=len(pebble_map),maximum_existing_blade_endpoint_or_midpoint_error_m=max_end,old_angular_grass_actor_retained_hidden=old.name,new_curved_grass_actor=new.name,
 material_reference='Albizia smooth grey-brown mature bark with subtle longitudinal grain/fine lenticels, and species-provisional Jacaranda pale cinnamon-grey shallow fissure/scaling; not measured bark samples or certified photo identification.',reference_links=['https://docs.blender.org/manual/en/4.3/render/shader_nodes/input/object_info.html','https://docs.blender.org/api/4.3/bpy.types/ShaderNodeAttribute.html','https://ask.ifas.ufl.edu/publication/ST068','https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A109795-1'])
A['structural_bark_ground_microdetail_revision']=revd;A['status']+=' Additive native bark and existing curved understory detail';A['master']=OUT.name
D.texts.new('Native cambial microdetail and living grass provenance').write(json.dumps(revd,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT ADDITIVE NATIVE MICRODETAIL SOURCE',A['sha256'],A['nbytes'],json.dumps(revd),flush=True)
