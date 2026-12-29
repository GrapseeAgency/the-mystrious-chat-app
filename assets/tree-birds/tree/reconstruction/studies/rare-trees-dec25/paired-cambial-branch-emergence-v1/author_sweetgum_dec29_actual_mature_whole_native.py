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
from sweetgum_dec29_actual_mature_full_canopy_native_instancer import author_leaf_instances,attribute,instancer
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
 full=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9');inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');yard=pin(D/'Sweetgum-Dec28-Actual-Mature-Original-Yard-Meadow-Source.json','9ba11777e9e6c3a5e294a5f053b62560bcc78d4c71d26c3af038b931878c185c')
 src=pin(D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json','9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec')
 V,off,f,role,fid,fields,nv,nnew=compose('sweetgum',W);need(manifest(V,off,f,role,fid,fields,nv,nnew,'sweetgum')==src,'actual original mature source bark composition')
 current=W/'sweetgum-dec29-actual-mature-whole-source';base=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances'
 def data(n,t,old=False):
  q=(base if old else current)/n;h=(inst if old else full)['members'][n]['sha256'];need(sha(q)==h,'actual exact source member '+n);return np.fromfile(q,t)
 need(np.array_equal(V,data('MatureWoodVertices.f32le','<f4').reshape(-1,3))and np.array_equal(off,data('MatureWoodOffsets.i32le','<i4'))and np.array_equal(f,data('MatureWoodFaceIndices.i32le','<i4'))and np.array_equal(role,data('MatureWoodRoles.i32le','<i4')),'exact wood full source arrays')
 ids=data('SourceActorId.i32le','<i4',True);host=data('SourceHostId.i32le','<i4',True);br=data('BranchId.i32le','<i4',True);var=data('DonorVariant.i32le','<i4',True);phase=data('SourceAnnualPhase.f64le','<f8',True);birth=data('SourceBirth.f64le','<f8',True);weight=data('SourceMatureSummerWeight.f64le','<f8',True);seat=data('HostPosition.f32le','<f4',True).reshape(-1,3);rest=data('MatureLeafRest.f64le','<f8').reshape(-1,3,3)
 need(len(ids)==49035 and np.array_equal(V[host],seat),'actual all original mature leaf seats')
 fruit=full['actual_mature_current_fruit_rows'];fv=data('MatureFruitDonor.f64le','<f8').reshape(-1,3);ff=full['actual_mature_current_fruit_face_topology'];fr=full['actual_mature_current_fruit_face_roles'];Fid=np.asarray([x['source_id']for x in fruit],np.int32);Fhost=np.asarray([x['source_host']for x in fruit],np.int32);FW=np.asarray([x['source_weight']for x in fruit],np.float32);FM=np.asarray([x['source_calm_pendant_rest']for x in fruit],np.float64)
 for x,M in zip(fruit,FM):need(dig(fv*x['source_weight']@M.T+V[x['source_host']])==x['actual_source_world_sha256'],'actual fruit actor rest')
 grid=yard['true_source_ground_grid_axes_m'];N=len(grid);terrain=np.asarray([(x,y,land(x,y))for y in grid for x in grid],np.float32);tf=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)]
 rows=yard['source_grass_rows'];grass=np.asarray([v0 for q in rows for v0 in q['original_vertices']],np.float32);gf=[];gr=[]
 for i,q in enumerate(rows):
  k=i*5;gf.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)]);gr.extend([q['material_role']]*2)
 if a.mode=='reopen':
  need(sha(a.master)==a.master_sha,'exact prior source master');bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
  need(s['scope']=='actual full mature source optical candidate; physical canopy contacts and artistic acceptance held','actual native source scope')
 else:
  need(not a.master.exists()and not a.master_sha,'fresh master only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Sweetgum full mature actual source summer';s['scope']='actual full mature source optical candidate; physical canopy contacts and artistic acceptance held';s['actual_source_age']=1.;s['actual_source_season']=.5
  tree=coll(s,'Actual mature source body');leaves=coll(s,'Actual all 49035 living source leaves');bank=coll(s,'Off-camera reusable physical source donors');ground=coll(s,'Actual source root-clear habitat')
  wood=packed(tree,'Actual full mature wood',V,off,f,role,shade())
  for k,q in fields.items():field(wood.data,attrname(k),q)
  a0=wood.data.attributes.new('original_source_face_lineage','INT','FACE');a0.data.foreach_set('value',fid)
  author_leaf_instances(W,leaves,bank)
  donor=mesh(bank,'Actual mature fruit donor body',fv.tolist(),ff,[basic('Fruit source role %d'%k,c,.64)for k,c in enumerate(full['actual_mature_current_fruit_pigment_linear_by_role'])],fr);donor.location=(0,0,-180)
  fm=bpy.data.meshes.new('Actual source fruit point seats');fm.vertices.add(len(Fid));fm.vertices.foreach_set('co',V[Fhost].reshape(-1));fm.update();fo=bpy.data.objects.new('Actual mature fruit source seats',fm);tree.objects.link(fo)
  for n,q,t in [('stable_organ_id',Fid,'INT'),('original_host',Fhost,'INT'),('actual_source_display_weight',FW,'FLOAT'),('born_age',np.asarray([x['source_birth']for x in fruit],np.float32),'FLOAT'),('leaf_phase',np.asarray([x['source_phase']for x in fruit],np.float32),'FLOAT'),('actual_source_rest_euler',np.asarray([list(Matrix(M.tolist()).to_euler('XYZ'))for M in FM],np.float32),'FLOAT_VECTOR')]:attribute(fm,n,q,t)
  instancer(fo,donor)
  gm=basic('Source soil',(.19,.14,.09),.88);mesh(ground,'Original mature habitat terrain',terrain.tolist(),tf,[gm]);colors=[(.062,.102,.025),(.09,.135,.035),(.14,.17,.047),(.21,.19,.064),(.09,.11,.032)];mesh(ground,'Original root-clear grass',grass.tolist(),gf,[basic('Grass role %d'%i,colors[i%len(colors)],.81)for i in range(max(gr)+1)],gr)
  z=full['actual_source_camera_fit'];c=bpy.data.cameras.new('Actual full source mature portrait');c.lens=z['actual_lens_mm'];c.sensor_fit='VERTICAL';c.sensor_height=z['actual_sensor_height_mm'];c.clip_start=.02;c.clip_end=420.;o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);o.location=z['actual_camera_location_m'];o.rotation_euler=(Vector(z['actual_camera_target_m'])-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
  world=bpy.data.worlds.new('Actual outdoor daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.72,.80,.91,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45;s.world=world
  l=bpy.data.lights.new('Directional midday sun','SUN');l.energy=2.2;l.angle=.13;ob=bpy.data.objects.new(l.name,l);s.collection.objects.link(ob);ob.rotation_euler=(.54,-.41,-.7)
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=360;s.render.resolution_y=540;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
 wood=s.objects['Actual full mature wood'];v0,o0,f0,r0=array(wood);need(np.array_equal(v0,V)and np.array_equal(o0,off)and np.array_equal(f0,f)and np.array_equal(r0,role),'actual whole wood exact');need(np.array_equal(attr_read(wood.data,'original_source_face_lineage',fid.shape,'<i4'),fid),'actual wood original lineage')
 for k,q in fields.items():need(np.array_equal(q,read(wood.data,attrname(k),q)),'actual whole wood source field '+k)
 records=[];dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 for i in range(4):
  pick=np.flatnonzero(var==i);ob=s.objects['Actual mature Sweetgum variant %d source seats'%i];m=ob.data;need(len(m.vertices)==len(pick),'actual point actor count');v,_,_,_=array(ob);need(np.array_equal(v,seat[pick]),'exact all leaf host positions')
  for n,q,t in [('stable_organ_id',ids,'<i4'),('original_host',host,'<i4'),('branch_id',br,'<i4'),('born_age',birth,'<f4'),('leaf_phase',phase,'<f4'),('actual_source_display_weight',weight,'<f4')]:need(np.array_equal(attr_read(m,n,(len(pick),),t),np.asarray(q[pick],dtype=t)),'actual leaf '+n)
  rr=attr_read(m,'actual_source_rest_euler',(len(pick),3));err=max(float(np.max(np.abs(np.asarray(Euler(x.tolist(),'XYZ').to_matrix())-R)))for x,R in zip(rr,rest[pick]));need(err<2e-6,'actual source rotation')
  d=s.objects['Actual mature Sweetgum donor %d'%i];dr=next(x for x in dm['actual_all8_original_source_donors']if not x['nursery']and x['source_variant']==i);don=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/dr['actual_output_file'],dr['actual_output_sha256']);dv,do,df,drole=array(d);need(np.array_equal(dv,np.asarray(don['vertices'],np.float32))and np.array_equal(df,np.asarray([k for q in don['faces']for k in q],np.int32))and np.array_equal(drole,np.asarray(don['roles'],np.int32)),'actual donor original topology')
  nodes=ob.modifiers[0].node_group.nodes;need(sum(x.bl_idname=='GeometryNodeInstanceOnPoints'for x in nodes)==1 and not any(x.bl_idname=='GeometryNodeRealizeInstances'for x in nodes),'bounded actual linked source instance route')
  records.append({'variant':i,'actors':len(pick),'rest':dig(rr),'donor':meshproof(d),'root_seats':dig(v),'actor_ids':dig(ids[pick],'<i4')})
 fo=s.objects['Actual mature fruit source seats'];m=fo.data;v,_,_,_=array(fo);need(np.array_equal(v,V[Fhost])and np.array_equal(attr_read(m,'stable_organ_id',Fid.shape,'<i4'),Fid)and np.array_equal(attr_read(m,'original_host',Fhost.shape,'<i4'),Fhost)and np.array_equal(attr_read(m,'actual_source_display_weight',FW.shape),FW),'actual fruit native seats and actors')
 for label,P,F in [('Original mature habitat terrain',terrain,tf),('Original root-clear grass',grass,gf)]:
  vv,oo,fi,r=array(s.objects[label]);need(np.array_equal(vv,P)and np.array_equal(fi,np.asarray([i for q in F for i in q],np.int32)),'actual exact terrain '+label)
 z=full['actual_source_camera_fit'];need(np.max(np.abs(np.asarray(s.camera.location)-z['actual_camera_location_m']))<2e-6 and s.camera.data.sensor_fit=='VERTICAL'and s.camera.data.lens==52,'actual full source camera')
 if a.mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(1024<a.master.stat().st_size<80_000_000,'actual bounded native source master')
 proof={'actual_native_source_leaf_actor_count':sum(x['actors']for x in records),'actual_native_source_fruit_actor_count':len(Fid),'actual_native_source_bark_new_points':nnew,'wood':meshproof(wood),'leaf_records':records,'fruit':meshproof(s.objects['Actual mature fruit donor body']),'fruit_seats':dig(v),'terrain':meshproof(s.objects['Original mature habitat terrain']),'grass':meshproof(s.objects['Original root-clear grass'])}
 a.receipt.open('x').write(json.dumps({'schema':'anuxeve.sweetgum.dec29.actual_mature_whole_native','mode':a.mode,'species':'sweetgum','master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'proof':proof,'scope':s['scope']},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
