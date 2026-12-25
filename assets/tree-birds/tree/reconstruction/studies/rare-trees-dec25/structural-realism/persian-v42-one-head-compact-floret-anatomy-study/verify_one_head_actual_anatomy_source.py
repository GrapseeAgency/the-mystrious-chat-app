"""Read-only actual V4.2 source verification of a single local Albizia head.
Usage: python -B verify_one_head_actual_anatomy_source.py ROOT KERNEL
A '-' kernel argument reads exact pinned source from stdin for read-only
managed hosts. No scene launch, output-file writes, render or opaque transfer.
"""
from pathlib import Path
import hashlib,json,sys,math
import numpy as np
assert len(sys.argv)==3
root=Path(sys.argv[1]);kernel_arg=sys.argv[2]
def digest(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hh(a):return hashlib.sha256(a).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
KPIN='d35140e7bb8f8809bb123d82c236848f4c4923ca4cfb5f67be924002d5bb92e1'
CPIN='39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389'
MORPH='5db16cf86cde26872131f55bfdd3235ef47e23b7a88940e29354237ad20fe159'
PIN='1ce424f5e40e9e0f56e1718b5c973afc0fec4b79e08d3668431c3de09ae0d256'
kernel_bytes=sys.stdin.buffer.read()if kernel_arg=='-' else Path(kernel_arg).read_bytes()
assert hh(kernel_bytes)==KPIN
kernel={};exec(compile(kernel_bytes,'one_head_albizia_anatomy_kernel.py','exec'),kernel)
source=root/'structural-realism/persian-v42-local-silk-extension-study/actual-floret-and-dry-wood-census.py'
compact=source.parent/'actual-floret-and-dry-wood-census-compact.json'
morph=root/'structural-realism/persian-v42-silk-morphology-source/actual-silk-donor-morphology-primary-botanical-comparison.json'
assert digest(source)==PIN and digest(compact)==CPIN and digest(morph)==MORPH
C=json.loads(compact.read_text());J=json.loads(morph.read_text())
assert C['source_master_sha256']==J['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
assert C['flowers']==1290
scope=source.read_text();assert scope.count('\nparent={}')==1
sys.argv=[str(source),str(root)]
# Exact previously verified SDNA prelude and native topology helpers;
# stop before whole-crown processing. No untrusted executable inputs.
exec(compile(scope.split('\nparent={}')[0],source.name,'exec'))
clean=root/'persian-silk-tree/v42-supported-emergence-clean-native-source'
identity='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
pins=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
assert digest(clean/'neutral-factory-ui-identity-proof.json')==identity
for phase,d in pins.items():
 f=clean/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
 assert digest(f)==d;r=json.loads(f.read_text())
 assert r['phase']==phase and r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==identity
 assert r['native_wood_axes']==576 and r['actual_native_organ_parents']==4607 and r['source_object_count']==5203
# Explicit exact original actor, not a newly created donor object.
name='Silk V3 • true attached silk head 1286'
x=next(w for w in author['flower_anchor_witnesses']if w['name']==name)
w=next(w for w in C['potential_front_flower_macro_sources']if w['name']==name)
assert x['axis']==w['axis']==574 and x['station']==w['station']==.91 and w['variant']==2
o=objs[name];po0=objs[W[574]['native_object']]
assert val(o,OB,'*parent')==po0['addr'] and not val(o,OB,'modifiers')
m=by[val(o,OB,'*data')];n=txt(m,ID,'name[66]')[2:];assert n=='Actual flowering anatomy variant 2'
v,e,mat,loops,po=mesh_info(m);assert len(v)==7068 and len(mat)==6293
d=next(x for x in C['actual_donors']if x['variant']==2)
for key,data in [('native_position_sha256',v),('native_edge_vertices_sha256',e),('native_face_material_sha256',mat),('native_corner_vertices_sha256',loops),('native_face_offsets_sha256',po)]:
 assert hh(data.tobytes())==d[key]
# Blender serializes bool arrays padded to a four-byte boundary. Read
# only verified actual records, never include padding in a source hash.
z0=ME['fields']['pdata']['offset'];q=by[val(m,CD,'*layers',shift=z0)];sm=[]
for j in range(intfield(m,CD,'totlayer',z0)):
 t=j*CL['sdna_size']
 if txt(q,CL,'name[68]',t)=='sharp_face':
  assert intfield(q,CL,'type',t)==50
  db=by[val(q,CL,'*data',shift=t)];assert db['length']==(len(mat)+3)//4*4
  arr0=np.frombuffer(raw,dtype='u1',count=len(mat),offset=db['off']);assert np.max(arr0)<=1
  sm.append(~arr0.astype(bool))
assert len(sm)==1;smooth=sm[0]
assert intfield(m,ME,'totcol')==5
ptr=by[val(m,ME,'**mat')]
materials=[txt(by[struct.unpack_from('<Q',raw,ptr['off']+8*j)[0]],ID,'name[66]')[2:]for j in range(5)]
assert materials==['Cream at stem of filament','Pink transition','Rose silk outer tip','Blush outer tip','Calyx and green floral pedicel']
bits=val(o,OB,'*matbits')
if bits:
 b=by[bits];assert b['length']>=5 and raw[b['off']:b['off']+5]==b'\0'*5
# Original source actor and owner actual gates/scale, all 840 dates.
c=action_curves(o);pc=action_curves(po0);g=vis(c);pg=vis(pc)
ss=np.column_stack([cv(c['scale',i])for i in range(3)]);ps=np.column_stack([cv(pc['scale',i])for i in range(3)])
assert np.array_equal(ps[:,0],ps[:,1])and np.array_equal(ps[:,0],ps[:,2])
obs=np.where((g&pg)[:,None],ss*ps,0.)
eff=obs.max(axis=1)
def thresholds(a,lo,hi):
 b=a[lo-1:hi];p=float(b.max());assert p>.5
 i=int(np.argmax(b));j=np.flatnonzero(b>=p*.15)
 return p,[lo+int(np.flatnonzero(b[:i+1]>=p*t)[0])for t in (.15,.35,.65,.9)]+[lo+i,lo+int(j[-1])]
p1,f1=thresholds(eff,470,612);p2,f2=thresholds(eff,787,840)
assert f1==w['first_growth_15_35_65_90_peak_last']and f2==w['return_growth_15_35_65_90_peak_last']
assert abs(p1-w['first_peak_scale'])<2.e-6 and abs(p2-w['return_peak_scale'])<2.e-6 and np.max(eff[612:766])==0.
V,F,MAT,S,R=kernel['plan'](v,mat,loops,po,smooth)
assert R['old_base_span_m']==next(x for x in J['actual_native_donor_morphology']if x['variant']==2)['actual_native_floret_green_base_pairwise_span_mm']/1000
# Preserve exact candidate byte digests plus detailed compact numeric rows,
# without dumping raw opaque geometry or thousands of redundant coordinates.
full_hash=hh(canon(R))
fl=[]
for row in R['florets']:
 s=row['stamens'];rr={k:v for k,v in row.items()if k!='stamens'}
 rr['source_and_new_filament_mapping_digest']=hh(canon(s))
 rr['source_original_unique_paths_count']=sum(len(x['original_curve_indices'])==1 for x in s)
 rr['added_interpolated_filament_count']=sum(len(x['original_curve_indices'])==2 for x in s)
 rr['candidate_assembly_length_m_min_max']=[min(x['native_candidate_total_length_m']for x in s),max(x['native_candidate_total_length_m']for x in s)]
 rr['candidate_free_filament_length_m_min_max']=[min(x['native_candidate_free_length_m']for x in s),max(x['native_candidate_free_length_m']for x in s)]
 assert rr['source_original_unique_paths_count']==row['original_source_strands'] and rr['source_original_unique_paths_count']+rr['added_interpolated_filament_count']==row['new_candidate_stamens']
 fl.append(rr)
r={k:v for k,v in R.items()if k not in ('florets','tissue_component_proof')}
r['candidate_tissue_component_count']=len(R['tissue_component_proof'])
r['full_tissue_component_proof_sha256']=hh(canon(R['tissue_component_proof']))
r['per_floret_numeric_rows']=fl
r['full_native_geometry_proof_sha256']=full_hash
r['source_master_sha256']=M;r['source_author_sha256']=A;r['source_identity_sha256']=identity;r['source_stock_receipts']=pins
r['source_kernel_sha256']=KPIN;r['source_native_census_sha256']=CPIN;r['source_native_census_script_sha256']=PIN;r['source_botanical_comparison_sha256']=MORPH
r['actual_source_actor']=name;r['actual_source_donor_mesh']=n;r['actual_source_donor_materials_in_order']=materials;r['actual_source_smooth_face_sha256']=hh(smooth.tobytes())
r['actual_source_axis']=574;r['actual_source_station']=.91;r['actual_source_original_owner_object']=W[574]['native_object']
r['actual_source_actor_native_scale_gate_curve_digest']=hh(canon([[k[0],k[1],hh(a.tobytes())]for k,a in sorted(c.items())]))
r['actual_source_owner_native_scale_gate_curve_digest']=hh(canon([[k[0],k[1],hh(a.tobytes())]for k,a in sorted(pc.items())]))
r['actual_source_owner_aware_gates_scale_840_digest']=hh(obs.tobytes())
r['actual_source_first_threshold_dates']=f1;r['actual_source_return_threshold_dates']=f2
r['actual_source_first_peak_scale']=p1;r['actual_source_return_peak_scale']=p2
r['actual_source_all_hidden_effective_zero_f613_f766']=True
r['actual_source_effective_world_scale_components_at_sampled_dates']=[[f,obs[f-1].tolist(),bool(g[f-1]),bool(pg[f-1])]for f in (1,450,486,492,498,500,506,510,514,522,534,577,605,612,738,811,815,821,830,834,840)]
r['source_peduncle_smooth_flags_original_first14']=smooth[:14].tolist()
r['primary_botanical_sources']=[
 dict(url='https://sweetgum.nybg.org/science/projects/barneby/narratives-details/?irn=5831',source='NYBG Barneby Catalogue, Albizia julibrissin',use='Near-sessile peripheral flowers on 1.5–2.5mm receptacle, 12–20 flowers, central sessile and differentiated, distinct dimensions for peripheral and central calyx/corolla and fused staminal tube, peripheral separation diameter <=1mm and central ca.2mm.'),
 dict(url='https://www.iplant.cn/z/frps/13149',source='Flora Reipublicae Popularis Sinicae, Albizia julibrissin',use='Species typical calyx ca.3mm, corolla ca.8mm and lobes ca.1.5mm.')]
r['scope']='Read-only reproducible native-SDNA-based one-head local candidate proof; no new Blender scene saved, no actual macro or developmental acceptance. All old actor and owner native curves are measured and preserved as inputs; future author and independent stock readback must verify they remain exact. Geometry in local source metres, effective source adult sizes still follow the actual original scale. No claim of anther/pollen/whole-head or crown collision fidelity.'
print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2)+'\n',end='')
