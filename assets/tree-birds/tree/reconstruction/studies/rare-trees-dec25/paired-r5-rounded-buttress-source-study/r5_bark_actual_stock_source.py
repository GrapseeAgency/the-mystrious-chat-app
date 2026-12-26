"""Actual R4 current native P/D/A and metric chart exact readback; re-evaluate
the same physical native chart on the newly rounded original root body.
Stock NumPy; no native runtime. No old source or material changes.
"""
import sys,json,hashlib,struct
from pathlib import Path
import numpy as np
from r5_exact_native_inputs import HERE,B,R4,AGES,actual_r4
from r5_original_body_sparse_source import load_original_subset
assert np.__version__=="2.2.4"
def sha(b):return hashlib.sha256(b).hexdigest()
def bits(v):return {"bytes":v.nbytes,"sha256":sha(np.ascontiguousarray(v).tobytes())}
def read_fields(master,readback,pin):
 from selective_native_key_read import Source
 b=readback.read_bytes();assert sha(b)==pin["readback_sha"];j=json.loads(b);assert j["master_sha256"]==pin["encoded_sha"] and j["source_unchanged"] is True
 expected={**j["bark_fields"],**j["curvilinear_chart"]};assert set(expected)=={"rest","flow","birth","radial","axial"}
 target={v["sha256"]:n for n,v in expected.items()};assert len(target)==5;sizes={v["bytes"] for v in expected.values()};s=Source(master.read_bytes(),pin);assert s.take(0,12)==b"BLENDER-v403"
 got={};dups=0;o=12;blocks=0
 while o<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(o,24));o+=24;blocks+=1;assert n<225_000_000 and o+n<=s.raw[-1]
  if code==b"DATA" and n in sizes:
   data=s.take(o,n);h=sha(data)
   if h in target:
    name=target[h];assert expected[name]["bytes"]==n
    if name in got:assert data==got[name];dups+=1
    else:got[name]=data
  o+=n
  if code==b"ENDB":break
 assert code==b"ENDB" and o==s.raw[-1] and set(got)==set(expected)
 out={n:np.frombuffer(v,"<f4").reshape(pin["vertices"],3) if n in ("rest","flow","radial") else np.frombuffer(v,"<f4") for n,v in got.items()}
 return out,{"actual_r4_master_sha256":pin["encoded_sha"],"actual_r4_stock_readback_sha256":pin["readback_sha"],"actual_saved_native_five_fields":expected,"actual_block_header_count":blocks,"duplicate_actual_exact_payloads":dups,"native_frames_decoded":len(s.decoded),"scope":"Exact saved current actual independently reopened R4 bark source arrays and curvilinear chart matched by physical native DATA SHA, no new Blender."}
def main(k):
 keys,w,roots,rids,trunk,meta,dense,off,flat,roles,hosts,spec,m,rb=actual_r4(k,[19])
 from asymmetric_bark_fields import local_fields
 import paired_root_r4_curvilinear_grain as grain
 import r5_rounded_original_root_body as geometry
 old=keys[19];orig=load_original_subset(k,roots,old,19);new,_=geometry.reshape(old,orig,roots,meta,1.,k)
 pr=json.loads((HERE/f"{k}-r5-rounded-original-root-body-all-age-stock-proof.json").read_bytes());expected=next(q for q in pr["all_age_witnesses"] if q.get("index")==19);assert bits(new)["sha256"]==expected["candidate_sha256"]
 f,read=read_fields(m,rb,R4[k]);assert np.array_equal(f["rest"],old)
 prior=(f["rest"],f["flow"],f["birth"]);new_b,bw=local_fields(meta,dense,old,new,*prior)
 old_chart,cw0=grain.fields(meta,dense,off,flat,roles,old)
 assert np.array_equal(old_chart[0],f["radial"]) and np.array_equal(old_chart[1],f["axial"])
 new_chart,cw=grain.fields(meta,dense,off,flat,roles,new)
 cr=np.flatnonzero(np.any(old_chart[0]!=new_chart[0],axis=1));ca=np.flatnonzero(old_chart[1]!=new_chart[1])
 assert np.all(np.isin(cr,rids)) and np.all(np.isin(ca,rids)) and np.array_equal(new_b[2],f["birth"])
 j={"schema":"anuxeve.rare-tree.r5-rounded-root-metric-bark-actual-stock-proof.v1","species":k,"actual_r4_parent_sha256":R4[k]["encoded_sha"],"actual_r4_stock_readback_sha256":R4[k]["readback_sha"],"actual_saved_native_five_fields":read,"actual_old_native_fields":{n:bits(q) for n,q in zip(("rest","flow","birth"),prior)},"actual_r5_future_native_original_fields":{n:bits(q) for n,q in zip(("rest","flow","birth"),new_b)},"actual_local_bark_update":bw,"old_chart_exact_replay":cw0,"new_curvilinear_chart":cw,"changed_native_radial_chart_vertices":len(cr),"changed_native_axial_chart_vertices":len(ca),"all_unrelated_chart_vertices_exact":len(old)-len(np.unique(np.r_[cr,ca])),"new_species_material_source_sha256":sha((HERE/"r5_species_interrupted_metric_bark.py").read_bytes()),"numpy":np.__version__,"scope":"Actual R4 exact old field and metric chart bytes, new physical root-dependent chart same original index/native material surface. No material graph authored or optics yet; future additive native author required."}
 p=HERE/f"{k}-r5-actual-dependent-bark-stock-proof.json"
 with p.open("x") as q:json.dump(j,q,sort_keys=True,indent=2)
 print(k,"root bark",p.name,sha(p.read_bytes()),"chart",len(cr),len(ca),flush=True)
if __name__=="__main__":main(sys.argv[1])
