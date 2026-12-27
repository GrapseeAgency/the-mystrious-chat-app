"""Pure exact archival Jac living terrain formula replay. Real continuous
native ground basis/topology matches independently recovered old native
source terrain byte for byte. No native author, no claim of terrain art."""
from pathlib import Path
import ast,sys,json,hashlib,types,math
from math import sin,cos,pi
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(out):
 assert not out.exists();p=D.parents[1]/'cerrado-jacaranda-study/v2-additive-source/author_jacaranda_dry_crown_v2_reviewed.py';r=D.parents[1]/'cerrado-jacaranda-study/v2-additive-source/existing_jacaranda_axis_recipe.py';g=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/jac.json';assert sha(p)=='ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2'and sha(r)=='299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5'and sha(g)=='b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352';G=json.loads(g.read_bytes());n=ast.parse(p.read_bytes()).body;q=ast.parse(r.read_bytes()).body;assert n[149].lineno==279 and n[155].lineno==286 and q[10].lineno==11 and q[12].lineno==14
 t=ast.Module(body=q[10:13],type_ignores=[]);ast.fix_missing_locations(t);L=types.ModuleType('exact_archived_jac_ramp');exec(compile(t,str(r),'exec'),L.__dict__);t=ast.Module(body=n[149:156],type_ignores=[]);ast.fix_missing_locations(t);e={'W':2*pi,'sin':sin,'cos':cos,'L':L};exec(compile(t,str(p),'exec'),e);v=np.asarray(e['coords'],dtype='f4');f=e['faces'];c=np.asarray([j for i in f for j in i],dtype='i4');o=np.r_[0,np.cumsum([len(x)for x in f])].astype('i4');assert len(v)==3937 and len(f)==3936 and hd(v)==G['actual_original_ground_vertex_sha256']and hd(c)==G['actual_original_ground_corner_vertices_sha256']and hd(o)==G['actual_original_ground_face_offsets_sha256'] and np.array_equal(v,np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4'))
 R=dict(scope='Actual original archived Jac living source terrain radial coordinate and face formula exact pure source replay against independent recovered original native V2 terrain basis/topology. No native author or final optics.',actual_archived_artist_sha256=sha(p),actual_archived_recipe_sha256=sha(r),actual_recovered_old_terrain_source_sha256=sha(g),actual_vertices=len(v),actual_faces=len(f),actual_basis_float32_sha256=hd(v),actual_corners_sha256=hd(c),actual_offsets_sha256=hd(o),actual_pure_terrain_source_exact=True,actual_native_held=True);out.write_text(json.dumps(R,indent=2)+'\n');print(sha(out),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
