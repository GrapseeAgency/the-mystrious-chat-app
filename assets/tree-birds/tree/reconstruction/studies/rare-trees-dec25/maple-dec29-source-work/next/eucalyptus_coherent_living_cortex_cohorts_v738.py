"""V738 distinct broad living-cortex exposure-cohort candidate, real E5 chart.
No synthetic colour, no random patch generation. Retain exact original phase
clocks at actual old physical sheet/neighbor pixels. Reassign ONLY tiny unbound
living-cortex islands to actual adjacent elongated older source cohorts, in a
new optional material variant. Original texture/source geometry remains intact.
Not a physical measurement, native/art accepted result, or old phase recovery.
"""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from eucalyptus_actual_exposure_edge_metric_v7371 import CACHE,metric_chart,horizontal_metric,sm

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def components(code,area):
    """Exact 4-connected run-length chart components with periodic seam."""
    h,w=code.shape;parent=[];rr=[];labels=np.empty((h,w),'i4')
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(a,b):
        a=find(a);b=find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    for y in range(h):
        edge=np.r_[0,1+np.flatnonzero(code[y,1:]!=code[y,:-1]),w];cur=[]
        for a,b in zip(edge[:-1],edge[1:]):
            i=len(parent);parent.append(i);cur.append((int(a),int(b),int(code[y,a]),i));labels[y,a:b]=i
        if len(cur)>1 and cur[0][2]==cur[-1][2]:union(cur[0][3],cur[-1][3])
        if rr:
            prev=rr[-1];i=j=0
            while i<len(cur) and j<len(prev):
                a,b,c,k=cur[i];x,z,d,l=prev[j]
                if min(b,z)>max(a,x) and c==d:union(k,l)
                if b<=z:i+=1
                if z<=b:j+=1
        rr.append(cur)
    roots=np.array([find(i)for i in range(len(parent))],'i4');_,inv=np.unique(roots,return_inverse=True);lab=inv[labels].astype('i4');n=int(lab.max())+1
    size=np.bincount(lab.ravel(),weights=area.ravel(),minlength=n);count=np.bincount(lab.ravel(),minlength=n)
    lo=np.full(n,h,'i4');hi=np.zeros(n,'i4');which=np.zeros(n,'i4')
    y=np.broadcast_to(np.arange(h)[:,None],(h,w));np.minimum.at(lo,lab.ravel(),y.ravel());np.maximum.at(hi,lab.ravel(),y.ravel());which[lab.ravel()]=code.ravel();assert np.array_equal(which[lab],code)
    return lab,size,count,lo,hi,which

def boundary_graph(lab,arc,perim,dy):
    """Exact shared original domain edge lengths under local metric chart."""
    n=int(lab.max())+1;g=[collections.defaultdict(float)for _ in range(n)]
    def add(a,b,v):
        k=np.where(a!=b);A=a[k];B=b[k];C=v[k];low=np.minimum(A,B);high=np.maximum(A,B);key=low.astype('i8')*n+high;u,inv=np.unique(key,return_inverse=True);tot=np.bincount(inv,weights=C)
        for item,t in zip(u,tot):
            x=int(item//n);y=int(item%n);g[x][y]+=float(t);g[y][x]+=float(t)
    v=np.broadcast_to(dy,lab.shape);add(lab,np.roll(lab,1,axis=1),v)
    # Horizontal boundary physical length approximated by true polygon-ring arc
    # width for each originating atlas cell. Explicitly not a geodesic solve.
    w=np.diff(np.c_[arc,arc[:,0]+perim],axis=1);a=(w[:-1]+w[1:])*.5;add(lab[:-1],lab[1:],a)
    return g

def derive(C):
    receipt=(C.parent/'fresh-source-reconstruction-complete.json').read_bytes();assert H(receipt)=='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7';r=json.loads(receipt);rows={q['stage']+'/'+q['filename']:q for q in r['actual_outputs_exact']}
    def get(n):
        z=(C/n).read_bytes();a=rows[n];assert H(z)==a['sha256']and len(z)==a['bytes'];return z
    B=json.loads(get('cache/source-expectations.json'))['blueprint'];A=np.frombuffer(get('cache/phase-primary.raw'),'u1').reshape(3072,768,4);Q=np.frombuffer(get('cache/phase-neighbor.raw'),'u1').reshape(3072,768,4);h,w=A.shape[:2];ss,arc,perim,dy=metric_chart(B,h,w);angular=np.diff(np.c_[arc,arc[:,0]+perim],axis=1);area=angular*dy;code=lambda x:x[:,:,0].astype('i4')*256+x[:,:,1].astype('i4');a=code(A);b=code(Q);dom=np.where(A[:,:,2]>=128,b,a)
    # Physical original E5 sheet phase RG is exact; protect all actual atlas
    # pixels referencing any of those sheet clocks, as either original layer.
    phases=np.asarray([x['phase']for x in B['ribbons']]);assert len(phases)==48
    sheet_codes=np.rint(127.5+127.5*np.cos(math.tau*phases)).astype('i4')*256+np.rint(127.5+127.5*np.sin(math.tau*phases)).astype('i4');lock=np.isin(a,sheet_codes)|np.isin(b,sheet_codes)
    # Source exact physical 48 sheet domains supported by both old images.
    assert all(np.any((a==c)|(b==c))for c in sheet_codes)
    lab,size,count,lo,hi,which=components(dom,area);n=len(size);locked=np.bincount(lab.ravel(),weights=lock.ravel(),minlength=n)>0;g=boundary_graph(lab,arc,perim,dy)
    # Keep genuinely long or substantial old islands and every physical sheet
    # component. Merge smaller actual adjacent islands into a coherent source
    # neighbour that has enough real axial extent. No unverified new phase.
    parent=np.arange(n,dtype='i4');original=size.copy();newlo=lo.copy();newhi=hi.copy();combined=size.copy();fixed=locked|((size>=.010)&((hi-lo+1)*dy>=.33))|(size>=.035);changes=[]
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=int(parent[x])
        return x
    # Two deterministic passes: first ordinary truly tiny islands; second
    # extend elongated neighbours slightly, subject to 1.4 m and 0.32 m² caps.
    for stage in (0,1):
        for i in np.argsort(original):
            i=int(i)
            if find(i)!=i or fixed[i]:continue
            if combined[i]>(.009 if stage==0 else .020):continue
            adjacent=collections.defaultdict(float)
            for j,v in g[i].items():
                j=find(j)
                if j!=i:adjacent[j]+=v
            cand=[]
            for j,v in adjacent.items():
                if locked[j] or not fixed[j]:continue
                # The old physical-paper domain is wholly immutable; don't
                # absorb living cortex into one of the locked paper domains.
                height=(max(newhi[i],newhi[j])-min(newlo[i],newlo[j])+1)*dy
                if height>1.40 or combined[i]+combined[j]>.32:continue
                merit=v*(1+.18*min(1.,(newhi[j]-newlo[j]+1)*dy/.8));cand.append((merit,j))
            if not cand:continue
            _,j=max(cand,key=lambda q:(q[0],combined[q[1]],-q[1]));parent[i]=j;combined[j]+=combined[i];newlo[j]=min(newlo[i],newlo[j]);newhi[j]=max(newhi[i],newhi[j]);changes.append((i,j,float(combined[i])))
            for k,v in g[i].items():
                k=find(k)
                if k!=j:g[j][k]+=v;g[k][j]+=v
    labels=np.array([find(i)for i in range(n)],'i4')[lab];newcode=which[labels];changed=newcode!=dom;assert not np.any(changed&lock) and np.all(np.isin(newcode,which));assert np.any(changed)
    # Fresh alternate optics: existing new cohort code as primary for living
    # cells; near its actual edge, real neighboring cohort code as secondary.
    # The original protected sheet pixels remain exact RAW RGBA both images.
    # No synthetic random hue or new clock values introduced.
    edge=newcode!=np.roll(newcode,1,axis=1);edge|=np.roll(edge,-1,axis=1);z=newcode[1:]!=newcode[:-1];edge[:-1]|=z;edge[1:]|=z
    out0=A.copy();out1=Q.copy();neww=np.zeros_like(A[:,:,2]);neighbor=newcode.copy();margin=max(.012,dy*1.35);ny=math.ceil(margin/dy)
    # Closest distinct source cohort within metric margin, select from actual
    # immediate boundary adjacency. Use nearest across neighboring rows, cap.
    for y in range(h):
        # Actual source coordinate; x periodic. Compare only few neighboring
        # boundary rows; derive nearest distinct neighbor directly from actual
        # adjacent old/new components, not noise. Edge pixels carry code contrast.
        best=np.full(w,np.inf);bestcode=newcode[y].copy()
        for yy in range(max(0,y-ny),min(h,y+ny+1)):
            dz=abs(yy-y)*dy
            if dz>margin:continue
            e=np.flatnonzero(edge[yy]);
            if not len(e):continue
            xp=arc[y,e];x=arc[y];j=np.searchsorted(xp,x)
            for k in ((j-1)%len(e),j%len(e)):
                idx=e[k];dx=np.minimum(np.abs(xp[k]-x),perim[y]-np.abs(xp[k]-x));dist=np.hypot(dx,dz)
                candidates=[newcode[yy,idx],newcode[yy,(idx-1)%w],newcode[yy,(idx+1)%w],newcode[max(0,yy-1),idx],newcode[min(h-1,yy+1),idx]]
                for cc in candidates:
                    take=(cc!=newcode[y])&(dist<best);best[take]=dist[take];bestcode[take]=cc[take]
        f=np.where(np.isfinite(best),.47*(1-sm(best/margin)),0.);neighbor[y]=bestcode;neww[y]=np.rint(f*255).astype('u1')
    sel=~lock
    out0[:,:,0][sel]=(newcode[sel]//256).astype('u1');out0[:,:,1][sel]=(newcode[sel]%256).astype('u1');out0[:,:,2][sel]=neww[sel];out1[:,:,0][sel]=(neighbor[sel]//256).astype('u1');out1[:,:,1][sel]=(neighbor[sel]%256).astype('u1')
    assert np.array_equal(out0[lock],A[lock])and np.array_equal(out1[lock],Q[lock]);assert np.array_equal(out1[:,:,2],Q[:,:,2])and np.array_equal(out0[:,:,3],A[:,:,3])and np.array_equal(out1[:,:,3],Q[:,:,3])
    # True actual lower-bole axial runs from old and new dominant RG codes.
    lower=ss<=6.5
    def runs(c):
        r=[]
        for x in range(c.shape[1]):
            a=c[:,x];j=np.r_[0,1+np.flatnonzero(a[1:]!=a[:-1]),len(a)];r.extend(np.diff(j).tolist())
        return np.quantile(np.asarray(r)*dy,[.5,.75,.9,.95,.99]).tolist()
    oldq=runs(dom[lower]);newq=runs(newcode[lower]);proof=dict(scope='new independent source living-cortex phase coalescence variant; actual old physical paper phase domains byte-exact; old raw images untouched; no native/optical/art/physical chronology claim.',old_primary_sha256=H(A.tobytes()),old_neighbor_sha256=H(Q.tobytes()),actual_bole_source_sha256=H(get('cache/source-expectations.json')),actual_ring_geometry_sha256=B['report']['geometry_sha256'],original_periodic_components=n,actual_original_locked_physical_sheet_phase_count=len(sheet_codes),actual_protected_raw_texels=int(lock.sum()),actual_original_lock_component_count=int(locked.sum()),actual_living_components_reassigned=len(changes),actual_changed_living_pixels=int(changed.sum()),actual_changed_living_area_m2=float(area[changed].sum()),lower_bole_changed_fraction=float(changed[lower].mean()),actual_lower_bole_old_axial_run_quantiles_m=oldq,actual_lower_bole_new_axial_run_quantiles_m=newq,merge_plan_sha256=H(raw(changes)),new_primary_sha256=H(out0.tobytes()),new_neighbor_sha256=H(out1.tobytes()),old_physical_sheet_source_texels_exact=True,all_new_phase_codes_from_original=True,old_weather_field_exact=True,unbound_living_phase_clocks_intentionally_alternative=True)
    return out0.tobytes(),out1.tobytes(),proof

def main(cache,out):
    a,b,p=derive(cache);out.mkdir(exist_ok=False);(out/'eucalyptus-coherent-living-cortex-v738-primary.raw').write_bytes(a);(out/'eucalyptus-coherent-living-cortex-v738-neighbor.raw').write_bytes(b);(out/'eucalyptus-coherent-living-cortex-v738-proof.json').write_bytes(raw(p));print(json.dumps(p,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,default=CACHE);p.add_argument('out',type=Path);a=p.parse_args();main(a.cache,a.out)
