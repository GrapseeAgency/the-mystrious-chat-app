"""Root-only helper; no entrypoint or native launch. Actual mature living
subordinate shafts and complete historical adult donor anatomy, generic
physically rooted broadleaf understory. Parent must pin exact stocked
V5 taper/cork, verify full inherited state with this collection detached.
No empirical growth clock or full artistic acceptance claim."""
import json,hashlib,importlib.util
from pathlib import Path
import numpy as np,bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
def need(p,h):
 with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 assert not p.is_symlink();return p
s=importlib.util.spec_from_file_location('silk_existing_geometry_helpers',need(D/'native_dec29_silk_jac_qualified_whole_crown_child_geometry_v2.py','59d0d6c30501fbe4008304fea020c8443b49aae6d2c406bcd88fe06fb2b7153a'));H=importlib.util.module_from_spec(s);s.loader.exec_module(H)
P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a')
G=('dec29-silk-actual-rooted-broadleaf-understory-v3','silk-actual-rooted-broadleaf-understory','6232d03c100bbab79854dff6e085642295b8b537d5f937a960fd1ef6e008619a','9775ca12286783e17111d633107270a142168d668e327081dea84e51c57866dc')
B0=('dec29-silk-actual-mature-subordinate-branch-full-compounds-v2','silk-actual-mature-subordinate-branch-full-compounds','e47eaf11ae12d23362fee2336af06e58eaddb71f214bf96cdc812741a1d8cf8b','6a440c82223e21c842b7185fcfdd1cf506723300d1a13b4d015cadee23cdbce1')
COL='Albizia actual mature subordinate and broadleaf habitat';GR='350 rooted broadleaf rosettes with 1770 true leaves';GM='Albizia generic herbaceous broadleaf pigment';GA='Actual broadleaf linear color'
def data(pins):
 g,G0=H.source(*G);assert g['actual_source_pass'] and g['actual_source_selected_plant_count']==350 and g['actual_source_selected_leaf_count']==1770 and g['actual_peer_rejected_plant_count']==0 and list(G0['actual_source_frames'])==[451,553,650,738,840]
 z0=[];P0=dict(np.load(P,allow_pickle=False));ids=set()
 for pin in (B0,)+tuple(pins):
  j,z=H.source(*pin);assert j['actual_source_pass']and j['actual_qualified_full_new_adult_compounds']==2*j['actual_qualified_complete_new_mature_subordinate_branches']
  for row in j['actual_rows']:
   i=row.get('prospective_new_dormant_source_bud_id',row.get('existing_actual_source_old_leaf_actor'));assert i is not None and i not in ids;ids.add(i)
   pref=f'actor_{i:04d}';V=z[pref+'_new_branch_vertices'];F=z[pref+'_new_branch_triangles'];assert len(row['actual_mature_adult_compounds'])==2
   leaves=[]
   for l in row['actual_mature_adult_compounds']:
    k=l['actual_adult_donor_variant'];tag=f'donor_{k}';v=P0[tag+'_root_vertices'].astype('f8').copy();q=P0[tag+'_root_adaptive_vertex_indices'];c=v[int(P0[tag+'_root_center_vertex_index'])];v[q]=c+(v[q]-c)*l['actual_adaptive_root_ratio'];D0=P0[tag+'_distal_vertices'];basis=np.asarray(l['actual_source_basis_f64']);loc=np.asarray(l['actual_source_location_f64']);M=np.eye(4);M[:3,:3]=basis;M[:3,3]=loc
    rf=P0[tag+'_root_triangles'];df=P0[tag+'_distal_triangles'];assert H.hd((v@basis.T+loc).astype('f4'))==l['actual_root_world_sha256'] and H.hd((D0.astype('f8')@basis.T+loc).astype('f4'))==l['actual_distal_world_sha256'] and H.hd(rf)==l['actual_root_faces_sha256'] and H.hd(df)==l['actual_distal_faces_sha256']
    leaves.append((k,v.astype('f4'),rf,D0,df,M,P0[tag+'_root_material_indices'],P0[tag+'_distal_material_indices']))
   z0.append((i,row,V,F,leaves))
 return g,G0,z0
def mat():
 m=bpy.data.materials.new(GM);assert m.name==GM;m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF');a=t.nodes.new('ShaderNodeAttribute');a.attribute_name=GA;t.links.new(a.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.69;return m
def add(d,wood,greens):
 g,G0,z=d;S=bpy.context.scene;C=bpy.data.collections.new(COL);S.collection.children.link(C);assert C.name==COL;gob=H.packed_mesh(GR,G0['actual_broadleaf_vertices'][0],G0['actual_broadleaf_triangles'],[mat()],C);H.setfield(gob.data,GA,G0['actual_broadleaf_color_linear'][0],True)
 meshes={}
 for i,row,V,F,leaves in z:
  o=H.packed_mesh(f'Actual mature subordinate {i}',V,F,[wood],C);o['Prospective physical source only']=True;o.data.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
  for j,(k,v,rf,x,df,M,rm,dm) in enumerate(leaves):
   a=H.packed_mesh(f'Actual adult root {i} {j}',v,rf,greens,C);a.data.polygons.foreach_set('material_index',rm.astype('i4'));a.matrix_world=Matrix(M)
   name=f'Actual adult compound {i} {j}'
   if k not in meshes:
    b=H.packed_mesh(name,x,df,greens,C);b.data.polygons.foreach_set('material_index',dm.astype('i4'));meshes[k]=b.data
   else:b=bpy.data.objects.new(name,meshes[k]);C.objects.link(b)
   b.matrix_world=Matrix(M)
 bpy.context.view_layer.update();return C
def verify(d,wood,greens):
 g,G0,z=d;C=bpy.data.collections[COL];assert len(C.objects)==1+5*len(z);o=C.objects[GR];H.exact(o,G0['actual_broadleaf_vertices'][0],G0['actual_broadleaf_triangles']);H.checkfield(o.data,GA,G0['actual_broadleaf_color_linear'][0],True);assert o.data.materials[0].name==GM and o.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].is_linked
 meshes={};err=0.
 for i,row,V,F,leaves in z:
  o=C.objects[f'Actual mature subordinate {i}'];H.exact(o,V,F);assert list(o.data.materials)==[wood]and all(x.use_smooth for x in o.data.polygons)
  for j,(k,v,rf,x,df,M,rm,dm)in enumerate(leaves):
   a=C.objects[f'Actual adult root {i} {j}'];b=C.objects[f'Actual adult compound {i} {j}'];H.exact(a,v,rf)
   if k not in meshes:H.exact(b,x,df);meshes[k]=b.data
   assert b.data==meshes[k] and list(a.data.materials)==list(b.data.materials)==list(greens)
   for o,q in ((a,rm),(b,dm)):
    t=np.empty(len(q),'i4');o.data.polygons.foreach_get('material_index',t);assert np.array_equal(t,q);err=max(err,float(np.max(abs(np.asarray(o.matrix_world,dtype='f8')-M))))
 assert err<3e-6
 return dict(actual_new_subordinate_biological_shafts=len(z),actual_new_complete_adult_compounds=2*len(z),actual_new_exact_shared_distal_donors=len(meshes),actual_native_source_pose_max_abs_error=err,actual_generic_understory_rosettes=350,actual_generic_understory_leaves=1770,actual_exact_current_date_only=True)
