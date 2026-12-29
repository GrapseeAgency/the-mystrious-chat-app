"""Source geometry helper only, no launch/entry point. Parent native author
must bind the exact independently stocked mature master, verify inherited
pre/post state (collection temporarily absent), and root-only native permit.
New prospective complete physical compound identities only; no original
clock or continuous morphology claim. Exact old material slots required.
"""
import hashlib,json
from pathlib import Path
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
PINS={'silk':('dec29-silk-sixteen-complete-new-shoot-growth-assembly-v1','silk-sixteen-complete-new-shoot-growth-assembly','5dd601419254686c90a640f28ae96de425f34c451fb029c99a248c2645a9dc02','63fe61e2eb2280c79d977a83ed38badcb9c65ef4678cce3221317e28cf40c8af',16,16,2850,3), 'jac':('dec29-jac-six-complete-new-shoot-growth-assembly-v1','jac-six-complete-new-shoot-growth-assembly','13fcd5ccb3632d866e9c61649053f05d423c4d0833be88af62f4dce6809c788e','bcf3c7e8add3e1b644883cd36bdd6707f48f1ad838725a085fef5123faae8d1b',6,12,5304,2)}
G=('dec29-silk-mature-dense-near-field-patchy-herbaceous-habitat-v1','fresh-silk-mature-dense-near-field-patchy-herbaceous-habitat','478c60494a408038862f76b4722dd281ed0528f61514e59fd1cc31e52841bd60','4a7084a7d9fc70badf378f371881ff9e080a5b9e74831689c15f1754b4135478')
ATTR={'color_linear':'Actual bark linear pigment','roughness':'Actual bark roughness','relief_m':'Actual bark relief cap metres','old_cortex_weight':'Actual old woody cortex amount','above_grade_m':'Actual wood above local soil metres'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def source(folder,stem,rs,ars):
 p=need(D/folder/(stem+'-receipt.json'),rs);a=need(D/folder/(stem+'.npz'),ars);j=json.loads(p.read_bytes());z=dict(np.load(a,allow_pickle=False));assert j['actual_archive_sha256']==ars
 for p,h in j['source_hashes'].items():need(R/p,h)
 for k,v in z.items():assert hd(v)==j['actual_array_hashes'][k]
 return j,z
def packed_mesh(name,V,F,mats,col):
 # Constant triangle topology. Bulk foreach avoids millions of Python
 # coordinate tuples and preserves exact original source triangle order.
 assert V.dtype==np.float32 and F.ndim==2 and F.shape[1]==3 and F.min()>=0 and F.max()<len(V) and len(mats)>0
 m=bpy.data.meshes.new(name);m.vertices.add(len(V));m.vertices.foreach_set('co',V.reshape(-1));m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.astype('i4').reshape(-1));m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4'));m.polygons.foreach_set('loop_total',np.full(len(F),3,'i4'));m.update(calc_edges=True);assert not m.validate(verbose=False,clean_customdata=False),'invalid source mesh would mutate checked geometry';m.update(calc_edges=True)
 for a in mats:m.materials.append(a)
 o=bpy.data.objects.new(name,m);col.objects.link(o);return o
def exact(o,V,F):
 m=o.data;x=np.empty(V.size,'f4');m.vertices.foreach_get('co',x);k=np.empty(F.size,'i4');m.loops.foreach_get('vertex_index',k);p=np.empty(len(F),'i4');m.polygons.foreach_get('loop_start',p);t=np.empty(len(F),'i4');m.polygons.foreach_get('loop_total',t);assert np.array_equal(x.reshape(V.shape),V)and np.array_equal(k.reshape(F.shape),F)and np.array_equal(p,np.arange(0,F.size,3,dtype='i4'))and np.all(t==3)
def setfield(mesh,name,v,color=False):
 if color:
  v=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');a=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
 else:a=mesh.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',v.astype('f4'))
def checkfield(mesh,name,v,color=False):
 if color:
  v=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');a=mesh.color_attributes[name];k=np.empty(v.size,'f4');a.data.foreach_get('color',k);assert np.array_equal(k.reshape(v.shape),v)
 else:a=mesh.attributes[name];k=np.empty(len(v),'f4');a.data.foreach_get('value',k);assert np.array_equal(k,v.astype('f4'))
def add_crown(s,col,woodmat,leafmats,woodattrs=None):
 """Use exact stocked old undifferentiated original donor palette for
 new juvenile source, not mature actor multiplier material inheritance.
 Child paths only; caller binds original stock and stash collection."""
 pin=PINS[s];j,z=source(*pin[:4]);assert len(j['actual_rows'])==pin[4];assert len(leafmats)>=4;attrs=woodattrs or ATTR;stems=[];leaves=[]
 for row in j['actual_rows']:
  i=row['prospective_new_shoot_at_original_source_leaf_actor'];pref=f'actor_{i:04d}';name=f'{s} | new genuine axillary stem at historical actor {i:04d}';o=packed_mesh(name,z[pref+'_new_branch_vertices'],z[pref+'_new_branch_triangles'],[woodmat],col)
  for k,a in attrs.items():setfield(o.data,a,z[pref+'_new_branch_'+k],k=='color_linear')
  for p in o.data.polygons:p.use_smooth=True
  stems.append((o,pref))
  for side in (('',)if s=='silk' else ('_side_0','_side_1')):
   tag=pref+side;name=f'{s} | new complete physical compound {i:04d}{side}';V=z[tag+'_new_compound_world_shapes'];F=z[tag+'_new_compound_triangles'];mat=z[tag+'_new_compound_material_indices'];assert len(V)==pin[7]and mat.max()<len(leafmats);o=packed_mesh(name,V[-1],F,leafmats,col);o.data.polygons.foreach_set('material_index',mat.astype('i4'));o['Scope']='New biological candidate at genuine source node, old historical clock not claimed';o['Stored verified morphology count']=len(V);o['Opening shape custody']='Earlier source morphology in exact NPZ, not falsely interpolated native breathing';leaves.append((o,tag))
 assert (len(stems),len(leaves))==pin[4:6];return j,z,stems,leaves
def verify_crown(s,col,j,z,woodmat,leafmats,woodattrs=None):
 pin=PINS[s];attrs=woodattrs or ATTR;stems=[];leaves=[]
 for row in j['actual_rows']:
  i=row['prospective_new_shoot_at_original_source_leaf_actor'];pref=f'actor_{i:04d}';name=f'{s} | new genuine axillary stem at historical actor {i:04d}';o=col.objects[name];exact(o,z[pref+'_new_branch_vertices'],z[pref+'_new_branch_triangles']);assert list(o.data.materials)==[woodmat]and all(p.use_smooth for p in o.data.polygons)
  for k,a in attrs.items():checkfield(o.data,a,z[pref+'_new_branch_'+k],k=='color_linear')
  stems.append(pref)
  for side in (('',)if s=='silk' else ('_side_0','_side_1')):
   tag=pref+side;o=col.objects[f'{s} | new complete physical compound {i:04d}{side}'];exact(o,z[tag+'_new_compound_world_shapes'][-1],z[tag+'_new_compound_triangles']);m=np.empty(len(o.data.polygons),'i4');o.data.polygons.foreach_get('material_index',m);assert np.array_equal(m,z[tag+'_new_compound_material_indices'])and list(o.data.materials)==list(leafmats);leaves.append((tag,hd(z[tag+'_new_compound_world_shapes'][-1])))
 assert(len(stems),len(leaves))==pin[4:6];return dict(actual_new_stems=stems,actual_new_compound_final_shape_hashes=leaves,actual_unchanged_old_actor_count=pin[6],actual_all_new_source_geometry_exact=True,actual_current_only_no_continuous_clock_claim=True)
def add_silk_dense_grass(col,grassmat,green_name):
 j,z=source(*G);assert j['actual_source_pass']and j['actual_blade_count']==14255 and j['actual_additional_tuft_count']==2600 and int(z['source_frames'][0])==451
 o=packed_mesh('Additional 14255 true near-field rooted Albizia habitat blades',z['actual_grass_vertices'][0],z['actual_grass_triangles'],[grassmat],col);setfield(o.data,green_name,np.repeat(z['actual_grass_green_factor'][0],28));return j,z,o
def verify_silk_dense_grass(col,j,z,grassmat,green_name):
 o=col.objects['Additional 14255 true near-field rooted Albizia habitat blades'];exact(o,z['actual_grass_vertices'][0],z['actual_grass_triangles']);checkfield(o.data,green_name,np.repeat(z['actual_grass_green_factor'][0],28));assert list(o.data.materials)==[grassmat]and j['actual_blade_count']==14255;return dict(actual_new_grass_count=14255,actual_old_grass_count_preserved=8378,actual_new_grass_source_exact=True)
