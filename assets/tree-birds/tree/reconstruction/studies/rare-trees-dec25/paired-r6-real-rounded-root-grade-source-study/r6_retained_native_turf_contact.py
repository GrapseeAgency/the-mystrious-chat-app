"""Exact R5 retained original source fine grass, same physical actors; only
earlier native fade indices from independently source-proven R6 contact."""
def native_fade(k,spec,garden,r4,r5proof,r6proof):
 from r5_existing_turf_contact_source import inputs,witness,apply_records,digest
 rows,ends4,fine=inputs(k,spec,garden,r4);end5=apply_records(rows,ends4,r5proof["earlier_actual_blade_contact_records"]);f5,w5=witness(spec,rows,end5)
 assert w5==r5proof["future_native_mesh_witness"]==r6proof["actual_old_native_mesh_witness"] and digest(end5)==r5proof["future_full_source_contact_end_sha256"]
 end6=apply_records(rows,end5,r6proof["updated_earlier_root_contact_only_records"]);f6,w6=witness(spec,rows,end6)
 assert w6==r6proof["actual_future_native_mesh_witness"] and digest(end6)==r6proof["future_contact_end_sha256"] and all(w6[n]==w5[n]for n in w5 if n!="fade_sha256")
 return f5,f6,w5,w6
