"""Source-only bank of qualified mature original lamina + actual original
petiole geometry, preserving explicit original source identity and seasonal fold
keys. Original veins/annual twig remain separately original source anatomy,
not silently removed or replaced; unresolved host, peer and wind contacts held.
"""
import argparse,ast,json,math,random
from math import pi,sin,cos
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_mature_original_lamina_paired_source_dec29_v2 import Vec,Soup,lin,PINS
D=Path(__file__).resolve().parent
P={
'rising-sun-redbud':('REDBUD-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','2746ffca33798db9c91173dd88e33dac1568c19b17b0bb2390cf309bf6de6acb','REDBUD-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json','9a58af3965d127c38711e1c1aa3f2896e598f26685d01a96bd6a42ce605fd1c3'),
'copper-beech':('COPPER-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','fa7f0d01478f327ac225ebdf41d089b30981ddbe34ab37af7faae09300fcaa46','COPPER-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json','d2a2ba3d4dce5e3bcacc2fac970c83eabd4cf0d544b0cb98500ab003f980071a')}
def load_bank(species):
 rev,sha,_=PINS[species];B=D.parent/species/rev/'src';p0,h0,p1,h1=P[species];p0=D/p0;p1=D/p1;need(H(p0)==h0 and H(p1)==h1 and H(B/'species_anatomy.py')==sha,'exact qualified actual mature donor sources')
 q=json.loads(p0.read_text());r=json.loads(p1.read_text());R={(x['group'],x['bladeIndex']):x for x in r['actualRows']};bee=species=='copper-beech';src=B/'species_anatomy.py'
 ns={'Soup':Soup,'Vector':Vec,'random':random,'math':math,'sin':sin,'cos':cos,'pi':pi,'lin':lin,'assign_leaf_fold':lambda *a:None};nodes=[x for x in ast.parse(src.read_text()).body if isinstance(x,ast.FunctionDef) and x.name in ('slightly','blade_into','leaf')];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),ns)
 rawclock=B/'leaf_fold_clock.py';clocknodes=ast.parse(rawclock.read_text());env={};exec(compile(clocknodes,str(rawclock),'exec'),env);fold=env['leaf_fold_keys']
 donor=[];original_tubes=[]
 for g in range(4):
  group=f'adult {"spray" if bee else "leaf"} {g}';s=ns['leaf'](None,'source',bee,g,None,'spray' if bee else 'single');V=np.asarray(s.v);A=np.asarray(s.alt);C=np.asarray(s.cols,float)
  for k,grid in enumerate(s.grids):
   ix=np.asarray(grid).ravel();z=next(x for x in q['actualRows'] if x['group']==group and x['bladeIndex']==k);w=R[group,k];N=len(ix)
   need(not z['held'] and not w['held'] and F(V[ix],'<f8')==z['originalUpperOpenSHA256'] and F(A[ix],'<f8')==z['originalUpperFoldSHA256'],'exact original local upper source geometry and qualified petiole')
   X=np.asarray(z['actualPairedOpenXYZ']);Y=np.asarray(z['actualPairedFoldXYZ']);need(np.array_equal(X[:N],V[ix]) and np.array_equal(Y[:N],A[ix]),'literal upper source equality')
   Px=np.asarray(w['actualOriginalPetioleOpenXYZ']);Py=np.asarray(w['actualOriginalPetioleFoldXYZ']);pet=w['actualOriginalPetioleSourcePaths'];pc=np.asarray([pet['colors'][min(i//pet['sides'],len(pet['colors'])-1)] for i in range(len(Px))]);need(pc.shape==(len(Px),3),'original per-ring source color')
   # Body tint is source unchanged above and below; material shader must
   # retain original species local pigment and optionally distinguish underside.
   rgb=np.r_[C[ix],C[ix],pc];rgb=np.c_[rgb,np.ones(len(rgb))]
   faces=z['actualPairedFaces']+[[i+len(X) for i in f] for f in w['actualOriginalPetioleFaces']]
   donors={'group':group,'blade':k,'open':np.r_[X,Px],'fold':np.r_[Y,Py],'faces':faces,'color':rgb,'laminaPointCount':len(X),'originalUpperPointCount':N,'laminaFaceCount':len(z['actualPairedFaces']),'originalPetiolePointCount':len(Px),'foldKeys':fold(bee,g,'spray' if bee else 'single'),'originalUpperOpenSHA':z['originalUpperOpenSHA256'],'originalUpperFoldSHA':z['originalUpperFoldSHA256']}
   donor.append(donors)
  original_tubes.append({'group':group,'originalUnchangedTubeSourcePaths':s.tubes,'originalPersistentTwigSourcePreserveActualNativeCorrectedTwig':bee,'originalExtendedVeinsRemainSeparate':not bee})
 return donor,original_tubes,{'actualPairedSourceSHA256':h0,'actualPetioleContactSHA256':h1,'originalAnatomySHA256':sha,'originalFoldClockSHA256':H(rawclock)}
def add_to_mature_payload(species,vals,actor,annual=None):
 d,t,pins=load_bank(species);names={z['group'] for z in d};groupnames=sorted(names);bank={}
 for k,z in enumerate(d):bank[z['group'],z['blade']]=k
 V=[];Y=[];C=[];faces=[];offset=[];dverts=[];dpolys=[];kinds=[];keys=[]
 for z in d:
  a=len(V);b=len(faces);V.extend(z['open']);Y.extend(z['fold']);C.extend(z['color']);faces.extend([[a+i for i in f] for f in z['faces']]);dverts.append([a,len(V)]);dpolys.append([b,len(faces)]);kinds.extend([0]*z['laminaFaceCount']+[1]*(len(z['faces'])-z['laminaFaceCount']));keys.append(z['foldKeys'])
 # Individual leaf bank retains actual original actor seats and scales.
 # Copper uses existing exact persistent annual spray cohort rather than
 # instantiating another full spray over the already-preserved twig.
 if species=='copper-beech':
  need(annual is not None and len(annual)==len(vals['annual_seat_xyz']),'original actual annual actor identities')
  pairs=[(i,bank[z['group'],j]) for i,z in enumerate(annual) if z['group'] in names for j in z['actualBladeIDs']]
  readonly=[i for i,z in enumerate(annual) if z['group'] not in names]
  expected=sum(len(z['actualBladeIDs']) for z in annual if z['group'] in names);need(len(pairs)==expected,'all visible original adult blades retained exactly')
  # Original annual twig payload and actor masks unchanged.
  identity='annual_original_index_in_payload';actor_maps=[{'annualSourceRow':i,'bankDonor':j} for i,j in pairs]
 else:
  pairs=[(i,bank[z['group'],0]) for i,z in enumerate(actor) if z['group'] in names];readonly=[i for i,z in enumerate(actor) if z['group'] not in names];expected=sum(z['group'] in names for z in actor);need(len(pairs)==expected,'all original visible adult Redbud leaf actors mapped exactly');identity='original_actor_index_in_payload';actor_maps=[{'originalActorRow':i,'bankDonor':j} for i,j in pairs]
 need(len({tuple(x) for x in pairs})==len(pairs),'no duplicated adult source actors or blades')
 vals.update(paired_lamina_open=np.asarray(V,dtype='<f8'),paired_lamina_fold=np.asarray(Y,dtype='<f8'),paired_lamina_color=np.asarray(C,dtype='<f4'),paired_lamina_polygon_offsets=np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i8'),paired_lamina_polygon_indices=np.concatenate([np.asarray(f,dtype='<i8') for f in faces]),paired_lamina_component=np.asarray(kinds,dtype='<i4'),paired_lamina_donor_group=np.asarray([z['group'] for z in d],dtype='<U64'),paired_lamina_donor_blade=np.asarray([z['blade'] for z in d],dtype='<i4'),paired_lamina_donor_vertex_ranges=np.asarray(dverts,dtype='<i8'),paired_lamina_donor_face_ranges=np.asarray(dpolys,dtype='<i8'),paired_lamina_original_fold_keys=np.asarray(keys,dtype='<f8'),paired_lamina_actual_owner_to_donor=np.asarray(pairs,dtype='<i8').reshape(-1,2))
 return {'actualPins':pins,'actualPairedDonorCount':len(d),'actualNativeFloat32ExactNotClaimed':True,'actualDonorLocalRestSourceShapeAndPetioleQualified':True,'actualOriginalActorIdentityField':identity,'actualOriginalAdultBladeOrLeafCount':len(pairs),'actualOtherOriginalActorsRemainOriginalSourceRows':readonly,'actualActorMaps':actor_maps,'actualOriginalTubeSourcesRetainedSeparately':t,'actualOriginalPersistentAnnualTwigAndMaskPreserved':species=='copper-beech','actualOriginalLeafClockKeysExact':True,'actualWholeHostPeerVeinWindAndNativeHeld':True}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists(),'fresh source report');d,t,ps=load_bank(a.species)
 out={'kind':'Exact original mature source donor bank, paired lamina and original petiole paths with original fold keys and source colors. Geometry reconstruction only, not native/whole crown contact.','species':a.species,'actualPins':ps,'actualRows':[{'group':z['group'],'blade':z['blade'],'openSHA256':F(z['open'],'<f8'),'foldSHA256':F(z['fold'],'<f8'),'colorSHA256':F(z['color'],'<f4'),'vertices':len(z['open']),'faces':len(z['faces']),'originalUpperOpenSHA256':z['originalUpperOpenSHA'],'originalUpperFoldSHA256':z['originalUpperFoldSHA'],'originalFoldKeys':z['foldKeys']} for z in d],'actualOriginalTubeSourcePathsRetained':t,'nativeStarted':False,'actualWholeHostPeerVeinWindAndNativeHeld':True}
 a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(d),sum(len(z['open']) for z in d),sum(len(z['faces']) for z in d))
if __name__=='__main__':main()
