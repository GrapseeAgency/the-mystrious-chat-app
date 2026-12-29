"""Actual f193 young distal00 is a living internal bud if and only if
the literal original closed child is entirely inside the measured host
shaft and has no surface contact. This is a physical developmental
classification, NOT an invented exterior collar, alpha or omitted source.
The full original child topology and its birth remain retained."""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris
PINS=('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','36edb9a79613e380f66cb83b8d6d893923a0b9ab950e3df174bd2300e660ef72','fd5dc7096a3262b4a5ce5d722a9382184bf9fa6bc3a973d810788dc8f86e000b')
def edges(T):
 e=defaultdict(list)
 for t in T:
  for u,v in zip(t,np.roll(t,-1)):e[tuple(sorted((int(u),int(v))))].append((int(u),int(v)))
 return e
def winding(V,A):
 r=A[None]-V[:,None,None];L=np.linalg.norm(r,axis=3);x,y,z=np.moveaxis(r,2,0);a,b,c=np.moveaxis(L,2,0)
 den=a*b*c + np.sum(x*y,2)*c + np.sum(y*z,2)*a + np.sum(z*x,2)*b
 return np.sum(2*np.arctan2(np.sum(x*np.cross(y,z),2),den),1)/(4*np.pi)
def main():
 p=argparse.ArgumentParser()
 for x in ('atlas','bundle','young','compound','old_chart','out'):p.add_argument(x,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.atlas,a.bundle,a.young,a.compound,a.old_chart))==PINS,'exact source and preceding physical pass/hold');q=json.loads(a.atlas.read_text());y=json.loads(a.young.read_text());cp=json.loads(a.compound.read_text());old=json.loads(a.old_chart.read_text());need(all(not r['held'] for r in cp['actualRows']) and all(r['held'] for r in old['actualRows'] if r['frame']==193),'exact old held interface and current stem/support compound')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'all literal atlas arrays')
 f=193;k=q['target']+'/00';sch=q['actualOriginalJunctionSchemaByAxis'][k];need(sch['actualOriginalAxisBirth']==191 and sch['actualOriginalBaseCapFaceID']==55763,'actual birth/cap')
 actor=[x for x in q['actualAgeRows'][str(f)]['actualAttachedOriginalActors'] if x['originalRow']['owner'].startswith(q['target']+'/')];need(not actor,'none of the distal shafts currently supports an original visible actor')
 ids=d['original_ids'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])]
 h=next(r for r in y['originalBranchesAndMaterialApertureRows'] if r['owner']==q['target']);base=h['originalFirstShaftIDs'][0];host=set(range(base,base+42));child=set(range(51470,51500));sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged strict SAT');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for fan in (0,1):
  A,AL=tris(P,ids,faces,fi,host,fan);B,BL=tris(P,ids,faces,fi,child,fan);T=[x[2] for x in AL];U=[x[2] for x in BL];e=edges(T);ec=edges(U);bd=[x[0] for x in e.values() if len(x)==1];need(set(v for x in bd for v in x)==set(range(base,base+6)) and len(bd)==6,'only diagnostic proximal original ring open');need(all(len(v)==2 and v[0]==v[1][::-1] for v in ec.values()),'actual distal wood closed shell')
  # This planar diagnostic cap closes the material cross-section at the
  # original proximal ring; it is not introduced into physical output.
  follow={b:a for a,b in bd};ring=[min(follow)]
  for _ in range(5):ring.append(follow[ring[-1]])
  need(follow[ring[-1]]==ring[0],'literal original ring winding closure')
  ring=ring[fan:]+ring[:fan];cap=[[ring[0],ring[j],ring[j+1]] for j in range(1,5)];ET=edges(T+cap);need(all(len(v)==2 and v[0]==v[1][::-1] for v in ET.values()),'closed oriented diagnostic original shaft')
  A=np.r_[A,P[np.searchsorted(ids,cap)]];V=P[np.searchsorted(ids,sorted(child))];w=winding(V,A)
  i,j=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-9)&(A.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2));hits=exact(A[i],B[j]);contacts=[[int(x),int(z)] for x,z in zip(i[hits],j[hits])]
  # Prove the original outer patch around the bud is retained by the
  # latest true physical exterior. No prior material edit may intersect
  # the enclosing child's AABB.
  pr=next(x for x in cp['actualRows'] if x['fan']==fan);R=np.asarray(pr['actualLocalXYZFloat32'],dtype='<f4').astype(float)[np.asarray(pr['actualLocalTriangles'])];labels=pr['actualLocalOriginalSourceLabels'];mask=((A[:-4].min(1)<=B.max((0,1))+1e-9)&(A[:-4].max(1)>=B.min((0,1))-1e-9)).all(1)
  kept=[]
  for aa,lab in zip(A[:-4][mask],np.asarray(AL,dtype=object)[mask]):
   matches=[int(n) for n in np.flatnonzero(np.all(R==aa,axis=(1,2)))]
   kept.append({'actualOriginalParentFacet':lab[:2].tolist(),'literalOriginalExteriorTriangleMatches':matches})
  # Winding is robust for all original vertices; no boundary contacts
  # and closed child imply the entire connected shell is interior.
  held=bool(contacts or np.max(np.abs(np.abs(w)-1))>1e-9 or any(not x['literalOriginalExteriorTriangleMatches'] for x in kept))
  rows.append({'frame':f,'fan':fan,'held':held,'actualOriginalChildVertexIDs':sorted(child),'actualOriginalChildXYZ':V.tolist(),'actualOriginalChildTriangles':U,'actualOriginalHostClosureDiagnosticOnly':cap,'actualWindingNumbersByOriginalChildVertex':w.tolist(),'actualBroadSurfacePairs':len(i),'actualStrictSurfacePairs':contacts,'actualNearChildExteriorFacesIdenticalInQualifiedCompound':kept,'actualPhysicalClassification':'internal developing cambial daughter, no exterior union seam at original f193' if not held else 'hold','actualNoActorRemovedOrRetimed':True})
 r={'kind':'Actual original f193 Redbud distal00 subcambial physical enclosure, source only. Future actual f226/f254 emergence requires separate observed material geometry; no exterior deletion, alpha or synthetic clock.','pins':PINS,'actualOriginalBirthAndAllGeometryUnchanged':True,'actualRows':rows,'nativeStarted':False}
 a.out.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['fan'],x['held'],x['actualBroadSurfacePairs'],len(x['actualStrictSurfacePairs']),len(x['actualNearChildExteriorFacesIdenticalInQualifiedCompound'])) for x in rows])
if __name__=='__main__':main()
