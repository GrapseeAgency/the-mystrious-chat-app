"""Pure source macro donor scope and exact material block proof, no Blender."""
import argparse,ast,pathlib,importlib.util,math,types,sys,re,hashlib,json
p=argparse.ArgumentParser();p.add_argument('engine',type=pathlib.Path);p.add_argument('macro',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
stub=load('vector_stub',a.vector_stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.engine));import plant_graph as pg,organs
s=a.macro.read_text();ast.parse(s);src=(a.engine/'author.py').read_text();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',src))}
cfg,axes,sites=pg.graph('camellia-japonica');i,q=next((i,q)for i,q in enumerate(sites)if q['flower']and q['variant']==3)
fol,L=organs.foliage_geo(False,cfg,q['variant'],M);bud=organs.bud_geo(False,cfg,q['variant'],M)
assert src[src.index('materials=[];M={}'):src.index('stage("materials_ready"')] in s
r={'source_only':True,'native_author_not_run':True,'not_master_or_lifecycle':True,'actual_source_site_id':i,'actual_source_axis_id':q['axis'],'actual_source_variant':q['variant'],'actual_source_phase':q['phase'],'foliage_vertices':len(fol.v),'foliage_faces':len(fol.f),'foliage_actual_blades':fol.leaf_count,'bud_vertices':len(bud.v),'bud_faces':len(bud.f),'actual_closed_perules':len(bud.cam_bud_scale_groups),'exact_full_author_local_bud_xyz_m':[.002,0,L*.9],'exact_full_author_bud_euler':[.20*math.sin(q['phase']*2*math.pi),.50*math.cos(q['phase']*2*math.pi),q['phase']*2*math.pi],'macro_author_sha256':sha(a.macro),'engine_organs_sha256':sha(a.engine/'organs.py'),'engine_author_sha256':sha(a.engine/'author.py'),'expected_native_scene_objects':7}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
