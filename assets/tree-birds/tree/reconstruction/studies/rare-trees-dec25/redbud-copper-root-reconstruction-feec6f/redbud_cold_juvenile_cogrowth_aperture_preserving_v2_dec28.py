"""Cercis developmental primary shortening with existing host aperture spans.

The saved co-growth source's heavy axial compression distorted genuine
secondary host openings. This distinct cold-source strategy shortens only
between real original direct-child apertures. All old apertures' axial span
intervals, including latent future seats, are protected independently of
date. The remaining actual measured inter-node travel is compressed with
a bounded smooth spatial mask. No new organs, axes, root, or clock.
"""
from __future__ import annotations
import numpy as np
from redbud_juvenile_distal_primary_measured_growth_remap_v1_1_chord import unit,shortest_rotation
from redbud_juvenile_cogrowth_monotone_age_envelope_v1_2 import growth_beta

def aperture_mask(tree,L,p,nring):
    b,n,t=L[p];mask=np.ones(nring-1,float);mask[:2]=0.;roster=[]
    for k,s in L.sockets.items():
        if s['host']!=p:continue
        q=np.asarray(s['boundary'],int);q=q[(q>=b)&(q<b+n*nring)]
        if not len(q):continue
        rs=np.unique((q-b)//n);start,end=int(rs[0]),int(rs[-1]);mask[start:end]=0.
        # A smooth transition into the neighbouring inter-node intervals,
        # with no hard step in requested axial compression near junctions.
        for i in (start-1,end):
            if 0<=i<len(mask):mask[i]=min(mask[i],.3)
        roster.append({'owner':k,'sourceBoundaryRingMin':start,'sourceBoundaryRingMax':end,'protectedIntervals':end-start})
    return mask,roster

def remap_primary(tree,L,p,original,frame,cw):
    a=np.asarray(original,dtype='<f4');o=a.astype(float);m,n,_=o.shape;c=o.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];delta=np.diff(arc)
    mask,roster=aperture_mask(tree,L,p,m)
    # End onset/retirement follows the existing original growth envelope,
    # and the per-segment compression never exceeds 55%.
    beta=growth_beta(frame,float(arc[-1]),p,cw.birth_switch(tree[p]));requested=beta*float(arc[-1]-arc[2]);capacity=float(np.dot(mask,delta));amount=min(requested,.55*capacity)
    if amount<=1e-12:return a.copy(),{'owner':p,'originalArcM':float(arc[-1]),'candidateArcM':float(arc[-1]),'requestedM':requested,'actualTravelShorteningM':0.,'sourceApertureRoster':roster}
    compression=(amount/max(capacity,1e-20))*mask;target=np.r_[arc[:3],arc[2]+np.cumsum(delta[2:]*(1-compression[2:]))];assert np.all(np.diff(target)>0.) and np.array_equal(target[:3],arc[:3])
    tang=np.asarray([unit(c[min(i+1,m-1)]-c[max(0,i-1)]) for i in range(m)]);out=a.copy()
    for i in range(3,m):
        at=target[i];j=max(2,min(m-2,int(np.searchsorted(arc,at,side='right')-1)));w=float(np.clip((at-arc[j])/max(delta[j],1e-15),0.,1.));p0=(1-w)*c[j]+w*c[j+1];axis=unit((1-w)*tang[j]+w*tang[j+1]);Q=shortest_rotation(tang[i],axis)
        out[i]=(p0+(o[i]-c[i])@Q.T).astype('<f4')
    assert np.array_equal(out[:3],a[:3]);newc=out.astype(float).mean(1);newd=np.linalg.norm(np.diff(newc,axis=0),axis=1)
    records=[]
    for r in roster:
        aa,bb=r['sourceBoundaryRingMin'],r['sourceBoundaryRingMax'];oldlen=float(delta[aa:bb].sum());newlen=float(newd[aa:bb].sum())
        records.append({**r,'originalPhysicalAxialSpanM':oldlen,'candidatePhysicalChordSpanM':newlen,'requestedAxialArcSpanM':float((target[bb]-target[aa])),'relativePhysicalChordSpan':newlen/oldlen if oldlen>1e-12 else None})
    return out,{'owner':p,'originalArcM':float(arc[-1]),'candidateArcM':float(newd.sum()),'requestedM':requested,'actualTravelShorteningM':float(arc[-1]-target[-1]),'actualFreeApertureIntervalCapacityM':capacity,'sourceApertureRoster':records}

def apply_wood(tree,L,meta,cw,old,frame,material_seat,ring):
    a=np.asarray(old,dtype='<f4');out=a.copy();records=[];moved=[]
    prim=('arm/00','arm/01','arm/02','arm/03');owners={k:[] for k in tree}
    for i,row in enumerate(meta):owners[row[0]].append(i)
    owners={k:np.asarray(ix,int) for k,ix in owners.items()};children={k:[] for k in tree}
    for k,v in tree.items():
        if v['host'] is not None:children[v['host']].append(k)
    rootstem=np.concatenate([owners[k] for k,v in tree.items() if v['root'] or k=='stem'])
    for p in prim:
        if cw.birth_switch(tree[p])>frame or cw.reach(tree[p],frame)<.001:continue
        b,n,t=L[p];ids=np.arange(b,b+n*len(t)).reshape(-1,n);nextp,rec=remap_primary(tree,L,p,a[ids],frame,cw);out[ids]=nextp;records.append(rec)
        if np.array_equal(nextp,a[ids]):continue
        for k in children[p]:
            todo=[k];sub=[]
            while todo:
                z=todo.pop();sub.append(z);todo.extend(children[z])
            r0,_=ring(a,tree,L,p,float(tree[k]['seat']),frame);cb,cn,_=L[k];rad=a[cb:cb+cn].astype(float).mean(0)-r0.mean(0)
            if np.linalg.norm(rad)<1e-10:rad=cw.tangents(tree[k]['path'],0.)
            v0,v1,Q,info=material_seat(a,out,tree,L,{'owner':p,'seat':float(tree[k]['seat']),'normal':unit(rad)},frame)
            ix=np.concatenate([owners[z] for z in sub]);out[ix]=(v1+(a[ix].astype(float)-v0)@Q.T).astype('<f4')
            if k in L.sockets:
                s=L.sockets[k];bd=np.asarray(s['boundary'],int);d=out[bd].astype(float)-a[bd].astype(float)
                for w,rr in zip((1/3,2/3),s['transitionRings']):
                    rr=np.asarray(rr,int);rig=v1+(a[rr].astype(float)-v0)@Q.T-a[rr].astype(float);out[rr]=(a[rr].astype(float)+(1-w)*d+w*rig).astype('<f4')
            moved.append({'child':k,'originalDescendantAxes':len(sub),'actualSeatDeltaM':float(np.linalg.norm(v1-v0)),'originalSourceMaterialEdge':info.get('actualOldSourceMaterialEdge')})
    assert np.array_equal(out[rootstem],a[rootstem]);return out,records,moved
