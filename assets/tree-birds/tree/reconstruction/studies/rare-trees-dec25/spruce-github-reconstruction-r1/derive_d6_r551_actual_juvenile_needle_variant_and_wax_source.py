"""Actual R55 young needle physical variants and local wax clock source.
All exact R21 original 744 and R51 supplemental826 donor records, source
directions, bases, lengths, birth/retirement, adult 5488 sprays unchanged.
No native render or broad collision search. Six-section four-angled stiff
needle forms, base identical to old prototype and no radial enlargement."""
import json,hashlib,math,argparse,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'colorado-blue-spruce/revision-d6/Source'))
from native_spruce_r21_exact_authoritative_needle_merge import actual_merge
from native_spruce_r51_accepted_first_flush import append_accepted
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x):x=float(np.clip(x,0,1));return x*x*(3.-2.*x)
def opening(a,b):
 x=float(np.clip((a-b)/.32,0,1));return x*x*x*(x*(6*x-15)+10)
def prototype():
 V=[];F=[]
 for j in range(6):
  s=j/5;r=.037*(1.-s)**.52+.0016
  for k in range(4):
   t=.78+k*math.tau/4;V.append((r*math.cos(t),r*.89*math.sin(t)+.076*s*s,s))
 for j in range(5):
  for k in range(4):F.append((4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k))
 F.extend(((3,2,1,0),(20,21,22,23)));return np.asarray(V,'f8'),F
def variant(old,sweep,arch,taper):
 # Same actual four-angled original base and z-axis length. Stiff subtle
 # end bend, gradually visible after original true opening; tip shoulder
 # narrower, not thicker or longer than existing original donor.
 V=[]
 for j in range(6):
  s=j/5;Q=old[4*j:4*j+4];c=Q.mean(0);rad=Q-c
  f=1.-taper*s**1.5
  if j==5:f*=.38
  dx=sweep*s*s;dy=arch*s*s;V.extend((c+rad*f+np.array([dx,dy,0.])).tolist())
 v=np.asarray(V,'f8');v[:4]=old[:4];v[:,2]=old[:,2];return v
def wax(elapsed,day,seed,t):
 young=sm((elapsed-.18)/1.1);aged=1.-.20*sm((elapsed-3.5)/2.5);surface=.55+.45*max(0.,math.sin(math.pi*t))**.8
 return float(np.clip((.10+.68*young)*aged*(.70+.30*seed)*surface*(1.+.04*math.cos(day*math.tau/365)),0,1))
def main(diagnostic,direction,flush,out):
 assert not out.exists();b=(diagnostic/'actual-native-original-needle-rows.json').read_bytes();assert H(b)=='c295b4ede32d4e9fb5150617ccd237279d5357fb98925e42523e697a57075dbd';old={int(k):v for k,v in json.loads(b).items()};new={int(k):v for k,v in json.loads((direction/'source-needle-orientation.json').read_bytes()).items()};rows,repair=actual_merge(old,new,diagnostic);R,add=append_accepted(rows,flush);assert add['actual_new_826_source_count']==826
 oldshape,F=prototype();variants=[]
 # Fixed deterministic families: firmer terminal leader, natural slight
 # left/right turn along whorls, gentle older outward bow; actual source
 # direction at base unchanged across all variants.
 options=[(-.018,-.025,.09),(.018,-.018,.08),(0.,-.030,.06),(-.024,.018,.11),(.023,.024,.10),(-.011,.035,.08),(.014,.040,.08)]
 for j,(s,a,t)in enumerate(options):
  V=variant(oldshape,s,a,t);delta=V-oldshape;assert np.array_equal(V[:4],oldshape[:4])and np.array_equal(V[:,2],oldshape[:,2])and np.max(np.abs(delta[:,2]))==0
  diam=[];old_diam=[]
  for k in range(6):
   x=V[k*4:k*4+4];y=oldshape[k*4:k*4+4];d=max(np.linalg.norm(x[i]-x[(i+2)%4])for i in range(4));od=max(np.linalg.norm(y[i]-y[(i+2)%4])for i in range(4));assert d<=od+1e-13;diam.append(float(d));old_diam.append(float(od))
  # The actual same original topology remains closed; all triangles
  # retain non-zero physical area and four-angled section geometry.
  tri=np.asarray([(x[0],x[k],x[k+1])for x in F for k in range(1,len(x)-1)]);p=V[tri];areas=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5;assert areas.min()>1e-9
  variants.append(dict(id=j,actual_local_vertices=V.tolist(),actual_exact_old_local_delta=delta.tolist(),actual_original_same_24_source_face_topology=F,actual_same_base_section_exact=True,actual_no_section_diameter_enlargement=True,actual_section_diameter_ratio=[x/y for x,y in zip(diam,old_diam)],actual_min_normalized_triangle_area=float(areas.min()),actual_tip_delta_normalized_m=float(np.linalg.norm(V[-4:].mean(0)-oldshape[-4:].mean(0)))))
 stations=[];source_rows_hash=H(J({str(k):v for k,v in R.items()}));ages=(.85,2.8,6.2,13.2,23.2,34.2);summ=[];by={}
 for i,rows0 in R.items():
  for r in rows0:
   phase=.5+.5*math.sin(r['index']*2.399963229728653+i*.76491+r['source_site_t']*2.2);seed=.5+.5*math.sin(r['index']*1.61803398875+i*1.038+r['tone']*4.2)
   # fixed source family per station, not age-dependent variant swapping
   if r['kind']==0:k=min(2,int(phase*3))
   else:k=3+min(3,int(phase*4))
   e=dict(actual_axis=i,actual_persistent_station=r['index'],actual_shape_variant_id=k,actual_wax_seed=seed,actual_original_source_row_sha256=H(J(r)));stations.append(e);by[i,r['index']]=e
 assert len(stations)==1570 and len(by)==1570 and H(J({str(k):v for k,v in R.items()}))==source_rows_hash==add['actual_all_1570_direct_source_rows_sha256']
 for age in ages:
  for day in (90.,203.,315.):
   live=[];base=[];w=[];widthrat=[];groups={}
   for i,rows0 in R.items():
    for r in rows0:
     if not r['birth']<age<r['retire']:continue
     z=by[i,r['index']];j=z['actual_shape_variant_id'];x=variants[j];op=opening(age,r['birth']);g=sm((age-r['birth']-.06)/.62);length=r['length']*op;off=length*g*x['actual_tip_delta_normalized_m'];live.append(off);base.append(length);w.append(wax(age-r['birth'],day,z['actual_wax_seed'],.6));widthrat.extend(x['actual_section_diameter_ratio']);groups.setdefault(i,set()).add(j)
   assert max(live,default=0.)<.002 and all(0<=x<=1 for x in w)
   summ.append(dict(actual_age_years=age,actual_local_day=day,actual_original_live_station_count=len(live),actual_visible_original_nonzero_length_count=sum(x>.006 for x in base),actual_mean_physical_tip_deflection_m=float(np.mean(live))if live else 0.,actual_max_physical_tip_deflection_m=max(live,default=0.),actual_min_needle_mid_wax_field=min(w,default=0.),actual_max_needle_mid_wax_field=max(w,default=0.),actual_mean_needle_mid_wax_field=float(np.mean(w))if w else 0.,actual_live_whorl_or_leader_owners_with_multiple_physical_needle_families=sum(len(s)>1 for s in groups.values())))
 assert all(x['actual_original_live_station_count']==0 for x in summ if x['actual_age_years']==34.2)
 raw=J(dict(actual_original_needle_prototype_vertices=oldshape.tolist(),actual_original_prototype_faces=F,actual_physical_variants=variants,actual_literal_station_variant_records=stations,actual_juvenile_source_rows_sha256=source_rows_hash,actual_young_only=True,actual_original_mature_linked_sprays_unchanged=5488));out.mkdir(mode=0o700);(out/'actual-juvenile-needle-shape-wax-source.json').write_bytes(raw);q=dict(scope='R551 actual direct young needle physical four-angled stiff bending/taper variants, original authoritative source IDs/direction/length/clocks/hosts exact, per-station wax age and mild local weather. Light pure source proof only; native/actual interneedle/optic acceptance pending.',actual_candidate_ready=True,actual_juvenile_authoritative_1570_rows_sha256=source_rows_hash,actual_original_744_rows_repair_receipt=repair,actual_exact_826_addon_source_receipt=add,actual_variant_count=len(variants),actual_source_bytes=len(raw),actual_source_geometry_sha256=H(raw),actual_all_original_source_records_unchanged=True,actual_original_mature_linked_sprays_unchanged=5488,actual_source_age_and_day_witness_rows=summ)
 (out/'source-proof.json').write_bytes(J(q));print({k:v for k,v in q.items()if k not in ('actual_source_age_and_day_witness_rows','actual_original_744_rows_repair_receipt','actual_exact_826_addon_source_receipt')},flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('diagnostic','direction','flush','out')];a=p.parse_args();main(a.diagnostic,a.direction,a.flush,a.out)
