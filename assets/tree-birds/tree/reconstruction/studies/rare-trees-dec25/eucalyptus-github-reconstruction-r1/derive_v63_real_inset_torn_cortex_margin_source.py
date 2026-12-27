"""Refine actual V61 paper shell boundary by literally cutting inward along
its real free edge. Every new surface vertex is a convex combination of
one original physical triangle. Matched top/bottom identical cut pattern,
closed new torn thickness rim. No external/outward geometry added, no
camera fitting, no changes to original 109 paper actors or temporal clocks.
Source only: old actual shell remains a separately preserved authority."""
from pathlib import Path
import argparse,json,hashlib,math,collections
import numpy as np
N,W=17,7;M=N*W
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def clip(poly,normal,b):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        fp=float(np.dot(normal,p)-b);fq=float(np.dot(normal,q)-b);ip=fp<=1e-10;iq=fq<=1e-10
        if ip:out.append(p)
        if ip!=iq:out.append(p+(q-p)*(fp/(fp-fq)))
    return out
def area(p):return sum(float(a[0]*b[1]-b[0]*a[1])for a,b in zip(p,p[1:]+p[:1]))*.5
def shell(row):
    ids=[];weights=[];coords=[];F=[];Roles=[];idx={};side=1 if row['patch_id']%2 else -1
    # Actual paper free edge is side-specific; inward cuts vary over axial
    # rows with smoothly changing notch depth, localized to outermost cell.
    # Pin ends, avoid artificial repeated sawtooth. Four axial units per source ring.
    rng=np.random.default_rng(row['patch_id']);cut=np.zeros((N-1)*4+1)
    for center in rng.choice(np.arange(5,len(cut)-5),size=12,replace=False):
        width=float(rng.uniform(.8,2.7));depth=float(rng.uniform(.12,.65));x=np.arange(len(cut));cut=np.maximum(cut,depth*np.maximum(0,1-abs(x-center)/width)**1.3)
    cut[0]=cut[-1]=0;cut=np.minimum(cut,.68)
    def add(p,tri):
        key=tuple(round(float(x),10)for x in p)
        if key in idx:return idx[key]
        T=np.array([[i//W,i%W]for i in tri],float);m=np.column_stack([T,np.ones(3)]);w=np.linalg.solve(m.T,np.r_[p,1.]);assert w.min()>-1e-8 and w.max()<1+1e-8
        w=np.maximum(0,w);w/=w.sum();ix=len(coords);idx[key]=ix;coords.append(key);ids.append(list(tri));weights.append(w.tolist());return ix
    for j in range(N-1):
      for k in range(W-1):
        a=j*W+k;b=a+1;c=a+W+1;d=a+W
        for tri in ((a,b,c),(a,c,d)):
          P=[np.array([i//W,i%W],float)for i in tri]
          # Nonfree original columns need no extra subdivision, but free
          # edge cell subdivided axially; all neighbors along common edge
          # share vertices by consistently applying same strips to every cell.
          for s in range(4):
            x=j+s/4;y=j+(s+1)/4
            Q=clip(P,np.array([-1.,0.]),-x);Q=clip(Q,np.array([1.,0.]),y)
            if not Q:continue
            l0=cut[j*4+s];l1=cut[j*4+s+1];slope=(l1-l0)*4
            # side +1: k<=W-1-cut. side -1: k>=cut.
            if side>0:Q=clip(Q,np.array([slope,1.]),W-1-l0+slope*x)
            else:Q=clip(Q,np.array([slope,-1.]),-l0+slope*x)
            if len(Q)<3 or abs(area(Q))<1e-10:continue
            seq=[]
            for q in Q:
                t=add(q,tri)
                if not seq or seq[-1]!=t:seq.append(t)
            if len(seq)>2 and seq[0]==seq[-1]:seq.pop()
            if len(seq)<3:continue
            for i in range(1,len(seq)-1):
                f=[seq[0],seq[i],seq[i+1]]
                if abs(area([np.array(coords[n])for n in f]))>1e-10:F.append(f)
    T=np.asarray(F,'i4');E=collections.defaultdict(list)
    for a,b,c in F:
        for x,y in ((a,b),(b,c),(c,a)):E[tuple(sorted((x,y)))].append((x,y))
    assert max(map(len,E.values()))==2 and all(len(x)==1 or x[0]==x[1][::-1] for x in E.values())
    boundary=[x[0]for x in E.values()if len(x)==1];degree=collections.Counter(k for e in boundary for k in e);assert all(v==2 for v in degree.values())
    n=len(coords);V=np.asarray(row['actual_preview_full'],'f8');L=np.asarray(row['actual_preview_lifted'],'f8');I=np.asarray(ids,'i4');w=np.asarray(weights);assert np.all(w>=0)and np.allclose(w.sum(1),1.,rtol=0,atol=1e-12)
    xyz=lambda v,i:np.einsum('ijk,ij->ik',v[i],w)
    source_full=np.concatenate((xyz(V,I),xyz(V,I+M)));source_lift=np.concatenate((xyz(L,I),xyz(L,I+M)))
    FF=[f[::-1]for f in F]+[[x+n for x in f]for f in F]+[[a,b,b+n,a+n]for a,b in boundary]
    roles=[1]*len(F)+[0]*len(F)+[2]*len(boundary)
    E2=collections.defaultdict(list)
    for f in FF:
        for a,b in zip(f,f[1:]+f[:1]):E2[tuple(sorted((a,b)))].append((a,b))
    assert all(len(v)==2 and v[0]==v[1][::-1] for v in E2.values())
    assert 2*n-len(E2)+len(FF)==2
    for v in (source_full,source_lift):
        p=v[np.asarray([f for f in FF if len(f)==3])];assert np.min(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1))>1e-13
    # New torn thickness rim connects two corresponding barycentric points.
    # Each edge lies within the local convex hull of the same original
    # paired source triangles. Geometry cannot extend original shell's
    # swept bounds; exact collision predicate certification still separate.
    I=np.concatenate((I,I+M));weights=np.concatenate((w,w));span=float(np.max(cut));notches=int(np.sum((cut[1:-1]>cut[:-2])&(cut[1:-1]>cut[2:])))
    return {'patch_id':row['patch_id'],'original_source_vertex_count':2*M,'actual_original_source_indices':I.tolist(),'actual_convex_source_weights':weights.tolist(),'actual_refined_closed_faces':FF,'actual_face_roles':roles,'actual_original_phase':row['phase'],'actual_original_intervals':row['actual_global_nonoverlap_visibility_intervals'],'actual_source_boundary_notch_depth_grid_units':cut.tolist(),'actual_nonuniform_notches':notches,'actual_max_inset_grid_units':span,'actual_preview_full_refined':source_full.tolist(),'actual_preview_lift_refined':source_lift.tolist()}
def main(source,out):
    assert not out.exists();raw=(source/'new-host-bound-cortical-shell-source.json').read_bytes();p=json.load(open(source/'source-proof.json'));assert H(raw)==p['actual_geometry_source_sha256'] and p['actual_candidate_ready'];rows=json.loads(raw);assert len(rows)==45
    refined=[shell(r)for r in rows];assert all(x['actual_nonuniform_notches']>=4 for x in refined)
    out.mkdir(mode=0o700);blob=J(refined);(out/'actual-refined-real-shell-source.json').write_bytes(blob)
    fact={'scope':'Physical removal of true original V61 shell paper along its actual free margin. New surface vertices within original triangles, new closed thickness edges within paired convex hull. Literal original V61 clocks, source and all old109 actors unchanged. Source topology only, separate swept native and visual stock required.','actual_candidate_ready':True,'actual_parent_source_sha256':H(raw),'actual_refined_source_sha256':H(blob),'actual_refined_source_bytes':len(blob),'actual_shell_count':len(refined),'actual_original_closed_shell_count':len(rows),'actual_new_vertices':sum(len(x['actual_original_source_indices'])for x in refined),'actual_new_faces':sum(len(x['actual_refined_closed_faces'])for x in refined),'actual_nonuniform_notches':sum(x['actual_nonuniform_notches']for x in refined),'actual_rows':[{'patch_id':r['patch_id'],'actual_notches':r['actual_nonuniform_notches'],'actual_max_inset_grid_units':r['actual_max_inset_grid_units'],'actual_new_vertices':len(r['actual_original_source_indices']),'actual_new_faces':len(r['actual_refined_closed_faces'])}for r in refined]}
    (out/'source-proof.json').write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.source,q.out)
