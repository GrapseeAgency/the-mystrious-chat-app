"""Read actual previously stock-reopened R3/R4 root section geometry.
This is source evidence, not a render or replacement. Native original ring
order, existing axis path, exact source keys and graded cross-sections.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;C=B/"paired-primary-collar-birth-seat-c1-source-study"
sys.path[:0]=[str(C)]
from paired_primary_collar_stock_readback import read_inputs,PINS as R3,AGES
from paired_primary_collar_stock_zstd import PIN as ZSTDPIN
R4={
"ginkgo":{"parent_dir":"autumn-gold-ginkgo-v52r4-root-grain-native-author-first","master":"Autumn-Gold-Ginkgo-Root-and-Grain-v5.2r4.blend","readback_dir":"autumn-gold-ginkgo-v52r4-root-grain-native-reopen-first","encoded_bytes":72107285,"encoded_sha":"4a98be675bbcfb4cc24d778a724f573fec9d22049a7f74b1eb379e8db78de72e","decoded_bytes":230963446,"frames":293,"vertices":529964,"readback_sha":"ea15997b52aefd6211617ca6a78a16b20e9ce5b4af9088a38ffd85cdcae22f11"},
"sweetgum":{"parent_dir":"american-sweetgum-v41r4-root-grain-native-author-first","master":"American-Sweetgum-Root-and-Grain-v4.1r4.blend","readback_dir":"american-sweetgum-v41r4-root-grain-native-reopen-first","encoded_bytes":47809440,"encoded_sha":"013fe0820ab4f9345fb704efdef22e08112a0ded44fa879e18a6c00f77a04a79","decoded_bytes":143163496,"frames":201,"vertices":290447,"readback_sha":"220a348f99df861e19a797348a33614a9218ec67e4de0a2ba4b10a284e2ec5c4"}}
def read_actual(k,indices=(19,)):
 r3m,r3b,meta,dense,off,flat,hosts,spec,_=read_inputs(B,k)
 from selective_native_key_read import extract_keys
 from grounded_root_relief import source_arrays,grade
 r4=R4[k];m=B/r4["parent_dir"]/r4["master"];rb=B/r4["readback_dir"]/"Native-Lifecycle-Readback.json"
 keys,x=extract_keys(m,rb,r4,list(indices));old,y=extract_keys(r3m,r3b,R3[k],list(indices));roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 return keys,old,roots,rids,trunk,hosts,meta,dense,off,flat,x,y
def cross_width(lat,h,lev):
 h=h-lev;ids=h>0;z=list(lat[ids]);hn=np.roll(h,-1);ln=np.roll(lat,-1)
 for i in range(len(lat)):
  if ids[i]!=(hn[i]>0):z.append(lat[i]+(-h[i])*(ln[i]-lat[i])/(hn[i]-h[i]))
 return float(np.ptp(z)) if len(z)>1 else 0.
def metrics(q):
 from grounded_root_relief import grade
 q=q.astype(np.float64);cen=q.mean(1);d=np.gradient(cen[:,:2],axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-12);side=np.stack((-d[:,1],d[:,0]),axis=1)
 lat=np.einsum("ijk,ik->ij",q[:,:,:2]-cen[:,None,:2],side);h=q[:,:,2]-grade(q[:,:,0],q[:,:,1]);top=h.max(1);bottom=h.min(1);W=np.ptp(lat,axis=1);station=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cen[:,:2],axis=0),axis=1))]
 rows=[]
 for j in range(len(q)):
  t=float(top[j]);w=cross_width(lat[j],h[j],0);half=cross_width(lat[j],h[j],max(0.,.5*t));rr=float(W[j]);rows.append({"ring":j,"station_m":round(float(station[j]),5),"top_m":round(t,5),"bottom_m":round(float(bottom[j]),5),"full_width_m":round(rr,5),"grade_width_m":round(w,5),"half_cap_width_m":round(half,5),"grade_width_over_top":round(w/max(1e-9,t),4) if t>0 else 0.,"half_cap_over_grade_width":round(half/max(1e-9,w),4) if w>1e-8 else 0.,"phase_lateral_alignment":round(float(lat[j,0]/max(rr/2,1e-12)),4),"phase_upper_a":round(float((h[j,3]+h[j,4])/2),5)})
 return rows
def main():
 k=sys.argv[1];keys,old,roots,rids,trunk,hosts,meta,dense,off,flat,x,y=read_actual(k)
 rows=[]
 for r in roots:
  ids=np.asarray(r["rings"],np.int32);rows.append({"axis":r["axis"],"r3":metrics(old[19][ids]),"r4":metrics(keys[19][ids])})
 j={"schema":"anuxeve.rare-tree.actual-r4-root-physical-section-readback.v1","species":k,"actual_r4_source":x,"actual_r3_source":y,"old_native_root_axes":rows,"scope":"Actual existing native source root ring coordinates only. Grade, true section width, exposed cap shape, root ring direction and original source phase. No render, no source edit."}
 path=P/f"{k}-actual-r4-section-proof.json"
 with path.open("x") as f:json.dump(j,f,indent=2,sort_keys=True)
 print(k,path.name,hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=="__main__":main()
