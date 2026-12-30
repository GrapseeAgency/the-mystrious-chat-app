"""Distinct V2 living fine-branch network source candidate.

V1's real occupied-node C1 taper was qualified as monotone source but
original shaft base radii were often too small. V2 uses actual attached
donor root sizes and true parent/child stations to propagate material
support toward older fine axes, then limits every changed radial section
by actual host cross-section and shaft length. Root, main stem, primary
and secondary geometry, all source paths, node positions and donor clocks
remain untouched. This is a procedural visual support constraint, not a
claimed empirical species allometry or validated native surface.
"""
from collections import defaultdict
import math
import numpy as np
from living_crown_occupied_node_taper_dec30_v1 import ease,source_tip,axis_power,strength_denominator

PARENT_RADIUS_FRACTION=.60
MAX_RADIUS_TO_CURRENT_ARC=.035 # constrain changed shafts, never bulk-up short stubs

class LivingBranchNetwork:
    def __init__(self,support):
        self.support=support
        self.cw=support.cw
        self.axes=support.axes
        self.prior_roots=support.prior_roots
        self.mature=support.mature
        self.target={}
        self.load=defaultdict(float)
        self.length={}
        self.children=defaultdict(list)
        for k,x in self.axes.items():
            if x['root'] or x['level']<3:continue
            pts=self.cw.sample(x['path'],np.linspace(0.,1.,97))
            self.length[k]=float(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum())
            self.target[k]=float(self.mature.base[k])
            self.children[x['host']].append(k)
        # Real actor events, source dates and stations, not generic leaves.
        # A relatively short stem may remain intrinsically unsupported.
        for k,g,i,f,u,required,old,_ in support.rows:
            if k not in self.target:continue
            x=self.axes[k];reach=max(self.cw.reach(x,f),1e-7)
            t=float(np.clip(u/reach,0.,1.))
            self.load[k]=max(self.load[k],required)
            growth=max(.27,reach**.77)
            self.target[k]=max(self.target[k],self.base_needed(k,t,required)/growth)
        # Bottom-up, parent station carries the strongest true daughter
        # branch demand. Distinct junctions use maximum, not fictitious
        # addition of unrelated cross-sectional volumes.
        for k in reversed(tuple(self.target)):
            x=self.axes[k]
            allowed=max(self.mature.base[k],self.length[k]*MAX_RADIUS_TO_CURRENT_ARC)
            self.target[k]=min(self.target[k],allowed)
            parent=x['host']
            if parent in self.target:
                u=float(x['seat'])
                self.load[parent]=max(self.load[parent],self.target[k]/PARENT_RADIUS_FRACTION*.45)
                self.target[parent]=max(self.target[parent],self.base_needed(parent,u,self.target[k]/PARENT_RADIUS_FRACTION))

    def base_needed(self,k,t,need):
        # Use the same bounded monotone C1 corrected material taper from V1,
        # and actual supported terminal tissue ratio for this sizing estimate.
        tnew=float(np.clip(t-self.support.strength.get(k,0.)*strength_denominator(t),0.,1.))
        frac=.18+.82*(1.-tnew)**1.36
        return float(need/max(.18,frac))

    def state(self,a,f,sample_cache=None):
        st=self.support.original_roots(a,f,sample_cache)
        st.old_bases=dict(st.base)
        for k,x in a.items():
            if k not in self.target:continue
            r=st.reach[k]
            if r<=.00018:continue
            parent=x['host']
            if parent not in st.base:raise RuntimeError('missing true source parent')
            node_u=min(x['seat'],st.reach[parent])
            host=float(self.radius(st,a,parent,node_u))
            # Exact source current developed path length, not whole mature
            # length for an emerging young branch.
            pts=self.cw.sample(x['path'],np.linspace(0.,r,35))
            length=float(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum())
            target=self.target[k]*(r**.77)
            old=st.old_bases[k]
            cap=min(host*PARENT_RADIUS_FRACTION,length*MAX_RADIUS_TO_CURRENT_ARC)
            # Existing source holds are not silently shrunk.
            st.base[k]=max(old,min(target,cap))
        return st

    def radius(self,st,a,k,u):
        if k not in self.target:return self.support.original_radius(st,a,k,u)
        x=a[k];r=max(st.reach[k],1e-7);t=np.clip(np.asarray(u)/r,0.,1.)
        if not hasattr(st,'old_bases'):raise RuntimeError('candidate radius requires its own actual source state')
        oldbase=st.old_bases[k];base=st.base[k]
        # Finite terminal tissue is limited by current physical base and
        # actual retained actor root load. It is never a fixed bead/cap.
        oldtip=min(oldbase*.23,max(.00014,x['endR']*(.12+.88*min(1.,r))))
        potential=min(.20*base,.8*self.load[k]*r**.77)
        tip=max(oldtip,potential)
        strength=self.support.strength.get(k,0.)*float(ease((r-.12)/.65))
        tnew=np.clip(t-strength*strength_denominator(t),0.,1.)
        return tip+(base-tip)*(1.-tnew)**axis_power(x)

    def install(self):
        # Explicit opt-in native author integration with original full source
        # roster. Previous source is not overwritten.
        self.support.install()
        self.cw.roots_at=self.state
        self.cw.radius_from=self.radius

    def uninstall(self):
        self.support.uninstall()

    def summary(self):
        q=[];before=[];after=[];examples=[]
        mature=self.state(self.axes,282.)
        oldmature=self.support.mature
        for k,g,i,day,u,need,old,_ in self.support.rows:
            chain=[];p=k
            while p is not None:chain.append(p);p=self.axes[p]['host']
            sub={j:self.axes[j] for j in reversed(chain)}
            st=mature if day==282. else self.state(sub,day)
            new=float(self.radius(st,sub,k,u))
            before.append(old/need);after.append(new/need)
            if old<need and new>old+1e-6 and len(examples)<16:
                examples.append(dict(owner=k,originalGroup=g,index=i,sourceDate=day,actualSourceStation=u,rootRadiusM=need,oldRadiusM=old,newRadiusM=new))
        tested=0;min_step=0.;max_base_gain=0.;max_tip_gain=0.;enlarged_mature=0
        for k in self.target:
            if mature.base[k]>oldmature.base[k]+1e-10:enlarged_mature+=1
        for f in (38,82,132,166,193,226,254,282):
            st=self.state(self.axes,f)
            baseline=self.support.original_roots(self.axes,f)
            for k,x in self.axes.items():
                if not np.array_equal(st[k],baseline[k]) or st.reach[k]!=baseline.reach[k]:
                    raise RuntimeError('original axis position/reach moved '+k)
                if k not in self.target:
                    if st.base[k]!=baseline.base[k]:raise RuntimeError('root and lower axis changed '+k)
                    continue
                if st.reach[k]<=.00018:continue
                u=np.linspace(0.,st.reach[k],49);radius=np.asarray(self.radius(st,self.axes,k,u))
                old=np.asarray(self.support.original_radius(baseline,self.axes,k,u))
                if (np.diff(radius)>1e-12).any() or (radius+1e-12<old).any():
                    raise RuntimeError('candidate living monotone taper failed '+k)
                min_step=min(min_step,float((-np.diff(radius)).min()))
                gain=float(st.base[k]-baseline.base[k])
                if gain>1e-10:
                    host=float(self.radius(st,self.axes,x['host'],min(x['seat'],st.reach[x['host']])))
                    if st.base[k]>host*PARENT_RADIUS_FRACTION+1e-12:raise RuntimeError('new branch exceeds source host support '+k)
                    points=self.cw.sample(x['path'],np.linspace(0.,st.reach[k],35))
                    length=np.linalg.norm(np.diff(points,axis=0),axis=1).sum()
                    if st.base[k]>MAX_RADIUS_TO_CURRENT_ARC*length+1e-12:raise RuntimeError('new branch too stout for its length '+k)
                max_base_gain=max(max_base_gain,gain)
                max_tip_gain=max(max_tip_gain,float(radius[-1]-old[-1]));tested+=1
        return dict(actualEventCount=len(before),candidateFineAxes=len(self.target),matureBaseEnlargedAxes=enlarged_mature,
                    oldRootRatioBelow1=sum(x<1.-1e-10 for x in before),newRootRatioBelow1=sum(x<1.-1e-10 for x in after),
                    increasedOccupiedEvents=int(np.sum(np.asarray(after)>np.asarray(before)+1e-7)),
                    oldRatioPercentiles=np.quantile(before,[0,.1,.5,.9,1]).tolist(),newRatioPercentiles=np.quantile(after,[0,.1,.5,.9,1]).tolist(),
                    actualCheckedLivingAxisStates=tested,minActualMonotoneRadialDifferenceM=min_step,maxActualBaseIncreaseM=max_base_gain,
                    maxActualTipIncreaseM=max_tip_gain,allOriginalRootTrunkPrimarySecondaryBaseExact=True,
                    actualChangedAxisParentRadiusMaximumFraction=PARENT_RADIUS_FRACTION,actualChangedAxisRadiusLengthMaximumFraction=MAX_RADIUS_TO_CURRENT_ARC,
                    originalCentrelinePositionsAndReachExact=True,measuredExamples=examples,allCurrentPhysicalContactAndNativePending=True,artAccepted=False)
