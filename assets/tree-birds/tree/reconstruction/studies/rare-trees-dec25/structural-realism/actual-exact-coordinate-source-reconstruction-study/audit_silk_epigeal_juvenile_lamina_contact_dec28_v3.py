"""Exact candidate donor lamina-lamina static representative source geometry.
No original live host/neighbor actors or native animation checked.
"""
from pathlib import Path
import itertools,json,hashlib,sys
import numpy as np
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate
D=Path(__file__).resolve().parent

def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def intersect(a,b,eps):
    # SAT for noncoplanar and coplanar triangles. Cross-product normals of
    # triangle edges + face normals and in-plane edge normals for coplanar
    # triangles; all unit axes, conservative tolerance.
    ea=np.roll(a,-1,axis=1)-a;eb=np.roll(b,-1,axis=1)-b
    na=np.cross(ea[:,0],ea[:,1]);nb=np.cross(eb[:,0],eb[:,1])
    axes=np.concatenate((na[:,None],nb[:,None],np.cross(ea[:,:,None],eb[:,None,:]).reshape((-1,9,3)),np.cross(na[:,None],ea),np.cross(nb[:,None],eb)),axis=1)
    n=np.linalg.norm(axes,axis=2);active=n>1e-24
    axes=axes/np.maximum(n[:,:,None],1e-30)
    pa=np.einsum('nvi,nki->nvk',a,axes);pb=np.einsum('nvi,nki->nvk',b,axes)
    separated=active&((np.min(pa,axis=1)-np.max(pb,axis=1)>eps)|(np.min(pb,axis=1)-np.max(pa,axis=1)>eps))
    return ~np.any(separated,axis=1)
def main(out):
    assert not out.exists();rows=[]
    for kind in ('first_pinnate','later_bipinnate'):
      for q in (.025,.05,.1,.15,.20,.25,.275,.3,.325,.35,.375,.4,.42,.55,.8,1.):
        m=build_epigeal_candidate(kind,q)
        p=np.asarray(m.vertices,dtype=np.float64)
        f=np.asarray(m.triangles,dtype=int)
        gs=[(x[0],p[f[x[3]:x[4]]])for x in m.groups if x[0].endswith('_lamina')]
        tol=1e-10*max(q*q,1e-3);narrow=0;held=[]
        for (an,a),(bn,b) in itertools.combinations(gs,2):
            if np.any(np.max(a,axis=(0,1))<np.min(b,axis=(0,1))-tol)or np.any(np.max(b,axis=(0,1))<np.min(a,axis=(0,1))-tol):continue
            alo=a.min(axis=1);ahi=a.max(axis=1);blo=b.min(axis=1);bhi=b.max(axis=1)
            i,j=np.where(np.all((alo[:,None,:]<=bhi[None,:,:]+tol)&(blo[None,:,:]<=ahi[:,None,:]+tol),axis=2))
            narrow+=len(i);contacts=[]
            for lo in range(0,len(i),512):
                ii=i[lo:lo+512];jj=j[lo:lo+512];ok=intersect(a[ii],b[jj],tol)
                contacts.extend(zip(ii[ok].tolist(),jj[ok].tolist()))
            if contacts:held.append(dict(leaflet_a=an,leaflet_b=bn,contact_count=len(contacts),first_contact_triangles=contacts[0]))
        rows.append(dict(kind=kind,development=q,actual_candidate_narrow_triangle_pairs=narrow,held_pair_count=len(held),held_pairs=held))
        print(kind,q,narrow,len(held),flush=True)
    r=dict(scope='Static candidate donor own lamina-vs-other-lamina geometry only at 32 local representative expansion poses; no contact/host/source lifecycle/native acceptance outside these exact poses.',source_sha256=sha(D/'derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3.py'),actual_source_all_sampled_lamina_pair_clear=not any(x['held_pair_count']for x in rows),rows=rows)
    out.write_text(json.dumps(r,indent=2)+'\n');print(sha(out),out.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
