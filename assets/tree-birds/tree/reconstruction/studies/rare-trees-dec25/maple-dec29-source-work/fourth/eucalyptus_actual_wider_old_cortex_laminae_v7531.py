"""Actual new wider longitudinal exfoliation on literal broad older source
cohort runs that were not occupied by any of the prior seven broad sheets.
Natural 90–175mm wide pale physical rind, previous exact 57 papers unchanged,
strict current source host/self/peer check. Not native/art acceptance."""
import argparse,hashlib,json,sys,math,collections
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main(prior,previous,six,out):
    R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');pins={'audit_v702_current_actual_three_lip_host_adjacent.py':'41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6','derive_v702_current_actual_midsurface_normal_transport.py':'82d4291e2b58ec3f073c9d824ac6a81f7b8fa07ad88c4513cd3aae363b26e716','derive_v701_current_actual_isometric_row_strip.py':'a717c09c38a96de7f51b039bc07ec88f8f41b17b36aadf90625a68e80ef9ce56'}
    for n,h in pins.items():assert H((R/n).read_bytes())==h
    # Exact prior source replay only, no native execution. Prefix ends before
    # original old three-lip audit loop; use the original active paper assembly.
    path=R/'audit_v702_current_actual_three_lip_host_adjacent.py';src=path.read_text();prefix=src[:src.index('for id in chosen:')];scope={'__file__':str(path)};exec(compile(prefix,str(path),'exec'),scope);B=scope['B'];bole=scope['bole'];active=scope['active'];assert len(active)>0
    work=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(work/'third'),str(work),str(work/'next')]
    from eucalyptus_actual_exposure_edge_metric_v7371 import metric_chart
    from eucalyptus_coherent_living_cortex_cohorts_v738 import components
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    a=(prior/'eucalyptus-coherent-living-cortex-v738-primary.raw').read_bytes();b=(prior/'eucalyptus-coherent-living-cortex-v738-neighbor.raw').read_bytes();assert H(a)=='524d38020ba5129f7acb022f3b85c55ec9901a75d88017ed2c9aafd0d81a906c'and H(b)=='8873f2372f92b30d4f652a491ddbb4bcbdaed6537d78d7db007b9b8dc8ff02d7';A=np.frombuffer(a,'u1').reshape(3072,768,4);Q=np.frombuffer(b,'u1').reshape(3072,768,4);h,w=A.shape[:2]
    code=lambda x:x[:,:,0].astype('i4')*256+x[:,:,1].astype('i4');dom=np.where(A[:,:,2]>=128,code(Q),code(A));ss,arc,L,dy=metric_chart(B,h,w);area=np.diff(np.c_[arc,arc[:,0]+L],axis=1)*dy;lab,size,count,ylo,yhi,which=components(dom,area)
    old0=np.frombuffer(scope['get']('cache/phase-primary.raw'),'u1').reshape(h,w,4);old1=np.frombuffer(scope['get']('cache/phase-neighbor.raw'),'u1').reshape(h,w,4);phases=np.asarray([x['phase']for x in B['ribbons']]);sheet=np.rint(127.5+127.5*np.cos(math.tau*phases)).astype('i4')*256+np.rint(127.5+127.5*np.sin(math.tau*phases)).astype('i4');lock=np.isin(code(old0),sheet)|np.isin(code(old1),sheet);assert lock.sum()==372310
    R0=np.asarray([r['s']for r in B['rings']]);host=bole[:len(R0)*64].reshape(len(R0),64,3);hostmesh=mesh(bole,[tuple(f)for f in B['faces']]);oldmesh={int(k):mesh(v,[tuple(f)for f in F])for k,(_,v,F)in active.items()};pb=previous.read_bytes();assert H(pb)=='08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f';prior_sheet=json.loads(pb)[0];oldmesh[prior_sheet['id']]=mesh(np.asarray(prior_sheet['actual_vertices'],'f8'),[tuple(f)for f in prior_sheet['faces']]);sb=six.read_bytes();assert H(sb)=='020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989';earlier=[prior_sheet]+json.loads(sb);assert len(earlier)==7
    for r in earlier[1:]:oldmesh[r['id']]=mesh(np.asarray(r['actual_vertices'],'f8'),[tuple(f)for f in r['faces']])
    assert len(oldmesh)==57
    # Actual triangulated chart sampling plus source ring interpolated outward
    # radial to select the correct host side. No guessed cylinder or texture.
    def sample(s,u):
        i=int(np.clip(np.searchsorted(R0,s,side='right')-1,0,len(R0)-2));f=float((s-R0[i])/(R0[i+1]-R0[i]));uu=(u%1)*64;j=int(math.floor(uu));g=uu-j;k=(j+1)%64
        corners=host[[i,i,i+1,i+1],[j,k,k,j]];weights=np.asarray([(1-f)*(1-g),(1-f)*g,f*g,f*(1-g)]);v=weights@corners;c=host[i].mean(0)*(1-f)+host[i+1].mean(0)*f;ds=(corners[3]-corners[0])*(1-g)+(corners[2]-corners[1])*g;du=(corners[1]-corners[0])*(1-f)+(corners[2]-corners[3])*f;normal=unit(np.cross(du,ds));normal=normal if normal@(v-c)>=0 else -normal
        return v,normal,[i*64+j,i*64+k,(i+1)*64+k,(i+1)*64+j],weights
    def face_grid(n,m):
        M=n*m;F=[]
        for j in range(n-1):
            for k in range(m-1):
                i=j*m+k;f=(i,i+1,i+1+m,i+m);pair=((f[0],f[1],f[2]),(f[0],f[2],f[3]));F.extend([r[::-1]for r in pair]+[tuple(x+M for x in r)for r in pair])
        rim=list(range(m))+[j*m+m-1 for j in range(1,n)]+[(n-1)*m+k for k in range(m-2,-1,-1)]+[j*m for j in range(n-2,0,-1)]
        F.extend(r for a,b in zip(rim,rim[1:]+rim[:1])for r in ((a,b,b+M),(a,b+M,a+M)));E=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2}and M*2-len(E)+len(F)==2;return F
    def contact(a,b):
        count=0;hits=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);count+=len(u)
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v]);
                if np.any(z):hits.append([d,int(z.sum())])
        return count,hits
    def selfcheck(a):
        cnt=0;rows=[]
        for d in (0,1):
            X=a['Q'][d];u,v=query(X,X);good=u<v;u=u[good];v=v[good];T=X['T'];touch=np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[~touch];v=v[~touch];cnt+=len(u)
            if len(u):
                z=tri_hits(T[u],T[v]);
                if np.any(z):rows.append(dict(fan=d,count=int(z.sum()),face_pairs=[[int(i),int(j)]for i,j in zip(X['face'][u[z]],X['face'][v[z]])][:32]))
        return cnt,rows
    # Search source actual co-phased older components for true contiguous
    # rows. Keep independently old physical clock domains excluded. The width
    # is measured from actual contiguous chart rows and changes naturally.
    cand=[]
    for k in np.argsort(size)[::-1]:
        if size[k]<.010:break
        code0=int(which[k]);phase=math.atan2((code0%256)*2-255,(code0//256)*2-255)/math.tau;age=(phase+203/365)%1
        if not .64<age<.95 or (yhi[k]-ylo[k])*dy<.30:continue
        Y,X=np.where((lab==k)&~lock&(ss[:,None]>.38)&(ss[:,None]<6.5))
        if len(Y)<100:continue
        u=math.atan2(np.sin(X*math.tau/w).mean(),np.cos(X*math.tau/w).mean())/math.tau%1;anchor=int(u*w);current=[];runs=[]
        # Follow actual continuous same-cohort interval over every axial
        # texel. A new run starts if source cells cease touching (or if
        # width ceases physiologically broad). No previous patch length cap
        # expansion, no synthetic source labels.
        for y in range(int(Y.min()),int(Y.max())+1):
            xx=np.sort((np.flatnonzero((lab[y]==k)&~lock[y])-anchor+w//2)%w-w//2)
            chunks=np.split(xx,1+np.flatnonzero(np.diff(xx)>1)) if len(xx) else []
            chunks=[(int(cc[0]),int(cc[-1])) for cc in chunks if (cc[-1]-cc[0]+1)*L[y]/w>=.105]
            if current:
                prev0,prev1=current[-1][1:];compatible=[z for z in chunks if min(z[1],prev1)>=max(z[0],prev0)]
                if compatible:
                    z=max(compatible,key=lambda x:min(x[1],prev1)-max(x[0],prev0));current.append((y,*z));continue
                runs.append(current);current=[]
            if chunks:
                z=max(chunks,key=lambda x:x[1]-x[0]);current.append((y,*z))
        if current:runs.append(current)
        for run in sorted(runs,key=len,reverse=True):
            if (len(run)-1)*dy<.30:continue
            # A single new physically long source strip per contiguous run.
            n=min(len(run),int(.95/dy)+1);off=(len(run)-n)//2;sub=run[off:off+n];ids=np.rint(np.linspace(0,len(sub)-1,25)).astype(int)
            if len(np.unique(ids))<13:continue
            z=np.asarray(sub)[ids];yy=z[:,0];span=z[:,1:]+anchor
            if any(k==r['component'] and not(yy[-1]<min(r['actual_source_chart_rows']) or yy[0]>max(r['actual_source_chart_rows']))for r in earlier):continue
            cand.append((k,phase,age,yy,span))
        if len(cand)>=60:break
    print('source physical long-cohort candidate charts',len(cand),'old active paper',len(active),flush=True)
    out.mkdir(exist_ok=False);accepted=[];held=[];tests=0;F=face_grid(25,11);M=25*11
    for k,phase,age,yy,span in cand:
        if len(accepted)>=6:break
        # Narrower near endpoints, broad central continuous longitudinal
        # lamina; varying source width and source midpoint are preserved.
        jf=np.linspace(0,1,25);taper=.48+.50*np.sin(math.pi*jf)**.65;mid=span.mean(1);half=(span[:,1]-span[:,0])*.46*taper;half=np.minimum(half,.175*w/(2*L[yy]));left=mid-half;right=mid+half
        for _ in range(4):
            left=np.clip(np.convolve(np.pad(left,(1,1),mode='edge'),[.20,.60,.20],mode='valid'),span[:,0]+.4,span[:,1]-.4);right=np.clip(np.convolve(np.pad(right,(1,1),mode='edge'),[.20,.60,.20],mode='valid'),span[:,0]+.4,span[:,1]-.4)
        assert np.all(right>left);X=left[:,None]+(right-left)[:,None]*np.linspace(0,1,11)
        hostpts=np.empty((25,11,3));norm=hostpts.copy();indices=[];weights=[]
        for j in range(25):
            for z in range(11):
                a,n,idx,wt=sample(float(ss[yy[j]]),float((X[j,z]+.5)/w));hostpts[j,z]=a;norm[j,z]=n;indices.append(idx);weights.append(wt)
        # 0.55mm adherent cortex plus actual paired 0.38mm thickness. New
        # tissue over adjacent living surface, free right-hand edge curl.
        # Candidate shape differences are physical geometry, not pigment.
        base=hostpts+norm*.00130;rolled=base.copy();normal=norm.copy();arc_error=0.;angles=[]
        for j,q0 in enumerate(jf):
            anchor=5;gate=float(sm(q0/.19)*sm((1-q0)/.19));theta=gate*math.radians(65+11*math.sin(5*q0));angles.append(theta);axis=unit(base[min(24,j+1),anchor]-base[max(0,j-1),anchor]);P=base[j]
            seg=np.linalg.norm(np.diff(P[anchor:],axis=0),axis=1);cum=0.;length=seg.sum();assert length>0;sign=1 if np.cross(axis,P[anchor+1]-P[anchor])@norm[j,anchor]>0 else -1
            for n,d in enumerate(seg,anchor+1):
                q=sign*theta*sm((cum+d*.5)/length);v=P[n]-P[n-1];v1=v*math.cos(q)+np.cross(axis,v)*math.sin(q)+axis*(axis@v)*(1-math.cos(q))
                rolled[j,n]=rolled[j,n-1]+v1;arc_error=max(arc_error,abs(np.linalg.norm(v1)-d));cum+=d
                # Transport actual local paper normal, with same sign as curl.
                angle=sign*theta*sm(cum/length)
                z=normal[j,n];normal[j,n]=unit(z*math.cos(angle)+np.cross(axis,z)*math.sin(angle)+axis*(axis@z)*(1-math.cos(angle)))
        # Actual thickness normals derived by local differential of new paper
        # midsurface, orient back to true exterior at fixed hinge row.
        ref=np.cross(base[12,6]-base[12,4],base[13,5]-base[11,5]);orientation=1 if ref@norm[12,5]>0 else -1
        for j in range(25):
            for z in range(11):
                ax=rolled[min(24,j+1),z]-rolled[max(0,j-1),z];t=rolled[j,min(10,z+1)]-rolled[j,max(0,z-1)];normal[j,z]=unit(np.cross(t,ax))*orientation
        V=np.concatenate(((rolled-normal*.00019).reshape(M,3),(rolled+normal*.00019).reshape(M,3)));Z=mesh(V,F)
        n,wh=contact(Z,hostmesh);tests+=n;f,narrow=selfcheck(Z);tests+=f;peers=[];near=[]
        for i,m in list(oldmesh.items())+[(a['id'],a['mesh'])for a in accepted]:
            if np.any(m['hi']<Z['lo'])or np.any(Z['hi']<m['lo']):continue
            near.append(i);n,p=contact(Z,m);tests+=n
            if p:peers.append([i,p])
        if tests>8_000_000:raise RuntimeError('V746 current-day physical source bound held; no partial qualified claim')
        width=float(np.median(np.linalg.norm(np.diff(base,axis=1),axis=2).sum(1)));length=float(np.linalg.norm(np.diff(base[:,5],axis=0),axis=1).sum());lift=float(np.max(np.linalg.norm(rolled-base,axis=2)));meta=dict(component=int(k),source_phase=phase,source_local_tissue_age=age,axial_length_m=length,median_irregular_width_m=width,maximum_free_lip_lift_m=lift,actual_nonstretch_segment_error_m=arc_error,actual_max_curl_degrees=float(np.degrees(max(angles))),actual_source_chart_rows=yy.tolist(),actual_source_chart_span=span.tolist(),current_host_hits=wh,current_self_hits=narrow,actual_prior_sheet_neighbors=near,current_old_or_new_sheet_hits=peers)
        if wh or narrow or peers or width<.090 or lift<.015:held.append(meta);continue
        row=dict(id=3002000+len(accepted),source_phase=phase,source_local_tissue_age=age,actual_host_vertex_indices=indices,actual_host_vertex_weights=[x.tolist()for x in weights],actual_source_root_core_midpoints=base[:,:6].tolist(),actual_vertices=V.tolist(),faces=F,geometry_sha256=H(V.astype('<f8').tobytes()),**{x:y for x,y in meta.items()if x not in ('source_phase','source_local_tissue_age')});accepted.append(dict(id=row['id'],mesh=Z,source=row));print('accepted actual broad lamina',row['id'],length,width,lift,flush=True)
    data=[a['source']for a in accepted];b=raw(data);(out/'eucalyptus-actual-older-cohort-longitudinal-runs-v7531-source.json').write_bytes(b)
    q=dict(scope='Actual V738 unbound old cohort chart, new coherent longitudinal two-surface paper on actual date203 V706 current source host and all active old paper. Strict local host/self/peer triangle screen. No continuous growth, native or art claim.',actual_v738_phase_sha256=[H(a),H((prior/'eucalyptus-coherent-living-cortex-v738-neighbor.raw').read_bytes())]if False else ['524d38020ba5129f7acb022f3b85c55ec9901a75d88017ed2c9aafd0d81a906c','8873f2372f92b30d4f652a491ddbb4bcbdaed6537d78d7db007b9b8dc8ff02d7'],actual_source_day=203,actual_original_active_paper_count=len(active),actual_original_paper_unchanged=True,actual_candidate_charts=len(cand),actual_broad_laminae_admitted=len(data),actual_attempted_held=len(held),actual_source_narrow_triangle_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),actual_admitted_rows=[{k:v for k,v in x.items()if k not in ('actual_vertices','faces','actual_host_vertex_indices','actual_host_vertex_weights','actual_source_root_core_midpoints')}for x in data],actual_held_rows=held,prior_V7463_broad_paper_exact_sha256=H(pb),prior_V7463_broad_paper_preserved=True,actual_prior_V748_all_six_preserved=True,actual_prior_V748_source_sha256=H(sb),actual_old_and_prior_new_physical_papers=57,explicit_homologous_paired_facet_topology=True,prior_external_V733_held=True)
    (out/'eucalyptus-actual-older-cohort-longitudinal-runs-v7531-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_admitted_rows','actual_held_rows')},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('previous',type=Path);p.add_argument('six',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.prior,a.previous,a.six,a.out)
