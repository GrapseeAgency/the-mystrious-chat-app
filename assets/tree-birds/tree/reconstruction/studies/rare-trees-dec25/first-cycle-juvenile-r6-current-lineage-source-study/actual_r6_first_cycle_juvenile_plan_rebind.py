"""Actual exact current R6 original author/reopen native source bank, re-run
the already retained first-cycle biological juvenility plan on the same
actual source stable host IDs. No new native launch or old source edit."""
import sys,json,hashlib,runpy
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;J=B/"first-cycle-juvenile-organ-source-study"/"final-v1";sys.path[:0]=[str(J),str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import read_inputs,R3,AGES
from selective_native_key_read import extract_keys
from juvenile_organ_plan import build
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,list(range(20)));rb=json.loads(r.read_bytes());cache=B/R3[k]["cache"];rowfile=cache/"Original-Organ-Rows.json";rows=json.loads(rowfile.read_bytes());prev=json.loads((J/"First-Cycle-Juvenile-Authenticated-Key-Replay.json").read_bytes())["species"][k]
 old=B/R3[k]["old_dir"];q=runpy.run_path(str(old/"botanical_presets.py"));age=np.asarray(q["AGE_KEYS"],float);year=np.asarray(q["YEAR_KEYS"],float)
 def age_at_season(clock):return float(np.interp(np.interp(clock,year[:,1],year[:,0]),age[:,0],age[:,1]))
 keyhash=[z["sha256"]for z in rb["native_key_positions"]];plan=build(spec,meta,dense,rows,[keys[i]for i in range(20)],keyhash,age_at_season)
 addr=[[z[v]for v in ("index","branch","source_ring","host","opposite","birth_age")]for z in plan["new_juvenile_rows"]];ad=hashlib.sha256(json.dumps(addr,separators=(",",":")).encode()).hexdigest();assert len(addr)==prev["new_candidate_count"]and ad==prev["new_candidate_address_sha256"],"actual exact prior new living juvenile station IDs and source birth ages"
 before=plan["actual_radial_dot_witness"];q={"schema":"anuxeve.rare-tree.r6-first-cycle-juvenile-authenticated-source-rebind.v1","species":k,"actual_r6_current_exact_master":p,"actual_current_r6_native_stock_readback_sha256":sha(r),"actual_same_original_organs_sha256":sha(rowfile),"actual_original_first_cycle_algorithm_sha256":sha(J/"juvenile_organ_plan.py"),"actual_predecessor_juvenile_source_replay_sha256":sha(J/"First-Cycle-Juvenile-Authenticated-Key-Replay.json"),"actual_current_rebound_candidate_address_sha256":ad,"actual_new_candidate_count":len(addr),"actual_corrected_old_nursery_radial_dots":[z["old_radial_dot"]for z in before],"actual_new_nursery_radial_dots":[z["new_radial_dot"]for z in before],"actual_growth_before_season":plan["growth_before_season"],"actual_source_candidates":addr,"actual_current_plan":plan,"scope":"Actual exact R6 original current native full 20 stored key source; same old first-cycle real leaf stations and birth addresses independently replayed, corrected ten original nursery petiole roots and restrained original living shoot leaf cohort. Landing is pure source-linear estimate; native actual original FCurve inversion and native optical/physics acceptance separate."};out=P/f"{k}-Actual-R6-First-Cycle-Juvenile-Source-Rebind.json"
 with out.open("x")as z:json.dump(q,z,sort_keys=True,indent=2);z.write("\n")
 print(k,sha(out),len(addr),"new original radial dot min",min(q["actual_new_nursery_radial_dots"]),flush=True)
if __name__=="__main__":run(sys.argv[1])
