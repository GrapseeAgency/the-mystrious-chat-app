"""V737 actual E5 mature exposure boundary sharpening on physical bole chart.
No new pigment, generation, random textures or sheet clocks. Retain old circular
phase images and material-age computations; reduce optical crossover only far
from their actual dominant-cohort edges, at a physical source margin. The field
is a source-only artistic material correction, not a photometric measurement.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
CACHE=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-fresh-source-reconstruction-run1/caches')

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x):x=np.clip(x,0,1);return x*x*(3.-2.*x)

def metric_chart(B,h,w):
    R=B['rings'];s=np.asarray([r['s']for r in R]);S=64;N=len(R)*S;uv=np.asarray(B['uv'],'f8')[:N].reshape(len(R),S,2);assert np.array_equal(uv[:,:,0],np.tile(np.arange(S)/S,(len(R),1))) and np.max(np.abs(uv[:,:,1]-s[:,None]/s[-1]))<1e-12;assert len(B['full'])-N==B['report']['actual_integrated_root_plate']['added_surface_vertices'];v=np.asarray(B['full'],'f8')[:N].reshape(len(R),S,3);ss=(np.arange(h)+.5)*s[-1]/h
    # Actual physical segment lengths from the original continuous cortical ring
    # chart, not uniform cylinder radius or arbitrary texture tile.
    q=np.linalg.norm(np.roll(v,-1,axis=1)-v,axis=2);width=np.stack([np.interp(ss,s,q[:,j])for j in range(S)],axis=1);start=np.c_[np.zeros(h),np.cumsum(width,axis=1)];u=(np.arange(w)+.5)*S/w;i=np.floor(u).astype(int);f=u-i;arc=start[:,i]+width[:,i]*f
    assert np.all(np.diff(arc,axis=1)>0) and np.all(start[:,-1]>0)
    return ss,arc,start[:,-1],float(s[-1]/h)

def horizontal_metric(rowedge,arc,L):
    """Nearest periodic edge along actual original ring coordinates."""
    if not np.any(rowedge):return np.full_like(arc,np.inf)
    x=arc[rowedge];p=np.searchsorted(x,arc);left=x[(p-1)%len(x)];right=x[p%len(x)];a=np.mod(arc-left,L);b=np.mod(right-arc,L);return np.minimum(a,b)

def derive(C):
    receipt=(C.parent/'fresh-source-reconstruction-complete.json').read_bytes();assert H(receipt)=='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7';r=json.loads(receipt);rows={q['stage']+'/'+q['filename']:q for q in r['actual_outputs_exact']}
    def get(n):
        z=(C/n).read_bytes();a=rows[n];assert len(z)==a['bytes']and H(z)==a['sha256'];return z
    B=json.loads(get('cache/source-expectations.json'))['blueprint'];A=np.frombuffer(get('cache/phase-primary.raw'),'u1').reshape(3072,768,4);Q=np.frombuffer(get('cache/phase-neighbor.raw'),'u1').reshape(3072,768,4);h,w=A.shape[:2];old=A[:,:,2].astype('f8')/255;f=.94*sm((old-.43)/.14)+.06*old
    a=np.arctan2(A[:,:,1].astype('f8')*2-255,A[:,:,0].astype('f8')*2-255)/math.tau;b=np.arctan2(Q[:,:,1].astype('f8')*2-255,Q[:,:,0].astype('f8')*2-255)/math.tau
    dominant=old>=.5;phase=np.where(dominant,b,a)
    # Mark literal dominant original tissue changes in each direction, cyclic
    # circumferential seam. Same-tissue quantized phases do not form new ridges.
    circular=lambda x,y:np.abs((x-y+.5)%1-.5)
    xedge=circular(phase,np.roll(phase,1,axis=1))>.0035;yedge=circular(phase[1:],phase[:-1])>.0035;edge=xedge|np.roll(xedge,-1,axis=1);edge[:-1]|=yedge;edge[1:]|=yedge
    ss,arc,perim,dy=metric_chart(B,h,w);dist=np.full_like(old,np.inf)
    # Finite physical margin. Need only rows whose axial separation can lie
    # inside 18mm; farther tissue states are certainly outside local crossover.
    # Metric uses actual ring circumference at each target row; variation over
    # these few rows is measured, not assumed exact geodesic distance.
    limit=.018;ny=math.ceil(limit/dy)
    for y in range(h):
        z=dist[y];L=perim[y]
        for yy in range(max(0,y-ny),min(h,y+ny+1)):
            dz=abs(yy-y)*dy
            if dz>limit:continue
            x=horizontal_metric(edge[yy],arc[y],L);z=np.minimum(z,np.hypot(x,dz))
        dist[y]=z
    # At the actual edge preserve the exact old interpolation. Beyond the
    # 12mm source margin use the existing dominant phase exactly, no new phase.
    # The width also respects physical axial texel resolution.
    margin=max(.012,dy*1.35);factor=1-sm(dist/margin);new=dominant.astype('f8')+(f-dominant.astype('f8'))*factor
    assert np.array_equal(new[edge],f[edge]) and np.array_equal(new[dist>=margin],dominant[dist>=margin].astype('f8')) and np.all((new>=0)&(new<=1))
    # Never introduce a larger crossover. Old exact local cohort selection
    # remains same, including the original clock wrap; only optical blending.
    assert np.all(np.abs(new-dominant)<=np.abs(f-dominant)+1e-12)
    tex=np.empty_like(A);tex[:,:,0]=np.rint(new*255).astype('u1');tex[:,:,1]=np.rint(np.minimum(dist,margin)/margin*255).astype('u1');tex[:,:,2]=np.where(dominant,255,0).astype('u1');tex[:,:,3]=255
    low=ss<=6.5;date=[]
    for day in (1,59,120,180,203,240,300,364):
        aa=(a+day/365)%1;bb=(b+day/365)%1
        # Preserve same primary vs neighbor actual physiological phase.
        same=np.where(dominant,bb,aa);fresh=(aa<.18)&(bb<.18);age_old=aa*(1-f)+bb*f;age_new=aa*(1-new)+bb*new
        distance=np.abs(age_new-same);assert np.all(distance<=np.abs(age_old-same)+1e-10)
        date.append(dict(day=day,lower_bole_old_phase_distance_mean=float(np.mean(np.abs(age_old[low]-same[low]))),lower_bole_new_phase_distance_mean=float(distance[low].mean()),actual_both_fresh_count=int(fresh[low].sum())))
    proof=dict(scope='actual original E5 primary/neighbor exposure clocks and physical ring chart, narrower optical blend only. No new source pigment, old skin topology, paper age or clocks touched; no native, optical or photometric/artist claim.',original_primary_sha256=H(A.tobytes()),original_neighbor_sha256=H(Q.tobytes()),actual_reconstructed_source_sha256=H(get('cache/source-expectations.json')),actual_ring_geometry_sha256=B['report']['geometry_sha256'],rows=h,columns=w,actual_continuous_chart_ring_sides=64,actual_separate_root_plate_vertices=1409,real_axial_source_texel_m=dy,actual_bole_perimeter_m=[float(perim.min()),float(perim.max())],actual_margin_m=margin,actual_dominant_edge_cells=int(edge.sum()),actual_lower_bole_cells=int(low.sum()*w),lower_bole_old_intermediate_optical_fraction=float(np.mean((f[low]>.10)&(f[low]<.90))),lower_bole_new_intermediate_optical_fraction=float(np.mean((new[low]>.10)&(new[low]<.90))),all_old_edge_exact_before_quantization=True,all_interior_dominant_phase_exact=True,source_texel_rgba_sha256=H(tex.tobytes()),actual_date_rows=date)
    return tex.tobytes(),proof

def main(cache,out):
    b,p=derive(cache);out.mkdir(exist_ok=False);(out/'eucalyptus-actual-exposure-edge-metric-v7371.raw').write_bytes(b);(out/'eucalyptus-actual-exposure-edge-metric-v7371-proof.json').write_bytes(raw(p));print(json.dumps(p,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,default=CACHE);p.add_argument('out',type=Path);a=p.parse_args();main(a.cache,a.out)
