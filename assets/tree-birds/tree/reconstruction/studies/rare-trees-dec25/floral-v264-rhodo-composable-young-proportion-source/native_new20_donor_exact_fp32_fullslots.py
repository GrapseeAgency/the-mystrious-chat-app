"""New native donor geometry did not exist in prior source. Independently
validated exact pure geometry source remains pinned; actual Blender
mathutils binary32 new generator and actual new native Mesh coordinates
must match raw bytes exactly. Exact original source topology/material
indices, same material lineage, and pure-to-native diagnostic numerical
difference checked. No approximation of any previously saved native
donor identity, no modification or native launch by worker."""
import json,math,hashlib,sys,struct
from array import array
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'v26421-exact-new20-complete-actual-native-slot-pure-donor-source-contract.json';PIN='53ac8c4f8f31f0d75a0b7fe8a98e76d4fb600e12e90a91a9a5b656e15a11e701';OLDPIN='05978a5ae779d8a39d275df4cdb08a40209065450ab1a3ac1f0f7773b469a461'
def need(v,s):
 if not v:raise RuntimeError(s)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def ledger(M):
 need(sha(P)==PIN,'exact pure new native donor source geometry closure differs');doc=json.loads(P.read_text())
 need(doc['species']=='rhododendron-arboreum'and doc['actual_previous_independent_raw_native_body_and_new_seat_source_sha256']==OLDPIN and doc['actual_source_exact_pure_geometry_donor_count']==20 and doc['actual_original_species_material_index_ledger']==M and len(M)==44 and M['soil']==36 and doc['actual_full_material_index_order_matches_original_raw_native_slots_exact'] and doc['actual_original_pure_new20_leaf_geometry_and_all_leaf_used_material_indices_unchanged'] and doc['actual_actual_original_raw_native_material_slot_ledger_sha256']=='fa513f9adbc908bf38068b1034b601f68d69cecc9bdbea69ac3cd57dcc5dfc36' and doc['actual_native_not_yet_authored'],'actual true new20 prior pure source donor proof differs')
 rows={a['node']:a for a in doc['actual_exact_finite_new_leaf_source_rows']};need(len(rows)==20,'actual distinct new20 source node count mismatch');return rows
def actual_new_native_donor(mesh,g,n,x,M,row):
 need(sys.byteorder=='little'and row['node']==n['id'] and row['actual_exact_new_node_source_sha256']==dig(n)and row['actual_source_candidate_valid_physical_bark_receipt_sha256']==dig(x),'actual same true source new fixed leaf identity or earlier body ground seat proof changed')
 pure=row['actual_source_original_pure_coordinates'];need(dig([pure,g.f,g.mi])==x['actual_new_finite_true_leaf_donor_sha256']==row['actual_source_original_pure_geometry_sha256'] and dig(g.f)==row['actual_source_original_exact_topology_sha256']and dig(g.mi)==row['actual_source_original_exact_face_material_sha256'] and len(pure)==len(g.v)==len(mesh.vertices)==row['actual_source_finite_leaf_vertex_count']and len(g.f)==len(mesh.polygons)==row['actual_source_finite_leaf_face_count'],'actual original pure exact source topology/material/finite geometry provenance mismatch')
 # Same newly instantiated native generator output -> raw saved Mesh.
 # Raw float32 coordinates exact. Previous pure computation independently
 # retained for source geometry and machine-rounding difference only.
 native=array('f',[0.])*(3*len(g.v));mesh.vertices.foreach_get('co',native);expected=array('f',(v for p in g.v for v in p));need(native.itemsize==expected.itemsize==4 and native==expected and hashlib.sha256(memoryview(native).cast('B')).digest()==hashlib.sha256(memoryview(expected).cast('B')).digest(),'actual new native source donor mesh coordinates differ from exact same-runtime generator bytes')
 diagnostic=max(math.dist(a,b)for a,b in zip(pure,zip(native[0::3],native[1::3],native[2::3])));need(diagnostic<3e-7,'actual new finite donor pure→native numerical difference exceeds rigorous original physical tolerance')
 need(all(tuple(p.vertices)==f and p.material_index==j for p,f,j in zip(mesh.polygons,g.f,g.mi)),'actual new native source donor exact face order/material indices differ')
 inv={v:k for k,v in M.items()}
 for j in set(g.mi):
  mm=mesh.materials[j];need(mm is not None and mm.get('v24_juvenile_aging_source_material')==inv[j],'actual new finite native leaf age material lineage differs')
 return dict(actual_new_original_pure_exact_geometry_sha256=row['actual_source_original_pure_geometry_sha256'],actual_new_true_native_raw_coordinate_sha256=hashlib.sha256(memoryview(native).cast('B')).hexdigest(),actual_native_same_runtime_generator_and_saved_mesh_raw_f32_exact=True,actual_new_native_pure_to_bpy_diagnostic_max_coordinate_difference_m=diagnostic,actual_native_true_source_exact_topology_sha256=row['actual_source_original_exact_topology_sha256'],actual_native_true_source_exact_face_material_sha256=row['actual_source_original_exact_face_material_sha256'],actual_new_leaf_vertex_count=len(mesh.vertices),actual_new_leaf_face_count=len(mesh.polygons),actual_previous_native_donors_not_approximated=True)
