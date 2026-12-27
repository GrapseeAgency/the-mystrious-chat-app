"""Light actual Camellia source soil grid/data lookup validation.
No wood skin shape dates, native images or shader evaluation."""
import argparse,hashlib,json,math,pathlib,importlib.util,sys,types,struct
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in old if old[n]!=new[n]]==['author.py'] and set(new)-set(old)=={'camellia_grade_contact.py'}
s=(a.candidate/'author.py').read_text().replace('from camellia_grade_contact import refine_camellia_grade_contact\n','').replace('\nif not rho:refine_camellia_grade_contact(bpy,materials,M,color,cfg,terrain_model,mesh_grade)','')
assert s==(a.base/'author.py').read_text()
spec=importlib.util.spec_from_file_location('stub',a.stub);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);mu=types.ModuleType('mathutils');mu.Vector=m.Vector;sys.modules['mathutils']=mu
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from camellia_grade_contact import cam_grade_samples,cam_contact_source_masks
cfg,axes,sites=graph('camellia-japonica');terrain=RootTerrain(cfg,axes);g=terrain.grid();grade=MeshGrade(g,[(x,y,terrain.height(x,y))for x in g for y in g])
inner,rgba=cam_grade_samples(cfg,terrain,grade);N=len(inner);extent=inner[-1];b=cfg['base_radius']
# float32 image data contract, not native image packed precision readback.
rgba32=struct.unpack('<%df'%len(rgba),struct.pack('<%df'%len(rgba),*rgba))
def tex(x,y):
 def pix(z):return max(0.,min(N-1,z*(N-1)/(2*extent)+.5*(N-1)))
 u,v=pix(x),pix(y);i,j=min(N-2,int(u)),min(N-2,int(v));du,dv=u-i,v-j
 a,b0,c,d=(rgba32[4*(j*N+i)],rgba32[4*(j*N+i+1)],rgba32[4*((j+1)*N+i+1)],rgba32[4*((j+1)*N+i)])
 return ((1-du)*(1-dv)*a+du*(1-dv)*b0+du*dv*c+(1-du)*dv*d-.5)*.1
noderr=0.;interp=0.;samples=0;maskmax=0.
for x in inner:
 for y in inner:noderr=max(noderr,abs(tex(x,y)-grade.low(x,y)))
for i in range(64):
 for j in range(64):
  for u,v in ((.2,.2),(.2,.8),(.5,.5),(.8,.2),(.8,.8)):
   x=inner[i]*(1-u)+inner[i+1]*u;y=inner[j]*(1-v)+inner[j+1]*v;z=tex(x,y);lo,hi=grade.pair(x,y)
   interp=max(interp,abs(z-lo),abs(z-hi));samples+=1
   maskmax=max(maskmax,cam_contact_source_masks(z-lo,.5,math.hypot(x,y),b))
assert noderr<1.e-7 and interp<.001
for grain in (0.,.5,1.):
 assert cam_contact_source_masks(.071,grain,0,b)==0.
 assert cam_contact_source_masks(0,grain,4*b,b)==0.
 assert .6<=cam_contact_source_masks(0,grain,0,b)<=1.
r={'source_only':True,'native_image_pack_or_optical_acceptance':False,'prior_author_exact_after_new_import_call_removal':True,'actual_original_grade_grid_nodes':len(g)**2,'actual_embedded_data_grid_nodes':N*N,'encoded_float32_data_bytes':len(rgba32)*4,'actual_grade_node_max_error_m':noderr,'actual_grade_bilinear_vs_both_triangle_max_error_m':interp,'actual_triangle_compare_samples':samples,'max_modeled_contact_mask':maskmax,'no_wood_shape_dates':True,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k!='source_sha256'})
