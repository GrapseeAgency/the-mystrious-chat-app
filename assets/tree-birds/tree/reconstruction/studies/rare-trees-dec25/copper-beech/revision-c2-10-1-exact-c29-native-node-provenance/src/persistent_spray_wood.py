"""Same editable Fagus spray geometry, fixed real organ nodes, permanent annual wood.
No new foliage stations or enlarged synthetic blades. Pure numerical helpers also
run independently of bpy on the exact parent native raw mesh coordinate blocks.
"""
import hashlib, math
import numpy as np
from spray_shedding import COUNTS,live_blades
BIRTH='Actual annual twig start'
SPAN='Actual annual twig growth span'
ANNUAL_GROUPS=('young spray',)+tuple('adult spray '+str(i) for i in range(4))

def h32(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def ease(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)

def growth_fields(stations,axes,reach,birth_switch,phenology,group):
    """Twig onset after its actual permanent parent node exists; smooth
    elongation overlaps the exact original blade opening and never reverses.
    New annual wood is not prematurely full-length in the juvenile/winter.
    """
    rows=[]
    for q in stations:
        ax=axes[q['owner']];lo=max(1,birth_switch(ax));hi=282
        assert not ax['root'] and reach(ax,hi)+1e-10>=q['seat']
        while lo<hi:
            m=(lo+hi)//2
            if reach(ax,m)+1e-10>=q['seat']:hi=m
            else:lo=m+1
        first=lo;phase=(q['flutter']%(2*math.pi))/(2*math.pi)
        original_birth=float(q['birth']);original_span=float(phenology(group,q)[0])
        # Real prior node is ready before an annual shoot begins. The small
        # lead is in original frame units; elongation continues into leafing.
        start=max(float(first),original_birth-(5.+5.*phase))
        finish=min(original_birth+.72*original_span,float(q['end'])-.25)
        assert start<=original_birth and finish>start and finish<q['end'],(group,q['owner'],first,original_birth,finish,q['end'])
        rows.append((start,finish-start,first))
    return np.asarray(rows,dtype='<f4')

def twig_faces():
    f=[]
    for i in range(2):
        for j in range(5):f.append((5*i+j,5*i+(j+1)%5,5*(i+1)+(j+1)%5,5*(i+1)+j))
    f.extend((tuple(reversed(range(5))),tuple(range(10,15))))
    return f

def inner_margin(v,pivots):
    """Conservative local shell interior distances: all four possible
    corner triangles of each non-planar quad, plus complete cap fans.
    Positive means each actual petiole origin is inside both diagonal choices.
    """
    v=np.asarray(v,dtype=np.float64);p=np.asarray(pivots,dtype=np.float64);floor=[]
    core=v.mean(axis=0)
    for f in twig_faces():
        triples=[(f[0],f[1],f[2]),(f[0],f[2],f[3]),(f[0],f[1],f[3]),(f[1],f[2],f[3])] if len(f)==4 else [(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
        for ia,ib,ic in triples:
            a,b,c=v[[ia,ib,ic]];n=np.cross(b-a,c-a);den=np.linalg.norm(n);assert den>1e-12
            n/=den
            if np.dot(n,core-a)>0:n=-n
            floor.append(-((p-a)@n))
    return np.min(np.asarray(floor),axis=0)

def solid_contains(v,points,alternate_diagonal=False):
    """Independent closed native polygon shell winding test. Unlike the
    conservative half-plane margin, this also handles the old bent tube."""
    v=np.asarray(v,dtype='f8');q=np.asarray(points,dtype='f8');w=np.zeros(len(q),dtype='f8')
    for f in twig_faces():
        if len(f)==4 and alternate_diagonal:tris=((f[0],f[1],f[3]),(f[1],f[2],f[3]))
        else:tris=tuple((f[0],f[i],f[i+1]) for i in range(1,len(f)-1))
        for ia,ib,ic in tris:
            a,b,c=v[ia]-q,v[ib]-q,v[ic]-q
            na=np.linalg.norm(a,axis=1);nb=np.linalg.norm(b,axis=1);nc=np.linalg.norm(c,axis=1)
            den=na*nb*nc+np.sum(a*b,axis=1)*nc+np.sum(b*c,axis=1)*na+np.sum(c*a,axis=1)*nb
            num=np.sum(a*np.cross(b,c),axis=1);w+=2.*np.arctan2(num,den)
    return np.abs(w)>2.*math.pi

def reseat_support(old,pivots):
    """Only existing middle five woody vertices move. Keep maximal part of
    original curvature allowed by a real, conservative interior petiole
    margin; base/end rings, exact radius/section orientations and faces stay.
    """
    old=np.asarray(old,dtype='<f4');pivots=np.asarray(pivots,dtype='<f4')
    assert old.shape==(15,3) and pivots.shape==(10,3)
    c=old.astype('f8').reshape(3,5,3).mean(axis=1);a,m,b=c
    d=b-a;t=float(np.dot(m-a,d)/np.dot(d,d));assert .3<t<.7
    chord=a+t*d;residual=m-chord
    def candidate(fraction):
        q=old.copy();q[5:10]=(old[5:10].astype('f8')-(1.-fraction)*residual).astype('<f4');return q
    min_margin=.00035
    if float(inner_margin(old,pivots).min())>=min_margin:retained=1.;new=old.copy()
    else:
        lo=0.;hi=1.;assert float(inner_margin(candidate(0.),pivots).min())>=min_margin
        for _ in range(23):
            mid=.5*(lo+hi)
            if float(inner_margin(candidate(mid),pivots).min())>=min_margin:lo=mid
            else:hi=mid
        retained=lo;new=candidate(retained)
    assert np.array_equal(old[:5],new[:5]) and np.array_equal(old[10:],new[10:])
    assert float(inner_margin(new,pivots).min())>=min_margin
    assert np.all(solid_contains(new,pivots)) and np.all(solid_contains(new,pivots,True))
    rigid=np.linalg.norm((new[5:10].astype('f8')-new[5:10].astype('f8').mean(axis=0))-(old[5:10].astype('f8')-old[5:10].astype('f8').mean(axis=0)),axis=1).max()
    assert rigid<1e-7
    return new,dict(originalTwigSHA256=h32(old),correctedTwigSHA256=h32(new),originalPetiolePivotSHA256=h32(pivots),allOriginalMidRingRadiusesAndSectionOrientationsRetainedWithinM=float(rigid),maximumActualMidRingDisplacementM=float(np.linalg.norm(new.astype('f8')-old.astype('f8'),axis=1).max()),originalCurvatureFractionRetained=float(retained),originalPetioleInteriorFacePlaneMarginsM=[float(x) for x in inner_margin(old,pivots)],correctedPetioleInteriorFacePlaneMarginsM=[float(x) for x in inner_margin(new,pivots)],baseAndTipRingsByteExact=True,oldActualClosedTubeContainsPetioleCenter=[bool(x) for x in solid_contains(old,pivots)],oldActualOtherDiagonalClosedTubeContainsPetioleCenter=[bool(x) for x in solid_contains(old,pivots,True)],correctedBothDiagonalClosedTubeContainsEveryOriginalPetioleCenter=True)

def split_native_spray(p,twig,blades,pivots,group,col,name,leaf_material,wood_material,assign_fold,bee,kind):
    """Author exact original blade-only subset meshes plus one true woody
    support. Only unfolding blades need the separate fixed-node instance;
    fully expanded sprays use combined original-coordinate leaf-only subsets.
    Keep every original donor and retained old donor independently editable.
    """
    from botanical_primitives import Soup
    assert bee and len(twig)==12 and len(blades)==len(pivots)==10
    assert tuple(tuple(p.faces[i]) for i in twig)==tuple(twig_faces())
    base=np.asarray(p.v,dtype='<f4');alt=np.asarray(p.alt,dtype='<f4');pv=np.asarray(pivots,dtype='<f4')
    woody=sorted({v for f in twig for v in p.faces[f]});assert woody==list(range(15)) and np.array_equal(base[woody],alt[woody])
    assert all(len(x)==60 for x in blades)
    old_ids=[set(v for f in fs for v in p.faces[f]) for fs in blades]
    assert all(len(x)==78 for x in old_ids) and len(set.union(*old_ids))==780 and set.union(*old_ids).isdisjoint(woody)
    assert sorted(set(twig).union(*map(set,blades)))==list(range(len(p.faces)))
    # The actual original petiole start is the five root-ring vertices after
    # the 63 lamina-grid vertices. Verify the generator's node is that ring.
    for j,ids in enumerate(old_ids):
        q=sorted(ids);assert len(q)==78
        for x in (base,alt):assert np.linalg.norm(x[q[63:68]].astype('f8').mean(axis=0)-pv[j].astype('f8'))<1e-7
    corrected,proof=reseat_support(base[:15],pv)
    def subset(faceids,localpivot=None,iswood=False,tag='',count=None):
        ids=sorted({i for f in faceids for i in p.faces[f]});r={i:j for j,i in enumerate(ids)};s=Soup()
        pivot=np.zeros(3,dtype='<f4') if localpivot is None else np.asarray(localpivot,dtype='<f4')
        v=(corrected if iswood else base[ids]-pivot).astype('<f4');av=(corrected if iswood else alt[ids]-pivot).astype('<f4')
        if not iswood:
            maxerr=max(float(np.max(np.abs((v+pivot).astype('f8')-base[ids].astype('f8')))),float(np.max(np.abs((av+pivot).astype('f8')-alt[ids].astype('f8')))))
            assert maxerr<1e-7
        for j,i in enumerate(ids):s.pt(v[j],p.cols[i],av[j])
        for i in faceids:s.face(tuple(r[j] for j in p.faces[i]),p.m[i])
        if iswood:o=s.object(name+' | permanent annual wood',col,[wood_material]);err=0.
        else:
            o,key=s.object(name+' | '+tag,col,[leaf_material],shape='Living lamina release / attached base');assign_fold(key,bee,group,kind);err=maxerr
        witness=dict(object=o.name,originalVertexIndices=ids,originalFaceIndices=list(faceids),vertices=len(ids),faces=len(faceids),localPivot=[float(x) for x in pivot],sourceBasisSHA256=h32(base[ids]),sourceAltSHA256=h32(alt[ids]),actualLocalBasisSHA256=h32(v),actualLocalAltSHA256=h32(av),maximumOriginalPositionReassemblyErrorM=err)
        if count is not None:witness['retainedBladeCount']=count
        return o,witness
    support,sw=subset(twig,iswood=True);support['role']='Existing actual woody spray tube; persists independently of foliage.'
    singles=[];single_proof=[]
    for j,fs in enumerate(blades):
        o,w=subset(fs,pv[j],tag='actual node '+str(j+1)+' leaf');singles.append(o);single_proof.append(w)
    variants=[];variant_proof=[]
    for cnt,alive in zip(COUNTS,live_blades(group)):
        fs=sorted(f for j in alive for f in blades[j]);o,w=subset(fs,tag='blade-only cohort '+str(cnt),count=cnt);variants.append(o);variant_proof.append(w)
    # All original full and retained leaf coordinates, colors, oriented
    # polygon/material identities and relative-fold donor clocks stay.
    proof.update(originalFullBasisSHA256=h32(base),originalFullAlternateSHA256=h32(alt),originalBladePivots=[[float(x) for x in r] for r in pv],originalAllBladeVertexPositionsUnchanged=True,support=sw,individualBlades=single_proof,leafOnlyRetainedDonors=variant_proof)
    return dict(support=support,singles=singles,variants=variants,pivots=[tuple(float(x) for x in v) for v in pv],proof=proof,group=group)
