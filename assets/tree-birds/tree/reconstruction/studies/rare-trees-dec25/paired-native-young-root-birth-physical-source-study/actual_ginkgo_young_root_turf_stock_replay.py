"""Native stock NumPy exact replay of source physical original blade fade."""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-native-r7-curved-true-root-surface-source-study")]
from actual_r7_root_strip_source_pilot import read_inputs,sha,digest
from r5_existing_turf_contact_source import inputs,witness,apply_records
def run():
 assert np.__version__=="2.2.4"
 k="ginkgo";_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";R7=B/"paired-native-r7-grounded-trunk-flare-source-study";rows,ends4,fine=inputs(k,spec,G,R4)
 a5=json.loads((R5/f"{k}-r5-actual-existing-turf-contact-proof.json").read_bytes());a6=json.loads((R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json").read_bytes());a7=json.loads((R7/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json").read_bytes());x=P/"ginkgo-Actual-R7-Young-Root-Birth-True-Turf-Contact-Source-Proof.json";a8=json.loads(x.read_bytes());ends5=apply_records(rows,ends4,a5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,a6["updated_earlier_root_contact_only_records"]);ends7=apply_records(rows,ends6,a7["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7);ends8=apply_records(rows,ends7,a8["actual_new_earlier_original_blade_contact_rows"]);fade8,w8=witness(spec,rows,ends8);assert w7==a8["actual_old_R7_native_meadow_source_witness"]and w8==a8["actual_new_native_meadow_source_witness"]and digest(ends8)==a8["actual_new_contact_end_sha256"]and np.all(fade8<=fade7)
 out=P/"ginkgo-Actual-R7-Young-Root-Birth-Turf-Stock-224-Exact-Replay.json"
 with out.open("x")as f:json.dump({"species":k,"numpy":np.__version__,"actual_new_young_root_turf_proof_sha256":sha(x),"actual_old_native_meadow_source_witness":w7,"actual_new_native_meadow_source_witness":w8,"actual_same_source_contact_end_sha256":digest(ends8),"actual_changed_fade_vertices":int(np.count_nonzero(fade8!=fade7))},f,sort_keys=True,indent=2);f.write("\n")
 print(sha(out),flush=True)
if __name__=="__main__":run()
