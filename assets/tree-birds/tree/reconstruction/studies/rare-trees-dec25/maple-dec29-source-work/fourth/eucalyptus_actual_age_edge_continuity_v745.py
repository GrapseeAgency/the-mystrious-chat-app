"""Actual V738 living cortex, wider true physical age transition.
Only unbound living domains. V738 changed cohort IDs retained, original physical
48 paper RG domains and weather alpha byte exact. Inverse actual shader mixing
law yields smooth local exposure transitions rather than abrupt painted edges.
No pigment injection or whole-trunk artistic/native claim.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def mix(x):return .94*sm((x-.43)/.14)+.06*x
def main(cache,prior,out):
    root=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(root/'next'));from eucalyptus_actual_exposure_edge_metric_v7371 import metric_chart
    receipt=(cache.parent/'fresh-source-reconstruction-complete.json').read_bytes();assert H(receipt)=='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7';rows={q['stage']+'/'+q['filename']:q for q in json.loads(receipt)['actual_outputs_exact']}
    def get(n):b=(cache/n).read_bytes();assert H(b)==rows[n]['sha256']and len(b)==rows[n]['bytes'];return b
    src0=np.frombuffer(get('cache/phase-primary.raw'),'u1').reshape(3072,768,4);src1=np.frombuffer(get('cache/phase-neighbor.raw'),'u1').reshape(3072,768,4);B=json.loads(get('cache/source-expectations.json'))['blueprint'];h,w=src0.shape[:2]
    pa=(prior/'eucalyptus-coherent-living-cortex-v738-primary.raw').read_bytes();pb=(prior/'eucalyptus-coherent-living-cortex-v738-neighbor.raw').read_bytes();pr=(prior/'eucalyptus-coherent-living-cortex-v738-proof.json').read_bytes();assert H(pa)=='524d38020ba5129f7acb022f3b85c55ec9901a75d88017ed2c9aafd0d81a906c'and H(pb)=='8873f2372f92b30d4f652a491ddbb4bcbdaed6537d78d7db007b9b8dc8ff02d7'and H(pr)=='8cade181da3b14707a295b8290f3f9db621e976f6a8105e2237aa3b3f6954737';A=np.frombuffer(pa,'u1').reshape(h,w,4);Q=np.frombuffer(pb,'u1').reshape(h,w,4)
    code=lambda a:a[:,:,0].astype('i4')*256+a[:,:,1].astype('i4');s0=code(src0);s1=code(src1);p=code(A);q=code(Q);sourcecodes=np.unique(np.r_[s0.ravel(),s1.ravel()]);phases=np.asarray([x['phase']for x in B['ribbons']]);sheet=np.rint(127.5+127.5*np.cos(math.tau*phases)).astype('i4')*256+np.rint(127.5+127.5*np.sin(math.tau*phases)).astype('i4');lock=np.isin(s0,sheet)|np.isin(s1,sheet);assert len(sheet)==48 and np.array_equal(A[lock],src0[lock])and np.array_equal(Q[lock],src1[lock]);assert lock.sum()==372310
    # Dominant actual source cohort remains the exact V738 primary/neighbor;
    # material blending is continuous in metric distance but never replaces
    # the physical exposure clocks.
    dom=np.where(A[:,:,2]>=128,q,p);ss,arc,L,dy=metric_chart(B,h,w);edge=dom!=np.roll(dom,1,axis=1);edge|=np.roll(edge,-1,axis=1);v=dom[1:]!=dom[:-1];edge[1:]|=v;edge[:-1]|=v
    old0=A.copy();old1=Q.copy();new0=A.copy();new1=Q.copy();margin=max(.029,dy*2.5);ny=math.ceil(margin/dy);oldblend=mix(A[:,:,2].astype('f8')/255);desired=np.zeros((h,w),'f8');neighbor=dom.copy()
    # Work with 8-bit stored mix values and exact inverse transfer response;
    # max edge .5 (equal old/new contribution) and true axial width 29mm.
    lut=mix(np.arange(256)/255)
    for y in range(h):
        best=np.full(w,np.inf);bestcode=dom[y].copy()
        for yy in range(max(0,y-ny),min(h,y+ny+1)):
            dz=abs(yy-y)*dy
            if dz>margin:continue
            e=np.flatnonzero(edge[yy])
            if not len(e):continue
            xp=arc[y,e];z=arc[y];k=np.searchsorted(xp,z)
            for j in ((k-1)%len(e),k%len(e)):
                i=e[j];dx=np.minimum(np.abs(xp[j]-z),L[y]-np.abs(xp[j]-z));dist=np.hypot(dx,dz)
                for c in (dom[yy,i],dom[yy,(i-1)%w],dom[yy,(i+1)%w],dom[max(0,yy-1),i],dom[min(h-1,yy+1),i]):
                    good=(c!=dom[y])&(dist<best);best[good]=dist[good];bestcode[good]=c[good]
        desired[y]=np.where(np.isfinite(best),.5*(1-sm(best/margin)),0.);neighbor[y]=bestcode
    # Store exact existing phase labels and actual shader transfer inverse.
    # No manufactured intermediate circular phase or palette. Quantization
    # at the boundary is measured rather than claimed perfectly continuous.
    idx=np.searchsorted(lut,desired);idx=np.clip(idx,1,len(lut)-1);prioridx=idx-1;idx=np.where(np.abs(lut[prioridx]-desired)<np.abs(lut[idx]-desired),prioridx,idx);sel=~lock
    new0[:,:,0][sel]=(dom[sel]//256).astype('u1');new0[:,:,1][sel]=(dom[sel]%256).astype('u1');new0[:,:,2][sel]=idx[sel].astype('u1');new1[:,:,0][sel]=(neighbor[sel]//256).astype('u1');new1[:,:,1][sel]=(neighbor[sel]%256).astype('u1')
    assert np.array_equal(new0[lock],src0[lock])and np.array_equal(new1[lock],src1[lock]);assert np.array_equal(new0[:,:,3],A[:,:,3])and np.array_equal(new1[:,:,2:],Q[:,:,2:]);assert np.all(np.isin(code(new0),sourcecodes))and np.all(np.isin(code(new1),sourcecodes))
    def age(a,day):return (np.arctan2(a[:,:,1].astype('f8')*2-255,a[:,:,0].astype('f8')*2-255)/math.tau+day/365)%1
    def grad(x,mask):
        z=np.r_[np.abs(x[1:]-x[:-1])[mask[1:]&mask[:-1]],np.abs(x-np.roll(x,1,axis=1))[mask&np.roll(mask,1,axis=1)]];return dict(mean=float(z.mean()),p95=float(np.quantile(z,.95)),gt_0_10_fraction=float(np.mean(z>.10)))
    low=(ss<=6.5)[:,None]&sel;newblend=mix(new0[:,:,2].astype('f8')/255);dates=[]
    for day in (1,59,120,180,203,240,300,364):
        a=age(A,day);b=age(Q,day);old=a*(1-oldblend)+b*oldblend;c=age(new0,day);d=age(new1,day);new=c*(1-newblend)+d*newblend;dates.append(dict(day=day,old_unbound_lower_bole_phase_gradient=grad(old,low),new_unbound_lower_bole_phase_gradient=grad(new,low)))
    out.mkdir(exist_ok=False);r0=new0.tobytes();r1=new1.tobytes();(out/'eucalyptus-age-edge-continuity-v745-primary.raw').write_bytes(r0);(out/'eucalyptus-age-edge-continuity-v745-neighbor.raw').write_bytes(r1);r=dict(scope='Actual V738 broad living cortex cohort labels retained; wider age edge optical transition inverse source shader only; physical 48 paper phases, geometry and weather unchanged. No physical peel growth/optics/art claim.',actual_v738_source_sha256=[H(pa),H(pb)],actual_locked_physical_sheet_cells=int(lock.sum()),actual_locked_sheet_clocks=48,original_sheet_rgba_exact=True,actual_phase_labels_from_original=True,actual_dominant_unbound_source_labels_retained=True,actual_physical_blend_margin_m=margin,actual_older_weather_fields_exact=True,actual_max_transfer_quantization_error=float(np.max(np.abs(newblend[sel]-desired[sel]))),actual_changed_unbound_pixels=int(((new0!=A).any(2)|(new1!=Q).any(2))[sel].sum()),actual_primary_sha256=H(r0),actual_neighbor_sha256=H(r1),actual_date_phase_gradient=dates);(out/'eucalyptus-actual-age-edge-continuity-v745-proof.json').write_bytes(raw(r));print(json.dumps(r,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','prior','out')];a=p.parse_args();main(a.cache,a.prior,a.out)
