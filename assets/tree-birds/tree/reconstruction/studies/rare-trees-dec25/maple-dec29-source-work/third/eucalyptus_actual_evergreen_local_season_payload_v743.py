"""V743 actual V734/V736/V742 tropical evergreen seasonal source payload.
Distinct local wet-season/annual flush clocks; no temperate autumn leaf swap.
All 2,137 original linked site clocks, original needle/leaf data archived,
new terminal body source qualified local. External V733/old V7291/wind/native
held. Source bitsets avoid millions of unique meshes/objects.
"""
import argparse,hashlib,json,math,functools
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
@functools.lru_cache(maxsize=None)
def inverse(v):
    lo,hi=0.,1.
    for _ in range(52):
        x=(lo+hi)*.5
        if x*x*(3.-2.*x)<v:lo=x
        else:hi=x
    return (lo+hi)*.5

def main(clock,renew,leaves,proof,out):
    cb=clock.read_bytes();rb=renew.read_bytes();lb=leaves.read_bytes();p=json.loads(proof.read_bytes());assert H(cb)=='847676ab53b28d229cd8529c190960624c1e6e0eaf1452799ede84ae11322d09'and H(rb)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e'and H(lb)==p['actual_new_source_sha256']=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94';assert all(not x['actual_remaining_new_wood_holds']and not x['actual_remaining_concurrent_leaf_holds']for x in p['templates']);C=json.loads(cb);R=json.loads(rb);L=json.loads(lb);assert len(C['sites'])==len(R['site_clock'])==2137
    roots=[]
    for var in (0,1):
        rr={(x['host_stem'],x['generation'],x['node'],x['opposed_side']):x for w in R['templates'][var]for x in w['new_nodes']};y=L['templates'][var];assert len(rr)==len(y)==1100;roots.append((np.asarray([x['generation']for x in y],'i4'),np.asarray([inverse(rr[x['host_stem'],x['generation'],x['node'],x['opposed_side']]['stem_station'])for x in y]),np.asarray([x['host_stem']for x in y],'i4'),np.asarray([x['node']for x in y],'i4'),np.asarray([x['opposed_side']for x in y],'i4')))
    states=[(age,day)for age in (13.2,23.2,27.5,34.2)for day in (15,90,203,300)];stats={str(age)+'/'+str(day):dict(active_sites=0,old_visible=0,old_full=0,new_visible=0,new_full=0,new_partial=0,current_successor_extension_sites=0,older_full_terminal_generations=0)for age,day in states};data=[]
    for s,q in zip(C['sites'],R['site_clock']):
        host=s['host'];idx=s['index'];var=s['variant'];r=s['original'];assert q['host']==host and q['index']==idx and q['variant']==var and q['original_birth']==r['birth']and q['original_retire']==r['retire'];lf=np.asarray(s['individual_leaf_days'],'f8');assert len(lf)==90;ids=np.arange(90);oldlife=1.75+.85*((ids*191+host*113+idx)%997)/996.;old_ret=r['birth']+lf[:,1]/365.2425+oldlife;gen,station,stem,node,side=roots[var];first=q['first_successor_birth'];new_born=first+gen+.17*station+.005;new_full=new_born+.05;new_life=1.8+.6*((host*31+idx*19+stem*43+gen*101+node*59+side*7)%997)/996.;new_ret=new_full+new_life
        for age,day in states:
            if not r['birth']<age<r['retire']:continue
            weather=math.floor(age)+day/365.;elapsed=(age-r['birth'])*365.2425;old=smooth((elapsed-lf[:,0])/(lf[:,1]-lf[:,0]));old=np.where(weather<old_ret,old,0.);new=smooth((weather-new_born)/(new_full-new_born));new=np.where(weather<new_ret,new,0.);of=np.rint(old*255).astype('u1');nf=np.rint(new*255).astype('u1');current=int(math.floor(weather-first));phase=weather-first-current;partial=float(smooth(phase/.17))if current>=0 else 0.;z=stats[str(age)+'/'+str(day)];z['active_sites']+=1;z['old_visible']+=int(np.sum(of>0));z['old_full']+=int(np.sum(of==255));z['new_visible']+=int(np.sum(nf>0));z['new_full']+=int(np.sum(nf==255));z['new_partial']+=int(np.sum((nf>0)&(nf<255)));z['current_successor_extension_sites']+=int(current>=0 and 0<partial<1);z['older_full_terminal_generations']+=max(0,current)*11
            def mask(x):return np.packbits(x>0,bitorder='little').tobytes().hex(),[[int(i),int(x[i])]for i in np.flatnonzero((x>0)&(x<255))]
            ob,op=mask(of);nb,np0=mask(nf);data.append(dict(host=host,index=idx,variant=var,actual_original_age=age,local_weather_day=day,source_calendar_time=weather,old_leaf_active_bits=ob,new_leaf_active_bits=nb,old_partial_leaf_opening=op,new_partial_leaf_opening=np0,older_full_terminal_generations=max(0,current),current_terminal_generation=current,current_terminal_extension_fraction=partial))
    for age in (13.2,23.2,27.5,34.2):assert all(stats[str(age)+'/'+str(day)]['old_visible']+stats[str(age)+'/'+str(day)]['new_visible']>0 for day in (15,90,203,300))
    b=raw(data);out.mkdir(exist_ok=False);(out/'eucalyptus-actual-evergreen-local-season-payload-v743-source.json').write_bytes(b);q=dict(scope='actual tropical evergreen local tissue/annual successor seasonal source; no whole crown defoliation; V742 local new leaf geometry source actual; old V7291 geometry and V733 external contacts/wind/native/art separately held.',actual_prior_V734_source_sha256=H(cb),actual_prior_V736_source_sha256=H(rb),actual_prior_V742_source_sha256=H(lb),actual_original_source_sites=2137,actual_source_season_site_rows=len(data),actual_source_payload_sha256=H(b),actual_source_payload_bytes=len(b),actual_evergreen_state_statistics=stats,original_site_clock_immutable=True,external_V733_held=True);(out/'eucalyptus-actual-evergreen-local-season-payload-v743-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('clock','renew','leaves','proof','out')];a=p.parse_args();main(a.clock,a.renew,a.leaves,a.proof,a.out)
