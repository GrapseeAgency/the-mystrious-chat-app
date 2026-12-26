"""Actual native current R6 mature litter exact donor and old seat fields:
match pure original donor coordinates and actual mature ground-seat DATA
payloads in current native archive. Measure true physical leaf settling
height over original piecewise soil, not a camera or synthetic image."""
import sys,json,hashlib,struct,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study"),str(B/"paired-r6-real-rounded-root-grade-source-study"),str(B/"grounded-cambial-pair-v52-v41-source")]
from actual_petiole_lifetime_frame_source import read_inputs,R3,rot
from selective_native_key_read import extract_keys,Source
from r6_living_side_root_body_v2 import soil_grid,soil_floor_bounds
from grounded_root_relief import grade
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2.*t)
def oldground(rows,adult):
 # Literal source old adult land_z scalar math, actual old source
 # used NumPy f32 native adult source coordinates and Python phase.
 out=[]
 for a in rows:
  x,y,z=adult[a["host"]];f=a["phase"];x=x+.87+.68*math.sin(17.2*f)+.25*z;y=y+.56*math.cos(16.3*f)
  h=.008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))
  out.append((x,y,h+.017+(.005 if a["variant"]%2 else .001)))
 return np.asarray(out,np.float32)
def scans(path,pin,target):
 s=Source(path.read_bytes(),pin);assert s.take(0,12)==b"BLENDER-v403";off=12;by={};nsize={q.nbytes for q in target.values()};H={digest(q):n for n,q in target.items()}
 while off<s.raw[-1]:
  code,n,_,_,_=struct.unpack("<4sIQII",s.take(off,24));off+=24;assert 0<=n<225_000_000 and off+n<=s.raw[-1]
  if code==b"DATA"and n in nsize:
   q=s.take(off,n);h=hashlib.sha256(q).hexdigest()
   if h in H:by[H[h]]=by.get(H[h],0)+1
  off+=n
  if code==b"ENDB":break
 assert code==b"ENDB"and off==s.raw[-1];return by
def bound(u,grid,lo,hi):
 a=np.searchsorted(u,lo,side="right")-1;b=np.searchsorted(u,hi,side="right");assert np.all(a>=0)and np.all(b<len(u));return np.asarray([np.max(grid[y:yy+1,x:xx+1])for (x,y),(xx,yy)in zip(a,b)])
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);adult=keys[19];cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";rows=[q for q in json.loads(cache.read_bytes())[0]if q["spur"]!=-1];targets={};donors={};data={}
 for i in range(4):
  v,f,mt=lamina(k,i);coords=np.asarray(v,np.float32);targets[f"actual_original_donor_{i}"]=coords;donors[i]=coords
  live=[q for q in rows if q["variant"]==i];sample=[q for q in live if q["index"]%4==0];targets[f"actual_old_mature_live_ground_{i}"]=oldground(live,adult);targets[f"actual_old_mature_litter_ground_{i}"]=oldground(sample,adult);data[i]=sample
 found=scans(a,n,targets);needall=set(found)==set(targets);print(k,"actual native DATA matches",sorted(found),flush=True)
 assert needall,"actual original current R6 native donor and old ground field bytes exact"
 u=soil_grid();grid=grade(u[None,:],u[:,None]);assert abs(grid[70,51]-grade(u[51],u[70]))<1e-15
 gaps=[];gnew=[];rows0=[];xyground=[];root_suspect=0
 for i in range(4):
  sample=data[i];land=targets[f"actual_old_mature_litter_ground_{i}"].astype(float);ph=np.asarray([q["phase"]for q in sample],np.float32).astype(float);sz=np.asarray([q["scale"]for q in sample],np.float32).astype(float);born=np.asarray([q["age"]for q in sample],np.float32).astype(float)
  enabled=sm(born,born+.12,1.);fac=enabled*sz;valid=np.flatnonzero(fac>.018);V=donors[i].astype(float)
  for lo in range(0,len(valid),128):
   j=valid[lo:lo+128];a0=ph[j];R=rot(np.column_stack((.14*np.sin(a0),.12*np.sin(a0*13.),a0*math.tau)))
   v=np.einsum("nij,kj->nki",R,V)*fac[j,None,None];actual=v+land[j,None,:];floor0,floor1=soil_floor_bounds(actual[:,:,0],actual[:,:,1]);gap=np.min(actual[:,:,2]-floor1,axis=1)
   xy=actual[:,:,:2];b=bound(u,grid,xy.min(1),xy.max(1));z=b-v[:,:,2].min(1)+.00030;new=v.copy();new[:,:,0]+=land[j,0,None];new[:,:,1]+=land[j,1,None];new[:,:,2]+=z[:,None];l,h=soil_floor_bounds(new[:,:,0],new[:,:,1]);gg=np.min(new[:,:,2]-h,axis=1)
   gaps.extend(gap.tolist());gnew.extend(gg.tolist());rows0.extend([int(sample[x]["index"])for x in j]);xyground.extend(land[j,:2].tolist());root_suspect+=int(np.sum(np.linalg.norm(land[j,:2],axis=1)<1.25))
 q=np.asarray(gaps);z=np.asarray(gnew);assert np.all(z>=.00029)
 d={"schema":"anuxeve.rare-tree.r6-actual-native-mature-litter-donor-floor-census.v1","species":k,"actual_native_source":p,"actual_existing_native_stock_readback_sha256":sha(r),"exact_native_donor_and_old_ground_field_matches":{n:{"sha256":digest(a),"bytes":a.nbytes,"actual_matching_native_DATA_payloads":found[n]}for n,a in targets.items()},"actual_existing_old_mature_litter_visible_rows":len(q),"actual_old_source_stock_visible_litter_at_f615":next(x["native_organ_counts"].get("litter",0)for x in json.loads(r.read_bytes())["frames"]if x["frame"]==615),"actual_old_source_min_floor_gap_m_percentiles":np.quantile(q,[0,.01,.1,.5,.9,.99,1]).tolist(),"actual_old_source_floor_gap_gt5mm":int(np.sum(q>.005)),"actual_old_source_floor_gap_gt10mm":int(np.sum(q>.010)),"actual_old_source_floor_penetration_below_1mm":int(np.sum(q<-.001)),"actual_new_donor_global_cell_conservative_floor_contact_gap_m_percentiles":np.quantile(z,[0,.01,.1,.5,.9,.99,1]).tolist(),"actual_new_conservative_floor_gap_gt5mm":int(np.sum(z>.005)),"old_landing_center_within_1p25m_root_room_requires_root_check":root_suspect,"actual_source_grounded_litter_original_stable_ids_sha256":digest(np.asarray(rows0,np.int32)),"scope":"Actual exact R6 native donor and original old ground-seat DATA payloads, actual sampled original mature litter stable rows and actual ground orientation/source scale. Conservative true native soil upper bound; root clearance separately required, no actual rendered pixel or art claim."}
 f=P/f"{k}-Actual-R6-Mature-Litter-Donor-Soil-Source-Census.json"
 with f.open("x")as w:json.dump(d,w,sort_keys=True,indent=2);w.write("\n")
 print(k,sha(f),len(q),"old gap median",np.median(q),">1cm",int(np.sum(q>.01)),"new median",np.median(z),"root needs",root_suspect,flush=True)
if __name__=="__main__":run(sys.argv[1])
