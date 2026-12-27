"""Fresh independent Japanese maple V14 source-native author. No original
four-tree maple touched. Native output only under sole root guard, no art claim."""
import argparse,hashlib,json,math,sys,random
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_maple_v14_leaf_fields import *
from maple_source_age_pose_and_organ_clock_v14 import grade
from native_maple_v14_reproductive_fields import organ_mesh
from native_maple_v174_juvenile_axillary_fields import install as install_axillary
from native_maple_v173_sparse_young_cambium_fields import install as install_basal
from native_maple_v173_physical_palmate_leaf_fields import leaf_mesh as physical_leaf_mesh
from native_maple_v171_actual_apical_bud_fields import install as install_buds
def H(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def mat(n,c,rough=.8):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;return m,p
def wood_mat(clock):
    m,p=mat('Acer muted olive gray young bark and shallow older ridges',(.17,.14,.1,1));g=m.node_tree;n=g.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=18;n.inputs['Detail'].default_value=3.2;n.inputs['Roughness'].default_value=.65
    t=g.nodes.new('ShaderNodeTexCoord');v=g.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(4.8,4.8,.62);g.links.new(t.outputs['Object'],v.inputs[0]);g.links.new(v.outputs[0],n.inputs['Vector'])
    r=g.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.19;r.color_ramp.elements[0].color=(.077,.068,.045,1);r.color_ramp.elements[1].position=.79;r.color_ramp.elements[1].color=(.23,.20,.14,1);g.links.new(n.outputs['Fac'],r.inputs[0]);g.links.new(r.outputs[0],p.inputs['Base Color'])
    bump=g.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.004;g.links.new(n.outputs['Fac'],bump.inputs['Height']);g.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    age=g.nodes.new('ShaderNodeValue');age.label='True juvenile cambium age';fc=age.outputs[0].driver_add('default_value');dr=fc.driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["Years"]';dr.expression='min(1,max(0,(a-1.4)/3.3))';assert dr.is_simple_expression
    mix=g.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.115,.162,.055,1);g.links.new(age.outputs[0],mix.inputs[0]);g.links.new(r.outputs[0],mix.inputs[2]);g.links.new(mix.outputs[0],p.inputs['Base Color'])
    scale=g.nodes.new('ShaderNodeMapRange');scale.inputs['To Min'].default_value=.000055;scale.inputs['To Max'].default_value=.004;g.links.new(age.outputs[0],scale.inputs['Value']);g.links.new(scale.outputs['Result'],bump.inputs['Distance']);return m
def leaf_mat():
    m,p=mat('Acer green to red orange real lamina clock',(.13,.29,.04,1),.58);g=m.node_tree;a=g.nodes.new('ShaderNodeAttribute');a.attribute_name='maple_autumn_clock';r=g.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.13,.29,.04,1);r.color_ramp.elements[1].color=(.45,.073,.024,1);r.color_ramp.elements.new(.52).color=(.60,.27,.035,1);g.links.new(a.outputs['Fac'],r.inputs[0]);g.links.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.08;return m
def key_clock(clock,k,rows):
    for f,v in rows:clock[k]=v;clock.keyframe_insert(data_path='["'+k+'"]',frame=f)
    for a in clock.animation_data.action.fcurves:
        for p in a.keyframe_points:p.interpolation='LINEAR'
    clock.id_properties_ui(k).update(min=0)
def key_driver(key,clock,left,a,right):
    fc=key.driver_add('value');d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["Years"]'
    u=f'(a-{left:.17g})/{a-left:.17g}'
    d.expression=f'max(0,min(1,{u}))' if right is None else f'max(0,min(1,{u},({right:.17g}-a)/{right-a:.17g}))';assert d.is_simple_expression
def material_data(bpy,S):
    m,_=mat('Actual source soil loam',(.09,.075,.045,1))
    step=.035;N=161;xy=[((x-(N-1)/2)*step,(y-(N-1)/2)*step)for y in range(N)for x in range(N)];z=grade(xy);v=[(x,y,float(h))for(x,y),h in zip(xy,z)];f=[]
    for y in range(N-1):
        for x in range(N-1):
            i=y*N+x;f.extend(((i,i+1,i+N+1),(i,i+N+1,i+N)))
    soil=geometry(bpy,S,'Triangulated actual independent source grade',v,f,m)
    rng=random.Random(1421);vs=[];fs=[];gr,_=mat('Mixed muted shade grasses',(.078,.118,.035,1))
    for i in range(2500):
        a=rng.uniform(0,2*math.pi);r=rng.uniform(.28,2.65);x=math.cos(a)*r;y=math.sin(a)*r;h=float(grade((x,y)));height=rng.uniform(.025,.105);w=rng.uniform(.002,.006);dx=rng.uniform(-.04,.04);dy=rng.uniform(-.04,.04);j=len(vs)
        vs.extend(((x-w,y,h),(x+w,y,h),(x+dx*.4-w*.6,y+dy*.4,h+height*.52),(x+dx*.4+w*.6,y+dy*.4,h+height*.52),(x+dx,y+dy,h+height)));fs.extend(((j,j+1,j+3,j+2),(j+2,j+3,j+4)))
    geometry(bpy,S,'Sparse meadow diagnostic habitat',vs,fs,gr)
def camera_light(S,rows,keys,source_age):
    S.world=bpy.data.worlds.new('Soft cloudy garden sky');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.52,.61,.68,1);bg.inputs['Strength'].default_value=.38
    l=bpy.data.lights.new('Soft daylight through foliage','AREA');l.energy=1050;l.shape='DISK';l.size=4.1;o=bpy.data.objects.new(l.name,l);S.collection.objects.link(o);o.location=(-3.5,-4.5,6.8);o.rotation_euler=(-o.location+Vector((0,0,1.7))).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('Portrait source camera');o=bpy.data.objects.new(c.name,c);S.collection.objects.link(o);c.type='ORTHO';S.camera=o
    for f,a in rows:
        i=int(np.argmin(np.abs(np.array(source_age)-a)));p=keys[i];h=float(max(p[:,2]));radius=float(np.max(np.linalg.norm(p[:,:2],axis=1)));c.ortho_scale=max(.65,1.22*h,2.25*radius*1.5);target=Vector((0,0,max(.16,.48*h)));o.location=target+Vector((.35,-7.,1.15));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f);c.keyframe_insert('ortho_scale',frame=f)
    for id in (o,c):
        for fc in id.animation_data.action.fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','cache','face','age','juvenile','repro','axillary','axillary_donors','basal','physical_leaf','attachment','bud')];a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_INDEPENDENT_MAPLE_V174_NATIVE_SOURCE_AUTHOR_ONLY' and not q.master.exists() and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    raw=(q.cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);b=(q.face/'temporal-face-schedule.json').read_bytes();F=json.loads(b);P=load(q.age/'source-proof.json');buf=(q.age/'native-age-key-poses.f32').read_bytes()
    assert P['actual_candidate_ready'] and H(raw)==P['actual_source_geometry_sha256'] and H(b)==P['actual_source_temporal_face_schedule_sha256'] and H(buf)==P['actual_key_data_sha256'];n=len(D['wood_vertices']);keys=np.frombuffer(buf,'<f4').reshape(-1,n,3);ages=[x['age']for x in P['actual_native_key_age_rows']];assert len(keys)==len(ages)
    J=(q.juvenile/'juvenile-opposed-leaf-source.json').read_bytes();assert H(J)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9'
    repro=(q.repro/'reproductive-source-plan.json').read_bytes();assert H(repro)=='1af240652c4504097302880e4d60920826e2a60d3d93f938fed50ee3347496c4'
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;clock=bpy.data.objects.new('Independent Acer local yearly clock',None);S.collection.objects.link(clock);key_clock(clock,'Years',P['actual_movie_age_anchors']);key_clock(clock,'Day',[(1,105),(43,160),(85,280),(105,365),(135,120),(185,160),(225,305),(245,365),(265,110),(345,160),(385,305),(405,365),(425,112),(505,160),(555,243),(600,300),(635,365),(660,92),(696,160)])
    m=wood_mat(clock);faces=[x['face']for x in F];ob=geometry(bpy,S,'Source welded age chart exact raw coordinates',keys[0],faces,m)
    me=ob.data
    for polygon in me.polygons:polygon.use_smooth=True
    attr(me,'source_face_id','INT','FACE',list(range(len(F))));attr(me,'source_vertex_id','INT','POINT',list(range(n)));attr(me,'face_birth_age','FLOAT','FACE',[x['start']for x in F]);attr(me,'face_end_age','FLOAT','FACE',[x['end']for x in F])
    for j,age in enumerate(ages):
        k=ob.shape_key_add(name=f'Exact source age {age:.12g}',from_mix=False);k.data.foreach_set('co',keys[j].ravel());arr=np.empty(n*3,'f4');k.data.foreach_get('co',arr);assert H(arr.tobytes())==P['actual_native_key_age_rows'][j]['actual_key_sha256']
        if j:key_driver(k,clock,ages[j-1],age,ages[j+1]if j+1<len(ages)else None)
    install_basal(ob,clock,q.basal)
    ob.hide_render=True;ob.hide_set(True)
    visible=geometry(bpy,S,'Visible continuous wood with actual event caps',[],[],m);g,_,out,age,_=graph(bpy,visible,clock,False)
    o=g.nodes.new('GeometryNodeObjectInfo');o.inputs['Object'].default_value=ob;o.transform_space='ORIGINAL';start=field(g,'face_birth_age','FLOAT');end=field(g,'face_end_age','FLOAT')
    selected=mathnode(g,'MAXIMUM',subtract(g,1,mathnode(g,'LESS_THAN',start,age)),mathnode(g,'LESS_THAN',end,age));link(g,delete(g,o.outputs['Geometry'],selected,'FACE'),out)
    leafmaterial=leaf_mat();leaves=physical_leaf_mesh(bpy,S,clock,ob,D['source_leaf_actors']+json.loads(J),q.physical_leaf,q.attachment);install_buds(bpy,S,clock,ob,q.bud);install_axillary(bpy,S,clock,ob,q.axillary,q.axillary_donors,m,leafmaterial);flower,_=mat('Small deep red maple floral laminae',(.24,.035,.024,1));fruit,_=mat('Green bronze pair samara wings',(.26,.26,.06,1));organ_mesh(bpy,S,clock,ob,json.loads(repro),D['wood_vertices'],flower,'flower');organ_mesh(bpy,S,clock,ob,json.loads(repro),D['wood_vertices'],fruit,'samara');material_data(bpy,S);camera_light(S,P['actual_movie_age_anchors'],keys,ages)
    S.frame_start=1;S.frame_end=696;S.render.fps=24;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True;S.frame_set(135);bpy.context.view_layer.update()
    vis=visible.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;assert len(vis.polygons)>0 and 'source_face_id' in vis.attributes
    S['independent_maple_source_scope']='Fresh V174 slender early living leader, pointed apical bud and actual palmate lamina with V173 biological sparse cambium with V14 exact welded wood and real juvenile+adult foliage clocks; native source tiny flowers and paired samaras plus six true early opposite axillary shoots and own leaves; fruit/leaf terrain flight proof remains pending, no final artistic acceptance.'
    S['actual_source_geometry_sha256']=H(raw);S['actual_source_face_events_sha256']=H(b);S['actual_source_age_cache_sha256']=H(buf);S['actual_juvenile_source_sha256']=H(J);S['actual_reproductive_source_sha256']=H(repro)
    bpy.ops.wm.save_as_mainfile(filepath=str(q.master),compress=True);print('INDEPENDENT_MAPLE_ACTUAL_SOURCE_AUTHOR',q.master.stat().st_size,hashlib.file_digest(q.master.open('rb'),'sha256').hexdigest(),flush=True)
if __name__=='__main__':main()
