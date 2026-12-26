"""Actual R5 stored native root sections and prior R5 same lens source anchor.
No geometry edits, native render, or speculative pixel-to-axis claim.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import PINS,read_inputs
from selective_native_key_read import extract_keys
def run(k):
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays,grade
 from root_r4_actual_section_read import metrics
 a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json"
 keys,p=extract_keys(a,r,c,[19]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 recs=[]
 for root in roots:
  i=root["axis"];ids=np.asarray(root["rings"],np.int32);q=keys[19][ids].astype(float);m=metrics(q);cen=q.mean(1);top=np.asarray([p["top_m"] for p in m]);grade=np.asarray([p["grade_width_m"]for p in m]);dt=np.diff(top)
  recs.append({"axis":i,"rings":m,"r5_actual_ring_centres_m":cen.tolist(),"actual_top_upslope_rings":[j+1 for j,v in enumerate(dt)if v>.004 and (top[j]>.004 or top[j+1]>.004)],"grade_cross_with_exposed_width_lt_0p06m":[j for j,(w,h)in enumerate(zip(grade,top))if 0<w<.06 and h>.006]})
 proof={"schema":"anuxeve.rare-tree.r6-actual-r5-root-sections-census.v1","species":k,"actual_r5_native_master_and_key":p,"actual_r5_root_axes":recs,"scope":"Actual same original R5 stored mature geometry and signed existing grade sections; exact hidden and exposed widths. No new native proof or claim that any one photographed pixel corresponds to a specific source root."}
 f=P/f"{k}-Actual-R5-Root-Crest-Seats.json"
 with f.open("x")as x:json.dump(proof,x,sort_keys=True,indent=2);x.write("\n")
 print(k,hashlib.sha256(f.read_bytes()).hexdigest())
 for rec in recs:
  print(rec["axis"],'up',rec["actual_top_upslope_rings"],'thin',rec["grade_cross_with_exposed_width_lt_0p06m"],[(q["ring"],q["top_m"],q["grade_width_m"],q["half_cap_over_grade_width"])for q in rec["rings"] if q["ring"]<=7])
if __name__=="__main__":run(sys.argv[1])
