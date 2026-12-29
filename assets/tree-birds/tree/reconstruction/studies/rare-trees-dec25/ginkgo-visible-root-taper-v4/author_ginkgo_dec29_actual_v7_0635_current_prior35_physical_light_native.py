"""Root-coordinated honest later .460 diagnostic native author/reopen only.
All 747 original available material fan actors and 23 linked editable donor
keys; all actual wood+13 real tip patches and original full rooted yard.
Global later physical contacts and artistic acceptance are expressly held.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(D),str(S)]
from botanical_presets import SPEC
from ginkgo_dec28_actual_primary_grain_projector_native_nodes import make_grain_projection
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def srgb(x):
 a=np.asarray(x,float)/255.;return tuple(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4))+(1.,)
def coll(s,n):q=bpy.data.collections.new(n);s.collection.children.link(q);return q
def packed(n,V,off,F,roles,mats):
 m=bpy.data.meshes.new(n);m.vertices.add(len(V));m.loops.add(len(F));m.polygons.add(len(roles));m.vertices.foreach_set('co',np.ascontiguousarray(V,np.float32).reshape(-1));m.loops.foreach_set('vertex_index',F);m.polygons.foreach_set('loop_start',off[:-1]);m.polygons.foreach_set('loop_total',np.diff(off).astype(np.int32))
 for x in mats:m.materials.append(x)
 m.polygons.foreach_set('material_index',roles);m.polygons.foreach_set('use_smooth',np.ones(len(roles),bool));m.update(calc_edges=True);return m
def obj(c,n,m):o=bpy.data.objects.new(n,m);c.objects.link(o);return o
def meshrows(m):
 v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);r=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',r);k=np.empty(len(r),np.int32);m.polygons.foreach_get('loop_total',k);off=np.r_[0,np.cumsum(k,dtype=np.int32)];f=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',f);return v.reshape(-1,3),off,f,r
def attr(m,n,x,t=None):
 kind=t or ('FLOAT_VECTOR'if x.ndim==2 else 'FLOAT');q=m.attributes.new(n,kind,'POINT');q.data.foreach_set('vector'if x.ndim==2 else 'value',x.reshape(-1))
def field(m,n,x):
 q=np.empty(x.shape,x.dtype);m.attributes[n].data.foreach_get('vector'if x.ndim==2 else 'value',q.reshape(-1));return q
def basic(n,c,rough=.65):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=tuple(c)+(1.,);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;return m
def bark(role):
 # Actual original species three-color tissue palette, not invented
 # generic pale clay. Material geometry axial projector, fine elongated
 # cortex grain and source birth variation. Microscopic relief shader
 # design from prior source metrics; no physical bark claim.
 c=SPEC['ginkgo']['woods'][role];m=basic('Actual layered Ginkgo tissue '+str(role),srgb(c[1])[:3],.77 if role<2 else .64);n=m.node_tree.nodes;L=m.node_tree.links;bs=n.get('Principled BSDF');tex=n.new('ShaderNodeTexCoord');along,cross=make_grain_projection(n,L,tex.outputs['Object'])
 a=n.new('ShaderNodeVectorMath');a.operation='SCALE';a.inputs['Scale'].default_value=[165.,190.,250.,220.][role];L.new(cross,a.inputs[0]);b=n.new('ShaderNodeVectorMath');b.operation='SCALE';b.inputs['Scale'].default_value=[35.,48.,68.,56.][role];L.new(along,b.inputs[0]);j=n.new('ShaderNodeVectorMath');j.operation='ADD';L.new(a.outputs['Vector'],j.inputs[0]);L.new(b.outputs['Vector'],j.inputs[1]);h=n.new('ShaderNodeTexNoise');h.inputs['Scale'].default_value=1.;h.inputs['Detail'].default_value=2.;L.new(j.outputs['Vector'],h.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.14;ramp.color_ramp.elements[0].color=srgb(c[0]);ramp.color_ramp.elements[1].position=.87;ramp.color_ramp.elements[1].color=srgb(c[2]);ramp.color_ramp.elements.new(.51).color=srgb(c[1]);L.new(h.outputs['Fac'],ramp.inputs[0])
 age=n.new('ShaderNodeAttribute');age.attribute_name='source_axis_birth';d=n.new('ShaderNodeMath');d.operation='SUBTRACT';d.inputs[0].default_value=.635;L.new(age.outputs['Fac'],d.inputs[1]);map0=n.new('ShaderNodeMapRange');map0.clamp=True;map0.inputs['From Max'].default_value=.635;map0.inputs['To Min'].default_value=.02;map0.inputs['To Max'].default_value=.22;L.new(d.outputs[0],map0.inputs['Value']);mix=n.new('ShaderNodeMixRGB');L.new(map0.outputs['Result'],mix.inputs[0]);L.new(ramp.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=srgb(c[0])
 root=n.new('ShaderNodeAttribute');root.attribute_name='physical_root_site';grade=n.new('ShaderNodeAttribute');grade.attribute_name='native_grade_distance_m';r=n.new('ShaderNodeMapRange');r.clamp=True;r.inputs['From Min'].default_value=0.;r.inputs['From Max'].default_value=.026;r.inputs['To Min'].default_value=.55;r.inputs['To Max'].default_value=0.;L.new(grade.outputs['Fac'],r.inputs['Value']);mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';L.new(root.outputs['Fac'],mul.inputs[0]);L.new(r.outputs['Result'],mul.inputs[1]);mix2=n.new('ShaderNodeMixRGB');L.new(mul.outputs[0],mix2.inputs[0]);L.new(mix.outputs[0],mix2.inputs[1]);mix2.inputs[2].default_value=srgb((87,73,60));L.new(mix2.outputs[0],bs.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.36;bump.inputs['Distance'].default_value=[.00012,.00008,.000045,.000055][role];L.new(h.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal']);return m
def leafmat(n,c,rough,trans):
 m=basic(n,c,rough)
 if trans:
  nt=m.node_tree;ns=nt.nodes;L=nt.links;bs=ns.get('Principled BSDF');output=ns.get('Material Output');tr=ns.new('ShaderNodeBsdfTranslucent');tr.inputs['Color'].default_value=tuple(c)+(1.,);mix=ns.new('ShaderNodeMixShader');mix.inputs[0].default_value=trans;L.new(bs.outputs['BSDF'],mix.inputs[1]);L.new(tr.outputs['BSDF'],mix.inputs[2]);L.new(mix.outputs['Shader'],output.inputs['Surface'])
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--workspace',type=Path,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);W=a.workspace;need(not a.receipt.exists(),'fresh actual source stock')
 src=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Native-Source.json','ee82521454c7130ba05d4c3d8e5162bafdfe0631776d1244a408e05037489050');bank=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Anatomical-Crown-Source.json','bf4a314318f56f53a5f2c2350c79ae965b4d6d60969f1174e4346b65adbfa95b');lineage=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Prior35-Current-Radial-Lineage-Source.json','e9ca1fdff7c697d055aa88033d34ba056b7a113e94ae34737539726c3bcf8bba');lightfield=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Current-Radial-Lineage-Crown-Light-Material-Source.json','bd99783731e3476c584f3185b342cf6aa3b08910552c404d36756db337c21af9');qualified=set(lineage['actual_current_contact_qualified_ids']);need(len(qualified)==31 and lineage['actual_current_remaining_scoped_held_ids']==[16,18,24,29] and len(lineage['actual_current_remaining_peer_holds'])==5,'actual current scoped31 and remaining four known hold');yard=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Full-Rooted-Yard-Source.json','35b0bc7d47dc69aff54c8e300e21a77367ad13b3f105d0b1b2f01204610cb4b8')
 def read(root,man,n,t):q=root/n;need(sha(q)==man['members'][n]['sha256'] and q.stat().st_size==man['members'][n]['bytes'],'actual exact native source member '+n);return np.fromfile(q,t)
 w=W/'ginkgo-dec29-actual-v7-0635-living-native-source';y=W/'ginkgo-dec29-actual-v7-0635-full-rooted-yard';dd=W/'ginkgo-dec29-actual-v7-0516-living-native-donor-bank'
 V=read(w,src,'WoodVertices.f32le','<f4').reshape(-1,3);off=read(w,src,'WoodOffsets.i32le','<i4');f=read(w,src,'WoodFaceIndices.i32le','<i4');role=read(w,src,'WoodMaterialRoles.i32le','<i4');need(len(V)==532625 and len(role)==575951,'actual current source wood shape')
 fields={}
 for k in ('source_axial_direction','source_axis_birth','physical_root_site','source_axis_order','source_grain_projector_diag','source_grain_projector_offdiag'):
  q=read(w,src,k+'.f32le','<f4');fields[k]=q.reshape(-1,3)if len(q)==3*len(V)else q
 TV=read(y,yard,'FullOriginalTerrainVertices.f32le','<f4').reshape(-1,3);RF=read(y,yard,'FullOriginalTerrainFaces.i32le','<i4').reshape(-1,4);# Explicit true source diagonal0
 TF=np.stack((RF[:,[0,1,2]],RF[:,[0,2,3]]),axis=1).reshape(-1,3);TO=np.arange(0,len(TF)*3+1,3,dtype=np.int32);TR=np.zeros(len(TF),np.int32)
 GV=read(y,yard,'FullOriginalYardGrassVertices.f32le','<f4').reshape(-1,3);GR0=read(y,yard,'FullOriginalYardGrassMaterial.i32le','<i4');GID=read(y,yard,'FullOriginalYardGrassIds.i32le','<i4').reshape(-1,2);N=len(GID);need(N==11351 and len(GV)==5*N,'actual all original retained yard blades');I=np.arange(N,dtype=np.int32)*5;GF=np.column_stack((I,I+1,I+2,I+3,I+2,I+4,I+3)).reshape(-1);GO=np.r_[0,np.cumsum(np.tile([4,3],N),dtype=np.int32)];GR=np.repeat(GR0,2)
 donors={}
 for q in bank['actual_current_donor_rows']:
  k=q['source_donor_key'];need(q['source_payload_root']in ('ginkgo-dec29-actual-v7-0460-curved-material-donor-bank','ginkgo-dec29-actual-v7-0516-current-physical-native-donor','ginkgo-dec29-actual-v7-0576-current-physical-donors'),'actual eight existing plus one new physical source donor payload');root=W/q['source_payload_root']/k;dv=read(root,q,'Vertices.f64le','<f8').reshape(-1,3);dof=read(root,q,'Offsets.i32le','<i4');df=read(root,q,'Faces.i32le','<i4');dr=read(root,q,'Roles.i32le','<i4');donors[k]=(q,dv,dof,df,dr)
 actors=[dict(q)for q in bank['actual_current_actor_rows']];need(len(actors)==8041 and len(donors)==11,'actual all 8041 linked original actor donor source');Amap={q['source_id']:q for q in actors}
 for row in lineage['actual_current_accepted_radial_material_source_rows']:
  z=row['actual_source_correction'];q=Amap[z['source_id']];need(q['actual_source_original_birth']==z['actual_original_birth'] and q['actual_source_original_phase']==z['actual_original_phase'] and q['actual_source_weight']==z['actual_unchanged_weight'],'actual original correction clocks')
  q['actual_source_host']=z['actual_new_host'];q['actual_source_rest_matrix']=z['actual_new_rest'];q['actual_source_world_sha256']=z['actual_new_source_world_sha256']
 lightroot=W/'ginkgo-dec29-actual-v7-0635-current-radial-lineage-crown-light-material';lids=read(lightroot,lightfield,'SourceActorId.i32le','<i4');bands=read(lightroot,lightfield,'SourceExposureBand.i32le','<i4');need(np.array_equal(lids,np.asarray([q['source_id']for q in actors],np.int32))and len(bands)==8041,'actual original corrected source light actor roster')
 bandmap={int(i):int(b)for i,b in zip(lids,bands)};pal={(q['source_donor_key'],q['source_exposure_band']):q for q in lightfield['actual_source_exposure_material_rows']};need(len(pal)==55,'actual all eleven source donors and five exposure materials')
 hashes=lightfield['actual_current_source_clock_geometry_members'];need(hashes['host']==dig([q['actual_source_host']for q in actors],'<i4')and hashes['rest']==dig([q['actual_source_rest_matrix']for q in actors],'<f8')and hashes['birth']==dig([q['actual_source_original_birth']for q in actors],'<f8')and hashes['phase']==dig([q['actual_source_original_phase']for q in actors],'<f8')and hashes['weight']==dig([q['actual_source_weight']for q in actors],'<f8'),'actual light field source geometry and clock closure')
 z0=lineage['actual_complete_current_camera'];camera={'actual_camera_location_m':z0['location_m'],'actual_camera_target_m':z0['target_m'],'actual_camera_lens_mm':z0['lens_mm'],'actual_camera_sensor_height_mm':z0['sensor_height_mm']}
 def matname(k,b,i):return k[:16]+' exposure '+str(b)+' tissue '+str(i)
 if a.mode=='reopen':
  need(sha(a.master)==a.master_sha,'actual prior master');bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
 else:
  need(not a.master.exists()and a.master_sha is None,'fresh master only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Ginkgo actual V7 .635 living material source diagnostic';s['source_static_age']=.635;s['source_static_season']=.5;s['source_scope']='actual all8041 original source actors; scoped31 current contacts clear, four prior known holds and remaining8010 full contacts and artistry held'
  tree=coll(s,'Actual later Ginkgo source tree');ground=coll(s,'Actual rooted full yard');wood=obj(tree,'Actual later Ginkgo wood',packed('Actual later Ginkgo wood',V,off,f,role,[bark(i)for i in range(4)]))
  for k,x in fields.items():attr(wood.data,k,x)
  soil=basic('Actual source loam',srgb(SPEC['ginkgo']['ground'])[:3],.92);nt=soil.node_tree;n=nt.nodes;L=nt.links;bs=n.get('Principled BSDF');tx=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9.;noise.inputs['Detail'].default_value=3.;L.new(tx.outputs['Object'],noise.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=srgb((76,74,44));r.color_ramp.elements[1].color=srgb(SPEC['ginkgo']['ground']);L.new(noise.outputs['Fac'],r.inputs[0]);L.new(r.outputs['Color'],bs.inputs['Base Color'])
  terr=obj(ground,'Actual full terrain',packed('Actual full terrain',TV,TO,TF.reshape(-1),TR,[soil]));bpy.context.view_layer.update();bvh=BVHTree.FromObject(terr,bpy.context.evaluated_depsgraph_get());dist=np.full(len(V),64.,np.float32)
  for i in np.flatnonzero(fields['physical_root_site']>0):
   xx,yy,zz=V[i];hit=bvh.ray_cast(Vector((float(xx),float(yy),2.)),Vector((0,0,-1)),4.);need(hit[0]is not None,'actual rooted terrain grade');dist[i]=zz-hit[0].z
  attr(wood.data,'native_grade_distance_m',dist)
  colors=[(100,121,65),(122,136,74),(139,144,90),(152,145,93),(98,120,62)]
  meadow=obj(ground,'Actual full original yard',packed('Actual full original yard',GV,GO,GF,GR,[basic('Original meadow role '+str(i),srgb(co)[:3],.79)for i,co in enumerate(colors)]));attr(meadow.data,'original_yard_tuft_id',np.repeat(GID[:,0],5).astype(np.int32),'INT');attr(meadow.data,'original_blade_ordinal',np.repeat(GID[:,1],5).astype(np.int32),'INT')
  meshbank={};matsbank={}
  for k,(q,dv,dof,df,dr) in donors.items():
   for b in range(5):
    rec=pal[k,b];matsbank[k,b]=[leafmat(matname(k,b,i),c,rec['source_original_role_roughness'][i],rec['source_original_lamina_translucency_fraction']if i in (0,3)else 0.)for i,c in enumerate(rec['source_exposure_role_colors_linear'])]
   meshbank[k]=packed('Actual physical Ginkgo fan '+k,dv,dof,df,dr,matsbank[k,2])
  for q in actors:
   i=q['source_id'];o0=obj(tree,'Actual later Ginkgo fan %05d'%i,meshbank[q['actual_source_donor_key']]);o0.location=V[q['actual_source_host']];o0.rotation_mode='QUATERNION';o0.rotation_quaternion=Matrix(q['actual_source_rest_matrix']).to_quaternion();w0=q['actual_source_weight'];o0.scale=(w0,)*3
   band=bandmap[i];o0['actual_source_light_exposure_band']=band
   for slot,mat in zip(o0.material_slots,matsbank[q['actual_source_donor_key'],band]):slot.link='OBJECT';slot.material=mat
   for k in ('actual_source_host','actual_source_weight','actual_source_original_birth','actual_source_original_phase','actual_source_original_branch','actual_source_original_variant'):o0[k]=q[k]
   o0['actual_source_donor_key']=q['actual_source_donor_key'];o0['actual_source_contact_status']='scoped physical current source contact clear' if i in qualified else 'held later stage'
  z=camera;cam=bpy.data.cameras.new('Actual full later portrait');cam.lens=z['actual_camera_lens_mm'];cam.sensor_fit='VERTICAL';cam.sensor_height=z['actual_camera_sensor_height_mm'];cam.clip_start=.01;cam.clip_end=420.;o0=obj(s.collection,cam.name,cam);o0.location=z['actual_camera_location_m'];o0.rotation_euler=(Vector(z['actual_camera_target_m'])-o0.location).to_track_quat('-Z','Y').to_euler();s.camera=o0
  world=bpy.data.worlds.new('Actual diffuse outdoor sky');world.use_nodes=True;nt=world.node_tree;n=nt.nodes;L=nt.links;sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=math.radians(38.);sky.sun_rotation=-.7;L.new(sky.outputs['Color'],n.get('Background').inputs['Color']);n.get('Background').inputs['Strength'].default_value=.33;s.world=world
  light=bpy.data.lights.new('Natural directional daylight','SUN');light.energy=2.2;light.angle=.10;o0=obj(s.collection,light.name,light);o0.rotation_euler=(.73,-.35,-.55)
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=360;s.render.resolution_y=540;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2;bpy.context.view_layer.update()
 def exact(n,P,O,F,R):
  m=s.objects[n].data;v,o,f,r=meshrows(m);need(np.array_equal(v,np.asarray(P,np.float32))and np.array_equal(o,O)and np.array_equal(f,F)and np.array_equal(r,R),'actual exact native '+n);return m
 wood=exact('Actual later Ginkgo wood',V,off,f,role)
 for k,q in fields.items():need(np.array_equal(q,field(wood,k,q)),'actual geometry material field '+k)
 exact('Actual full terrain',TV,TO,TF.reshape(-1),TR);meadow=exact('Actual full original yard',GV,GO,GF,GR)
 need(np.array_equal(field(meadow,'original_yard_tuft_id',np.repeat(GID[:,0],5).astype(np.int32)),np.repeat(GID[:,0],5)),'actual original grass identity')
 # Native independent mesh ray for actual source root and original grass
 # center seats; native source terrain uses explicit source diagonal0.
 terr=s.objects['Actual full terrain'];bvh=BVHTree.FromObject(terr,bpy.context.evaluated_depsgraph_get());root=fields['physical_root_site'];dist=field(wood,'native_grade_distance_m',np.zeros(len(V),np.float32));err0=0.
 for i in np.flatnonzero(root>0):
  x,y,z=V[i];h=bvh.ray_cast(Vector((float(x),float(y),2.)),Vector((0,0,-1)),4.);need(h[0]is not None,'actual native grade')
  err0=max(err0,abs(float(z)-h[0].z-float(dist[i])))
 need(err0<2e-6,'actual independent native rooted grade field')
 errGrass=0.
 for i in range(0,len(GV),5):
  c=(GV[i].astype(float)+GV[i+1].astype(float))*.5;h=bvh.ray_cast(Vector((float(c[0]),float(c[1]),3.)),Vector((0,0,-1)),6.);need(h[0]is not None,'actual native full yard central grade');errGrass=max(errGrass,abs(float(c[2])-h[0].z))
 need(errGrass<3e-6,'actual all original centered grass root grade')
 checked={};records=[];err=0.
 for q in actors:
  i=q['source_id'];o0=s.objects['Actual later Ginkgo fan %05d'%i];k=q['actual_source_donor_key'];_,dv,dof,df,dr=donors[k]
  if k not in checked:
   m=o0.data;nv,no,nf,nr=meshrows(m);need(np.array_equal(nv,np.asarray(dv,np.float32))and np.array_equal(no,dof)and np.array_equal(nf,df)and np.array_equal(nr,dr),'actual linked donor topology exact');checked[k]=m
  else:need(o0.data==checked[k],'actual editable source donor shared')
  M=np.asarray(q['actual_source_rest_matrix']);w0=q['actual_source_weight'];v0=np.asarray(dv,np.float32).astype(float);mat=np.asarray(o0.matrix_world,float);X=v0@mat[:3,:3].T+mat[:3,3];P=dv*w0@M.T+V[q['actual_source_host']];err=max(err,float(np.max(np.abs(X-P))));need(dig(P)==q['actual_source_world_sha256']and np.max(np.abs(X-P))<2e-6,'actual current world source native source geometry')
  for n in ('actual_source_host','actual_source_original_birth','actual_source_original_phase','actual_source_weight','actual_source_original_branch','actual_source_original_variant'):need(o0[n]==q[n],'actual original source actor clock/seat')
  need(o0['actual_source_contact_status']==('scoped physical current source contact clear' if i in qualified else 'held later stage'),'actual scoped physical known contact status')
  band=bandmap[i];rec=pal[k,band];need(o0['actual_source_light_exposure_band']==band and len(o0.material_slots)==5,'actual per-actor source sky material band')
  for j,slot in enumerate(o0.material_slots):
   need(slot.link=='OBJECT' and slot.material.name==matname(k,band,j),'actual linked editable geometry with exact object source material')
   bs=slot.material.node_tree.nodes.get('Principled BSDF');need(np.max(np.abs(np.asarray(bs.inputs['Base Color'].default_value)[:3]-rec['source_exposure_role_colors_linear'][j]))<2e-7 and abs(bs.inputs['Roughness'].default_value-rec['source_original_role_roughness'][j])<2e-7,'actual current source material colors and roughness')
  records.append({'source_id':i,'actual_native_world_vertices_sha256':dig(X),'actual_native_donor_key':k,'actual_native_current_contact_status':o0['actual_source_contact_status'],'actual_current_source_exposure_band':band})
 need(len(checked)==11 and len(records)==8041,'actual complete editable source actor count')
 z=camera;need(np.max(np.abs(np.asarray(s.camera.location)-z['actual_camera_location_m']))<2e-6 and s.camera.data.sensor_fit=='VERTICAL' and s.camera.data.lens==52,'actual full portrait source camera')
 if a.mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(a.master.exists()and 1024<a.master.stat().st_size<80_000_000,'actual bounded native editable master')
 proof={'actual_native_source_wood_vertices':len(V),'actual_native_source_wood_faces':len(role),'actual_native_source_leaf_count':len(records),'actual_native_current_scoped_physical_qualified_count':len(qualified),'actual_native_linked_material_donor_count':len(checked),'actual_native_source_meadow_blades':N,'actual_native_source_living_cap_count':len(src['actual_current_cap_rows']),'actual_native_root_grade_max_error_m':err0,'actual_native_grass_center_grade_max_error_m':errGrass,'actual_native_source_world_max_error_m':err,'actual_native_all_actor_record_count':len(records),'actual_native_all_actor_material_geometry_record_sha256':hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'actual_native_current_source_exposure_band_counts':[int(np.sum(bands==b))for b in range(5)],'actual_native_source_wood_sha256':dig(V),'actual_native_source_terrain_sha256':dig(TV),'actual_native_source_grass_sha256':dig(GV)}
 a.receipt.open('x').write(json.dumps({'schema':'anuxeve.ginkgo.dec29.actual_v7_0635.current_prior35_physical_light_native_diagnostic','mode':a.mode,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'source_composition_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Native-Source.json'),'actual_current_actor_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Anatomical-Crown-Source.json'),'actual_current_radial_lineage_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0635-Prior35-Current-Radial-Lineage-Source.json'),'actual_current_light_material_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0635-Current-Radial-Lineage-Crown-Light-Material-Source.json'),'proof':proof,'scope':'Actual full 8041 source diagnostic, exact root-only. 31 scoped current physical actors, four known scoped holds and broader source crown contact/artist/lifecycle acceptance held.'},sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':main()
