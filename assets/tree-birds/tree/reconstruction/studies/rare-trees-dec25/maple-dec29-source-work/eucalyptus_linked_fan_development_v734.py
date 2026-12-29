"""E. deglupta linked-fan tissue clocks, based on original E5 internodes.
This is a source-only development candidate. No altered mature donor, no claim of
V733 contact clearance, no native save. Time constants are modeled, not measured.
The existing whole-template scalar is replaced in a future author only after
physical partial-stem and leaf root mesh integration has been independently checked.
"""
import argparse, hashlib, json, math, sys
from pathlib import Path
from functools import lru_cache

E5 = Path('/workspace/shared/rare-trees-dec25/rainbow-eucalyptus/revision-e5/Source')

def H(b): return hashlib.sha256(b).hexdigest()
def canonical(v): return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):
    x=max(0.,min(1.,x)); return x*x*(3.-2.*x)
@lru_cache(maxsize=None)
def inverse_smooth(v):
    lo,hi=0.,1.
    for _ in range(52):
        mid=(lo+hi)*.5
        if smooth(mid)<v:lo=mid
        else:hi=mid
    return (lo+hi)*.5

def capture(C, variant):
    """Execute exact original generator; record its literal actual donors."""
    old_stem,old_leaf=C.Template.stem,C.Template.broad_leaf
    stems=[]; leaves=[]
    def stem(self,path,r0,r1):
        i=len(self.vertices);j=len(self.faces);old_stem(self,path,r0,r1)
        stems.append(dict(id=len(stems),path=path,r0=r0,r1=r1,vertices=[i,len(self.vertices)],faces=[j,len(self.faces)]))
    def leaf(self,start,axis,L,width,roll,rng):
        i=len(self.vertices);j=len(self.faces);old_leaf(self,start,axis,L,width,roll,rng)
        leaves.append(dict(id=len(leaves),start=start,axis=axis,L=L,width=width,roll=roll,vertices=[i,len(self.vertices)],faces=[j,len(self.faces)]))
    C.Template.stem=stem;C.Template.broad_leaf=leaf
    try:m=C.eucalyptus_module(variant)
    finally:C.Template.stem=old_stem;C.Template.broad_leaf=old_leaf
    assert len(stems)==m.shoot_count==11 and len(leaves)==m.leaf_count==90
    return m,stems,leaves

def owner_sites(C,stems,leaves,variant):
    j=0
    for h in stems:
        p=h['path']; L=C.path_length(p); h['length']=L
        n=max(2,int(L/.070))
        for k in range(n):
            original=.12+.83*(k+.50)/n
            # V7282 physically re-seated one opposite pair; exact source rule.
            t=original-.01 if variant==0 and j==74 else original
            for side in range(2):
                a=leaves[j];a['host']=h['id'];a['station']=t;a['station_original']=original;a['opposed_side']=side
                assert C.norm(C.sub(a['start'],C.path_at(p,original)))<max(h['r0'],h['r1'])*1.01
                j+=1
    assert j==len(leaves)
    # Actual same literal known parent path position, not spatial nearest guessed.
    # Main has seven laterals at its exact original t; three odd laterals have
    # exact actual extra twig at t=.63. Recover and assert parent identity.
    stems[0]['parent']=-1;stems[0]['socket']=0.
    i=1
    for j in range(7):
        s=stems[i];t=.15+j*.116;s['parent']=0;s['socket']=t
        assert C.norm(C.sub(s['path'][0],C.path_at(stems[0]['path'],t)))<1e-14
        owner=i;i+=1
        if j%2==1:
            s=stems[i];s['parent']=owner;s['socket']=.63
            assert C.norm(C.sub(s['path'][0],C.path_at(stems[owner]['path'],.63)))<1e-14
            i+=1
    assert i==len(stems)

def timing(stems,leaves,scale):
    """A finite extension clock on the actual source path, not fan-wide scaling.
    Original .29-year fan opening is kept, with modelized 3-day axillary delay and
    18-day leaf expansion. Path speed scales with actual shell's whole fan size.
    Leaves start only after their true own twig station is grown.
    """
    limit=.29*365.2425; lag=3.; leaf_lag=1.5; duration=18.
    def clocks(speed):
        out=[]
        for h in stems:
            parent=h['parent'];length=h['length']*scale
            start=0. if parent==-1 else out[parent][0]+inverse_smooth(h['socket'])*(out[parent][1]-out[parent][0])+lag
            end=start+max(5.,length/speed)
            out.append((start,end))
        lr=[]
        for leaf in leaves:
            a,b=out[leaf['host']]
            start=a+inverse_smooth(leaf['station'])*(b-a)+leaf_lag
            lr.append((start,start+duration))
        return out,lr
    low,high=.0001,.2
    assert max(b for a,b in clocks(high)[1])<limit
    for _ in range(56):
        mid=(low+high)*.5;out,lr=clocks(mid)
        if max(max(b for a,b in out),max(b for a,b in lr))>limit:low=mid
        else:high=mid
    # Slightly faster than minimum gives terminal wood/leaf time to settle,
    # never schedules beyond original full fan-age endpoint.
    speed=max(.009,high*1.08);out,lr=clocks(speed)
    assert max(max(b for a,b in out),max(b for a,b in lr))<=limit+1e-8
    return out,lr,speed

def state(wood,leaf,elapsed):
    # A native partial-tube implementation must sample local prefix through t;
    # the output is a clock contract, not a mesh collision result.
    return [smooth((elapsed-b)/(e-b)) for b,e in wood],[smooth((elapsed-b)/(e-b)) for b,e in leaf]

def main(src,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C
    import architecture as A
    plan=A.build('eucalyptus');assert len(plan.axes)==1336
    templates=[]
    for v in range(2):
        m,w,l=capture(C,v);owner_sites(C,w,l,v)
        # mature donor is the existing V7291 closure, not a re-cut of older E5 faces.
        # ids and original t are retained; V7291 leaf indexing is 264+168*id.
        for a in l:a['qualified_v7291_vertex_interval']=[264+168*a['id'],264+168*(a['id']+1)]
        assert l[-1]['qualified_v7291_vertex_interval'][1]==15384
        templates.append((w,l,H(canonical([m.vertices,m.faces,m.material]))))
    sites=[]; all_seats=0; sample_counts={}; rates=[]; cohorts={}; min_delay=15.; latest_end=0.
    for host in plan.axes:
        variant=host.id%2;w,l,_=templates[variant]
        for j,st in enumerate(C.stations('eucalyptus',host)):
            # preserve every original site/clock/scale/tone and actual axis.
            wo,le,speed=timing(w,l,st['scale']);rates.append(speed)
            for a,(start,end) in zip(l,le):
                b,e=wo[a['host']];cross=b+inverse_smooth(a['station'])*(e-b)
                assert start>=cross and end>start and end<=.29*365.2425
                min_delay=min(min_delay,start-cross);latest_end=max(latest_end,end)
                all_seats+=1
            for h,(start,end) in zip(w,wo):
                if h['parent']>=0:
                    b,e=wo[h['parent']];cross=b+inverse_smooth(h['socket'])*(e-b)
                    assert start>=cross and end>start
            # Four representative frame ages and local opening snapshots; no
            # new leaf location/old retirement or lineage is silently invented.
            for age in (13.2,23.2,27.5,34.2):
                if not st['birth']<age<st['retire']:continue
                k=str(age);rec=sample_counts.setdefault(k,[0,0,0,0]);rec[0]+=1
                a,b=state(wo,le,(age-st['birth'])*365.2425);rec[1]+=sum(x>0 for x in a);rec[2]+=sum(x>0 for x in b);rec[3]+=sum(x==1 for x in b)
                ages=cohorts.setdefault(k,[0,0,0,0]);x=age-st['birth'];ages[0]+=x<=1;ages[1]+=1<x<=3;ages[2]+=3<x<=6;ages[3]+=x>6
            for frac in (0,.10,.25,.5,.75,.9,1.):
                a,b=state(wo,le,frac*.29*365.2425)
                for h,s in zip(w,a):
                    if h['parent']>=0 and s>0: assert a[h['parent']]>=h['socket']-1e-12
                for leaf,s in zip(l,b):
                    if s>0: assert a[leaf['host']]>=leaf['station']-1e-12
                if frac==1.:assert min(a+b)==1.
            sites.append(dict(host=host.id,index=j,variant=variant,original=st,wood_days=wo,individual_leaf_days=le,speed_m_day=speed))
    assert len(sites)==2137 and all_seats==2137*90
    data=dict(scope='actual original linked canopy tissue clock source; no mesh/native/contact/optical acceptance',source_pins={x:H((src/x).read_bytes()) for x in ('crown_modules.py','architecture.py','build_tree.py')},templates=[dict(wood=w,leaves=l,original_E5_vertex_face_material_sha256=h) for w,l,h in templates],sites=sites)
    raw=canonical(data);out.mkdir(exist_ok=False);(out/'eucalyptus-linked-fan-v734-tissue-clocks.json').write_bytes(raw)
    proof=dict(scope=data['scope'],source_pins=data['source_pins'],site_ledger_sha256=H(raw),site_ledger_bytes=len(raw),actual_original_stations=len(sites),actual_individual_leaf_clock_witnesses=all_seats,actual_wood_clock_count=len(sites)*11,minimum_leaf_delay_days=min_delay,latest_leaf_full_days=latest_end,model_speed_m_per_day=[min(rates),max(rates)],actual_active_sites_wood_started_leaf_started_leaf_full=sample_counts,actual_site_age_distribution_le1_1to3_3to6_gt6=cohorts,prior_V733_hold_unchanged=True,unresolved='True seasonal evergreen cohort renewal needs physical new terminal/node leaf sites; do not hide old leaves or recycle dead leaf sockets. Partial stem/leaf root geometry and full native opener held.')
    (out/'eucalyptus-linked-fan-v734-tissue-clock-proof.json').write_bytes(canonical(proof)); print(json.dumps(proof,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=E5);p.add_argument('output',type=Path);a=p.parse_args();main(a.source,a.output)
