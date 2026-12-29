"""Actual source physical outer/inner bud-scale material through qualified
own-scale opening. Exact closed original outer RGBA and seam material
identity retained; physically exposed inner dry scale uses the literal
old original anatomical palette, not a green leaf or global seasonal tint.
Per-scale opening/dry keys follow the actual original actor clock.
Species references: NRCan Cercis canadensis dark reddish-brown lateral
scales, NC State Fagus sylvatica reddish/light brown overlapping scales;
color magnitudes are artist source controls rather than measured spectra.
https://tidcf.nrcan.gc.ca/en/trees/factsheet/415
https://plants.ces.ncsu.edu/plants/fagus-sylvatica/common-name/common-beech/
No geometry, date, host, scale, retirement, or native changes."""
import argparse,ast,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_bud_v3_qualified_future_shape_driver_dec29_v1 import P,load
from cercis_fagus_mature_original_lamina_paired_source_dec29_v2 import lin
D=Path(__file__).resolve().parent
def material(s,orig,colors,bee,u):
 V=np.asarray(s['actualLocalOpeningStages'][0]['actualXYZ']);ids=np.asarray(s['actualOldGlobalVertexIDOrMinusOne']);faces=s['actualPairedScaleFaces'];n=len(s['actualOriginalOuterPolygonIDs']);need(len(faces)==2*n,'original physical paired topology')
 inner={}
 for outer,back in zip(faces[:n],faces[n:]):
  b=back[:1]+back[:0:-1]
  for a,j in zip(outer,b):
   if j in inner:need(inner[j]==a,'true paired source vertex material correspondence')
   inner[j]=a
 need(set(inner)==set(range(len(V)))-set(np.flatnonzero((ids>=0)&~np.isin(np.arange(len(V)),list(inner)))),'true inner and merged material correspondence')
 C=np.empty((len(V),4),float);outer=np.flatnonzero(ids>=0);C[outer]=orig[ids[outer]];L=float(colors['length']);dry=u*u*(3-2*u)
 inner_target=np.asarray(colors['inner']);tip_target=np.asarray(colors['tip']);new_rows=np.flatnonzero(ids<0)
 for j in new_rows:
  k=inner[j];need(ids[k]>=0,'literal original matching exterior material identity');base=orig[ids[k]].copy();t=np.clip(V[k,2]/L,0,1);depth=np.linalg.norm(V[k]-V[j])/s['actualScaleMaterialThicknessM'];w=np.clip(depth,0,1)*(.45+.35*dry)*(.68+.32*np.sin(np.pi*t));target=inner_target*(1-.3*t)+tip_target*(.3*t);C[j,:3]=base[:3]*(1-w)+target*w;C[j,3]=1.
 # Newly exposed internal cuticle receives dry color only; no exterior
 # hue changes or cross-scale seams because original exact source remains.
 need(np.array_equal(C[outer],orig[ids[outer]]) and len(new_rows)>0 and np.isfinite(C).all() and ((C>=0)&(C<=1)).all(),'immutable closed original outer color, finite real inner palette')
 return C
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists(),'new source result');q,al,ids,extra=load(a.species);bee=a.species=='COPPER';sp='copper-beech' if bee else 'rising-sun-redbud';rev='revision-c2-9-persistent-spray-wood-node-leaves' if bee else 'revision-c3-9-true-root-collar-continuity';src=D.parent/sp/rev/'src/species_anatomy.py';need(H(src)==('94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f' if bee else 'a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334'),'original anatomy source')
 fn=next(x for x in ast.parse(src.read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='bud');literal={x.value for x in ast.walk(fn) if isinstance(x,ast.Constant) and isinstance(x.value,str)};need({'835037','be8c61','a97750','6e362b'}<=literal,'literal original inner/scale warm palette')
 colors={'length':.026 if bee else .0072,'inner':lin('a97750' if bee else '835037'),'tip':lin('be8c61' if bee else 'a97750')}
 orig=np.asarray(al['actualDonorBodyTintRGBA'],float);rows=[]
 for s in q['actualScaleRows']:
  keys=[];C0=None
  for u in (0,.25,.50,.75,1.):
   C=material(s,orig,colors,bee,u);C0=C.copy() if C0 is None else C0
   keys.append({'actualOwnOpening':u,'actualRGBAFloat64SHA256':F(C,'<f8'),'actualRGBAFloat32SHA256':F(C,'<f4'),'actualMaxChangeFromClosedLinearRGB':float(np.max(np.abs(C-C0)))})
  rows.append({'actualRegion':s['actualScaleRegion'],'actualGeometrySourceKeySHA256':[x['actualXYZSHA256'] for x in s['actualLocalOpeningStages']],'actualOriginalExteriorColorRows':len(s['actualOriginalOuterVertexIDs']),'actualMaterialKeys':keys})
 actors=[{'actualOriginalDormantActorIndex':r['actualOriginalDormantActorIndex'],'actualOriginalSourceClockAndSeat':r['actualOriginalSourceClockAndSeat'],'actualOwnMaterialScaleOpeningTimeline':r['actualIndividualScaleOpeningTimeline']} for r in q['actualOriginalActorOwnHandoffRows'] if r['actualOriginalDormantActorIndex'] in ids]
 o={'kind':'Actual original source outer material exactly preserved, actual physical inner scale color material handoff keyed by same real opening schedule; botanical reference supports brown bud scales, artist palette and unmeasured dry controls. No geometry, source clock, host, native, retirement change. Redbud lateral candidate and actor241 holds retained.','species':sp,'actualLiteralOriginalPalette':{'inner':colors['inner'],'tip':colors['tip']},'actualOriginalSourceExteriorRGBAFloat64SHA256':F(orig,'<f8'),'actualSourceRecipeInputs':P[a.species],'actualRegionRows':rows,'actualQualifiedOwnOpeningActors':actors,'nativeStarted':False}
 a.out.write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),len(actors))
if __name__=='__main__':main()
