#!/usr/bin/env python3
"""Bounded pure-source and actual prior pixel audit. No bpy, rendering, photos or writes."""
from pathlib import Path
import sys,ast,hashlib,json,colorsys
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c3-6-juvenile-node-coverage';O=D.parent/'revision-c3-5-1-open-lamina'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
m=P/'SOURCE-CHECKPOINT-C3-6.json'
need(H(m)=='aab26b88d31aaaa4aeacdceb6f5ade8d6b2e641793ec7e33e571093b82928368' and all(H(P/n)==v['sha256'] and (P/n).stat().st_size==v['bytes'] for n,v in J(m)['files'].items()),'exact parent source and prior evidence unchanged')
live=D/'EXECUTION-PINS.json';pins=J(live)
need(all(H(D/n)==h for n,h in pins.items()),'all exact new source closure')
for q in (D/'src').glob('*.py'):ast.parse(q.read_text(),filename=q.name)
oldnames={x.name for x in (P/'src').glob('*.py')};newnames={x.name for x in (D/'src').glob('*.py')}
changed={n for n in oldnames if H(P/'src'/n)!=H(D/'src'/n)}
need(newnames-oldnames=={'cultivar_leaf_pigment.py'} and changed=={'species_anatomy.py','build_species.py','probe_species.py','bounded_native_entry.py'},'only expected material and new source identity changes')
def defs(path):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a=defs(P/'src/species_anatomy.py');b=defs(D/'src/species_anatomy.py')
need(set(b)-set(a)=={'cultivar_mature_pigment'} and all(a[k]==b[k] for k in a if k!='leaf_shader'),'all old organ anatomy and every old donor mesh-producing function AST exact')
s=(D/'src/species_anatomy.py').read_text();n0=s.index('def cultivar_mature_pigment(');n1=s.index('def leaf_shader(',n0);s=s[:n0]+s[n1:]
s=s.replace('from cultivar_leaf_pigment import keys as cultivar_keys, gate as cultivar_gate, fleck as cultivar_fleck, DARKEST'+chr(10),'').replace(" pigment=phase.outputs[0] if bee or nursery else cultivar_mature_pigment(t,phase.outputs[0],g)"+chr(10)+" link(t,pigment,mix.inputs[1]);link(t,attr.outputs['Color'],mix.inputs[2])"," link(t,phase.outputs[0],mix.inputs[1]);link(t,attr.outputs['Color'],mix.inputs[2])")
need(s==(P/'src/species_anatomy.py').read_text(),'old entire shader, original seasonal curves, old vertex tint and every other line restored exactly when new layer removed')
s=(D/'src/build_species.py').read_text().replace('revision-c3-7-cultivar-lamina-pigment','revision-c3-6-juvenile-node-coverage')
s=chr(10).join(x for x in s.split(chr(10)) if not x.startswith("scene['cultivar mature leaf pigment']="))
need(s==(P/'src/build_species.py').read_text(),'exact unchanged physical author, camera, garden, season and growth aside additive label')
need((D/'src/probe_species.py').read_text().replace('revision-c3-7-cultivar-lamina-pigment','revision-c3-6-juvenile-node-coverage')==(P/'src/probe_species.py').read_text(),'same native optical probe except edition')
a=defs(P/'src/bounded_native_entry.py');b=defs(D/'src/bounded_native_entry.py')
need(a['run']==b['run'] and a['environment']==b['environment'] and H(P/'src/offline_blender_child.py')==H(D/'src/offline_blender_child.py'),'original resource isolation untouched')
sys.path.insert(0,str(D/'src'));from cultivar_leaf_pigment import keys,gate,fleck,DARKEST
for g in range(4):
 for seq in (keys(g),gate(g),fleck(g)):
  t=[f for f,v in seq];need(t==sorted(set(t)) and t[0]==1 and t[-1]==672,'ordered continuous key source')
 need(gate(g)[0][1]==gate(g)[1][1]==gate(g)[-1][1]==gate(g)[-2][1]==0. and fleck(g)[0][1]==fleck(g)[-1][1]==0.,'outside specified pigment gate exactly old output')
 need(all(0<=v<=1 for _,v in gate(g)+fleck(g)),'bounded smooth blending only')
# Source swatch interpolation here is a descriptive approximation, not
# a native evaluation of automatic Bezier curves, texture or light.
def srgb(c):return np.array([int(c[i:i+2],16)/255 for i in (0,2,4)])
def lin(c):
 c=np.asarray(c);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def display(c):
 return np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055)
def samp(seq,f,is_rgb=False):
 dates=[t for t,x in seq];v=np.array([lin(srgb(x)) if is_rgb else x for t,x in seq]);return np.array([np.interp(f,dates,v[:,k]) for k in range(3)]) if is_rgb else float(np.interp(f,dates,v))
def old_keys(g):
 off=g*7
 return [(1,'9c8037'),(393+off,'d48547'),(434+off,('b8a14e','d2aa49','db9b4a','e79650')[g]),(475+off,('77924c','a4a347','b5aa43','d89748')[g]),(525+off,('5f8240','789341','8b9a43','afaa4e')[g]),(566+off,'b49b4a'),(604+off,'bf8949'),(672,'856336')]
def hx(c):return ''.join('%02x'%round(float(k)*255) for k in np.clip(display(c),0.,1.))
def hue(c):return round(colorsys.rgb_to_hsv(*display(c))[0]*360,2)
def comparison(f,g):
 old=samp(old_keys(g),f,True);new=samp(keys(g),f,True);w=samp(gate(g),f);q=samp(fleck(g),f)
 # A mid fleck factor (0.5) only documents the material source swatch.
 mixed=(1-w)*old+w*((1-q*.5)*new+q*.5*lin(srgb(DARKEST[g])))
 return {'oldIllustrativeLinearSourceSwatch':hx(old),'newIllustrativeLinearMidFleckSwatch':hx(mixed),'oldHueDegrees':hue(old),'newHueDegrees':hue(mixed),'gate':w,'fleckMaximum':q}
v={str(f):[comparison(f,g) for g in range(4)] for f in (3,132,282,347,410,430,450,470,500,525,550,582,605,651)}
need(all(x['oldIllustrativeLinearSourceSwatch']==x['newIllustrativeLinearMidFleckSwatch'] for f in ('3','132','282','347','605','651') for x in v[f]),'old earlier nursery/flower, later autumn and winter material values preserved')
need(all(x['newHueDegrees']>x['oldHueDegrees'] for x in v['470']) and all(x['gate']==1. for x in v['470']),'adult f470 every physical cohort color shifts toward actual yellow-green/lime')
p=O/'proof-native-seasonal/Rising-Sun-Redbud-Cambial-Rootplate-C3-5-1-Open-Lamina.compact.f0470.whole.png'
need(H(p)=='253b90a84d3b8c73c889c0bf83bc7823ae680afe44853a719c28323453bedc22','exact actual older whole native output')
rc=O/'proof-native-seasonal/Rising-Sun-Redbud-Cambial-Rootplate-C3-5-1-Open-Lamina.compact.f0470.whole.json'
need(H(rc)=='480fe6432a5def4caf4b33ce5bf6ce156df5553c398fd143720f300a51977085','exact actual older whole native receipt')
rgb=np.asarray(Image.open(p).convert('RGB'))/255.;need(tuple(rgb.shape)==(640,360,3),'actual exact native frame')
c=rgb[196:420,30:335].reshape(-1,3);h,s,z=np.array([colorsys.rgb_to_hsv(*point) for point in c]).T
mask=(h>=.055)&(h<.43)&(s>.27)&(z>.12)
q=int(mask.sum());need(q==31800,'exact current observed chromatic-region audit')
bins={k:float((mask&cond).sum()/q) for k,cond in {'warm':h<.17,'yellowToLime':(h>=.17)&(h<.24),'green':h>=.24}.items()}
census=P/'proof/PREVIOUS-CURRENT-SOURCE-DENSITY-CENSUS.json';need(H(census)=='b7ab37ffeeede355678cfd82d7558bf21055dbe053f798d4c157b7b79c75c6c9','exact prior density evidence')
v0=next(x for x in J(census)['dates'] if x['frame']==470);groups={k:x for k,x in v0['originalSourceGroupDetail'].items() if k.startswith('adult leaf ')}
need(sum(x['attachedRealModeledBlades'] for x in groups.values())==8356,'same mature source rows and physical coverage')
result={'kind':'actual previous native pixel evidence with source-only focused cultivar material correction; no new native or pixel claims','actualPriorNativeImageSHA256':H(p),'actualPriorNativeReceiptSHA256':H(rc),'parentSourceSHA256':H(m),'parentJuvenileProofSHA256':'adb33cdf4c53370c3a759bbd423c76a7b5358400e328157d779c90240c878b48','actualPriorNativeRGBRegionXYXY':[30,196,335,420],'actualSelectedChromaticPixelCount':q,'actualObservedChromaticFractions':bins,'pixelSelectionLimits':'A chromatic canopy-region subset (HSV hue .055–.43, S>.27,V>.12); excludes most sky but does not distinguish bark, surrounding vegetation or each leaf. Not semantic leaf segmentation or final predicted pixels.','actualUnchangedSourceMatureGroups':groups,'sameAdult8356NativeSourceRowsAndAnatomy':True,'allOriginalOldMaterialFunctionsAndAuthorElseExact':True,'priorGeometryAndSeasons':{'sourceJuvenileAddedLeaves':439,'preservedEverythingExceptAdultPigmentLayerAndEditionIdentity':True,'parentIndependentSourceProofSHA256':'adb33cdf4c53370c3a759bbd423c76a7b5358400e328157d779c90240c878b48'},'pigmentSourceSwatchesByGroupAndDate':v,'newMaterialInterpolation':'Auto-clamped Bezier authored; numeric audit uses linear source knot interpolation only, not measured native output. Four unchanged physical cohorts, source gradient in age order and gated subtly darker green speckle. No new adult leaf, camera or illumination change.','unchangedGuardAndResourceIsolation':True,'references':[{'url':'https://patents.google.com/patent/USPP21451P3/en','trait':'Breeder original description: golden-orange new growth, yellow to yellow-green, light green with lighter/darker speckles on old lamina; RHS 23B/6C/151D/139B and green 141B on yellow-green153A. Source hex are artist estimates, not measured RHS.'},{'url':'https://plantfinder.mobot.org/PlantFinderDetails.aspx?isprofile=0&letter=C&taxonid=257370','trait':'Botanical garden records the same distinctive JN2 golden-orange to speckled lime-green foliage.'}],'nativeStarted':False,'nativeOutputProduced':False}
print(json.dumps(result,indent=2,sort_keys=True))
