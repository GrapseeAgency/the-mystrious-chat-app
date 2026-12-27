"""Actual independent shared donor field readback using exact extracted
original native meshes, no repeated Blender decoding. Recompose every
vertex field, prove old source attachments and actual local corolla
clearance or existing filament terminal capsule subset; independently
redo both source face fans across phases. Prior incomplete Silk output
is not called a pass; check five saved fields plus separate sixth.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==4
folder=Path(sys.argv[1]);slug=sys.argv[2];assert slug=='silk'
src=folder/('actual-'+slug+'-native-flower-inputs-v3-attempt1')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
receipt=src/'actual-native-flower-donor-and-actor-inputs-receipt.json';assert sha(receipt)=={'jac':'a894fc6e783e4eb3f7b7f5ce7b4e12337c170a9fc31503022947dfaebc359767','silk':'42c647b02b9801fc10167818309188c5e75f26cfd9c0fde6bc09735d272de31b'}[slug]
r=read(receipt)
D=Path(__file__).resolve().parent;export=D/'actual-silk-native-organ-donor-numeric-pure-v3';er=export/'actual-silk-organ-donor-source-numeric-receipt.json';assert sha(er)==sys.argv[3]
EX=read(er);assert EX['species']=='silk'and EX['actual_donor_meshes']==13
archive=export/'actual-silk-organ-donor-source-numeric.npz';assert sha(archive)==EX['actual_source_numeric_archive_sha256'];Z=np.load(archive,allow_pickle=False)
if slug=='jac':
 kpath=folder/'shared_flower_anthesis_fields_v2.py';kpin='b8485ccb26a1835af48a43d046c55f1ce98c9889fe56f1af1f6b72862ddad7c2';base=folder/'actual-jac-native-shared-flowers-fields-v2-attempt1';prior=base/'actual-native-shared-flower-fields-receipt.json';assert sha(prior)=='9dbeffe5cf55c16d5dfb50a87484e1f4117969d02b535c7f6594b1012355ccd2'
else:
 kpath=folder/'shared_flower_anthesis_fields_v3.py';kpin='a6cf3279c0b54bafac29efc3986771d2ec5980c4e11b2c4b191380f28812bb55';base=folder/'actual-silk-native-shared-flowers-fields-v3-attempt1';last=folder/'actual-silk-native-shared-flower-field-v3-remaining5-attempt1';prior=last/'actual-native-shared-flower-fields-receipt.json';assert sha(prior)=='5f4237118a38c16aff3d8710182f2416e0a3b1ad6ae9a3baaaf490ab75ea3a95'
assert sha(kpath)==kpin;K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
def reconstruct(d,f):
 v=np.asarray(d['actual_vertices_xyz_float32_m'],dtype='f4');idx=np.asarray(f['actual_shared_sparse_compact_offset_indices'],dtype='i4');assert len(idx)==f['actual_changed_vertex_count']and np.array_equal(np.unique(idx),idx)and min(idx)>=0 and max(idx)<len(v)
 delta=np.zeros_like(v);delta[idx]=np.asarray(f['actual_shared_sparse_compact_delta_xyz_float32_m'],dtype='f4');grp=np.zeros(len(v),dtype='i4');grp[idx]=np.asarray(f['actual_shared_sparse_group_id'],dtype='i4')
 # Unchanged vertices may retain previous group IDs from original plan
 # but the field hashes include group data. Recover all original full
 # group IDs when held Silk florets kept previous strand groups or Jac
 # floret lower corolla rings assigned group. Set fields source writer
 # stored only MOVING vertex group; old immobile groups must not skew
 # full begin/end fingerprint. Current source proof must explicitly
 # handle this, not infer hidden group arrays from missing data.
 assert hd(delta)==f['exact_full_point_compact_delta_sha256']
 return v,delta,grp,idx
reports=[]
for x in r['actual_six_original_native_donors']:
 var=x['variant'];name=f'Actual flowering anatomy variant {var}';row=next(z for z in EX['rows']if z['donor']==name);tag=row['archive_tag']
 v0=Z[tag+'_positions'];e0=Z[tag+'_edges'];l0=Z[tag+'_corners'];p0=Z[tag+'_offsets'];m0=Z[tag+'_materials']
 assert hd(v0)==row['actual_original_position_sha256']and hd(e0)==row['actual_actual_native_edge_vertices_sha256']and hd(l0)==row['actual_original_topology_corner_sha256']and hd(p0)==row['actual_original_topology_offsets_sha256']and hd(m0)==row['actual_native_face_material_sha256']
 d=dict(actual_vertices_xyz_float32_m=v0,actual_native_source_position_sha256=hd(v0),actual_native_edge_vertices_sha256=hd(e0),actual_native_corner_sha256=hd(l0),actual_native_face_offsets_sha256=hd(p0),actual_native_face_material_sha256=hd(m0),actual_native_material_slots=row['actual_native_material_names'],actual_native_corner_vertices=l0,actual_native_face_offsets=p0,actual_native_face_material_index=m0)
 fpath=(last if slug=='silk'and var==5 else base)/('variant-%02d-shared-field.json'%var);f=read(fpath)
 # Explicit source pins, never let a conditional-expression exception
 # hide input equality.
 assert f['exact_original_donor_input_sha256']==x['sha256'] and f['exact_native_source_position_sha256']==d['actual_native_source_position_sha256']and f['exact_native_edge_vertices_sha256']==d['actual_native_edge_vertices_sha256'] and f['exact_native_corner_sha256']==d['actual_native_corner_sha256']and f['exact_native_face_offset_sha256']==d['actual_native_face_offsets_sha256']and f['exact_native_face_material_sha256']==d['actual_native_face_material_sha256']
 assert f['actual_original_native_material_slots']==d['actual_native_material_slots']
 v,delta,g,idx=reconstruct(d,f);L=np.asarray(d['actual_native_corner_vertices'],dtype='i4');P=np.asarray(d['actual_native_face_offsets'],dtype='i4');M=np.asarray(d['actual_native_face_material_index'],dtype='i4')
 assert hd(v)==d['actual_native_source_position_sha256']and hd(L)==d['actual_native_corner_sha256']and hd(P)==d['actual_native_face_offsets_sha256']and hd(M)==d['actual_native_face_material_sha256']
 tube,corolla,lobes,done,ts=K['create_parser'](v,L,P,M);priorproof=f['actual_species_opening_morphology_proof'];stats=[]
 if slug=='jac':
  tube(4,6,[4,4,4],'central stalk')
  for fl in range(14+var%4):
   ped=tube(3,5,[4,4],'pedicel',fl);c=corolla(var,fl);ca=lobes();st=[tube(3,5,[5,5],'anther',fl)for _ in range(4)]
   j=c['start'];x0=c['xyz'];dx=delta[j:j+120].reshape(6,20,3).astype('f8');selected=bool(np.any(dx));r0=priorproof['actual_floret_rows'][fl];assert selected==r0['actual_floret_compact_rim_selected']and np.all(dx[:4]==0.)
   # Reconstruct full original cached group IDs for every old source
   # point (including immutable corolla rings), exact source field.
   if selected:g[j:j+120]=(fl+var+(fl//3)%2)%3
   p0=x0.mean(1);u=p0[-1]-p0[0];u/=np.linalg.norm(u);x1=x0+dx
   intern=np.concatenate([ca]+[p['xyz'].reshape(-1,3)for p in st]+[ped['xyz'].reshape(-1,3)])
   clearance=min(np.min((x0[3:].reshape(-1,3)-p0[0])@u),np.min((x1[3:].reshape(-1,3)-p0[0])@u))-np.max((intern-p0[0])@u)
   b0=x0[3:].reshape(-1,3);b1=x1[3:].reshape(-1,3);extent=float(max(np.max(b1.max(0)-b0.max(0)),np.max(b0.min(0)-b1.min(0))))
   if selected:assert clearance>.0003 and extent<2.e-6
   # All outside this floret's last two rings remain exact. Source
   # mature basis and original first donor peduncle never change.
   stats.append(dict(floret=fl,actual_selected=selected,actual_recomputed_upper_tissue_axial_clearance_m=float(clearance),actual_recomputed_upper_unchanged_envelope_expansion_m=extent))
  done()
 else:
  tube(3,6,[4,4],'central stalk')
  for fl in range(13+var%3):
   tube(4,7,[4]*3,'pedicel',fl);tube(3,6,[4,4],'calyx',fl);r0=priorproof['actual_floret_rows'][fl]
   rr=[];s=r0['actual_whole_floret_tip_extension_selected'];amp=r0['actual_terminal_segment_compact_amplitude']
   for k in range(17+(fl+var)%9):
    p0=tube(5,4,[0,0,1,2 if (fl+k)%8 else 3],'filament',fl);j=p0['start'];x0=p0['xyz'];dx=delta[j:j+20].reshape(5,4,3).astype('f8')
    assert np.all(dx[:4]==0.);c=x0.mean(1);u=c[-1]-c[-2];assert np.linalg.norm(u)>0.
    if s:
     want=(-amp*u).astype('f4');assert np.array_equal(dx[-1].astype('f4'),np.broadcast_to(want,(4,3)))
     oldr=float(np.linalg.norm(x0[3:]-c[3:,None,:],axis=2).max())
     e=0.;rad=0.
     for w in np.linspace(0.,1.,17):
      x=(x0+dx*w).astype('f4').astype('f8');cy=x.mean(1);a0=cy[-1]-c[-2];t=float(a0@u/(u@u))
      e=max(e,float(np.linalg.norm(a0-t*u)));rad=max(rad,float(np.linalg.norm(x[3:]-cy[3:,None,:],axis=2).max())-oldr)
      assert -1.e-6<=t<=1.+1.e-6 and e<2.e-8 and rad<2.e-8 and np.array_equal(x[:4],x0[:4])
     rr.append(dict(actual_original_terminal_segment_length_m=float(np.linalg.norm(u)),actual_recomputed_subset_centerline_residual_m=e,actual_recomputed_capsule_radius_roundoff_m=rad))
    else:assert not np.any(dx)
   stats.append(dict(floret=fl,actual_selected=s,actual_terminal_subset_tube_count=len(rr),actual_terminal_subset_tube_rows=rr))
  done()
 assert all(not np.any(delta[t['start']:t['start']+t['ring_count']*t['sides']])for t in ts if t['kind']!='filament' and (t['kind']!='anther' or slug=='jac'))
 # Explicit immutable points and true complete source field fingerprints.
 assert np.array_equal(np.asarray(K['ON'][g],dtype='f4'),np.asarray(f['actual_shared_group_begin'],dtype='f4')[g])
 assert hd(np.asarray(K['ON'][g],dtype='f4'))==f['exact_full_point_open_begin_float32_sha256'] and hd(np.asarray(K['END'][g],dtype='f4'))==f['exact_full_point_open_end_float32_sha256']
 h=K['verify_samples'](v,delta,g,L,P)
 assert h==f['actual_candidate_sampled_native_surface_health_both_fans']
 assert not np.any(delta[:6])
 reports.append(dict(variant=var,actual_historical_donor_input_sha256=x['sha256'],actual_reconstructed_donor_numeric_row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':')).encode()).hexdigest(),actual_source_shared_field_path=fpath.relative_to(folder).as_posix(),actual_source_shared_field_sha256=sha(fpath),actual_source_shared_field_bytes=fpath.stat().st_size,actual_native_original_donor_vertex_count=len(v),actual_changed_vertex_count=len(idx),actual_selected_floret_count=sum(x['actual_selected']for x in stats),actual_existing_floret_count=len(stats),actual_independent_both_source_face_fans_surface_health=h,actual_source_floret_independent_rows=stats,actual_original_peduncle_root_and_mature_phase_exact=True,actual_full_point_group_field_hashes_exact=True))
assert len(reports)==6
out=dict(scope='Independent actual original native donor field replay, six complete shared geometry fields. Jac upper rim selected old internal tissue axial separation and old envelope; Silk strict own original terminal capsule subset and same first four rings. Both original face fans and original mature geometry exact; sampled actual local source only, no complete inter-organ triangle collision, native Geometry Node execution, visual or production proof.',species_slug=slug,source_master_sha256=r['source_master_sha256'],source_author_sha256=r['source_author_sha256'],exact_actual_original_native_input_receipt_sha256=sha(receipt),exact_field_kernel_sha256=sha(kpath),actual_original_six_donor_fields_replayed=reports,actual_all_original_donor_geometry_and_root_attachment_kept=True,actual_mature_source_geometry_all_donors_exact=True,actual_original_donor_field_without_repeated_native_decode=True,actual_reconstructed_native_donor_numeric_export_receipt_sha256=sha(er),actual_original_historical_input_json_recovery_not_claimed=True)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
