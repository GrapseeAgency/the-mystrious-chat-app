"""Root-only additive actual finite original corolla tissue fields.
All original saved-native open/closed geometry/topology/material slots
matched before and after point field authoring. Shared native material
mapping is exact-zero on noncorolla unannotated meshes. Donor count is
explicit; native author and independent reopened scope separate. No
native launch, opaque transfer, or global lifecycle/actor modification."""
import hashlib,json,sys
from array import array
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'floral-v265-actual-leaf-surface-microanatomy-source'))
from raw_native_leaf_surface_fields import mesh_bytes
from petal_tissue_fields import MASK,UV,METRIC,CROSS,ATTRS,REFERENCES,actual_fields,fhash,need
from native_petal_tissue_shader import apply_materials
PROOFS={'camellia-japonica':'e530a93c26c95d3480e6ee9a20fd893507388ecac28881627fdbcf086dad0600','rhododendron-arboreum':'4b06c4d53cc1692e24b43f1881a95433f4e90d8687033053ebf801ba737559b1'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fold(mesh,pin):
 n=len(mesh.vertices);attr=mesh.attributes.get('closed_bud_position');need(attr is not None and attr.domain=='POINT'and attr.data_type=='FLOAT_VECTOR'and len(attr.data)==n,'exact old native genuine folded corolla position missing');data=array('f',[0.])*(3*n);attr.data.foreach_get('vector',data);h=hashlib.sha256(memoryview(data).cast('B')).hexdigest();need(h==pin['actual_native_raw_closed_bud_position_sha256'],'exact old actual native corolla fold data differs')
 return h,list(zip(data[0::3],data[1::3],data[2::3]))
def read_exact(mesh,pin):
 base,pos,faces,mi=mesh_bytes(mesh,pin);h,closed=fold(mesh,pin);return dict(**base,actual_native_raw_closed_bud_position_sha256=h),pos,closed,faces,mi
def scope(bpy,slug,names,stage,verify_only=False):
 need(slug in PROOFS and isinstance(names,(tuple,list)) and 0<len(names)<=8 and len(names)==len(set(names)),'exact previous native bounded original flower mesh scope required')
 p=D/f'v266-actual-native-{slug}-petal-tissue-source-proof.json';need(sha(p)==PROOFS[slug],'actual raw native precise petal source ledger differs')
 doc=json.loads(p.read_text());need(doc['actual_native_original_exact_raw_geometry_and_fold_source']and doc['actual_old_geometry_material_actor_and_clock_unchanged'] and doc['species']==slug and doc['actual_original_eight_blossom_donors']==8,'actual exact prior raw tissue proof provenance differs')
 ledger={r['actual_native_mesh_name']:r for r in doc['actual_raw_named_flower_donor_and_field_ledger']};need(set(names)<=set(ledger),'actual selected existing finite original flower number absent')
 rows=[]
 for i,name in enumerate(names):
  w=ledger[name];pin=w['actual_original_raw_geometry'];m=bpy.data.meshes.get(name);need(m is not None,'actual old exact floral donor missing');before,pos,closed,faces,mi=read_exact(m,pin);M={n:j for j,n in enumerate(pin['actual_native_mesh_material_slots'])};fs,rec=actual_fields(slug,w['original_variant'],pos,closed,faces,mi,M)
  expected=w['actual_metric_tissue_fields_sha256'];need(fhash(fs)==expected and rec==w['actual_native_finite_shell_receipt'],'actual native original tissue coordinates differ from independent raw mesh proof')
  out={}
  for key,source in fs.items():
   n=ATTRS[key];typ='FLOAT_VECTOR'if n==3 else'FLOAT';prop='vector'if n==3 else'value';attr=m.attributes.get(key)
   if verify_only:need(attr is not None and attr.data_type==typ and attr.domain=='POINT'and len(attr.data)==len(m.vertices),'actual independent stored finite petal field missing')
   else:
    need(attr is None,'actual existing native finite petal attribute already edited');attr=m.attributes.new(key,typ,'POINT');attr.data.foreach_set(prop,source)
   back=array('f',[0.])*(n*len(m.vertices));attr.data.foreach_get(prop,back);need(source==back,'actual native point field float32 readback differs');out[key]=hashlib.sha256(memoryview(back).cast('B')).hexdigest()
  need(out==expected and read_exact(m,pin)[0]==before,'actual original source open/folded geometry or material faces edited')
  if verify_only:need(m.get('v266_actual_raw_petal_fields_verified')and m.get('v266_source_exact_petal_proof_sha256')==PROOFS[slug],'actual independently saved finite tissue provenance metadata missing')
  else:m['v266_actual_raw_petal_fields_verified']=True;m['v266_source_exact_petal_proof_sha256']=PROOFS[slug]
  rows.append(dict(actual_named_original_finite_native_flower_mesh=name,actual_original_open_raw_sha256=before['actual_native_raw_position_sha256'],actual_original_folded_raw_sha256=before['actual_native_raw_closed_bud_position_sha256'],actual_original_corolla_finite_point_count=rec['actual_original_corolla_vertex_count'],actual_original_fold_motion_and_material_face_ids_untouched=True,actual_native_point_field_readback_sha256=out,actual_native_finite_corolla_count=len(rec['real_native_shells'])))
  stage('actual_native_original_petal_field_scope',mesh=i+1,donor_count=len(names),verify_only=verify_only)
 mat=apply_materials(bpy,slug,verify_only=verify_only);need(sha(p)==PROOFS[slug],'exact original raw tissue proof changed')
 return dict(species=slug,actual_native_original_flower_mesh_scope=names,actual_native_original_finite_readback_scope_count=len(rows),actual_full8_original_flower_scope=len(rows)==8,actual_original_geometry_and_fold_unchanged=True,actual_native_tissue_fields=rows,actual_native_material_scope=mat,actual_read_only_independent_saved_native_field_scope=verify_only,actual_root_native_optical_review_pending=True)
