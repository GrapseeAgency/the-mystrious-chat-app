"""Actual f166 physically qualified new actors, individual pigment lifecycle
source without moving geometry or changing any birth/drop/end/retention.
Existing fixed native at f166 unchanged: opening stays original and dry,
maturity zero. For Redbud JN2, old juvenile lamina progressively gold
then light green and subtle adaxial islands; source artist swatches not
measured cultivar values. Copper keeps true copper original phase and
dries before its own original release, no invented marcescent new actor.
Detached material remains same; actual later host/wind/grade contact held.
Native adapters only, no execution."""
import argparse,ast,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_juvenile_actor_local_open_senesce_clock_dec28_v1 import timing,smooth
D=Path(__file__).resolve().parent
P={'rising-sun-redbud':('632d90e8ad0c72afe4531247740f960f396a72601ce7a078185d24649a58ea32','f1271cca98ae29593ce17c9bc52bcf210d8165e1068daed32b27e8301cc51d6b','77f6f905dc2ef5b1fcf7d3d7e217a0d114097939082f84bedb456c69398166ff','a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334','revision-c3-9-true-root-collar-continuity'), 'copper-beech':('6936eee514916f44ba7072ef4b2df0bc9db37b3acf48cb3bb8bcef2eff2360d3','734c0b726a5b0dd935074cd1ac84f99b94a3a2499fc216b7481d796f12202e66','1ca85196cda45157406ba7ac515fad3099e28232abaf0a3a41bface84321d9b0','94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f','revision-c2-9-persistent-spray-wood-node-leaves')}
CONTROL={'JN2Gold':'dec151','JN2MaturingLime':'9cc36b','JN2SmallDarkGreenIsland':'7eb250','JN2Dry':'a1a35c','CopperDry':'986e4c'}
def local(row,op,ex,t):
 b,m,c,d=timing(row,op,ex);need(b<m<c<d,'actual source opening and drying windows genuinely distinct')
 w=1-smooth((t-b)/(m-b));dry=smooth((t-c)/(d-c));green=smooth((t-m)/(c-m))
 # Original release/expiry, never invent future attached retention.
 return (w,dry,green,t>=b and t<d,t>=d and t<row['end'])
def jn2_juvenile_copy(existing,bp,blade):
 """Only the actual source material copy for individual NEW Redbud
 actors. Existing opening phase, tissue material and donor preserved.
 Caller uses actual blade face indices and verified +Z orientation."""
 m=existing.copy();t=m.node_tree;need(t is not existing.node_tree,'literal distinct new actor material')
 op=[n for n in t.nodes if n.label=='Original early nursery tissue → old phase, local opening'];info=[n for n in t.nodes if n.label=='Actual individual source leaf age weights R/G'];need(len(op)==len(info)==1,'literal actual existing source age bridge');op=op[0];info=info[0];sep=info.outputs['Color'].links[0].to_node;old=list(op.outputs[0].links);need(len(old)==1,'actual original live age color into existing body tint');dest=old[0].to_socket;t.links.remove(old[0]);u=sep.outputs['Blue'];dry=sep.outputs['Green']
 def math(op,label,x,y):
  n=bp.node(t,'ShaderNodeMath',-900,-650);n.label=label;n.operation=op
  for i,v in enumerate((x,y)):
   if isinstance(v,(float,int)):n.inputs[i].default_value=v
   else:bp.link(t,v,n.inputs[i])
  return n.outputs[0]
 def mix(f,x,y,label):
  n=bp.node(t,'ShaderNodeMixRGB',-640,-650);n.blend_type='MIX';n.label=label
  for i,v in enumerate((f,x,y)):
   if isinstance(v,(float,int,tuple)):n.inputs[i].default_value=v
   else:bp.link(t,v,n.inputs[i])
  return n.outputs[0]
 u2=math('MULTIPLY','Individual leaf maturity phase',u,2.);gold=math('MINIMUM','Young gold gradual weight',u2,1.);lime=math('MAXIMUM','Older natural yellow-green transition',math('SUBTRACT','Second age phase',u2,1.),0.)
 src=mix(gold,op.outputs[0],bp.lin(CONTROL['JN2Gold']),'Young JN2 golden lamina, own leaf age')
 src=mix(lime,src,bp.lin(CONTROL['JN2MaturingLime']),'Older JN2 light green, own leaf age')
 if blade:
  geo=bp.node(t,'ShaderNodeNewGeometry',-1050,-900);uv=bp.node(t,'ShaderNodeTexCoord',-1120,-740);vor=bp.node(t,'ShaderNodeTexVoronoi',-950,-860);vor.voronoi_dimensions='2D';vor.feature='F1';vor.distance='EUCLIDEAN';vor.inputs['Scale'].default_value=34.;bp.link(t,uv.outputs['Generated'],vor.inputs['Vector'])
  rr=bp.node(t,'ShaderNodeMapRange',-750,-920);rr.clamp=True;rr.interpolation_type='SMOOTHSTEP';rr.inputs['From Min'].default_value=.1;rr.inputs['From Max'].default_value=.24;rr.inputs['To Min'].default_value=.55;rr.inputs['To Max'].default_value=0.;bp.link(t,vor.outputs['Distance'],rr.inputs['Value'])
  front=math('SUBTRACT','Actual adaxial lamina only',1.,geo.outputs['Backfacing']);mask=math('MULTIPLY','Actual upper green islands',front,rr.outputs['Result']);mask=math('MULTIPLY','Mature light green leaf tissue only',mask,lime);mask=math('MULTIPLY','Live leaf only',mask,math('SUBTRACT','Keep dried original leaf hue',1.,dry));src=mix(mask,src,bp.lin(CONTROL['JN2SmallDarkGreenIsland']),'Tiny uneven darker islands of mature upper leaf')
 src=mix(dry,src,bp.lin(CONTROL['JN2Dry']),'Individual original pre-drop dry nursery tissue');bp.link(t,src,dest);m['actual local juvenile leaf pigment']='New physically qualified actor only: original opening phase, local age gold/lime, upper only mature islands, dry before original release.'
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for k in ('crown','history','lamina','out'):p.add_argument(k,type=Path)
 a=p.parse_args();sp=a.species;rh,hh,lh,sh,rev=P[sp];need(not a.out.exists() and tuple(H(x) for x in (a.crown,a.history,a.lamina))==(rh,hh,lh),'exact actual physically qualified new actors, original historical clocks and lamina proof')
 source=D.parent/sp/rev/'src/species_anatomy.py';need(H(source)==sh and H(D/'copper_juvenile_actor_local_open_senesce_clock_dec28_v1.py')=='ea636d1a8a7a42600d09d8981ac5a3528694863b718012e20f9e597cb209fe76','literal original source pigment and per-actor timing')
 q=json.loads(a.crown.read_text());h=json.loads(a.history.read_text());z=json.loads(a.lamina.read_text());need(all(x['actualFullLinearFoldNoOrientationReversal'] for x in z['actualFullFoldOrientation']),'actual original blade adaxial normals in all local fold states')
 new={r['newAppendGroupIndex']:r for r in h['actualNewRows']};buds={}
 for r in h['actualOriginalWinterBudClockRows']:buds.setdefault(r['actualOriginalOwner'],[]).append(r)
 rows=[]
 for x in q['actualAppendRows']:
  i=x['index'];r=x['actualOriginalNewFixedSourceRow'];cl=x['actualOriginalGrowthClockFields'];need(new[i]['actualNewFixedSourceRow']==r,'literal original later reached node source row')
  op=cl['sourceOpeningSpan'];ex=cl['sourceExitSpan'];b,m,c,d=timing(r,op,ex);dates=sorted(set([b,m,c,d,r['end'],166.,*np.arange(b,r['end']+.01,.5).tolist()]))
  vals=[]
  for f in dates:
   w,dry,g,attached,detached=local(r,op,ex,f);vals.append({'sourceFrame':f,'originalOpeningWeight':w,'newLocalDryWeight':dry,'newLocalMaturePigmentWeight':g if sp=='rising-sun-redbud' else 0.,'originalAttached':attached,'originalDetachedClock':detached})
  f166=next(v for v in vals if v['sourceFrame']==166.);need(abs(f166['originalOpeningWeight']-x['actualRelativeFold'])<1e-14 and f166['newLocalDryWeight']==f166['newLocalMaturePigmentWeight']==0.,'literal f166 existing native early phase unchanged')
  at=next(v for v in vals if v['sourceFrame']==d);need(at['newLocalDryWeight']==1 and at['originalDetachedClock'] and not at['originalAttached'],'original leaf release dry material continuous')
  need(all(v['newLocalDryWeight']==1. for v in vals if v['sourceFrame']>=d),'same dry material on original detached leaf clock')
  bs=[r2 for r2 in buds.get(r['owner'],[]) if r2['actualOriginalBudBirthFullDropEnd'][0]>=d]
  rows.append({'actualActorGroup':'juvenile node leaf','actualOriginalGroupIndex':i,'actualOwner':r['owner'],'actualOriginalSourceBirthFullPreDropDropEnd':[b,m,c,d,r['end']],'actualOriginalHostSeat':r['seat'],'actualOriginalNewNodePhysicalArcM':r['sourcePhysicalNodeArcM'],'actualOriginalSceneScaleClocksPreserved':True,'actualSourceWorldOnlyQualifiedF166':True,'actualSourceLocalMaterialTimeline':vals,'actualSameShootLaterDistinctOriginalBudRows':bs,'actualSameLeafBudIdentityNotClaimed':True})
 out={'kind':'Actual original new rooted f166 individual leaf pigment stage source, distinct Redbud JN2 local gold→lime and adaxial matured islands, Copper original hue and local pre-drop dry. Existing f166 fixed actual original material phase exact. Same-shoot later source bud handoff only where actual original identities exist. No retimed drop, invented persistence, changed geometry, or later actual world/native claim.','species':sp,'actualInputPins':P[sp][:4],'actualArtistPigmentControl':CONTROL,'actualRows':rows,'actualOriginalNewActorCount':len(rows),'actualLaterSameShootBudActorCount':sum(bool(z['actualSameShootLaterDistinctOriginalBudRows']) for z in rows),'actualNativeMaterialAdapterSourceOnly':True,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),out['actualLaterSameShootBudActorCount'])
if __name__=='__main__':main()
