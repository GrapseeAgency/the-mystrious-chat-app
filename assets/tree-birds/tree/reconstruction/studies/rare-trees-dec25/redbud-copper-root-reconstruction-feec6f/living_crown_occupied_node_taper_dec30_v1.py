#!/usr/bin/env python3
"""Living crown taper, based on actual occupied original source node loads.

This is a distinct source candidacy from the exact restored Redbud c3-9 and
Copper c2-9 revisions. It does NOT assert recovered Dec29 local meshes.
Original topology/axis identities, attachment stations, organ dimensions,
source calendars and donor random seeds are retained. Only finite distal
shaft taper is adjusted, not stem/root/primary silhouettes. The field
protects each graft's initial physical sleeve and terminal end radius;
the underlying branch geometry remains the existing exact source graph.

Species distinction: Cercis carries individual cordate leaves; Fagus
has source seasonal woody leaf sprays. The existing measured donor root
radii are replayed from the original species_anatomy.py seed/ranges or
literal spray tube radius, not enlarged leaves. Source target ratio of
1:1 host radius to organ neck radius is a conservative artwork design
constraint, not a measured botanical allometric law. Generic priorities:
https://plants.ces.ncsu.edu/plants/cercis-canadensis/
https://plants.ces.ncsu.edu/plants/fagus-sylvatica-atropurpurea-group-purpurea/
"""
from collections import defaultdict
import math, random, types, copy
import numpy as np

T0=.14
MAX_STRENGTH=2.40 # x-derivative >= .2; no local reverse/inverted taper

def donor_root(group,bee):
    """Exact radius at the first tube ring of selected original donor."""
    if group.startswith(('adult leaf ','adult spray ')):
        variant=int(group[-1])
        spray=bee
    elif group=='young spray':
        variant=1;spray=True
    elif group in ('nursery leaf','juvenile leaf','age-fill leaf','young heart',
                   'juvenile node leaf','leader juvenile leaf'):
        variant=1;spray=False
    else:
        return None
    if spray:
        return .0041 # literal first ring of durable spray stem
    rng=random.Random(87393+variant+(1200 if bee else 0))
    length=rng.uniform(.083,.116) if bee else rng.uniform(.109,.142)
    return .013*length # literal petiole root in species_anatomy.blade_into

def ease(z):
    z=np.clip(z,0.,1.)
    return z*z*(3.-2.*z)

def strength_denominator(t):
    z=np.clip((np.asarray(t)-T0)/(1.-T0),0.,1.)
    return (1.-T0)*z*z*(1.-z)

def axis_power(x):
    return 1.12 if x['level']<=2 else 1.36

def source_tip(st,x,k):
    r=max(st.reach[k],1e-7)
    return min(st.base[k]*.23,max(.00014,x['endR']*(.12+.88*min(1.,r))))

class LivingCrown:
    def __init__(self,cw,slug,axes,groups):
        self.cw=cw
        self.slug=slug
        self.axes=axes
        self.groups=groups
        self.original_radius=cw.radius_from
        self.prior_roots=cw.roots_at
        self.prior_org=cw.org
        # Freeze the original radius dependency in the exact original state
        # solver. This prevents adjusted parent diameter feeding forward
        # into old child base radii or root/primary tissue.
        self.original_roots=types.FunctionType(cw.roots_at.__code__,dict(vars(cw)),cw.roots_at.__name__,cw.roots_at.__defaults__,cw.roots_at.__closure__)
        self.strength={}
        self.rows=[]
        self.events=defaultdict(list)
        self.states={}
        self.mature=self.original_roots(axes,282.)
        bee=slug=='copper-beech'
        # Preserve attached donor identity. Annual wood remains at source
        # end; release duplicates (falling leaf) are deliberately excluded.
        for name,rows in groups.items():
            r0=donor_root(name,bee)
            if r0 is None:continue
            for i,row in enumerate(rows):
                k=row['owner'];x=axes[k]
                if x['root'] or x['level']<3:continue
                opening,_=cw.phenology_spans(name,row)
                day=min(float(row['birth']+opening),float(row['end'])-.0001,float(row['drop'])-.0001)
                if day<=row['birth']:continue
                day=min(282.,day) # mature woody geometry is held after source development
                u=float(row['seat'])
                if cw.reach(x,day)+1e-9<u:continue
                self.events[k].append((name,i,day,u,float(row['scale'])*r0))
        # Compute one real source developmental state per observed event age.
        # Sample exact event open date; do not substitute mature host radius
        # for an earlier material neck.
        for k,ev in self.events.items():
            x=axes[k]
            # Same aperture first sleeve and tip remain untouched; all
            # candidate shoulder widening is finite C1 material taper.
            target=0.
            for name,i,day,u,need in ev:
                # Only ancestor chain is necessary and exact for roots_at.
                chain=[];p=k
                while p is not None:chain.append(p);p=axes[p]['host']
                local={j:axes[j] for j in reversed(chain)}
                st=self.mature if day==282. else self.original_roots(local,day)
                t=float(np.clip(u/max(st.reach[k],1e-7),0.,1.))
                base=float(st.base[k]);tip=float(source_tip(st,x,k));p=axis_power(x)
                before=float(self.original_radius(st,local,k,u))
                need=float(need)
                den=float(strength_denominator(t))
                if before>=need or den<=1e-13 or base<=tip or need>=base:
                    req=0. if before>=need else math.inf
                else:
                    tneeded=1.-((need-tip)/(base-tip))**(1./p)
                    req=max(0.,(t-tneeded)/den)
                if den>1e-13 and before<need and base>tip:
                    activation=float(ease((st.reach[k]-.12)/.65))
                    if activation>1e-12:
                        target=max(target,min(req/activation,MAX_STRENGTH))
                self.rows.append([k,name,i,day,u,need,before,req])
            # No invention of a swollen central stem or direct graft collar:
            # strength is bounded, and physical support can remain held.
            if target>1e-10:self.strength[k]=target

    def radius(self,st,axes,k,u):
        original=self.original_radius(st,axes,k,u)
        if k not in self.strength:return original
        x=axes[k]
        r=max(st.reach[k],1e-7)
        t=np.clip(np.asarray(u)/r,0.,1.)
        # Cambial extension is monotone with original living axis reach;
        # the correction settles during growth and persists after leaf fall.
        growth=float(ease((r-.12)/.65))
        amount=self.strength[k]*growth
        delta=amount*strength_denominator(t)
        tnew=np.clip(t-delta,0.,1.)
        base=st.base[k];tip=source_tip(st,x,k)
        new=tip+(base-tip)*(1.-tnew)**axis_power(x)
        # Exact root sleeve/terminal arithmetic (also avoids ULP drift).
        return np.where((t>T0)&(t<1.),new,original)

    def install(self):
        # Explicitly candidate-only; caller must select this module before
        # importing its native author. Never silently alter the saved engine.
        if self.cw.radius_from is not self.original_radius:
            raise RuntimeError('existing source hook not original')
        self.cw.radius_from=self.radius
        self.cw.roots_at=self.original_roots
        def exact_roster(slug,s,a):
            if slug!=self.slug or list(a)!=list(self.axes):raise RuntimeError("candidate source axis identity mismatch")
            for k in a:
                x,y=a[k],self.axes[k]
                if not np.array_equal(x["path"],y["path"]) or any(x[z]!=y[z] for z in ("host","seat","birth","full","R","endR","level","root")):
                    raise RuntimeError("candidate source axis/path mismatch "+k)
            return copy.deepcopy(self.groups)
        self.cw.org=exact_roster

    def uninstall(self):
        self.cw.radius_from=self.original_radius
        self.cw.roots_at=self.prior_roots
        self.cw.org=self.prior_org

    def source_summary(self):
        before=[];after=[];unsupported=[];improved=[];examples=[]
        for k,g,i,day,u,need,old,req in self.rows:
            x=self.axes[k]
            chain=[];q=k
            while q is not None:chain.append(q);q=self.axes[q]['host']
            sub={j:self.axes[j] for j in reversed(chain)}
            st=self.mature if day==282. else self.original_roots(sub,day)
            new=float(self.radius(st,sub,k,u))
            before.append(old/need);after.append(new/need)
            if new+1e-12<need:unsupported.append((k,g,i,old/need,new/need))
            if new>old+1e-9:improved.append((k,g,i,old/need,new/need))
            if len(examples)<12 and old<need and new-old>1e-6:
                examples.append(dict(owner=k,originalGroup=g,index=i,sourceDate=day,sourceSeat=u,
                    donorRootRadiusM=need,oldRadiusM=old,newRadiusM=new))
        # Verify exact unmoved primary/root and finite physical shaft taper on
        # a representative real source growth chronology. Parent state
        # remains original: no hidden global scaling through source loader.
        stations=np.linspace(0.,1.,49)
        tested=0;minstep=0.;maxgrow=0.;anchor_error=0.
        for f in (38,82,132,166,193,226,254,282):
            st=self.original_roots(self.axes,f)
            for k,amt in self.strength.items():
                if st.reach[k]<=.00018:continue
                u=stations*st.reach[k]
                old=self.original_radius(st,self.axes,k,u)
                new=self.radius(st,self.axes,k,u)
                anchor_error=max(anchor_error,float(np.max(np.abs(new[[0,-1]]-old[[0,-1]]))))
                minstep=min(minstep,float(np.min(-np.diff(new))))
                maxgrow=max(maxgrow,float(np.max(new-old)))
                if np.any(np.diff(new)>1e-12) or np.any(new+1e-12<old):
                    raise RuntimeError('non-monotone actual shaft taper '+k)
                tested+=1
        require=anchor_error<1e-14
        if not require:raise RuntimeError('old shaft end ring changed')
        return {'species':self.slug,'originalOccupiedOrganEvents':len(self.rows),
                'correctedAerialFineAxes':len(self.strength),'originalDonorRootRatioUnder1':sum(z<1.-1e-10 for z in before),
                'candidateDonorRootRatioUnder1':sum(z<1.-1e-10 for z in after),'increasedSupportEvents':len(improved),
                'stillHeldEvents':len(unsupported),'oldRatioPercentiles':np.quantile(before,[0,.10,.5,.9,1]).tolist(),
                'newRatioPercentiles':np.quantile(after,[0,.10,.5,.9,1]).tolist(),
                'maxActualRadiusIncreaseM':maxgrow,'originalEndRingsMaxErrorM':anchor_error,
                'checkedActualAxisGrowthStates':tested,'minMonotoneRadiusDifferenceM':minstep,
                'measuredExamples':examples,'originalRootTrunkPrimaryAndLevel2Unchanged':True,
                'originalAxisIDsHostsSeatsAndOrganRostersUnchanged':True,
                'wholeCurrentWoodAndPeerContactNotYetQualified':True,'nativeStarted':False,'artAccepted':False}
