"""Exact extra first opening of five actual Cam native-sized leaves.
Apply original V246 three genuine earlier corrections first. Original
physical dimensions, all seat inset requirements, maturity and every
source clock stay exact. No additional Rhododendron opening needed.
"""
import hashlib,json
from pathlib import Path
from physical_apical_emergence_pitch_v246 import display_node as prior_display
P=Path(__file__).with_name('camellia-v24731-actual-early-opening-pose-proof.json')
SHA='d5f71c145f297d886344c9b99fc25b068bb9d2d514e5c0ad9cfdd9681123912c'
PITCH={5:-.665,13:-.725,16:-.800,32:-.655,36:-.790}
def exact_new_opening_source():
 assert hashlib.sha256(P.read_bytes()).hexdigest()==SHA
 d=json.loads(P.read_text());assert d['species']=='camellia-japonica'and d['physical_insertion_gate_preserved']and d['all_original_leaf_size_clock_unchanged']and d['actual_predicted_corrected_first_opening_nodes']==len(PITCH)==d['exact_original_physical_source_failure_count']
 assert {x['node_id']:x['new_initial_pitch_rad']for x in d['source_first_unfolding_corrections']}==PITCH
 assert all(x['actual_source_original_dimensions_unchanged']and x['original_leaf_growth_clock_unchanged']and x['original_actual_native_physical_insertion_requirement_unchanged'] and all(w['new_exterior_bound_m'] is None or w['new_exterior_bound_m']>.0025 for w in x['source_same_body_finite_donor_witnesses']) and next(w['new_exterior_bound_m']for w in x['source_same_body_finite_donor_witnesses']if w['frame']==x['source_frame'])>.00265 for x in d['source_first_unfolding_corrections'])
 return d
def display_node(node,slug):
 n=prior_display(node,slug)
 if not slug.startswith('cam')or n['id']not in PITCH:return n
 q=PITCH[n['id']];start=n['emergence_frame'];rows=[]
 for f,v in n['attached_pitch_rows']:
  if f in (1,start):v=q
  elif f==start+3:v=max(v,q)
  rows.append((f,v))
 assert all(y[1]>=x[1]for x,y in zip(rows,rows[1:]))and tuple(rows[-1])==tuple(n['attached_pitch_rows'][-1]) and tuple(rows[-2])==tuple(n['attached_pitch_rows'][-2])
 return dict(**{k:v for k,v in n.items()if k!='attached_pitch_rows'},attached_pitch_rows=rows)
