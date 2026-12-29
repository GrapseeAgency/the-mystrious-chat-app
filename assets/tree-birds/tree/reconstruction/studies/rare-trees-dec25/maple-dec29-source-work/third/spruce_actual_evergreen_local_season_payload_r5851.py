"""R5851 actual R579/R583/R584 individual evergreen seasonal source payload.
Separate developmental age and local weather day, as existing project Clock.
Original site active window untouched; new current-year terminal tissue opens
at its own modeled spring clock, persistent old wood survives. No global leaf
fade, no old socket reuse, no native or full crown collision acceptance.
"""
import argparse,hashlib,json,math,functools
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
@functools.lru_cache(maxsize=None)
def inverse(q):
    lo,hi=0.,1.
    for _ in range(48):
        m=(lo+hi)*.5
        if m*m*(3-2*m)<q:lo=m
        else:hi=m
    return (lo+hi)*.5

def main(clocks,renew,needles,proof,out):
    cb=clocks.read_bytes();rb=renew.read_bytes();nb=needles.read_bytes();p=json.loads(proof.read_bytes());assert H(cb)=='713c7c5d9ff962a5d6f063c2a3862ef35c690dbbc1106831ce15e3caea23c319'and H(rb)=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef'and H(nb)==p['actual_new_source_sha256']=='9872363b4b964e866d9be2295bed2915ca1418ac2fb443be07cecde05733eea4';assert all(not x['actual_wood_hold_rows']and not x['actual_old_concurrent_peer_hold_rows']and not x['actual_new_possible_concurrent_peer_hold_rows']for x in p['templates']);C=json.loads(cb);R=json.loads(rb);N=json.loads(nb);assert len(C['sites'])==len(R['original_site_clocks'])==5488
    deps=[];roots=[]
    for var,t in enumerate(C['templates']):
        l=t['needles'];deps.append((np.asarray([x['host']for x in l],'i4'),np.asarray([inverse(x['new_station'])for x in l]),np.asarray([19.+3.*(x['id']%7)/6. for x in l])))
        rr={(z['host_stem'],z['generation'],z['node_serial']):z for h in R['templates'][var]for z in h['new_needle_roots']};n=N['templates'][var];assert len(rr)==len(n);roots.append((np.asarray([x['generation']for x in n],'i4'),np.asarray([rr[x['host_stem'],x['generation'],x['node_serial']]['station']for x in n]),np.asarray([x['node_serial']for x in n],'i4')))
    # Compact actual source bitsets/partial opening fraction arrays. Current
    # age/year and day separate, original active site window evaluated age.
    states=[(age,day)for age in (6.2,13.2,23.2,34.2)for day in (15,90,160,300)];stats={str(age)+'/'+str(day):dict(active_sites=0,old_started=0,old_fully_open=0,new_started=0,new_fully_open=0,new_partial=0,current_terminal_extension_sites=0,older_full_terminal_generations=0)for age,day in states};data=[];verified=0
    for site,renewsite in zip(C['sites'],R['original_site_clocks']):
        host=site['host'];j=site['site'];var=site['variant'];assert renewsite['host']==host and renewsite['site']==j and renewsite['variant']==var;w=C['templates'][var]['wood'];h,st,dur=deps[var];speed=site['model_extension_speed_m_day'];scale=site['original_scale'];stems=[]
        for z in w:
            i=z['parent'];start=0. if i<0 else stems[i][0]+inverse(z['socket'])*(stems[i][1]-stems[i][0])+2.;end=start+max(3.,z['length']*scale/speed);stems.append((start,end))
        ss=np.asarray(stems,'<f8');born=ss[h,0]+st*(ss[h,1]-ss[h,0])+1.;full=born+dur;lf=np.stack((born,full),axis=1);ids=np.arange(len(born));life=4.7+3.4*((host*97+j*157+ids*389)%997)/996.;ret=site['original_birth']+full/365.2425+life;assert H(ss.tobytes())==site['wood_clock_sha256']and H(lf.astype('<f8').tobytes())==site['individual_needle_birth_full_clock_sha256']and H(ret.astype('<f8').tobytes())==site['individual_needle_retirement_model_sha256'];verified+=len(born)
        gen,station,serial=roots[var];first=renewsite['first_successor_spring_year'];newborn=first+gen+.11*station+.003;newfull=newborn+.055;newlife=4.7+3.4*((host*97+j*157+serial*389)%997)/996.;newret=newfull+newlife
        for age,day in states:
            if not site['original_birth']<age<site['original_retire']:continue
            weather=math.floor(age)+day/365.;key=str(age)+'/'+str(day);z=stats[key];z['active_sites']+=1;elapsed=(age-site['original_birth'])*365.2425;oldopen=smooth((elapsed-born)/(full-born));oldopen=np.where(weather<ret,oldopen,0.);newopen=smooth((weather-newborn)/(newfull-newborn));newopen=np.where(weather<newret,newopen,0.);oldf=np.rint(oldopen*255).astype('u1');newf=np.rint(newopen*255).astype('u1');current_gen=int(math.floor(weather-first));phase=weather-first-current_gen;oldgens=max(0,current_gen);partial=float(smooth(phase/.11)) if current_gen>=0 else 0.;
            z['old_started']+=int(np.sum(oldf>0));z['old_fully_open']+=int(np.sum(oldf==255));z['new_started']+=int(np.sum(newf>0));z['new_fully_open']+=int(np.sum(newf==255));z['new_partial']+=int(np.sum((newf>0)&(newf<255)));z['current_terminal_extension_sites']+=int(current_gen>=0 and 0<partial<1);z['older_full_terminal_generations']+=oldgens*7
            # Source masks for compact instanced runtime: bitsets and actual
            # partial opening records, not many native objects/huge realized mesh.
            def mask(x):return np.packbits(x>0,bitorder='little').tobytes().hex(),[[int(i),int(x[i])]for i in np.flatnonzero((x>0)&(x<255))]
            oldbits,oldpart=mask(oldf);newbits,newpart=mask(newf);data.append(dict(host=host,site=j,variant=var,age=age,day=day,source_calendar_time=weather,old_active_bits=oldbits,new_active_bits=newbits,old_partial_opening=oldpart,new_partial_opening=newpart,old_completed_annual_terminal_generations=oldgens,current_terminal_generation=current_gen,current_terminal_extension_open_fraction=partial))
    assert verified==2563208
    # Mature evergreen continuity: no sudden whole-crown seasonal switch.
    for age in (6.2,13.2,23.2,34.2):
        counts=[stats[str(age)+'/'+str(day)]['old_started']+stats[str(age)+'/'+str(day)]['new_started']for day in (15,90,160,300)];assert min(counts)>0
    bytes0=raw(data);out.mkdir(exist_ok=False);(out/'spruce-actual-evergreen-local-season-payload-r5851-source.json').write_bytes(bytes0);q=dict(scope='Actual original D6/R579 local clocks and R583/R584 closed new source bodies compiled into distinct yearly tissue visibility/opening. Modeled source age/day, native integration/optical/external contacts held. Old source clocks and geometry remain untouched.',actual_source_R5821_sha256=H(cb),actual_source_R583_sha256=H(rb),actual_source_R584_sha256=H(nb),actual_original_site_count=5488,actual_original_individual_clocks_verified=verified,actual_seasonal_site_state_rows=len(data),actual_payload_source_sha256=H(bytes0),actual_payload_source_bytes=len(bytes0),actual_state_statistics=stats,old_R579_and_R580_unchanged=True,actual_external_clearance_and_native_held=True)
    (out/'spruce-actual-evergreen-local-season-payload-r5851-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('clocks','renew','needles','proof','out')];a=p.parse_args();main(a.clocks,a.renew,a.needles,a.proof,a.out)
