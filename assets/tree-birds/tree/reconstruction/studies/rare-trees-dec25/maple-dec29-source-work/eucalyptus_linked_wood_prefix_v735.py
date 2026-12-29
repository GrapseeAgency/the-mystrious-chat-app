"""Actual E5 linked twig growing-prefix source, with V7291 mature mesh graft API.
No source contact caps rerun. Complete mature stock is returned without mutation.
Early partial donor coupled to V734 actual tissue clocks; contact and native held.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from eucalyptus_linked_fan_development_v734 import E5,capture,owner_sites,state,canonical,H
V7291=('103a51d8c9f7d6e4e410a729f6b258359ea85491e2f0a453d0c75a610b8b518a','d4ad883fe8abb1841d1a0bb7420d04a8751f7099e20bf7ce6c5e64fca53056a1')

def faces_for_rings(n,s=6):
    f=[]
    for j in range(n-1):
        for i in range(s):f.append((j*s+i,j*s+(i+1)%s,(j+1)*s+(i+1)%s,(j+1)*s+i))
    f.append(tuple(range(s-1,-1,-1)));f.append(tuple((n-1)*s+i for i in range(s)))
    return f

def wood_prefix(v,progress):
    """Use exact existing full ring rows, and a literal interpolated tip ring.
    The old root, existing material stations and original mature faces are unchanged.
    Growth does not scale the whole stem or move previously grown ring rows.
    """
    v=np.asarray(v,dtype='<f8');assert v.shape==(24,3) and 0<=progress<=1
    if progress==0:return v[:0].copy(),[]
    x=v.reshape(4,6,3);q=3.*progress;j=min(3,int(q));f=q-j
    # Floating point exact ring boundaries use no duplicate end ring.
    if j==3 or f==0:ans=x[:j+1].copy()
    else:ans=np.concatenate((x[:j+1],(x[j]*(1-f)+x[j+1]*f)[None,:,:]),axis=0)
    assert len(ans)>=2
    return ans.reshape(-1,3),faces_for_rings(len(ans))

def assemble_qualified_partial_donor(vertex_array,faces,variant,wood_progress,leaf_progress):
    """Native-ready pure geometry API for the actual V7291 upstream source.
    Fail closed if exact full source vertex closure is not present. Keep every
    wood and leaf actor's original explicit identity. Leaf expands about its
    literal original host root cap center rather than the fan's base. It is NOT
    yet a collision-tested stage and may not be claimed visually qualified.
    """
    v=np.array(vertex_array,dtype='<f8');assert v.shape==(15384,3)
    assert H(v.tobytes())==V7291[variant],('qualified mature donor missing',variant)
    if min(wood_progress+leaf_progress)==1:return v.copy(),list(faces),[('wood',i,24*i,24*(i+1)) for i in range(11)]+[('leaf',i,264+168*i,264+168*(i+1)) for i in range(90)]
    out=[];ff=[];actors=[]
    def add(a,f,kind,i):
        z=len(out);out.extend(a.tolist());ff.extend(tuple(z+k for k in t) for t in f);actors.append((kind,i,z,len(out)))
    for i,g in enumerate(wood_progress):
        if g>0:
            a,f=wood_prefix(v[24*i:24*(i+1)],g);add(a,f,'wood',i)
    for i,g in enumerate(leaf_progress):
        if g>0:
            z=264+168*i;a=v[z:z+168];root=a[:12].mean(0)
            a=a.copy() if g==1 else root+(a-root)*g
            f=[tuple(k-z for k in q) for q in faces[220+158*i:220+158*(i+1)]]
            assert len(f)==158 and min(min(q) for q in f)==0 and max(max(q) for q in f)==167
            add(a,f,'leaf',i)
    return np.asarray(out,dtype='<f8').reshape(-1,3),ff,actors

def check(v,f):
    if not len(v):assert f==[];return math.inf,0.
    e=collections.Counter(tuple(sorted((a,b))) for q in f for a,b in zip(q,q[1:]+q[:1]));assert set(e.values())=={2}
    assert len(v)-len(e)+len(f)==2
    t=np.asarray([(q[0],q[j],q[j+1]) for q in f for j in range(1,len(q)-1)])
    p=v[t];x=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);area=np.sqrt((x*x).sum(1));assert np.min(area)>0
    q=p-v.mean(0);vol=np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6
    assert vol>0
    return float(np.min(area)),float(vol)

def main(src,clock,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C
    q=json.loads(clock.read_bytes());assert q['scope'].startswith('actual original linked canopy tissue clock source')
    assert H(clock.read_bytes())=='847676ab53b28d229cd8529c190960624c1e6e0eaf1452799ede84ae11322d09'
    donors=[]; count=0; minimum=math.inf; min_vol=math.inf; full=[]; prior=[]
    for var in range(2):
        m,w,l=capture(C,var);owner_sites(C,w,l,var);outward=[]
        for h in w:
            i,j=h['vertices'];v=np.asarray(m.vertices[i:j],dtype='<f8');g0,g1=h['faces'];f=[tuple(k-i for k in x) for x in m.faces[g0:g1]]
            a,b=wood_prefix(v,1.);assert np.array_equal(v,a) and f==b
            full.append(H(a.tobytes()));old=v.copy();previous=0.
            for g in sorted(set([j/1000 for j in range(1,1001)]+[1/3,2/3])):
                a,b=wood_prefix(v,g);area,vol=check(a,b);count+=1
                assert vol>=previous-1e-16;previous=vol;minimum=min(minimum,area);min_vol=min(min_vol,vol)
                assert np.array_equal(a[:6],v[:6]);n=(len(a)//6)-1
                assert np.array_equal(a[:n*6],v[:n*6]);assert np.array_equal(old,v)
            outward.append(v)
        donors.append(outward)
    # Actual site states. Validate prefix existence and no movement of previous
    # full rings at representative elapsed times. Independent generic 1002-point
    # physical check above ensures each literal exact template donor is closed.
    actual=0;stage_skin=[]
    for site in q['sites']:
        wood=site['wood_days'];leaf=site['individual_leaf_days'];v=site['variant'];w,l=q['templates'][v]['wood'],q['templates'][v]['leaves']
        for frac in (0,.10,.25,.5,.75,.9,1.):
            p,u=state(wood,leaf,frac*.29*365.2425)
            for h,g in zip(w,p):
                if g>0:
                    a,f=wood_prefix(donors[v][h['id']],g);actual+=1
                    n=len(a)//6-1;assert np.array_equal(a[:n*6],donors[v][h['id']][:n*6])
            if frac==1:assert min(p+u)==1
    rec=dict(scope='pure actual local twig partial-prefix donor geometry; no whole tree contact, qualified leaf pose, native or optical acceptance',clock_ledger_sha256=H(clock.read_bytes()),actual_growing_wood_shell_checks=count,actual_original_wood_phase_witnesses=actual,minimum_doubled_triangle_area_m2=minimum,minimum_positive_local_shell_volume_m3=min_vol,mature_exact_wood_actors=22,mature_wood_sha256=full,qualified_upstream_full_donor_sha256=list(V7291),whole_template_scalar_not_used=True,prior_V733_contact_hold_unchanged=True,remaining='V7291 actual full arrays must be supplied to native-ready assemble API; leaf and parent attachment/contact during grow, frame topology readback and original donor hashes required before native author.')
    out.write_bytes(canonical(rec));print(json.dumps(rec,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=E5);p.add_argument('clock',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.clock,a.out)
