"""Light actual packed R54 source geometry witness for R551 young needle
tip silhouette, at true source age/owner world scale. All old needle
centers/directions/lengths/clocks retained. No pair/triangle collision scan,
native render or photoreal claim."""
import argparse,json,hashlib,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'colorado-blue-spruce/revision-d6/Source'))
from derive_d6_actual_juvenile_cambium_r5 import build,radial_gain,child_gain,world_scales
from native_spruce_r21_exact_authoritative_needle_merge import actual_merge
from native_spruce_r51_accepted_first_flush import append_accepted
from derive_d6_r551_actual_juvenile_needle_variant_and_wax_source import sm,opening
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(np.linalg.norm(x),1e-12)
def rot(d):
 z=unit(np.asarray(d));up=np.array([0.,0.,1.]);y=up-z*(up@z)
 if np.linalg.norm(y)<1e-9:y=np.array([0.,1.,0.])-z*z[1]
 y=unit(y);x=unit(np.cross(y,z));y=unit(np.cross(z,x));return np.stack((x,y,z),axis=1)
def delta(r,raw,a):
 rows=r['actual_source_keys'];ages=np.array([x['age']for x in rows]);j=min(len(rows)-2,max(0,int(np.searchsorted(ages,a,'right')-1)));u=float(np.clip((a-ages[j])/(ages[j+1]-ages[j]),0,1))
 def get(x):return np.frombuffer(raw[x['offset']:x['offset']+x['bytes']],'<f4').reshape(-1,3).astype('f8')
 b=get(rows[-1]);return get(rows[j])*(1-u)+get(rows[j+1])*u-b
def main(cache,schedule,diagnostic,direction,flush,variants,out):
 assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();D=json.loads(raw);B=D['blueprint'];Q=D['branches'];P=build('spruce');p=json.loads((schedule/'source-proof.json').read_bytes());buf=(schedule/'bounded-native-relative-keys.f32').read_bytes();assert H(buf)==p['actual_native_relative_key_source_sha256']=='f54c42adaf1350b1365b61c839306b99b0d0d71c3e08f404c2b969e9915347c7';S={r['axis']:r for r in p['actual_source_object_rows']}
 b=(diagnostic/'actual-native-original-needle-rows.json').read_bytes();old={int(k):v for k,v in json.loads(b).items()};new={int(k):v for k,v in json.loads((direction/'source-needle-orientation.json').read_bytes()).items()};rows,_=actual_merge(old,new,diagnostic);R,ad=append_accepted(rows,flush);vraw=(variants/'actual-juvenile-needle-shape-wax-source.json').read_bytes();vp=json.loads((variants/'source-proof.json').read_bytes());assert H(vraw)==vp['actual_source_geometry_sha256'];V=json.loads(vraw);assert V['actual_juvenile_source_rows_sha256']==ad['actual_all_1570_direct_source_rows_sha256'];rec={(x['actual_axis'],x['actual_persistent_station']):x for x in V['actual_literal_station_variant_records']};X=[np.asarray(x['actual_exact_old_local_delta'])for x in V['actual_physical_variants']];proto=np.asarray(V['actual_original_needle_prototype_vertices']);assert len(rec)==1570
 dates=(.85,2.8,6.2,13.2,23.2,34.2);report=[]
 for age in dates:
  sc=world_scales(P,age);T=np.asarray(B['thin']);F=np.asarray(B['full']);tr=T+(F-T)*radial_gain(age)+delta(S[-1],buf,age);rows0=[]
  for i,rs in R.items():
   live=[q for q in rs if q['birth']<age<q['retire']]
   if not live:continue
   if rs[0]['kind']==0:wood=tr
   else:
    z=Q[str(i)];t=np.asarray(z['thin']);f=np.asarray(z['full']);wood=t+(f-t)*child_gain(P.axes[i],age)
    if str(P.axes[i].parent)in Q:
     n=z['sides'];wood[:n]=t[:n]+(f[:n]-t[:n])*child_gain(P.axes[P.axes[i].parent],age)
    wood+=delta(S[i],buf,age)
   dirs=[];dirs1=[];len0=[];len1=[];tip=[];dif=[];rad=[];rad1=[]
   for q in live:
    a,b=wood[q['wood_index0']],wood[q['wood_index1']];u=q['edge_fraction'];seat=a*(1-u)+b*u;v0=rec[i,q['index']];g=sm((age-q['birth']-.06)/.62);L=q['length']*opening(age,q['birth']);M=rot(q['direction']);oldp=(M@proto[-4:].mean(0))*L;newp=(M@(proto[-4:]+X[v0['actual_shape_variant_id']][-4:]*g).mean(0))*L;T0=unit(np.asarray(P.axes[i].at(min(.999,q['source_site_t']+.013)))-np.asarray(P.axes[i].at(max(0,q['source_site_t']-.013))));s=oldp-T0*(oldp@T0);s1=newp-T0*(newp@T0);d=math.degrees(math.acos(float(np.clip(unit(s)@unit(s1),-1,1))));dif.append(d);tip.append(float(np.linalg.norm(oldp-newp)*sc[i]));len0.append(float(np.linalg.norm(oldp)*sc[i]));len1.append(float(np.linalg.norm(newp)*sc[i]));rad.append(float(np.linalg.norm(s)*sc[i]));rad1.append(float(np.linalg.norm(s1)*sc[i]))
    assert np.isfinite(seat).all() and np.array_equal(X[v0['actual_shape_variant_id']][:4],np.zeros((4,3)))
   rows0.append(dict(axis=i,actual_live_needles=len(live),actual_same_source_base_ring_and_seat_exact=True,actual_real_owner_hierarchy_world_scale=sc[i],actual_old_mean_physical_tip_length_m=float(np.mean(len0)),actual_new_mean_physical_tip_length_m=float(np.mean(len1)),actual_old_mean_radial_tip_reach_m=float(np.mean(rad)),actual_new_mean_radial_tip_reach_m=float(np.mean(rad1)),actual_max_tip_center_deflection_world_m=max(tip),actual_max_radial_tip_angular_change_degrees=max(dif)))
  report.append(dict(actual_source_age_years=age,actual_active_owner_rows=rows0,actual_total_original_direct_needles=sum(x['actual_live_needles']for x in rows0),actual_max_world_tip_deflection_m=max((x['actual_max_tip_center_deflection_world_m']for x in rows0),default=0.),actual_max_radial_tip_angular_change_degrees=max((x['actual_max_radial_tip_angular_change_degrees']for x in rows0),default=0.)))
  print('actual packed whorl age',age,'sites',report[-1]['actual_total_original_direct_needles'],flush=True)
 assert report[-1]['actual_total_original_direct_needles']==0 and report[-2]['actual_total_original_direct_needles']==0 and max(x['actual_max_world_tip_deflection_m']for x in report)<.002
 q=dict(scope='Actual packed R54 source support positions and owner world-scale R551 young needle physical tip silhouette, no collision or optic guarantee. All original attachment/rotation/step clocks unchanged, adult source unaffected.',actual_candidate_ready=True,actual_original_R54_literal_packed_source_sha256=H(buf),actual_R551_source_variant_sha256=H(vraw),actual_original_1570_source_rows_sha256=ad['actual_all_1570_direct_source_rows_sha256'],actual_source_age_rows=report,actual_max_physical_world_tip_deviation_m=max(x['actual_max_world_tip_deflection_m']for x in report),actual_max_radial_tip_angular_change_degrees=max(x['actual_max_radial_tip_angular_change_degrees']for x in report));out.write_bytes(J(q));print({k:v for k,v in q.items()if k!='actual_source_age_rows'})
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','schedule','diagnostic','direction','flush','variants','out')];a=p.parse_args();main(a.cache,a.schedule,a.diagnostic,a.direction,a.flush,a.variants,a.out)
