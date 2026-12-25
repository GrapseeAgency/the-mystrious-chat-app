"""First-year and adult leaf release/landing plan for exact original nodes.
No Blender, no native launch, no file writes. Actual original leaf IDs, indexed
bark seats, donor scales, original structural ages and annual clocks remain.
The first-year fall uses the *actual growing* wood at release; mature fall
uses its authentic adult rest. Actual native drop dates, total fall interval, opacity/scale handoff and annual clock stay exact.
A physically shorter airborne fraction reaches its local ground seat early
inside that same original release interval, preserving the rapid Ginkgo shed
without a wholesale canopy melt.
"""
from __future__ import annotations
import numpy as np
import hashlib
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
PRESETS={
 "sweetgum":{"prior":(.773,.132,.064),"min_airborne_fraction":.48,"span_airborne_fraction":.20},
 "ginkgo":{"prior":(.811,.023,.035),"min_airborne_fraction":.43,"span_airborne_fraction":.17}}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def native_field(a):return np.asarray(a,dtype=np.float32)
def source_release(spec,phase,branch,seat):
 c=PRESETS[spec["kind"]];need((spec["fall_base"],spec["fall_spread"],spec["fall_time"])==c["prior"],"only actual species' own source preset, not other co-located species defaults")
 # Exact original release date and original total release interval are NOT
 # rescheduled. Only the fraction spent in actual airborne motion changes.
 drop=native_field(spec["fall_base"]+phase*spec["fall_spread"])
 duration=native_field(spec["fall_time"]*.76+phase*(spec["fall_time"]*.24))
 varied=.5+.5*np.sin(phase*13.1+branch*.061+seat[:,1]*.39)
 fraction=native_field(c["min_airborne_fraction"]+c["span_airborne_fraction"]*varied)
 return drop,duration,fraction
def positions_at_ages(keys,ages,hosts):
 ages=np.asarray(ages,dtype=np.float64);need(ages.shape==hosts.shape and np.all((ages>=0)&(ages<=1)),"actual structural release ages")
 index=np.clip(np.searchsorted(AGES,ages,side="right")-1,0,len(AGES)-2)
 result=np.empty((len(hosts),3),dtype=np.float32)
 for i in np.unique(index):
  ix=np.flatnonzero(index==i);w=(ages[ix]-AGES[i])/(AGES[i+1]-AGES[i])
  result[ix]=keys[i][hosts[ix]].astype(np.float64)*(1-w[:,None])+keys[i+1][hosts[ix]].astype(np.float64)*w[:,None]
 return result
def landing(seat,phase,branch,kind):
 # Fall near each genuine existing branch; two-dimensional drift may swing
 # either way instead of universally pushing all upper leaves to screen-right.
 h=np.maximum(0.,seat[:,2]);length=np.minimum(1.6 if kind=="ginkgo" else 1.9,.13+.115*h)
 theta=phase*2*np.pi+branch*.037+.29*np.sin(seat[:,0]*.8+seat[:,1]*.42)
 x=seat[:,0]+length*(.31+.69*np.cos(theta));y=seat[:,1]+length*.66*np.sin(theta+.51)
 z=.008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))+.012
 return native_field(np.column_stack((x,y,z)))
def build(spec,rows,keys,key_hashes,age_at_season):
 k=spec["kind"];need(len(keys)==len(AGES)==len(key_hashes) and all(digest(native_field(q))==h for q,h in zip(keys,key_hashes)),"all actual authenticated original grounded key bytes")
 leaves=[r for r in rows[0] if r["spur"]!=-1];ids=np.asarray([r["index"] for r in leaves],dtype=np.int32)
 hosts=np.asarray([r["host"] for r in leaves],dtype=np.int32);branch=np.asarray([r["branch"] for r in leaves],dtype=np.int32)
 phase=native_field([r["phase"] for r in leaves]);birth=native_field([r["age"] for r in leaves]);scale=native_field([r["scale"] for r in leaves])
 need(len(ids)==len(set(map(int,ids))) and np.all(hosts>=0) and np.max(hosts)<len(keys[-1]),"exact true original leaf addresses")
 adult=native_field(keys[-1][hosts]);drop,duration,fraction=source_release(spec,phase,branch,adult)
 jage=native_field(age_at_season(drop));need(jage.shape==drop.shape and np.all((jage>0)&(jage<1)),"actual first-cycle structural release mapping")
 jseat=positions_at_ages(keys,jage,hosts)
 jground=landing(jseat,phase,branch,k);aground=landing(adult,phase,branch,k)
 jen=native_field(smooth(birth,birth+.071,jage)*smooth(.055,.175,jseat[:,2]))
 aen=native_field(smooth(birth,birth+.071,1.)*smooth(.055,.175,adult[:,2]))
 paired=(ids%4==0).astype(np.float32)
 # Original mature half-season must retain every originally visible attached
 # leaf. These values are used unchanged before actual abscission.
 fields={"fall_airborne_fraction":fraction,"fall_first_release_seat":jseat,"fall_first_ground":jground,"fall_adult_ground":aground,"fall_first_eligible":jen,"fall_adult_eligible":aen,"fall_has_paired_litter":paired}
 need(all(len(q)==len(ids) and np.all(np.isfinite(q)) for q in fields.values()),"real bounded primitive stored geometry attributes")
 # Old mature release visibility and motion density, evaluated from actual
 # original leaf source rows, not new output pixels.
 def counts(drop_values,dur_values,p,old):
  progress=np.clip((p-drop_values)/dur_values,0.,1.)
  weight=1.-smooth(.84,1.,progress)
  air=progress<(.84 if old else fraction)
  alive=(scale*aen*weight)>.018
  return {"attached":int(np.count_nonzero(alive&(progress==0))),"airborne":int(np.count_nonzero(alive&(progress>0)&air)),"settling":int(np.count_nonzero(alive&(~air)))}
 old_drop=native_field(spec["fall_base"]+phase*spec["fall_spread"]);old_dur=native_field(spec["fall_time"]*.76+phase*spec["fall_time"]*.24)
 clock_samples=[.53,.73,.78,.79,.80,.81,.82,.8310000896453857,.84,.85,.86,.87,.89,.91,.93,.96,.971362352371216]
 calendar=[{"phase":p,"old":counts(old_drop,old_dur,p,True),"same_timing_new_contact":counts(old_drop,old_dur,p,False)} for p in clock_samples]
 old_ground=np.column_stack((adult[:,0]+.87+.68*np.sin(17.2*phase)+.25*adult[:,2],adult[:,1]+.56*np.cos(16.3*phase)))
 first_visible=scale*jen>.018
 old_dist=np.linalg.norm(old_ground-jseat[:,:2],axis=1);new_dist=np.linalg.norm(jground[:,:2]-jseat[:,:2],axis=1)
 # Previous year's true eligibility is distinct from next winter/spring age.
 # At f196 native age is later than the first fall; using the authored clock
 # is required so newly grown twigs do not spawn fictitious fallen leaves.
 next_age=float(age_at_season(np.asarray([1.133],dtype=np.float32))[0])
 old_carry_enabled=(scale*smooth(birth,birth+.12,next_age)*smooth(.28,.54,next_age))>.018
 carry=paired>0
 ghost=int(np.count_nonzero(carry&old_carry_enabled&~first_visible))
 metrics={"species":k,"source_rows":len(ids),"original_paired_litter_rows":int(paired.sum()),"first_year_eligible_leaf_rows":int(first_visible.sum()),
  "adult_original_attached_rows":int(np.count_nonzero(scale*aen>.018)),"first_year_land_old_offset_m_median":float(np.median(old_dist[first_visible])),"first_year_land_new_offset_m_median":float(np.median(new_dist[first_visible])),
  "first_year_land_old_offset_m_max":float(np.max(old_dist[first_visible])),"first_year_land_new_offset_m_max":float(np.max(new_dist[first_visible])),
  "old_carry_potential_newborn_ghost_rows":ghost,"first_year_carry_eligible_paired_rows":int(np.count_nonzero(carry&first_visible)),"mature_release_samples":calendar,
  "field_hashes":{name:{"bytes":data.nbytes,"sha256":digest(data)} for name,data in fields.items()},
  "scope":"Stored plan fields describe actual original source leaf rows. Native author must use bounded precision actual FCurve age mapping; pure linear source time estimates are diagnostic only. Original drop date, duration, leaf fade and sampled litter fade timings stay identical. Native reedits and shaded motion remain separate; original litter is representative 1-in-4 geometry, not a literal all-leaf carpet."}
 return ids,hosts,fields,metrics
