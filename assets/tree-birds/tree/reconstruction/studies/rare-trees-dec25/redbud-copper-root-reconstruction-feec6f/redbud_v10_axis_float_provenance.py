"""Shared read-only Redbud axis numerical provenance from exact geometry.
No native or source mutation at import. Preserve actual path, frame basis,
ring centers and cumulative source arcs separately to locate discrepancies.
"""
import numpy as np
def collect(cw,tree,L,mature):
 path=[];refs=[];basis=[];centers=[];arcs=[];roster=[]
 for k,row in tree.items():
  b,n,t=L[k];p=np.asarray(row['path'],dtype='<f8');r=np.asarray(L.refs[k],dtype='<f8');xyz=mature[b:b+n*len(t)].astype(float).reshape(-1,n,3)
  cen=xyz.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))];A,U,V=cw.bases(row['path'],t,L.refs[k]);q=np.stack((A,U,V),axis=1)
  roster.append({'owner':k,'pathFirst':sum(len(z) for z in path),'pathRows':len(p),'ringFirst':sum(len(z) for z in centers),'ringRows':len(cen),'woodFirst':b,'woodRows':n*len(t)})
  path.append(p);refs.append(r);basis.append(q);centers.append(cen);arcs.append(arc)
 return {'originalBranchPaths':np.concatenate(path,axis=0).astype('<f8'),'originalReferenceVectors':np.asarray(refs,dtype='<f8'),'actualLongitudinalCrosswiseBases':np.concatenate(basis,axis=0).astype('<f8'),'actualGeometryRingCenters':np.concatenate(centers,axis=0).astype('<f8'),'actualGeometryRingCumulativeArcs':np.concatenate(arcs,axis=0).astype('<f8')},roster
