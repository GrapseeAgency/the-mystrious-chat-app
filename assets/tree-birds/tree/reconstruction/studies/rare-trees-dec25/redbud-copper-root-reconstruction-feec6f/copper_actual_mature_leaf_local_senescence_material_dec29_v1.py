"""Actual original Copper mature pigment cohorts and individual source releases.
New continuous local drying response retains original pigment program, material
vertex tints, geometry, leaf release/retention masks, and twig clocks. Artist
parameters from earlier reviewed candidate, not measured native optics."""
import argparse,ast,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_mature_original_leaf_abscission_handoff_dec29_v1 import ease
from fagus_existing_marcescent_dry_leaf_material_dec28_v1 import KEYS,FIELDS
D=Path(__file__).resolve().parent
def local_state(frame,event):
 # Separate leaf-local dry response begins before its own actual original
 # release; original retained marcescent blades fully dry by f626 even
 # when their preserved physical leaf clocks retain them until f721.
 lo=max(520.,min(event-22.,574.));hi=min(event,626.);need(hi>lo,'source actual drying window')
 t=ease((frame-lo)/(hi-lo));a=np.asarray(KEYS[0][1:]);b=np.asarray((.82,.012,.004,.045))
 return t,(1-t)*a+t*b,lo,hi
def main():
 p=argparse.ArgumentParser();p.add_argument('release',type=Path);p.add_argument('trajectory',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.release)=='dfdb2059fb7badc99812471c8fbc3262c86a050f753b8a16b2df2b5b3c59827b' and H(a.trajectory)=='b8d5c3cd9a094a0dbf12c858340951895e487b9bcdf60240f92dc61eb0c3f25b','actual original and candidate release/grade source identities')
 q=json.loads(a.release.read_text());r=json.loads(a.trajectory.read_text());R={(x['group'],x['index'],x['blade']):x for x in r['actualRows']}
 src=D.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/species_anatomy.py';need(H(src)=='94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f','actual exact original pigment code')
 fn=next(x for x in ast.parse(src.read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='leaf_shader');nodes=fn.body[:1];need(isinstance(nodes[0],ast.If),'actual original adult pigment branch');pigment=[]
 for g in range(4):
  ns={'bee':True,'g':g};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),ns);pigment.append(ns['stops'])
 rows=[]
 for z in q['actualRows']:
  for e in z['actualReleaseEvents']:
   key=z['group'],z['index'],e['actualBladeID'];f=e['actualReleaseFrame'];need(R[key]['actualReleaseFrame']==f,'same original actual release identity for material ownership');t,v,lo,hi=local_state(f,f);need(t==1 and np.isfinite(v).all(),'leaf dries continuously before original release')
   dates=sorted(set([506,520,540,574,583,615,626,651,672,697,721,lo,hi,f]))
   values=[]
   for t in dates:
    d,r0,_,_=local_state(t,f);values.append({'frame':t,'attachedOriginalMask':t<f,'dryWeight':d,'sourceDrySocketCandidate':dict(zip(FIELDS,r0.tolist()))})
   # Frozen source material transfer at the real event keeps dry response
   # identical on the detached blade; original pigment program remains
   # independent and unchanged. No alpha or source scale manipulation.
   need(all(x['dryWeight']==1 for x in values if x['frame']>=max(626.,f)),'all local retained/retired mature leaves dry by existing autumn/winter bound')
   rows.append({'group':z['group'],'index':z['index'],'blade':e['actualBladeID'],'actualOriginalReleaseFrame':f,'actualOriginalGroupPigmentKeys':pigment[int(z['group'][-1])],'actualNewDryStartAndFinish':[lo,hi],'actualSourceDryResponseKeys':values,'actualAtReleaseDrySocketCandidate':dict(zip(FIELDS,v.tolist())),'actualDetachedMaterialAtInitialReleaseSame':True,'actualOriginalPigmentUnchanged':True,'actualNoAlphaOrSizeChange':True})
 out={'kind':'Actual existing Copper 520 individual original release identities, original cohort pigment keys retained and gradual local drying material candidates. No native material optical or peer/host proof.','actualOriginalPigmentSourceSHA256':H(src),'actualOriginalGlobalArtistDryResponse':KEYS,'actualSourceRows':rows,'actualOldOriginalReleaseIdentityAndMasksUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows))
if __name__=='__main__':main()
