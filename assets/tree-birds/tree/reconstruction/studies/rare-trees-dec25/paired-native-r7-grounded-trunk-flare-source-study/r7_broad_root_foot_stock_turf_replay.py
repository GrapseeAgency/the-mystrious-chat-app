"""Actual new earlier old living turf fade stock-native source replay, no
Blender, original full mesh/positions/material/wind field source retained."""
import sys,json,hashlib,runpy
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(k):
 assert np.__version__=="2.2.4"
 old="autumn-gold-ginkgo-v51-cambial-crown"if k=="ginkgo"else"american-sweetgum-v4-cambial-crown";sys.path[:0]=[str(B/q)for q in (old,"paired-r5-rounded-buttress-source-study","paired-r6-real-rounded-root-grade-source-study","grounded-cambial-pair-v52-v41-source","paired-r4-curvilinear-root-source-study","paired-fine-root-garden-r3-source-study","grounded-living-meadow-source-study","cambial-optional-ground-source-study","asymmetric-grounded-root-bark-source-study")]
 from r5_existing_turf_contact_source import inputs,witness,apply_records,digest
 spec=runpy.run_path(str(B/old/"botanical_presets.py"))["SPEC"][k];R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";rows,ends4,fine=inputs(k,spec,G,R4);a5=json.loads((R5/f"{k}-r5-actual-existing-turf-contact-proof.json").read_bytes());a6=json.loads((R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json").read_bytes());p=P/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json";a7=json.loads(p.read_bytes());ends5=apply_records(rows,ends4,a5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,a6["updated_earlier_root_contact_only_records"]);fade6,w6=witness(spec,rows,ends6);ends7=apply_records(rows,ends6,a7["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7)
 assert w6==a7["actual_old_native_grass_witness"]==a6["actual_future_native_mesh_witness"]and w7==a7["actual_new_native_grass_witness"]and digest(ends7)==a7["actual_new_contact_end_sha256"]and np.all(fade7<=fade6)
 d={"species":k,"numpy":np.__version__,"actual_true_floor_contact_source_sha256":sha(p),"actual_new_native_grass":w7,"actual_older_preserved_native_grass":w6,"actual_changed_native_fade_vertices":int(np.count_nonzero(fade6!=fade7)),"scope":"Stock native NumPy exact older and candidate real existing turf mesh all unchanged except earlier root contact. No native or optics."};f=P/f"{k}-Actual-R7-Broad-Rooted-Foot-Turf-Stock-224-Proof.json"
 with f.open("x")as q:json.dump(d,q,sort_keys=True,indent=2);q.write("\n")
 print(k,sha(f),flush=True)
if __name__=="__main__":run(sys.argv[1])
