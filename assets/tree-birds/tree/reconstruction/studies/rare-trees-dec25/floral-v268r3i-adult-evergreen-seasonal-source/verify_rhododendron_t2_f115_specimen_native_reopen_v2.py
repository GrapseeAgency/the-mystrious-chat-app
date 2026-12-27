"""Independent read-only native reopen verifier for the distinct T2 specimen.
Not full master validation, no rendering, no saving or mutation. Root native lane only."""
import bpy,sys,argparse,pathlib,hashlib,json,math,random,struct,re
from array import array
from mathutils import Vector,Euler,Quaternion
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=pathlib.Path);p.add_argument('--proof',required=True,type=pathlib.Path);p.add_argument('--proof-sha256',required=True);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert sha(a.proof)==a.proof_sha256 and not a.output.exists()
r=json.loads(a.proof.read_text());scene=bpy.context.scene
# Native mathutils is float32 internally. The pure source audit's double
# Vector is scope evidence only; do not mistake its cast vertex hash for
# native donor identity. Reconstruct the exact donor with actual native
# mathutils here without creating meshes, objects or editing the scene.
assert all(sha(a.engine/n)==h for n,h in r['exact_engine_pins'].items())
sys.path.insert(0,str(a.engine))
import organs
from plant_graph import graph
cfg,_,_=graph('rhododendron-arboreum')
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
def native_donor_digest(g):
 return dict(vertices=len(g.v),faces=len(g.f),actual_vertex_float32_sha256=hashlib.sha256(b''.join(struct.pack('<fff',*q) for q in g.v)).hexdigest(),actual_faces_sha256=hashlib.sha256(json.dumps(g.f,separators=(',',':')).encode()).hexdigest(),actual_material_indices_sha256=hashlib.sha256(json.dumps(g.mi,separators=(',',':')).encode()).hexdigest())
native_donors={}
for key,proof in r['actual_donor_prototypes'].items():
 k,v=key.split(':');v=int(v)
 g=organs.juvenile_upper_leaf_geo(True,cfg,v,M) if k=='upper' else organs.pioneer_geo(True,cfg,v,M) if k=='pioneer' else organs.adult_annual_foliage_geo(True,cfg,v,M)[0]
 q=native_donor_digest(g)
 assert all(q[n]==proof[n]for n in q if n!='actual_vertex_float32_sha256')
 native_donors[key]=q
rng=random.Random(cfg['seed']+503);g=organs.Geo();S0=.026
organs.tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'],7)
for k in range(3):organs.leaf(g,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
native_seed=native_donor_digest(g);g=organs.Geo();organs.ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
for k in range(3):organs.leaf(g,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
native_meristem=native_donor_digest(g)
for q,proof in ((native_seed,r['actual_seed_donor']),(native_meristem,r['actual_meristem_donor'])):
 assert all(q[n]==proof[n]for n in q if n!='actual_vertex_float32_sha256')
assert scene['not_whole_tree_master'] and scene['not_animated_lifecycle'] and scene['not_rooted_habitat']
assert scene.frame_current==r['actual_source_frame']==115 and len(scene.objects)==r['expected_native_objects']==116
def mesh_digest(me):
 co=array('f',[0.]*(len(me.vertices)*3));me.vertices.foreach_get('co',co)
 return dict(vertices=len(me.vertices),faces=len(me.polygons),actual_vertex_float32_sha256=hashlib.sha256(co.tobytes()).hexdigest(),actual_faces_sha256=hashlib.sha256(json.dumps([tuple(f.vertices)for f in me.polygons],separators=(',',':')).encode()).hexdigest(),actual_material_indices_sha256=hashlib.sha256(json.dumps([int(f.material_index)for f in me.polygons],separators=(',',':')).encode()).hexdigest())
def same_mesh(o,proof):
 q=mesh_digest(o.data)
 assert all(q[k]==proof[k]for k in q),(o.name,q,proof)
 return q
core=scene.objects['Exact f115 connected living cambial source'];m=mesh_digest(core.data)
assert m['vertices']==r['actual_raw_wood_vertices'] and m['faces']==r['actual_raw_wood_faces']
assert m['actual_vertex_float32_sha256']==r['actual_raw_wood_vertex_float32_sha256'] and m['actual_faces_sha256']==r['actual_raw_wood_faces_sha256']
assert len(core.modifiers)==1 and core.modifiers[0].type=='SUBSURF' and core.modifiers[0].levels==core.modifiers[0].render_levels==1
assert core.data.attributes.get('source_axis_id') and core.data.attributes.get('living_tissue_birth')
def qdistance(q,r):return min(math.dist(tuple(q.normalized()),tuple(r.normalized())),math.dist(tuple(q.normalized()),tuple(-x for x in r.normalized())))
witness=[]
for s in r['actual_active_source_rows']:
 i,k=s['site'],s['kind'];root=scene.objects['Exact source owner %04d'%i];o=scene.objects['Exact visible source %s %04d'%(k,i)]
 assert root['source_site_id']==o['source_site_id']==i and o.parent==root
 assert root['source_parent_axis_id']==s['axis'] and o['source_variant']==s['variant']
 assert math.dist(root.location,s['location'])<2e-6 and math.dist(o.scale,[s['scale']]*3)<2e-6
 assert qdistance(root.rotation_quaternion,Vector((0,0,1)).rotation_difference(Vector(s['tangent']).normalized()))<2e-6
 assert abs(o.rotation_euler.z-s['azimuth'])<2e-6
 (l,x),(h,y)=s['wind_source_bracket'];t=(115-l)/(h-l);q0=Euler(x,'XYZ').to_quaternion();q1=Euler(y,'XYZ').to_quaternion();q=Quaternion(tuple(q0[j]*(1-t)+q1[j]*t for j in range(4)))
 assert qdistance(root.delta_rotation_quaternion,q)<2e-6
 assert not o.hide_render
 same_mesh(o,native_donors['%s:%d'%(k,s['variant'])])
 witness.append(i)
same_mesh(scene.objects['Exact source initial juvenile true leaves'],native_seed)
same_mesh(scene.objects['Exact source advancing apical vegetative bud'],native_meristem)
assert len(witness)==54 and len(set(witness))==54 and len([o for o in scene.objects if o.type=='MESH'])==57
assert {o.name for o in scene.objects if o.type=='CAMERA'}=={'Juvenile upper living leader and leaf flush','Whole young source silhouette without soil','Real lower branch collar and photosynthetic leaves'}
a.output.write_text(json.dumps({'not_whole_tree_master':True,'not_animated_lifecycle':True,'source_frame':115,'actual_native_file_sha256':sha(bpy.data.filepath),'source_proof_sha256':a.proof_sha256,'actual_wood_mesh_sha256':m['actual_vertex_float32_sha256'],'actual_wood_faces_sha256':m['actual_faces_sha256'],'actual_native_object_count':len(scene.objects),'exact_native_source_actor_ids':witness,'source_geometry_and_native_reopen_verified':True,'native_donor_raw_digests':native_donors,'render_or_visual_acceptance':False},sort_keys=True,indent=2)+'\n')
print('PASS distinct actual specimen reopen raw geometry and 54 actor transforms',flush=True)
