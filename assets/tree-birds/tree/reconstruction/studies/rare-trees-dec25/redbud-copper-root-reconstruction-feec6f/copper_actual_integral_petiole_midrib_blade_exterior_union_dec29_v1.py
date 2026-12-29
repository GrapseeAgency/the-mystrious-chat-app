"""Construct a genuine exterior union from actual closed tube+blade source
and exact dual-material 806-segment physical intersection chart. No hidden
overlap exemption: split literal original material triangles along measured
interfaces, keep exterior only by robust original closed-shell winding,
weld same measured intersection vertex IDs, retain exact uncut original
exterior positions. Source open pose only; fold topology/pose, previous
other veins and native all separate. Preserve prior physical holds."""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_source_pose_dec29_v1 import fan_triangles
D=Path(__file__).resolve().parent
P=('777f8cdefe77e7d2d39a1d741cb30ec55a008261adfedbef771dce8075f06e86','5dd11157b217fad43e273bc774ac19a05de5719cfa7e255b8bcda1b4fea60525','1f73e7c0ecc90d15d8449962694ff51cfc0b10ef193c12abb3684fb6cd031d07','784321bcf3b69bec85ad456f4395e0b0bc1a3bade34ddb7dff78e06dacce22b0')
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def signed(poly,Q):return .5*sum(cross(Q[a],Q[b]) for a,b in zip(poly,poly[1:]+poly[:1]))
def triangulate(poly,Q):
 """Ear triangulate bounded source plane polygon; preserve every actual
 interface/outer edge node, no dropping collinear shared ID."""
 poly=list(poly);out=[]
 while len(poly)>3:
  found=False
  for j,b in enumerate(poly):
   a=poly[j-1];c=poly[(j+1)%len(poly)];x,y,z=Q[a],Q[b],Q[c];area=cross(y-x,z-x)
   if area<=1e-20:continue
   others=[v for v in poly if v not in (a,b,c)]
   if any(min(cross(y-x,Q[v]-x),cross(z-y,Q[v]-y),cross(x-z,Q[v]-z))>=-1e-20 for v in others):continue
   out.append([a,b,c]);poly.pop(j);found=True;break
  if not found:raise RuntimeError('actual material polygon has no nondegenerate constrained ear')
 need(cross(Q[poly[1]]-Q[poly[0]],Q[poly[2]]-Q[poly[0]])>1e-20,'actual last constrained material triangle area');return out+[poly]
def split(tri,records,V):
 if not records:return [list(tri)]
 a,b,c=V[tri];e1=b-a;e1/=np.linalg.norm(e1);normal=np.cross(b-a,c-a);normal/=np.linalg.norm(normal);e2=np.cross(normal,e1)
 ids=set(map(int,tri));segs=[]
 for u,v in records:
  ids.update((u,v));segs.append((u,v))
 Q={i:np.asarray([(V[i]-a)@e1,(V[i]-a)@e2]) for i in ids};edges=set()
 for j in range(3):
  u,v=map(int,(tri[j],tri[(j+1)%3]));x=Q[u];d=Q[v]-x;L=np.linalg.norm(d);z=[]
  for k in ids:
   t=float((Q[k]-x)@d/(L*L));dist=abs(cross(d,Q[k]-x))/L
   if dist<=1e-9 and -1e-8<=t<=1+1e-8:z.append((t,k))
  z.sort();need(z[0][1]==u and z[-1][1]==v,'actual original triangle edge source IDs retained')
  for p,q in zip(z[:-1],z[1:]):edges.add(tuple(sorted((p[1],q[1]))))
 for u,v in segs:
  if u!=v:edges.add(tuple(sorted((u,v))))
 N=defaultdict(list)
 for u,v in edges:N[u].append(v);N[v].append(u)
 for k in N:N[k].sort(key=lambda j:np.arctan2(*(Q[j]-Q[k])[::-1]))
 # Actual planar graph must be connected to the original triangle boundary.
 visit={int(tri[0])};todo=list(visit)
 while todo:
  u=todo.pop()
  for j in N[u]:
   if j not in visit:visit.add(j);todo.append(j)
 need(visit==ids,'contained material intersection component not handled; hold rather than omit')
 used=set();parts=[]
 for u,v in sorted((a,b) for a in N for b in N[a]):
  if (u,v) in used:continue
  start=(u,v);i,j=u,v;poly=[]
  for _ in range(2*len(edges)+1):
   if (i,j) in used:
    need((i,j)==start,'actual unique planar tissue halfedge');break
   used.add((i,j));poly.append(i);z=N[j];k=z[(z.index(i)-1)%len(z)];i,j=j,k
  else:raise RuntimeError('actual planar material face did not close')
  area=signed(poly,Q)
  if area>1e-20:
   need(len(set(poly))==len(poly),'actual simple constrained material polygon')
   parts.extend(triangulate(poly,Q))
 need(len(used)==2*len(edges) and len(parts)>0,'all actual planar constrained elements retained')
 original=signed(list(map(int,tri)),Q);result=sum(signed(f,Q) for f in parts);need(abs(original-result)<max(1e-16,original*1e-9),'actual material triangle partition area exactly conserved')
 return parts
def winding(P,T):
 """Solid-angle winding against the actual closed oriented source shell,
 not a heuristic visibility test. Vectorized bounded chunks."""
 out=[]
 for k in range(0,len(P),48):
  Q=P[k:k+48];a=T[None,:,0]-Q[:,None];b=T[None,:,1]-Q[:,None];c=T[None,:,2]-Q[:,None];la=np.linalg.norm(a,axis=2);lb=np.linalg.norm(b,axis=2);lc=np.linalg.norm(c,axis=2)
  num=np.einsum('bti,bti->bt',a,np.cross(b,c));den=la*lb*lc+np.einsum('bti,bti->bt',a,b)*lc+np.einsum('bti,bti->bt',b,c)*la+np.einsum('bti,bti->bt',c,a)*lb
  out.extend(np.abs(np.sum(2*np.arctan2(num,den),axis=1)/(4*np.pi)))
 out=np.asarray(out);need(np.isfinite(out).all() and np.all((out<.1)|(out>.9)),'actual material exterior/inside winding not ambiguous');return out>.5
def main():
 p=argparse.ArgumentParser()
 for k in ('source','junction','blade','interface','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(getattr(a,k)) for k in ('source','junction','blade','interface'))==P,'literal exact donor and physical interface')
 j=json.loads(a.junction.read_text());l=json.loads(a.blade.read_text());r=json.loads(a.interface.read_text());g=r['actualWeldedInterfaceGraph'];need(r['fan']==0 and r['actualFold']==0. and len(g['actualConnectedComponents'])==2 and g['actualDegreeCounts']=={'2':806},'actual two complete closed physical interface loops')
 with np.load(a.source,allow_pickle=False) as z:
  O=z['donor_open'].astype(float);allfaces=[list(map(int,z['donor_faces'][x:y])) for x,y in zip(z['donor_offsets'][:-1],z['donor_offsets'][1:])];tissues=z['donor_material_tissue'].tolist()
 kept=j['actualPreservedOriginalFaceIDs'];faces=[allfaces[i] for i in kept]+j['actualInsertedBridgeFaces'];mat=[tissues[i] for i in kept]+['petiole']*8;off=np.r_[0,np.cumsum([len(x) for x in faces])];TT,TL=fan_triangles(off,np.concatenate(faces),mat,0);ti=np.asarray([i for i,t in enumerate(TL) if t[2] in ('petiole','midrib')])
 BF=l['actualPhysicalFaces'];bOff=np.r_[0,np.cumsum([len(x) for x in BF])];BT,BL=fan_triangles(bOff,np.concatenate(BF),['blade']*len(BF),0);X=np.asarray(l['actualClosedLocalOpenXYZ']);need(np.array_equal(X[:746],O[:746]),'exact original upper world source points')
 # Retain every literal original source position, append only actual lower
 # lamina and new canonical intersection positions.
 V=np.r_[O,X[746:],np.asarray(g['actualInterfaceVertices'])];bmap=np.r_[np.arange(746),np.arange(len(O),len(O)+746)];BT=bmap[BT];base=len(O)+746;coords=V[base:];R0=defaultdict(list);R1=defaultdict(list)
 need(len(coords)==806,'literal actual measured physical interface nodes')
 for x in r['actualMeasuredSegments']:
  pair=[]
  for y in x['actualEndpoints']:
   dist=np.linalg.norm(coords-np.asarray(y['xyz']),axis=1);k=int(np.argmin(dist));need(dist[k]<=1e-8,'same measured source material interface node');pair.append(base+k)
  need(pair[0]!=pair[1],'actual positive material segment')
  R0[x['actualTubeTriangle']].append(pair);R1[x['actualBladeLocalTriangle']].append(pair)
 A=V[TT[ti]];B=V[BT];out=[];provenance=[];stats=[]
 for ts,ix,seg,other,label in ((TT,ti,R0,B,'tube'),(BT,np.arange(len(BT)),R1,A,'blade')):
  cand=[];pv=[]
  for i in ix:
   parts=split(ts[i],seg.get(int(i),[]),V)
   cand.extend(parts);pv.extend([int(i)]*len(parts))
  C=np.asarray(cand,int);centroid=V[C].mean(1);inside=winding(centroid,other);active=C[~inside];out.extend(active.tolist());provenance.extend([[label,k] for k,h in zip(pv,inside) if not h]);stats.append({'actualTissue':label,'actualOriginalTriangles':len(ix),'actualSplitTriangles':len(C),'actualInteriorTrianglesRemoved':int(inside.sum()),'actualExteriorTriangles':len(active)})
 E=defaultdict(list);used=set()
 for f in out:
  used.update(f)
  for i,j in zip(f,f[1:]+f[:1]):E[tuple(sorted((i,j)))].append((i,j))
 bad=[{'edge':list(k),'incidences':v} for k,v in E.items() if len(v)!=2 or v[0]!=v[1][::-1]];area=np.linalg.norm(np.cross(V[np.asarray(out)[:,1]]-V[np.asarray(out)[:,0]],V[np.asarray(out)[:,2]]-V[np.asarray(out)[:,0]]),axis=1)
 result={'kind':'Actual physical exterior union candidate of original connected stem+midrib and finite real blade via measured dual interface and source shell winding; source original exterior positions preserved, actual interior faces excluded as part of union, no hidden overlap. Open pose only, full strict self and other original tissues/actual fold/native held.','actualOriginalSourcePins':P,'actualSourceOriginalXYZPreservedSHA256':F(O,'<f8'),'actualNewLowerLaminarSourceSHA256':F(X[746:],'<f8'),'actualActualInterfaceVertexCount':len(coords),'actualOriginalSourceVertexCount':len(O),'actualUnionActiveVertexCount':len(used),'actualUnionVerticesXYZ':V.tolist(),'actualUnionFaces':out,'actualUnionFaceProvenance':provenance,'actualMaterialStats':stats,'actualEuler':len(used)-len(E)+len(out),'actualNonmanifoldOrOrientationEdges':bad,'actualMinDoubleAreaM2':float(area.min()),'held':bool(bad or np.any(area<=1e-18)),'nativeStarted':False}
 a.out.write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),result['held'],result['actualEuler'],len(bad),len(out),stats)
if __name__=='__main__':main()
