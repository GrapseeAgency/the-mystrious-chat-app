"""Root-only future native V267 exact original calyx size patch. Original
native raw open/fold geometry before and after pinned, only actual
selected original floral calyx points change (Cam outer 4 bracteoles,
Rhodo 5 minute triangle tips per bell). Original petals, inner Cam
calyx, actual old reproductive organs/pedicels, V266 local mapped
corolla fields if present, faces/material indices/slots unchanged.
No native launch, actor/clock edit, or prior source overwrite."""
import json,sys,hashlib
from pathlib import Path
from array import array
D=Path(__file__).resolve().parent;PRE=D.parent/'floral-v266-actual-petal-pigment-microanatomy-source';sys.path.insert(0,str(PRE))
from native_exact_original_petal_field_scope import read_exact
from petal_tissue_fields import ATTRS,need
from true_scale_calyx_geometry import patch,hashpos,REFERENCES
PROOF={'camellia-japonica':'c990ace6a2f65b9f973718c234125eea67fd2dac9bf4ccd1891f60f83e9fe989','rhododendron-arboreum':'56abdcd25c282f18dfcbbfc5017eed9e43ba785b6c6fcfff4e2fa869bb87f647'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fields(mesh,expected):
 a=set(k for k in ATTRS if mesh.attributes.get(k)is not None);need(not a or a==set(ATTRS),'actual previous V266 native corolla field scope incomplete');r={}
 for n in a:
  attr=mesh.attributes[n];k=ATTRS[n];need(attr.domain=='POINT'and attr.data_type==('FLOAT_VECTOR'if k==3 else'FLOAT'),'actual previous true native petal mapped field type differs');b=array('f',[0.])*(k*len(mesh.vertices));attr.data.foreach_get('vector'if k==3 else'value',b);r[n]=hashlib.sha256(memoryview(b).cast('B')).hexdigest()
 need(not r or r==expected,'actual exact prior V266 original corolla fields differ from actual immutable source field ledger');return r
def scope(bpy,slug,names,stage,verify_only=False):
 need(slug in PROOF and len(names)==len(set(names)) and 0<len(names)<=8,'exact selected prior native flower donor scope only');p=D/f'v267-actual-native-{slug}-calyx-source-proof.json';need(sha(p)==PROOF[slug],'actual exact source calyx patch proof differs');doc=json.loads(p.read_text());need(doc['species']==slug and doc['actual_exact_original_native_flower_donor_count']==8 and doc['actual_all_noncalyx_original_native_open_and_fold_points_exact']and doc['actual_original_material_and_polygon_source_retained'],'actual exact prior calyx source proof scope differs')
 ledger={r['actual_native_original_flower_donor_name']:r for r in doc['actual_corrected_existing_calyx_raw_source_mesh_ledger']};need(set(names)<=set(ledger),'exact original native named flower meshes unavailable in source ledger')
 receipts=[]
 for i,n in enumerate(names):
  w=ledger[n];q=w['actual_corrected_species_calyx_patch'];pin=w['actual_exact_original_geometry_topology_and_material_identity'];after_pin={**pin,'actual_native_raw_position_sha256':q['actual_new_calyx_only_open_position_sha256'],'actual_native_raw_closed_bud_position_sha256':q['actual_new_calyx_only_fold_position_sha256']};m=bpy.data.meshes.get(n);need(m is not None,'actual original native flower mesh missing');field=fields(m,w['actual_protected_original_finite_petal_surface_source_field_sha256'])
  if verify_only:
   b0,pos,closed,faces,mi=read_exact(m,after_pin);need(m.get('v267_actual_species_calyx_source_sha256')==PROOF[slug] and m.get('v267_actual_true_existing_calyx_only_point_count')==q['actual_exact_changed_calyx_only_point_count'],'actual exact saved native calyx source provenance missing');need(all(tuple(co)==pos[j]==closed[j]for j,co in q['actual_exact_local_calyx_source_point_edits']),'actual independent native local corrected calyx point differs')
  else:
   b0,pos,closed,faces,mi=read_exact(m,pin);M={k:j for j,k in enumerate(pin['actual_native_mesh_material_slots'])};r=patch(slug,q['actual_source_flower_variant'],pos,closed,faces,mi,M);need(r==q,'actual true calyx patch differs from exact prior raw native source')
   npos=list(pos);nfold=list(closed)
   for j,co in q['actual_exact_local_calyx_source_point_edits']:npos[j]=tuple(co);nfold[j]=tuple(co)
   a=array('f',(v for t in npos for v in t));b=array('f',(v for t in nfold for v in t));m.vertices.foreach_set('co',a);m.attributes['closed_bud_position'].data.foreach_set('vector',b);m.update()
   read_exact(m,after_pin);need(field==fields(m,w['actual_protected_original_finite_petal_surface_source_field_sha256']),'actual original V266 mapped corolla tissue fields changed')
   m['v267_actual_species_calyx_source_sha256']=PROOF[slug];m['v267_actual_true_existing_calyx_only_point_count']=q['actual_exact_changed_calyx_only_point_count']
  receipts.append(dict(actual_native_corrected_flower_donor=n,actual_original_calibrated_calyx_only_point_count=q['actual_exact_changed_calyx_only_point_count'],actual_previous_native_original_raw_position_sha256=pin['actual_native_raw_position_sha256'],actual_native_corrected_raw_open_position_sha256=after_pin['actual_native_raw_position_sha256'],actual_native_corrected_raw_fold_position_sha256=after_pin['actual_native_raw_closed_bud_position_sha256'],actual_original_material_topology_exact=True,actual_original_other_geometry_exact=True,actual_existing_V266_mapped_corolla_fields_exact=field))
  stage('actual_species_native_exact_calyx_geometry_scope',mesh=i+1,donor_count=len(names),verify_only=verify_only)
 need(sha(p)==PROOF[slug],'actual exact unchanged source proof differs')
 return dict(species=slug,actual_native_original_flower_donor_mesh_scope=names,actual_exact_calibrated_physical_calyx_change_readback=receipts,actual_native_total_existing_calyx_only_point_count=sum(r['actual_original_calibrated_calyx_only_point_count']for r in receipts),actual_original_corolla_and_reproductive_geometry_open_and_fold_unchanged=True,actual_native_original_topology_material_and_actor_calendar_unchanged=True,actual_native_independent_readback_scope=verify_only,actual_native_required_optical_review_pending=True)
