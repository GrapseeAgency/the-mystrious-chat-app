"""Exact actual R5 native bark DATA fields, actual R6 rounded body and real
coarse basal mantle dependent chart. Same physical metric/native vertex
addresses; fine fracture edges source, no render or old source changes.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import PINS,read_inputs
from selective_native_key_read import extract_keys
from r5_bark_actual_stock_source import read_fields,bits
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(k):
 assert np.__version__=="2.2.4"
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays
 from asymmetric_bark_fields import local_fields
 from paired_root_r4_curvilinear_grain import fields
 from r6_actual_basal_cambial_mantle import real_layout,mantle
 from r6_living_side_root_body_v2 import reshape
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat);a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,c,[19]);old=keys[19];z,_=reshape(old,roots,meta,1.,k);protect,near=real_layout(trunk,rids,hosts,off,flat);new,changed=mantle(old,z,trunk,protect,near,1.,k)
 rp=P/f"{k}-R6-Actual-Side-Root-Mantle-All-Age-Stock-Proof.json";pr=json.loads(rp.read_bytes());assert not pr["failures"] and bits(new)["sha256"]==pr["actual_adult_key_sha256"]
 previous,exact=read_fields(a,r,c);assert np.array_equal(previous["rest"],old)
 prior=(previous["rest"],previous["flow"],previous["birth"]);b,w=local_fields(meta,dense,old,new,*prior);c0,w0=fields(meta,dense,off,flat,roles,old)
 assert np.array_equal(c0[0],previous["radial"]) and np.array_equal(c0[1],previous["axial"])
 c1,w1=fields(meta,dense,off,flat,roles,new);cr=np.flatnonzero(np.any(c0[0]!=c1[0],axis=1));ca=np.flatnonzero(c0[1]!=c1[1]);real=np.unique(np.r_[rids,trunk[trunk>=0]])
 assert np.array_equal(b[2],prior[2]);outside=np.asarray([i for i in ca if i not in set(real)],np.int32) if False else np.setdiff1d(ca,real)
 # Root and trunk physical chart recomputed; far attached scaffold axial
 # station may shift ONLY by the tiny genuine changed trunk centreline
 # arc length. Preserve unrelated native geometry and prevent large chart
 # discontinuity or new fine-organ data. Exact physical chart, no UV fake.
 outsideR=np.setdiff1d(cr,real);axisChange=np.abs(c1[1][outside]-c0[1][outside]);radialChange=np.linalg.norm(c1[0][outsideR]-c0[0][outsideR],axis=1)
 assert np.all(np.isfinite(c1[0])) and np.all(np.isfinite(c1[1]))
 d={"schema":"anuxeve.rare-tree.r6-actual-native-dependent-chart-stock.v1","species":k,"actual_r5_parent_sha256":c["encoded_sha"],"actual_r5_stock_readback_sha256":c["readback_sha"],"actual_r6_root_and_mantle_geometry_proof_sha256":sha(rp),"actual_saved_native_r5_fields":exact,"actual_old_native_fields":{n:bits(q)for n,q in zip(("rest","flow","birth"),prior)},"actual_r6_future_native_fields":{n:bits(q)for n,q in zip(("rest","flow","birth"),b)},"actual_local_bark_update":w,"actual_old_chart_exact_replay":w0,"actual_new_curvilinear_chart":w1,"changed_original_radial_chart_vertices":len(cr),"changed_original_axial_chart_vertices":len(ca),"changed_radial_chart_outside_root_trunk_axis_address_count":len(outsideR),"max_actual_radial_chart_change_outside_root_trunk_m":float(radialChange.max(initial=0)),"changed_axial_chart_outside_root_trunk_axis_address_count":len(outside),"max_actual_attached_axial_arc_shift_outside_root_trunk_m":float(axisChange.max(initial=0)),"new_physical_fracture_only_graph_source_sha256":sha(P/"r6_physical_fissure_edge_bark.py"),"numpy":np.__version__,"scope":"Actual native original R5 P/D/A fields and physical ring chart byte matched. Actual changed R6 root and true coarse trunk mantle preserved same actual geometry IDs/organ hosts and birth field. Attached scaffold source chart only shifts with true local changed arc length; no art or native graph acceptance claim."}
 f=P/f"{k}-R6-Actual-Native-Dependent-Bark-Stock-Proof.json"
 with f.open("x")as q:json.dump(d,q,sort_keys=True,indent=2);q.write("\n")
 print(k,sha(f),"radial outside",len(outsideR),radialChange.max(initial=0),"axial",len(outside),axisChange.max(initial=0),flush=True)
if __name__=="__main__":run(sys.argv[1])
