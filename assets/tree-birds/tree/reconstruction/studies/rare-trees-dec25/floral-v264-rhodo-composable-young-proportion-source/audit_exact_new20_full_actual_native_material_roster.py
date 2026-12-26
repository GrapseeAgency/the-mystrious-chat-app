"""Read-only exact twenty novel Rhodo finite lower donor COMPLETE real native material ledger correction
before native author exists, preserving original independent raw body
seat proof. Original pure-double donor hash is independently reproduced.
Native Blender mathutils genuinely stores different float32 coordinates;
old native donor custody is not approximated. This new-source proof
records exact pure coordinates/material and topology; actual future
same-source native generator raw binary32 bytes must equal actually saved
mesh exactly, and finite numerical difference independently bounded.
No Blender/BPY or old source edits."""
import sys,os,resource,ast,types,math,json,hashlib,struct
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;JUV=R/'floral-v24-juvenile-persistence';SRC=R/'floral-v263-rhododendron-living-juvenile-proportions-source';OLD=SRC/'v2631-actual-rhodo-lower-true-juvenile-native-body-source-proof.json';PIN='05978a5ae779d8a39d275df4cdb08a40209065450ab1a3ac1f0f7773b469a461';AUTHOR=R/'floral-v24731-coupled-collar-age-source/author_v24731_candidate.py';PY='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85';P0=D/'v2642-exact-new20-pure-donor-geometry-and-source-contract.json';P0PIN='58dc208a738919dc38cd6eaafd2f77abe2d4695c0ddb6ef6f2dbfdb2ad57002c';RAW=R/'floral-v265-actual-leaf-surface-microanatomy-source/v2651-actual-raw-native-rhododendron-arboreum-leaf-field-custody-proof.json';RAWPIN='fa513f9adbc908bf38068b1034b601f68d69cecc9bdbea69ac3cd57dcc5dfc36'
def need(x,s):
 if not x:raise RuntimeError(s)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def main():
 need(sha(Path(sys.executable))==PY and len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(OLD)==PIN,'exact prior source and isolated official bundled Python only')
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(75,75));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
 p=JUV/'source_only_juvenile_audit.py';need(sha(p)=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60','actual original pure Vec source differs');a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);m=types.ModuleType('mathutils');m.Vector=scope['Vec'];sys.modules['mathutils']=m
 for p in (R/'floral-pair-engine-v2.3-root-ribs',JUV,R/'floral-v245-young-branch-anatomy-source',R/'floral-v2421-apical-runtime-source',SRC,R/'floral-v241-juvenile-surface-seats',R/'floral-v243-branch-flush-bark-source',R/'floral-v246-mature-cambial-union-source',R/'floral-v24731-coupled-collar-age-source',R/'floral-v244-integrated-physical-candidate',R/'floral-v244-apical-evaluated-skin-source'):sys.path.insert(0,str(p))
 from plant_graph import graph
 from apical_native_organs_v244 import make_leaf_donor
 cfg,axes,sites=graph('rhododendron-arboreum');M={}
 for q in ast.parse(AUTHOR.read_text()).body:
  if isinstance(q,(ast.Expr,ast.Assign))and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
   k=ast.literal_eval(q.value.args[0]);need(k not in M,'actual original donor material source duplicate');M[k]=len(M)
 need(sha(P0)==P0PIN and sha(RAW)==RAWPIN,'actual old pure donor and original raw native material proof differs');p0=json.loads(P0.read_text());raw=json.loads(RAW.read_text());rawmesh=next(x for x in raw['actual_raw_native_named_donor_and_field_ledger']if x['native_exact_old_mesh_name']=='rhododendron-arboreum | shoot foliage 0');names=rawmesh['actual_exact_previous_raw_native_donor_geometry']['actual_native_mesh_material_slots'];need(len(names)==len(M)==44 and names==list(M) and all(i==M[n]for i,n in enumerate(names)) and names[36]=='soil' and len(p0['actual_original_species_material_index_ledger'])==43 and set(M)-set(p0['actual_original_species_material_index_ledger'])=={'soil'},'actual full material AST order must match previous actual raw native donor slots EXACTLY')
 doc=json.loads(OLD.read_text());rows=[];oldrow={x['node']:x for x in p0['actual_exact_finite_new_leaf_source_rows']};used=set();oldm=p0['actual_original_species_material_index_ledger'];rev={v:k for k,v in M.items()}
 for x in doc['source_new_true_candidate_physical_native_body_witnesses']:
  n=x['source_true_fixed_new_node'];g=make_leaf_donor(cfg,True,n,M);need(digest([g.v,g.f,g.mi])==x['actual_new_finite_true_leaf_donor_sha256'],'exact original pure finite new leaf geometry proof differs')
  # Store original pure double coordinates exactly, and exact original
  # topology/material SHA. No native float32 geometry hash predicted.
  need(all(oldm[rev[j]]==j for j in g.mi),'actual leaf material indices changed after full exact native slot correction');used.update(set(g.mi));need(oldrow[n['id']]['actual_source_original_pure_coordinates']==[list(p)for p in g.v]and oldrow[n['id']]['actual_source_original_pure_geometry_sha256']==x['actual_new_finite_true_leaf_donor_sha256'],'actual original source pure coordinates not identical after complete slot roster correction');rows.append(dict(node=n['id'],actual_exact_new_node_source_sha256=digest(n),actual_source_original_pure_geometry_sha256=x['actual_new_finite_true_leaf_donor_sha256'],actual_source_original_pure_coordinates=g.v,actual_source_original_exact_topology_sha256=digest(g.f),actual_source_original_exact_face_material_sha256=digest(g.mi),actual_source_finite_leaf_vertex_count=len(g.v),actual_source_finite_leaf_face_count=len(g.f),actual_source_candidate_valid_physical_bark_receipt_sha256=digest(x)))
 need(len(rows)==20 and len({r['node']for r in rows})==20 and sha(OLD)==PIN,'actual exact new20 source node/proof roster differs')
 out=D/'v26421-exact-new20-complete-actual-native-slot-pure-donor-source-contract.json';need(not out.exists(),'fresh immutable pure source receipt only');out.write_text(json.dumps(dict(scope='Exact original previous pure double finite new20 donor geometry independently re-generated, new native donor not yet exists. Old actual raw native source identity proof separately immutable. Actual future native regenerated FP32 donor geometry must match newly saved source exactly, pure-to-native diagnostic bounded, exact source topology/material and physical seats retained.',species='rhododendron-arboreum',actual_previous_independent_raw_native_body_and_new_seat_source_sha256=PIN,actual_source_exact_pure_geometry_donor_count=20,actual_original_species_material_index_ledger=M,actual_actual_original_raw_native_material_slot_ledger_sha256=RAWPIN,actual_actual_original_raw_native_material_mesh_name=rawmesh['native_exact_old_mesh_name'],actual_previous_43_expression_only_pure_donor_contract_sha256=P0PIN,actual_full_material_index_order_matches_original_raw_native_slots_exact=True,actual_original_pure_new20_leaf_geometry_and_all_leaf_used_material_indices_unchanged=True,actual_exact_used_leaf_indices=sorted(used),actual_exact_used_leaf_material_names=[rev[j]for j in sorted(used)],actual_exact_finite_new_leaf_source_rows=rows,actual_native_not_yet_authored=True),separators=(',',':'))+'\n');print('SEALED_EXACT_NEW20_PURE_SOURCE '+sha(out)+' '+str(out.stat().st_size))
if __name__=='__main__':main()
