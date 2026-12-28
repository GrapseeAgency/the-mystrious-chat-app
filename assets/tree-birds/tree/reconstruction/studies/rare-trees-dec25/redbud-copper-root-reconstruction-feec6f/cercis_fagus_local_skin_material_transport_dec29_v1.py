"""Persistent material skin station transport for original shape-key
coordinates. Old skin topology IDs and fixed parent triangle weights.
Each appended point follows precisely the same underlying original
material through source geometry interpolation; no sliding skin vertices
or changed birth clock. If an earlier parent material row is absent,
hold rather than reconstruct it. Aperture cross-section co-growth beyond
current f166 seat still requires actual later source geometry qualification.
"""
import numpy as np
def material_rows(base_map,facet_report):
 a=[(int(r['newOriginalID']),r['sourceOriginalIDs'],r['materialWeights']) for r in base_map['actualSourceRows']]
 a.extend((int(r['newID']),r['actualSourceFacetVertexIDs'],r['actualMaterialBarycentricWeights']) for r in facet_report['actualCorrection']['actualAppendedChartIntersectionRows'])
 a.sort(key=lambda r:r[0]);ids=np.asarray([v[0] for v in a],int);tri=np.asarray([v[1] for v in a],int);w=np.asarray([v[2] for v in a],float)
 if not np.array_equal(ids,np.arange(ids[0],ids[0]+len(ids))) or np.min(w)<-1e-9 or not np.allclose(w.sum(1),1,atol=1e-12):raise ValueError('exact original chart persistent rows')
 return ids,tri,w
def transport(original_ids,xyz,tri,w):
 i=np.searchsorted(original_ids,tri)
 if np.any(i>=len(original_ids)) or not np.array_equal(original_ids[i],tri):raise ValueError('actual required original parent material rows absent')
 return np.sum(np.asarray(xyz,float)[i]*w[:,:,None],axis=1)
