"""Planned root-only geometry correction proven on the actual immutable
saved V7661 recipient vertices, independently hash-matched prior native
world geometry. Reproduce actual prior V7701 pair241 failure, then exact
spherical lattice correction. No new native contact or master claim."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from eucalyptus_actual_torn_rind_substrate_transport_v763 import transport
from eucalyptus_actual_layer_f32_fixed_root_quantization_v7701 import quant as priorquant
from eucalyptus_actual_layer_exact_sphere_lattice_v287 import quant
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,layer,saved,held,out):
 a=prior.read_bytes();assert H(a)=='58160b5c0f7a7f1367a8c0bc09dfc0ac239aa3de337dedee8c3118e043e07580';P={q['id']:q for q in json.loads(a)};b=layer.read_bytes();assert H(b)=='b7db196af813b162489f95b2bdc4d9244664544014b2408af92dfe4849ff824a';q=json.loads((saved/'actual-v7661-saved-substrate-readback-proof.json').read_bytes());assert q['actual_master_sha256']=='57841b82c19636740ed5c4361b2b13790b08fe34fd3ee0ecfb0b6bfba49e7055'and q['actual_independent_stock_seal_sha256']=='7233f6d846651b9176c33f024a66a8a5e6849f40ee22380fb979af856bebdea5';assert H(held.read_bytes())=='22a43f19d84d0ae7ed43cede7c0871422a104b5872978d7e9af5f39084d19fb0';T={r['actual_paper_id']:r for r in q['actual_rows']};rows=[];fail=[]
 for r in json.loads(b):
  i=r['actual_old_physical_substrate_id'];f=(saved/f'paper{i}.f64').read_bytes();assert H(f)==T[i]['actual_saved_f64_vertex_sha256']and T[i]['actual_matched_stock_geometry'];src=np.asarray(P[i]['actual_vertices'],'f8');dst=np.frombuffer(f,'<f8').reshape(550,3);z=dict(r,actual_retained_substrate_outer_indices=list(range(275)));W,tr=transport(z,src,dst);roots=np.asarray(r['actual_root_shared_vertex_indices'],'i4')
  try:priorquant(W,r['actual_faces'],roots)
  except AssertionError as e:fail.append(dict(actual_paper_id=i,actual_error=str(e)))
  Z,p=quant(W,r['actual_faces'],roots);assert np.array_equal(Z[roots],dst[275:][roots]);rows.append(dict(actual_paper_id=r['id'],actual_source_old_paper_id=i,actual_mapped_substrate_transport=tr,actual_native_recipient_f32_quantization=p))
 assert fail==[dict(actual_paper_id=3004001,actual_error='(241, 1.711379007362764e-07)')],fail
 q=dict(scope='Exact actual V7661 saved native recipient geometry matches prior independent stock. V7701 actual pair241 error reproduced exactly; distinct analytic spherical coordinate lattice solve passes both full actual mapped paper arrays unchanged original physical thickness/direction/displacement/root predicates. Actual new native host/self/73 peer clearance still pending.',actual_prior_native_V7701_hold_sha256=H(held.read_bytes()),actual_prior_source_sha256=H(a),actual_new_layer_source_sha256=H(b),actual_exact_native_prior_geometry_readback_sha256=H((saved/'actual-v7661-saved-substrate-readback-proof.json').read_bytes()),actual_prior_failure_reproduced=fail,actual_new_native_recipient_quantization_rows=rows);out.write_bytes(raw(q));print([(r['actual_paper_id'],r['actual_native_recipient_f32_quantization']['actual_corrected_f32_thickness_error_m'],r['actual_native_recipient_f32_quantization']['actual_max_coordinate_displacement_m'])for r in rows]);print(fail)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','layer','saved','held','out')];a=p.parse_args();main(a.prior,a.layer,a.saved,a.held,a.out)
