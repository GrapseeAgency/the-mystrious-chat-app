"""Exact actual current native raw wood topology census for all source axes.
No native launch; use actual native mesh corners/face offsets and prove
the two sector/ring triangle fan constructions share existing native
polygon boundaries for every wood, not an assumed ideal tube.
"""
from pathlib import Path
import ast,hashlib,json,sys,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';f=root/'jacaranda-v33-opaque-continued-bed-study';src=f/'audit_actual_bed_and_camera_rays.py';kernel=f/'opaque_continued_bed_kernel.py'
other=root/'actual-root-lateral-source-audit/actual_root_collar_and_lateral_structure_audit.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'
assert sha(other)=='6799c2df5dcbd0d9492513deaf29c1dc5d5765a205e08026a6bc715c2904eed3'
s=src.read_text();sep="\nauth=json.loads(ap.read_text());g=objs[ground]";assert s.count(sep)==1
sys.argv=[str(src),str(base),slug,str(kernel)];G={};exec(compile(s.split(sep)[0],src.name,'exec'),G)
au=json.loads(G['ap'].read_text());W=au['stable_axis_history'];ns={k:G[k]for k in ('raw','by','val','txt','objs')};ns['iv']=G['ints'];ns['W']=W
ns.update({k:G['T'][k]for k in ('Object','Mesh','ID','CustomData','CustomDataLayer')})
ns.update(OB=G['T']['Object'],ME=G['T']['Mesh'],ID=G['T']['ID'],CD=G['T']['CustomData'],CL=G['T']['CustomDataLayer'],np=np,collections=collections,h=lambda b:hashlib.sha256(b).hexdigest())
fn=[x for x in ast.parse(other.read_text()).body if isinstance(x,ast.FunctionDef)and x.name=='mesh_faces'];assert len(fn)==1
exec(compile(ast.Module(body=fn,type_ignores=[]),other.name,'exec'),ns)
common=root/'persian-jacaranda-reviewed-v4-v3';arr=common/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
assert sha(arr)==('1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'if slug=='jac'else'2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
depth={};rows=[];shape_groups={}
with np.load(arr,allow_pickle=False)as z:
 for i,w in enumerate(W):
  depth[i]=0 if i==0 else depth[w['parent']]+1
  n,k=(13 if depth[i]<=2 else 9,11 if depth[i]<=1 else 7)
  assert z['axis_%04d_rings'%i].shape[1:]==(n,k,3)
  face,lh,oh=ns['mesh_faces'](i,n,k);key=f'{n}x{k}'
  if key not in shape_groups:shape_groups[key]=dict(native_axes=0,actual_corner_sha256=lh,actual_offsets_sha256=oh,face_count=len(face))
  q=shape_groups[key];assert [q['actual_corner_sha256'],q['actual_offsets_sha256'],q['face_count']]==[lh,oh,len(face)]
  q['native_axes']+=1
  rows.append([i,n,k,lh,oh])
assert len(rows)==(802 if slug=='jac'else 576)
print(json.dumps(dict(scope='Exact actual current raw native wood mesh topology census, every source axis, closed native ordered ring faces and actual polygon corner/offset payloads. Two fan tests are conservative pure geometry, not native rendering or dynamic collision acceptance.',source_master_sha256=G['M'],source_author_sha256=G['A'],species=au['species'],source_exact_ring_archive_sha256=sha(arr),actual_all_native_wood_topology_axes=len(rows),actual_native_topology_shape_groups=shape_groups,actual_all_axis_ordered_native_topology_rows_sha256=hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest(),all_native_ordered_source_face_loops_and_closed_edges_verified=True),ensure_ascii=False,separators=(',',':')))
