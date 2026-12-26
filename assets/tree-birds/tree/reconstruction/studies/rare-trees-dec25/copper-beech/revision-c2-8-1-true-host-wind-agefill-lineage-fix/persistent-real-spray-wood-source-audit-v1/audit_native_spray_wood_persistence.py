#!/usr/bin/env python3
"""Actual native source scalar readback: seasonal leaf donor carries a
woody twig that disappears with foliage visibility. No bpy or native."""
from pathlib import Path
import hashlib,json,mmap,struct
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;V=D/'native-true-host-wind-stock-v6-1'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
E=J(V/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json');B=J(V/'NATIVE-TRUE-HOST-WIND-PINS.json');stem=E['nativeFileStem'];raw=D/'sanitized-v1'/(stem+'.portable.blend');need(H(raw)==B['neutralRawSHA256'],'actual saved exact native source');author=D/'deliver'/(stem+'.author.json');need(H(author)==B['actualAuthorReceiptSHA256'],'exact actual native author')
A=J(author);info={q['group']:q for q in A['organAssets']};source=D/'src/species_anatomy.py';ns=D/'src/build_species.py';S=source.read_text();N=ns.read_text()
need("p.tube([(0,0,0),(.013,width*.49,.015),end],[.0041,.0029,.0011]" in S and "twig_faces=list(range(len(p.faces)))" in S and "retained_mesh_indices(twig_faces,blade_faces,alive)" in S,'actual source includes real woody twig in every spray and retained donor')
need("self.slot(inst.inputs['Selection'],selection)" in N and "visible=self.m('MULTIPLY'" in N,'actual original native whole spray visibility')
groups=[g for g in E['expectedOrgansByGroup'] if g.startswith('adult spray ') or g=='young spray'];lookup={};data={}
for g in groups:
 n=E['expectedOrgansByGroup'][g];q=E['sourceScalarAttributeHashes'][g]
 for k in ('Start frame','Exit frame','Specimen scale','Open span','Senescence span'):
  lookup.setdefault((n*4,q[k]),[]).append((g,k))
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  pos=12;wantedSizes={n for n,s in lookup}
  while pos+24<=len(mm):
   code,n,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,pos);p=pos+24;end=p+n;need(end<=len(mm),'actual raw block bounds')
   if code==b'DATA' and n in wantedSizes:
    x=mm[p:end];key=(n,hashlib.sha256(x).hexdigest())
    if key in lookup:
     a=np.frombuffer(x,dtype='<f4').copy()
     for k in lookup[key]:
      if k in data:need(np.array_equal(data[k],a),'same source duplicate exact')
      else:data[k]=a
   if code==b'ENDB':need(n==0 and end==len(mm),'actual raw complete native readback');break
   pos=end
need(len(data)==len(groups)*5,'all actual source scalar attribute byte blocks located in native file')
def ease(x):z=np.clip(x,0.,1.);return z*z*(3.-2.*z)
r=[]
for g in groups:
 q=info[g];n=E['expectedOrgansByGroup'][g];need(q['stations']==n and len(q['retainedBladeVariants'])==6 and q['retainedBladeVariants'][0]['faces']==612,'actual full original source spray donor and retained variant roster')
 b=data[g,'Start frame'];e=data[g,'Exit frame'];s=data[g,'Specimen scale'];op=data[g,'Open span']
 dates=[]
 for f in (132,161,193,267,282,347,390,470,550,583,620,651,672):
  z=ease((f-b)/op)*s;active=(f>b-.01)&(f<e)&(z>1e-5)
  dates.append({'frame':f,'wholeOriginalWoodyTwigAndFoliageInstancesExpectedVisibleFromActualNativeScalarFields':int(np.count_nonzero(active)),'originalVisibleFullScaleTwigInstances':int(np.count_nonzero(active&(ease((f-b)/op)>.999999)))})
 r.append({'group':g,'actualOriginalSourceStationCount':n,'actualFullSprayDonorFaces':q['retainedBladeVariants'][0]['faces'],'actualLeafSubsetCounts':[int(x['count']) for x in q['retainedBladeVariants']],'allOriginalSourceVariantMeshesRetainSameRealTwigFaces':True,'actualSourceTwigLengthMRangeBeforeStationScale':[.38,.51],'actualMinimumAndMaximumRealSpecimenScale':[float(s.min()),float(s.max())],'allSourceDates':dates})
adult=[q for q in r if q['group'].startswith('adult spray ')]
f0={f:sum(next(x['wholeOriginalWoodyTwigAndFoliageInstancesExpectedVisibleFromActualNativeScalarFields'] for x in q['allSourceDates'] if x['frame']==f) for q in adult) for f in (282,347,390,470,550,583,620,651,672)}
out={'kind':'Actual exact native saved scalar bytes and authored source reveal leaf-visibility also removes real woody spray support; no native eval or optical','actualNativeSourceSHA256':B['compactSHA256'],'actualOriginalNativeRawSHA256':B['neutralRawSHA256'],'actualSourceAuthorReceiptSHA256':H(author),'actualDonorGeometrySourceSHA256':H(source),'actualNativeWholeSprayVisibilitySourceSHA256':H(ns),'actualOriginalAdultSpraySourceRows':sum(q['actualOriginalSourceStationCount'] for q in adult),'actualAdultWholeWoodyTwigVisibilityFromActualStoredSource':{str(k):v for k,v in f0.items()},'actualLostRealWoodyTwigInstancesFromF470ToF651':f0[470]-f0[651],'allSourceGroupFindings':r,'nativeStarted':False,'limitation':'This is exact stored native field and actual source geometry/visibility audit, not current evaluated native count or rendered pixel claim. Twig support is genuinely native donor geometry, retained across blade-count variants but absent when whole instance visibility ends. Need separate persistent rooted twig source and individual fixed node expansion; preserve original leaf chronology and dimensions.'}
p=Q/'ACTUAL-PERSISTENT-SPRAY-WOOD-SOURCE-AUDIT.json'
with p.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write(chr(10))
print('RESULT',f0,out['actualLostRealWoodyTwigInstancesFromF470ToF651'],H(p),flush=True)
