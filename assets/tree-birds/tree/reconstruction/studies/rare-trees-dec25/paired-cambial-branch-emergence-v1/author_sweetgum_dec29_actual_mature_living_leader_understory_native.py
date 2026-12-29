"""Root-coordinated editable actual mature Sweetgum full source specimen.
All 49035 traditional source actors, source fruit, root-clear habitat and material.
No production/physical whole-canopy or seasonal acceptance is implied.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix,Euler
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from author_actual_mature_wood_bark_macro_native_explicit_source_import import packed,array,coll,field,read,attrname,shade,land
from sweetgum_dec29_actual_mature_full_canopy_native_instancer import attribute,instancer
from sweetgum_dec29_actual_mature_living_leader_light_native_instancer import author_light_variation_leaf_instances
from compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2 import compose,manifest
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):
 need(p.is_file()and not p.is_symlink()and sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def basic(name,c,rough=.7):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1.);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1.);q.inputs['Roughness'].default_value=rough;return m
def mesh(c,n,V,F,mats,roles=None):
 m=bpy.data.meshes.new(n);m.from_pydata(V,[],F);m.update()
 for x in mats:m.materials.append(x)
 if roles is not None:m.polygons.foreach_set('material_index',np.asarray(roles,np.int32))
 o=bpy.data.objects.new(n,m);c.objects.link(o);return o
def attr_read(m,n,shape,t='<f4'):
 z=np.empty(shape,dtype=t);m.attributes[n].data.foreach_get('vector' if z.ndim==2 else 'value',z.reshape(-1));return z
def meshproof(o):
 v,off,f,r=array(o);return {'vertices_n':len(v),'faces_n':len(r),'v':dig(v),'offset':dig(off,'<i4'),'f':dig(f,'<i4'),'r':dig(r,'<i4')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--species',choices=('sweetgum',),required=True)
 for n in ('workspace','master','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);W=a.workspace;need(not a.receipt.exists(),'fresh actual specimen receipt')
 full=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9');inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');yard=pin(D/'Sweetgum-Dec29-Actual-Mature-Full-Rooted-Yard-V2-Source.json','d6ee4c83489bfa0b515077a54faf506170c24b53e2f7a3b1b56ab52284769f9f');latest=pin(D/'Sweetgum-Dec29-Actual-Mature-Terminal-Yard-Native-Source.json','53f13c086ba7474be47ab7d9d89497be83390912edc7bfb4b8a6b1bfa4b24c5f');light=pin(D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Crown-Light-Variation-Source.json','58e8b99dd0518b957fc68509ed3fab8ed05516c6d5130b7bb3fb28cd7ac23520')
 src=pin(D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json','9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec')
 V,off,f,role,fid,fields,nv,nnew=compose('sweetgum',W);need(manifest(V,off,f,role,fid,fields,nv,nnew,'sweetgum')==src,'actual original mature source bark composition')
 current=W/'sweetgum-dec29-actual-mature-whole-source';base=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances'
 def data(n,t,old=False):
  q=(base if old else current)/n;h=(inst if old else full)['members'][n]['sha256'];need(sha(q)==h,'actual exact source member '+n);return np.fromfile(q,t)
 need(np.array_equal(V,data('MatureWoodVertices.f32le','<f4').reshape(-1,3))and np.array_equal(off,data('MatureWoodOffsets.i32le','<i4'))and np.array_equal(f,data('MatureWoodFaceIndices.i32le','<i4'))and np.array_equal(role,data('MatureWoodRoles.i32le','<i4')),'exact wood full source arrays')
 root=W/'sweetgum-dec29-actual-mature-terminal-yard-native-source'
 def latest_data(n,t):q=root/n;need(sha(q)==latest['members'][n]['sha256'],'actual exact newer terminal source '+n);return np.fromfile(q,t)
 oldV=V;V=latest_data('WoodVertices.f32le','<f4').reshape(-1,3);off=latest_data('WoodOffsets.i32le','<i4');f=latest_data('WoodFaceIndices.i32le','<i4');role=latest_data('WoodRoles.i32le','<i4');fid=latest_data('WoodOriginalFaceLineage.i32le','<i4');need(np.array_equal(V[:len(oldV)],oldV) and len(V)==latest['actual_current_vertices'] and len(role)==latest['actual_current_faces'],'exact source old coordinate prefix and29 living cap patches')
 oldfields=fields;fields={}
 for k,x in oldfields.items():
  fields[k]=latest_data(k+'.f32le','<f4').reshape((-1,3)) if x.ndim==2 else latest_data(k+'.f32le','<f4')
  need(np.array_equal(fields[k][:len(x)],x),'exact original material field prefix')
 actor=pin(D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Actors-Hull-Source.json','764c24e90f2e5395c038db5b56ac5d9d88070110cd0970c33f9caee39fccb0ee');under=pin(D/'Sweetgum-Dec29-Actual-Mature-Rooted-Understory-Native-Source.json','7de666888de4ce7960e933090cc54c4327f7b0cf2c3bad0e9ed1e14d6ccdf649');key=W/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Curve-Float-Material-Repair-Two.f32le';need(sha(key)==actor['actual_repaired_wood_source_sha256'],'actual newest source qualified leader geometry');V=np.fromfile(key,'<f4').reshape(-1,3);need(len(V)==latest['actual_current_vertices'],'exact same original source topology')
 actorroot=W/'sweetgum-dec29-actual-mature-living-leader-actors-hull';underroot=W/'sweetgum-dec29-actual-mature-rooted-understory-native-source'
 def actor_data(n,t):q=actorroot/n;need(sha(q)==actor['members'][n]['sha256'],'actual latest material source '+n);return np.fromfile(q,t)
 def under_data(n,t):q=underroot/n;need(sha(q)==under['members'][n]['sha256'],'actual new rooted ground source '+n);return np.fromfile(q,t)
 for k in ('GrainProjectorDiagonal','GrainProjectorOffDiagonal'):fields[k]=actor_data(k+'.f32le','<f4').reshape(-1,3)
 UV=under_data('UnderstoryVertices.f32le','<f4').reshape(-1,3);UO=under_data('UnderstoryOffsets.i32le','<i4');UF=under_data('UnderstoryFaceIndices.i32le','<i4');UR=under_data('UnderstoryMaterialRoles.i32le','<i4');UT=under_data('UnderstoryTuftFaceIds.i32le','<i4');need(len(UV)==len(UR)==297560,'actual all6920 new real rooted understorey bodies')
 fieldroot=W/'sweetgum-dec29-actual-mature-living-leader-crown-light-variation'
 def light_data(n,t):q=fieldroot/n;need(sha(q)==light['members'][n]['sha256'],'exact source leaf light '+n);return np.fromfile(q,t)

 ids=data('SourceActorId.i32le','<i4',True);host=data('SourceHostId.i32le','<i4',True);br=data('BranchId.i32le','<i4',True);var=data('DonorVariant.i32le','<i4',True);phase=data('SourceAnnualPhase.f64le','<f8',True);birth=data('SourceBirth.f64le','<f8',True);weight=data('SourceMatureSummerWeight.f64le','<f8',True);seat=actor_data('MatureLeafHostPosition.f32le','<f4').reshape(-1,3);rest=actor_data('MatureLeafRest.f64le','<f8').reshape(-1,3,3)
 need(len(ids)==49035 and np.array_equal(V[host],seat),'actual all original mature leaf seats')
 fruit=actor['actual_current_fruit_rows'];fv=data('MatureFruitDonor.f64le','<f8').reshape(-1,3);ff=full['actual_mature_current_fruit_face_topology'];fr=full['actual_mature_current_fruit_face_roles'];Fid=np.asarray([x['source_id']for x in fruit],np.int32);Fhost=np.asarray([x['source_host']for x in fruit],np.int32);FW=np.asarray([x['source_weight']for x in fruit],np.float32);FM=np.asarray([x['source_calm_pendant_rest']for x in fruit],np.float64)
 for x,M in zip(fruit,FM):need(dig(fv*x['source_weight']@M.T+V[x['source_host']])==x['actual_new_world_sha256'],'actual fruit actor rest')
 yroot=W/'sweetgum-dec29-actual-mature-full-rooted-yard-v2'
 def yard_data(n,t):q=yroot/n;need(sha(q)==yard['members'][n]['sha256'],'actual whole yard '+n);return np.fromfile(q,t)
 grid=yard['true_source_ground_grid_axes_m'];N=len(grid);terrain=yard_data('FullOriginalTerrainVertices.f32le','<f4').reshape(-1,3);quad=yard_data('FullOriginalTerrainFaces.i32le','<i4').reshape(-1,4);tf=np.stack((quad[:,[0,1,2]],quad[:,[0,2,3]]),axis=1).reshape(-1,3)
 grass=yard_data('FullOriginalYardGrassVertices.f32le','<f4').reshape(-1,3);Grole=yard_data('FullOriginalYardGrassMaterial.i32le','<i4');Gid=yard_data('FullOriginalYardGrassIds.i32le','<i4').reshape(-1,2);need(len(Gid)==11271,'actual full original rooted grass')
 ii=np.arange(len(Gid),dtype=np.int32)*5;gf=np.stack((np.c_[ii,ii+1,ii+2],np.c_[ii,ii+2,ii+3],np.c_[ii+3,ii+2,ii+4]),axis=1).reshape(-1,3);gr=np.repeat(Grole,3)
 centers=(grass.reshape(-1,5,3)[:,0].astype(float)+grass.reshape(-1,5,3)[:,1].astype(float))*.5;G=np.asarray(grid);Z=terrain[:,2].reshape(N,N);i=np.clip(np.searchsorted(G,centers[:,0])-1,0,N-2);j=np.clip(np.searchsorted(G,centers[:,1])-1,0,N-2);u=(centers[:,0]-G[i])/(G[i+1]-G[i]);v=(centers[:,1]-G[j])/(G[j+1]-G[j]);z00=Z[j,i];z10=Z[j,i+1];z01=Z[j+1,i];z11=Z[j+1,i+1];z=np.where(u>=v,z00+u*(z10-z00)+v*(z11-z10),z00+v*(z01-z00)+u*(z11-z01));need(np.max(np.abs(z-centers[:,2]))<3e-6,'actual true diagonal0 rooted yard source')
 band=light_data('SourceExposureBand.i32le','<i4');sky=light_data('SourceSkyExposure.f64le','<f8');need(np.array_equal(ids,light_data('SourceActorId.i32le','<i4')),'actual original actor exposure identity')
 if a.mode=='reopen':
  need(sha(a.master)==a.master_sha,'exact prior source master');bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
  need(s['scope']=='actual full mature living leader and rooted understorey source optical candidate; physical canopy contacts and artistic acceptance held','actual native source scope')
 else:
  need(not a.master.exists()and not a.master_sha,'fresh master only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Sweetgum full mature actual source summer';s['scope']='actual full mature living leader and rooted understorey source optical candidate; physical canopy contacts and artistic acceptance held';s['actual_source_age']=1.;s['actual_source_season']=.5
  tree=coll(s,'Actual mature source body');leaves=coll(s,'Actual all 49035 living source leaves');bank=coll(s,'Off-camera reusable physical source donors');ground=coll(s,'Actual source root-clear habitat')
  wood=packed(tree,'Actual full mature wood',V,off,f,role,shade())
  for k,q in fields.items():field(wood.data,attrname(k),q)
  a0=wood.data.attributes.new('original_source_face_lineage','INT','FACE');a0.data.foreach_set('value',fid)
  author_light_variation_leaf_instances(W,leaves,bank)
  donor=mesh(bank,'Actual mature fruit donor body',fv.tolist(),ff,[basic('Fruit source role %d'%k,c,.64)for k,c in enumerate(full['actual_mature_current_fruit_pigment_linear_by_role'])],fr);donor.location=(0,0,-180)
  fm=bpy.data.meshes.new('Actual source fruit point seats');fm.vertices.add(len(Fid));fm.vertices.foreach_set('co',V[Fhost].reshape(-1));fm.update();fo=bpy.data.objects.new('Actual mature fruit source seats',fm);tree.objects.link(fo)
  for n,q,t in [('stable_organ_id',Fid,'INT'),('original_host',Fhost,'INT'),('actual_source_display_weight',FW,'FLOAT'),('born_age',np.asarray([x['source_birth']for x in fruit],np.float32),'FLOAT'),('leaf_phase',np.asarray([x['source_phase']for x in fruit],np.float32),'FLOAT'),('actual_source_rest_euler',np.asarray([list(Matrix(M.tolist()).to_euler('XYZ'))for M in FM],np.float32),'FLOAT_VECTOR')]:attribute(fm,n,q,t)
  instancer(fo,donor)
  gm=basic('Source soil',(.19,.14,.09),.88);mesh(ground,'Original mature habitat terrain',terrain.tolist(),tf.tolist(),[gm]);colors=[(.062,.102,.025),(.09,.135,.035),(.14,.17,.047),(.21,.19,.064),(.09,.11,.032)];mesh(ground,'Original root-clear grass',grass.tolist(),gf.tolist(),[basic('Grass role %d'%i,colors[i%len(colors)],.81)for i in range(max(gr)+1)],gr)
  # Actual new physical low woodland understorey on exact existing terrain.
  umats=[]
  for k,row in enumerate(under['actual_new_ground_palette']):
   for band0,label in enumerate(('lower_linear','upper_linear','tip_linear')):umats.append(basic('Rooted understorey tissue %d %d'%(k,band0),row[label],.79))
  underob=packed(ground,'Actual rooted understorey living blades',UV,UO,UF,UR,umats);at=underob.data.attributes.new('actual_source_tuft_id','INT','FACE');at.data.foreach_set('value',UT)
  # Physically scaled visual soil grain. Original native terrain unchanged.
  q=gm.node_tree.nodes;link=gm.node_tree.links;bs=q.get('Principled BSDF');geo=q.new('ShaderNodeNewGeometry');noise=q.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.7;noise.inputs['Detail'].default_value=3.;link.new(geo.outputs['Position'],noise.inputs['Vector']);ramp=q.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.17;ramp.color_ramp.elements[0].color=(.065,.043,.025,1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(.23,.18,.10,1);link.new(noise.outputs['Fac'],ramp.inputs['Fac']);link.new(ramp.outputs['Color'],bs.inputs['Base Color'])
  micro=q.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=46.;micro.inputs['Detail'].default_value=2.;link.new(geo.outputs['Position'],micro.inputs['Vector']);bump=q.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.012;link.new(micro.outputs['Fac'],bump.inputs['Height']);link.new(bump.outputs['Normal'],bs.inputs['Normal'])
  z=actor['actual_source_camera_fit'];c=bpy.data.cameras.new('Actual full source mature portrait');c.lens=z['lens_mm'];c.sensor_fit='VERTICAL';c.sensor_height=36.;c.clip_start=.02;c.clip_end=420.;o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);o.location=z['location_m'];o.rotation_euler=(Vector(z['target_m'])-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
  world=bpy.data.worlds.new('Actual outdoor daylight');world.use_nodes=True;skyNode=world.node_tree.nodes.new('ShaderNodeTexSky');skyNode.sky_type='NISHITA';skyNode.sun_elevation=.65;skyNode.sun_rotation=.5;skyNode.sun_disc=False;world.node_tree.links.new(skyNode.outputs['Color'],world.node_tree.nodes['Background'].inputs['Color']);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.28;s.world=world
  l=bpy.data.lights.new('Directional midday sun','SUN');l.energy=2.2;l.angle=.13;ob=bpy.data.objects.new(l.name,l);s.collection.objects.link(ob);ob.rotation_euler=(.54,-.41,-.7)
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=360;s.render.resolution_y=540;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
 wood=s.objects['Actual full mature wood'];v0,o0,f0,r0=array(wood);need(np.array_equal(v0,V)and np.array_equal(o0,off)and np.array_equal(f0,f)and np.array_equal(r0,role),'actual whole wood exact');need(np.array_equal(attr_read(wood.data,'original_source_face_lineage',fid.shape,'<i4'),fid),'actual wood original lineage')
 for k,q in fields.items():need(np.array_equal(q,read(wood.data,attrname(k),q)),'actual whole wood source field '+k)
 records=[];dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 for i in range(4):
  for band0 in range(5):
   pick=np.flatnonzero((var==i)&(band==band0));ob=s.objects[f'Actual Sweetgum mature leaf variant {i} exposure {band0}'];m=ob.data;need(len(m.vertices)==len(pick),'actual point actor count');v,_,_,_=array(ob);need(np.array_equal(v,seat[pick]),'exact all leaf host positions')
   for n,q,t in [('stable_organ_id',ids,'<i4'),('original_host',host,'<i4'),('branch_id',br,'<i4'),('born_age',birth,'<f4'),('leaf_phase',phase,'<f4'),('actual_source_display_weight',weight,'<f4'),('actual_source_sky_exposure',sky,'<f4'),('actual_source_exposure_band',band,'<i4')]:need(np.array_equal(attr_read(m,n,(len(pick),),t),np.asarray(q[pick],dtype=t)),'actual leaf '+n)
   rr=attr_read(m,'actual_source_rest_euler',(len(pick),3));err=max(float(np.max(np.abs(np.asarray(Euler(x.tolist(),'XYZ').to_matrix())-R)))for x,R in zip(rr,rest[pick]));need(err<2e-6,'actual source rotation')
   d=s.objects[f'Actual Sweetgum mature source donor {i} exposure {band0}'];dr=next(x for x in dm['actual_all8_original_source_donors']if not x['nursery']and x['source_variant']==i);don=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/dr['actual_output_file'],dr['actual_output_sha256']);dv,do,df,drole=array(d);need(np.array_equal(dv,np.asarray(don['vertices'],np.float32))and np.array_equal(df,np.asarray([k for q in don['faces']for k in q],np.int32))and np.array_equal(drole,np.asarray(don['roles'],np.int32)),'actual donor original topology')
   nodes=ob.modifiers[0].node_group.nodes;need(sum(x.bl_idname=='GeometryNodeInstanceOnPoints'for x in nodes)==1 and not any(x.bl_idname=='GeometryNodeRealizeInstances'for x in nodes),'bounded actual linked source instance route')
   records.append({'variant':i,'exposure_band':band0,'actors':len(pick),'rest':dig(rr),'donor':meshproof(d),'root_seats':dig(v),'actor_ids':dig(ids[pick],'<i4')})
 fo=s.objects['Actual mature fruit source seats'];m=fo.data;v,_,_,_=array(fo);need(np.array_equal(v,V[Fhost])and np.array_equal(attr_read(m,'stable_organ_id',Fid.shape,'<i4'),Fid)and np.array_equal(attr_read(m,'original_host',Fhost.shape,'<i4'),Fhost)and np.array_equal(attr_read(m,'actual_source_display_weight',FW.shape),FW),'actual fruit native seats and actors')
 for label,P,F in [('Original mature habitat terrain',terrain,tf),('Original root-clear grass',grass,gf)]:
  vv,oo,fi,r=array(s.objects[label]);need(np.array_equal(vv,P)and np.array_equal(fi,np.asarray([i for q in F for i in q],np.int32)),'actual exact terrain '+label)
 ub=s.objects['Actual rooted understorey living blades'];u0,uo,uf,ur=array(ub);need(np.array_equal(u0,UV)and np.array_equal(uo,UO)and np.array_equal(uf,UF)and np.array_equal(ur,UR)and np.array_equal(attr_read(ub.data,'actual_source_tuft_id',UT.shape,'<i4'),UT),'actual editable source new rooted understorey exact')
 gm=s.objects['Original mature habitat terrain'].data.materials[0];need(sum(n.bl_idname=='ShaderNodeTexNoise'for n in gm.node_tree.nodes)==2 and sum(n.bl_idname=='ShaderNodeBump'for n in gm.node_tree.nodes)==1,'actual native soil material design')
 z=actor['actual_source_camera_fit'];need(np.max(np.abs(np.asarray(s.camera.location)-z['location_m']))<2e-6 and s.camera.data.sensor_fit=='VERTICAL'and s.camera.data.lens==52,'actual full source camera')
 if a.mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(1024<a.master.stat().st_size<80_000_000,'actual bounded native source master')
 proof={'actual_native_source_leaf_actor_count':sum(x['actors']for x in records),'actual_native_source_fruit_actor_count':len(Fid),'actual_native_source_bark_new_points':nnew,'actual_native_source_living_cap_count':len(latest['actual_live_cap_rows']),'actual_native_source_rooted_grass_count':len(Gid),'actual_native_source_new_ground_blades':under['actual_new_ground_blade_count'],'actual_native_source_new_ground_tufts':under['actual_new_ground_tuft_count'],'understory':meshproof(ub),'wood':meshproof(wood),'leaf_records':records,'fruit':meshproof(s.objects['Actual mature fruit donor body']),'fruit_seats':dig(v),'terrain':meshproof(s.objects['Original mature habitat terrain']),'grass':meshproof(s.objects['Original root-clear grass'])}
 a.receipt.open('x').write(json.dumps({'schema':'anuxeve.sweetgum.dec29.actual_mature_living_leader_understory_native','mode':a.mode,'species':'sweetgum','master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'proof':proof,'scope':s['scope']},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
