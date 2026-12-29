"""R582 actual D6/R579 linked spruce individual tissue and evergreen clocks.
Local woody paths and every actual original needle identity/station preserved.
Modeled spring extension and multi-year needle retention use same early D6
4.7-8.1 year retention model, not a measured species lifetime. No whole-crown
colour swap or virtual needle regeneration at old dead sockets.
"""
import argparse,functools,hashlib,json,math,sys
from pathlib import Path
import numpy as np
D6=Path('/workspace/shared/rare-trees-dec25/colorado-blue-spruce/revision-d6/Source')
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
@functools.lru_cache(maxsize=None)
def inverse(q):
    lo,hi=0.,1.
    for _ in range(48):
        m=(lo+hi)*.5
        if smooth(m)<q:lo=m
        else:hi=m
    return (lo+hi)*.5

def main(src,r579,r580,out):
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent));from spruce_actual_linked_needle_surface_r577 import capture
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C
    oldraw=r579.read_bytes();rootraw=r580.read_bytes();assert H(oldraw)=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b'and H(rootraw)=='2c164c7c5fdf582c333c68019fb6a4753e9fce5425d24dbabf743830fb9040ba';D=json.loads(oldraw);S=json.loads(rootraw)['sites'];assert len(S)==5488
    templates=[]
    for var in (0,1):
        m,w,l=capture(C,var);d=D['templates'][var]['donors'];assert len(d)==len(l)and len(w)==12;w[0]['parent']=-1;w[0]['socket']=0.;i=1
        for j in range(7):
            w[i]['parent']=0;w[i]['socket']=.19+j*.115;assert C.norm(C.sub(w[i]['path'][0],C.path_at(w[0]['path'],w[i]['socket'])))<1e-14;par=i;i+=1
            if j%2==0:w[i]['parent']=par;w[i]['socket']=.56;assert C.norm(C.sub(w[i]['path'][0],C.path_at(w[par]['path'],.56)))<1e-14;i+=1
        assert i==12
        for h in w:h['length']=C.path_length(h['path'])
        for i,z in enumerate(d):
            assert z['id']==i and z['host']==l[i]['host'];# actual R579 shifted station retained, not reset to old.
            l[i]['new_station']=z['station'];l[i]['root']=z['new_seat'];l[i]['original_shape_length']=z['length']
        templates.append((w,l))
    # Physical local initial extension from exact source lengths. Whole old
    # .29-year opening endpoint retained. Modelized extension/needle growth
    # happens sequentially per tissue, not scaling full template around one root.
    def clock_dependency(w,l):
        return np.asarray([a['host'] for a in l],'i4'),np.asarray([inverse(a['new_station'])for a in l],'f8'),np.asarray([19.+3.*(a['id']%7)/6. for a in l],'f8')
    def clocks(w,l,scale,dep):
        host,station,leaf_dur=dep
        def calc(speed):
            stems=[]
            for h in w:
                p=h['parent'];start=0. if p<0 else stems[p][0]+inverse(h['socket'])*(stems[p][1]-stems[p][0])+2.;end=start+max(3.,h['length']*scale/speed);stems.append((start,end))
            ss=np.asarray(stems,'f8');born=ss[host,0]+station*(ss[host,1]-ss[host,0])+1.;leaf=np.stack((born,born+leaf_dur),axis=1)
            return ss,leaf
        maxday=.29*365.2425;lo,hi=.001,.2
        for _ in range(36):
            m=(lo+hi)*.5;w0,l0=calc(m)
            if max(w0[:,1].max(),l0[:,1].max())>maxday:lo=m
            else:hi=m
        speed=max(.0045,hi*1.08);st,lf=calc(speed);assert max(st[:,1].max(),lf[:,1].max())<=maxday+1e-9;return st,lf,speed
    dependencies=[clock_dependency(w,l)for w,l in templates]
    # Avoid huge duplicate per-site 5,488*470 clock JSON. Exact template
    # tissue dependency plus deterministic per-site clock inputs and source
    # checked totals, regenerate individual clocks directly from this script.
    stats={};maxend=0.;rootdelay=math.inf;count=0;stcount=0;site_rows=[];rates=[]
    for row in S:
        host=row['host'];site=row['local_site'];var=row['template_variant'];old=row['original'];w,l=templates[var];st,lf,speed=clocks(w,l,old['scale'],dependencies[var]);rates.append(speed)
        arr=np.asarray(lf);host_ids,station,_=dependencies[var];cross=st[host_ids,0]+station*(st[host_ids,1]-st[host_ids,0]);assert np.all(arr[:,0]>=cross);rootdelay=min(rootdelay,float(np.min(arr[:,0]-cross)));maxend=max(maxend,float(arr[:,1].max()));ids=np.arange(len(l));lifespan=4.7+3.4*((host*97+site*157+ids*389)%997)/996.;ret=old['birth']+arr[:,1]/365.2425+lifespan
        count+=len(l);stcount+=len(w);r=dict(host=host,site=site,variant=var,original_birth=old['birth'],original_retire=old['retire'],original_scale=old['scale'],model_extension_speed_m_day=speed,wood_clock_sha256=H(np.asarray(st,'<f8').tobytes()),individual_needle_birth_full_clock_sha256=H(arr.astype('<f8').tobytes()),individual_needle_retirement_model_sha256=H(ret.astype('<f8').tobytes()));site_rows.append(r)
        for age in (6.2,13.2,23.2,34.2):
            if not old['birth']<age<old['retire']:continue
            rec=stats.setdefault(str(age),dict(active_sites=0,original_total_needles=0,modeled_needle_started=0,modeled_needle_full=0,modeled_original_needle_remaining=0,old_site_older_than_8_years=0));rec['active_sites']+=1;rec['original_total_needles']+=len(l);elapsed=(age-old['birth'])*365.2425;rec['modeled_needle_started']+=int(np.sum(arr[:,0]<elapsed));rec['modeled_needle_full']+=int(np.sum(arr[:,1]<=elapsed));rec['modeled_original_needle_remaining']+=int(np.sum((arr[:,1]<=elapsed)&(age<ret)));rec['old_site_older_than_8_years']+=age-old['birth']>8.
    b=raw(dict(scope='actual original linked spruce clocks + source per-tissue dependency, no native or physical new leaf contact',actual_prior_R579_source_sha256=H(oldraw),actual_prior_R580_source_sha256=H(r580.read_bytes()),templates=[dict(wood=w,needles=l)for w,l in templates],sites=site_rows));out.mkdir(exist_ok=False);(out/'spruce-actual-linked-tissue-seasons-r5821-source.json').write_bytes(b);q=dict(scope='actual D6 linked source needle/twig clocks, year retention model source only; original site birth/retire untouched, actual old geometry not modified, no new needle renewal yet, no annual defoliation or native proof.',actual_original_site_count=len(S),actual_individual_needle_clock_witnesses=count,actual_wood_clock_witnesses=stcount,minimum_needle_root_delay_days=rootdelay,max_needle_full_days=maxend,actual_modeled_extension_speed_m_day_range=[min(rates),max(rates)],actual_modeled_old_needle_life_year_range=[4.7,8.1],statistics=stats,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_R579_local_geometry_and_R580_roots_unchanged=True,next_biological_gap='Need new actual annual terminal shoots/needle nodes to replace shed cohorts, not regeneration at old needle root; no old needle hiding installed.')
    (out/'spruce-actual-linked-tissue-seasons-r5821-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);[p.add_argument(k,type=Path)for k in ('r579','r580','out')];a=p.parse_args();main(a.source,a.r579,a.r580,a.out)
