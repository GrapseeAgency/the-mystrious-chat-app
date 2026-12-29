"""Actual original mature petiole source geometry against new paired lamina.
Original tube primitive source replay, same donor fold endpoints and strict SAT,
no unmeasured host/peer/native or extended vein qualification."""
import argparse,ast,json,math
from math import pi,sin,cos
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_mature_original_lamina_paired_source_dec29_v2 import Vec,PINS
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
ROOT=Path(__file__).resolve().parent;P={'copper-beech':'fa7f0d01478f327ac225ebdf41d089b30981ddbe34ab37af7faae09300fcaa46','rising-sun-redbud':'2746ffca33798db9c91173dd88e33dac1568c19b17b0bb2390cf309bf6de6acb'}
class TubeVec(Vec):
 @property
 def z(self):return float(self[2])
class Tube:
 def __init__(self):self.v=[];self.alt=[];self.faces=[]
 def pt(self,p,c,alt=None):self.v.append(tuple(p));self.alt.append(tuple(p if alt is None else alt));return len(self.v)-1
 def face(self,p,m):self.faces.append(list(p))
def triangles(faces,fan):
 T=[];L=[]
 for j,z in enumerate(faces):
  z=z[fan:]+z[:fan]
  for i in range(1,len(z)-1):T.append([z[0],z[i],z[i+1]]);L.append(j)
 return np.asarray(T),np.asarray(L)
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P);p.add_argument('lamina',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(H(a.lamina)==P[a.species] and not a.out.exists(),'exact paired lamina local qualified source')
 q=json.loads(a.lamina.read_text());rev=PINS[a.species][0];src=ROOT.parent/a.species/rev/'src/botanical_primitives.py';need(H(src)=='aa90b63b0c5043659802658f07b4a1944a42bce4daabec548bbc709c244232b6','actual original tube primitive')
 cls=next(x for x in ast.parse(src.read_text()).body if isinstance(x,ast.ClassDef) and x.name=='Soup');fn=next(x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name=='tube');env={'Vector':TubeVec,'pi':pi,'sin':sin,'cos':cos};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(src),'exec'),env)
 sat=ROOT.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact original strict predicate');exact=onlyfn(sat,'exact_sat')
 tube={r['group']:r['actualUnchangedOriginalTubeSourcePaths'] for r in q['actualRows'] if 'actualUnchangedOriginalTubeSourcePaths' in r};bee=a.species=='copper-beech';rows=[]
 for r in q['actualRows']:
  need(not r['held'],'actual prior local paired geometry')
  d=tube[r['group']][r['bladeIndex']+1 if bee else 0];s=Tube();env['tube'](s,d['points'],d['radii'],d['colors'],d['material'],d['sides'],d['alternate'])
  V=np.asarray(r['actualPairedOpenXYZ']);Y=np.asarray(r['actualPairedFoldXYZ']);W=np.asarray(s.v);Z=np.asarray(s.alt);n=len(V)//2;nr,nc=r['originalSourceGridShape'];need(n==nr*nc and len(W)==15,'actual own three ring five side petiole')
  # Only base-most two material intervals and second petiole interval / distal cap 
  # are expected seating tissue. No other contact is exempted.
  checks=[]
  for fan in (0,1):
   T,TL=triangles(r['actualPairedFaces'],fan);U,UL=triangles(s.faces,fan)
   for f in (0.,.5,1.):
    A=((1-f)*V+f*Y)[T];B=((1-f)*W+f*Z)[U];i,j,_=sweep(A,B,T+len(W),U);hit=exact(A[i],B[j]);local=[];non=[]
    for k,l in zip(i[hit],j[hit]):
     near=int((T[k]%n//nc).max())<=2 and (5<=int(UL[l])<=9 or int(UL[l])==11)
     (local if near else non).append([int(k),int(l)])
    checks.append({'fan':fan,'fold':f,'actualOriginalStrictPairs':len(i),'actualOwnPetioleBaseContactPairs':local,'actualNonbaseOrRootwardContactPairs':non,'held':not local or bool(non)})
  rows.append({'group':r['group'],'bladeIndex':r['bladeIndex'],'actualOriginalPetioleOpenXYZ':W.tolist(),'actualOriginalPetioleFoldXYZ':Z.tolist(),'actualOriginalPetioleFaces':s.faces,'actualOriginalPetioleSourcePaths':d,'actualChecks':checks,'held':any(x['held'] for x in checks)})
 out={'kind':'Actual mature original petiole root/paired lamina sampled contact scoped to first two lamina material intervals and distal petiole; all original clocks retained, no host/vein/wind/native claim.','species':a.species,'actualPairedSourceSHA256':P[a.species],'actualRows':rows,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(x['held'] for x in rows))
if __name__=='__main__':main()
