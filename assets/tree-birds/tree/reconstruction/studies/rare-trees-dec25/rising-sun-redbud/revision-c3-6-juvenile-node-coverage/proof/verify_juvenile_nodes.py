#!/usr/bin/env python3
"""Exact previous source & new physical juvenile nodes; no bpy."""
from pathlib import Path
import hashlib,json,sys,ast,copy,importlib.util
from collections import defaultdict,Counter
import numpy as np
D=Path(__file__).resolve().parents[1];R=D.parents[1];bee=D.parent.name=='copper-beech';slug=D.parent.name
P=D.parent/('revision-c2-5-1-open-lamina' if bee else 'revision-c3-5-1-open-lamina')
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(b,m):
 if not b:raise ValueError(m)
m=P/('SOURCE-CHECKPOINT-C2-5-1.json' if bee else 'SOURCE-CHECKPOINT-C3-5-1.json');need(H(m)==('3f3b7df32ae857cea3858225edc912156bc37f37695f27ff1ca22f77d9cdaf2e' if bee else 'c4d6a5b350c6faf78d5d8fe1e9ff1771d56a88d9d0ce092cb90b34e1733337d6'),'exact parent author source')
need(all(H(P/n)==v['sha256'] and (P/n).stat().st_size==v['bytes'] for n,v in J(m)['files'].items()),'all previous source file identities unchanged')
for q in (P/'src').glob('*.py'):
 if q.name not in ('bounded_native_entry.py','build_species.py','probe_species.py','cambial_wood.py','species_anatomy.py'):need(H(q)==H(D/'src'/q.name),'unrelated old source altered '+q.name)
pins=J(D/'EXECUTION-PINS.json');need(all(H(D/n)==x for n,x in pins.items()),'exact execution source pins')
for p in (D/'src').glob('*.py'):ast.parse(p.read_text(),filename=p.name)
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from juvenile_node_coverage import GAP_GROUP,add_juvenile_coverage
s=importlib.util.spec_from_file_location('previous_exact_source',P/'src/cambial_wood.py');O=importlib.util.module_from_spec(s);s.loader.exec_module(O)
sp,a=C.grow_tree(slug);old=O.org(slug,sp,a);new=copy.deepcopy(old)
rows=add_juvenile_coverage(slug,a,new,C.reach,C.tangents,C.sample,C.birth_switch,C.rad,C.organ_point,C.ground_grade)
need(new[GAP_GROUP] is rows and all(new[k]==v for k,v in old.items()),'every earlier actual old row exact')
need(sum(map(len,old.values()))==(54505 if bee else 23290),'same earlier old+leader+fruit stations')
need(set(new)==set(old)|{GAP_GROUP},'only one distinct fixed single-leaf group appended')
# Every true added leaf is on a real existing axis whose physical extent
# reached that exact fixed seat before its birth. All else remains exact.
prior=defaultdict(list)
for name,rr in old.items():
 if 'leaf' in name or 'spray' in name or name=='young heart':
  for q in rr:prior[q['owner']].append(q)
by=defaultdict(list)
for q in rows:by[q['owner']].append(q)
max_radius=0.;min_reach=1.;min_spacing=99.;max_perp=0.;owners=Counter()
for k,rr in by.items():
 x=a[k];need(not x['root'],'real youth leaf on aerial growth only')
 u=np.linspace(0.,1.,257);p=C.sample(x['path'],u);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 along=lambda v:float(np.interp(v,u,arc))
 for q in rr:
  t=q['seat'];b=q['birth'];drop=q['drop'];r=C.rad(a,k,t,b);v=C.reach(x,b)
  need(abs(r-q['sourceNewNodeBarkRadiusAtBirthM'])<1e-10 and r<= (.032 if bee else .017),'actual newly available thin twig radius bound')
  need(v+1e-10>=t and C.birth_switch(x)<=b and C.reach(x,q['sourceActualSeatFirstFrame'])>=t,'actual chronological reachable seat')
  n=np.asarray(q['normal']);h=np.asarray(q['axis']);tan=C.tangents(x['path'],t);p0=abs(float(np.dot(n,tan)))
  need(p0<1e-10 and abs(np.linalg.norm(n)-1)<1e-10 and abs(np.linalg.norm(h)-1)<1e-10,'true radial petiole base and unit blade normal')
  need(.40<=q['scale']<=.80 and b+25<=drop and drop+q['fall']<q['end']<=247.,'normal nursery scale and true individual leaf lifetime')
  p0arc=along(t);need(abs(p0arc-q['sourcePhysicalNodeArcM'])<1e-10,'actual measured physical internode')
  for y in prior[k]:
   if y['birth']<drop and min(y['drop'],y['end'])>b:need(abs(along(y['seat'])-p0arc)>=q['sourcePhysicalMinimumSpacingM']-1e-12,'overlap old actual leaf at same node')
  for y in rr:
   if y is not q and y['birth']<drop and y['drop']>b:
    dis=abs(along(y['seat'])-p0arc);need(dis>=min(q['sourcePhysicalMinimumSpacingM'],y['sourcePhysicalMinimumSpacingM'])-1e-12,'overlap two new direct blade nodes');min_spacing=min(min_spacing,dis)
  max_radius=max(max_radius,r);min_reach=min(min_reach,v-t);max_perp=max(max_perp,p0);owners[x['level']]+=1
# Old exact actual density census and original literal donor surface size.
audit=D/'proof/PREVIOUS-CURRENT-SOURCE-DENSITY-CENSUS.json'
need(H(audit)==('9ded3e35fcb40d82fc4a3f9af23dd4f380ab922106b51d98323eee7060277196' if bee else 'b7ab37ffeeede355678cfd82d7558bf21055dbe053f798d4c157b7b79c75c6c9'),'exact previously observed current source density audit')
prev=J(audit)
nr=next(v['nominalUnscaledOpenBasisAreaM2'] for v in prev['sourceLeafDonors'] if v['cohort']==1 and v['kind']=='nursery')
z=np.asarray([(q['birth'],q['end'],q['drop'],q['scale'],*C.phenology_spans(GAP_GROUP,q)) for q in rows]);b,e,d,s,u,w=z.T
if bee:
 import spray_shedding as S
 oldspray=old['young spray'];zz=np.asarray([(q['birth'],q['end'],q['scale'],*O.phenology_spans('young spray',q)) for q in oldspray]);bb,ee,ss,uu,ww=zz.T
 areas=np.array(next(v['perBladeNominalOpenBasisAreaM2'] for v in prev['sourceLeafDonors'] if v['cohort']==1 and v['kind']=='nursery spray'))
 retained_area=np.array([sum(areas[i] for i in q) for q in S.live_blades(1)])
 need(len(areas)==10 and len(oldspray)>0 and all(q['drop']>=C.MAX_FRAME for q in oldspray),'actual ten-blade prior intact juvenile spray group')
by_frame=[]
for row in prev['dates']:
 f=row['frame'];on=C.smooth((f-b)/u);dm=C.smooth((e-f)/w);sz=s*on*dm;alive=(f>b-.01)&(f<e)&(sz>1e-5);attached=alive&(f<d);released=alive&~attached
 plus=int(attached.sum());a0=float(np.sum(sz[attached]**2)*nr);base=int(row['actualAttachedRealBladeCount']);a1=float(row['nominalOpenBasisAttachedSurfaceAreaM2']);young=None
 if bee:
  on0=C.smooth((f-bb)/uu);dm0=C.smooth((ee-f)/ww);oldvis=(f>bb-.01)&(f<ee)&(ss*on0*dm0>1e-5);newvis=(f>bb-.01)&(f<ee)&(ss*on0>1e-5);area=dm0*dm0;index=np.select((area>.9,area>.7,area>.5,area>.3,area>.15),(0,1,2,3,4),default=5)
  cnt=np.asarray(S.COUNTS)[index];oldcount=int(oldvis.sum()*10);newcount=int(cnt[newvis].sum())
  olda=float(np.sum((ss*on0*dm0)[oldvis]**2)*areas.sum());newa=float(np.sum(retained_area[index[newvis]]*(ss*on0)[newvis]**2))
  olddetail=row['originalSourceGroupDetail'].get('young spray',{});need(oldcount==olddetail.get('attachedRealModeledBlades',0) and abs(olda-olddetail.get('openBasisNominalAttachedAreaM2',0.))<1e-8,'exact prior juvenile spray count/area recomputed')
  base+=newcount-oldcount;a1+=newa-olda
  partial=newvis&(cnt<10);young={'oldVisibleTrueBlades':oldcount,'newRealSurvivingBlades':newcount,'oldNominalAreaM2':olda,'newNominalAreaM2':newa,'newSubsetPointCount':int(partial.sum()),'oldPartialMedianDemiseScale':float(np.median(dm0[partial])) if partial.any() else None,'newSurvivingDimScaleOnsetsIdentical':True,'actualSelectedStageCounts':dict((str(k),int(v)) for k,v in Counter(cnt[newvis]).items())}
 if f>=248:need(plus==0 and not released.any(),'supplemental source entirely absent before old root/winter/mature dates')
 if f>=282:need(base==row['actualAttachedRealBladeCount'] and abs(a1-row['nominalOpenBasisAttachedSurfaceAreaM2'])<1e-9,'exact prior mature/seasonal leaf occupancy and source area')
 by_frame.append({'frame':f,'priorActualAttachedBladeCount':row['actualAttachedRealBladeCount'],'newSupplementalIndividualAttachedLeaves':plus,'newSupplementalIndividualReleasedLeaves':int(released.sum()),'newSupplementalNominalAreaM2':a0,'resultingTrueAttachedBladeCount':base+plus,'resultingNominalOpenBasisAttachedAreaM2':a1+a0,'priorNominalOpenBasisAttachedAreaM2':row['nominalOpenBasisAttachedSurfaceAreaM2'],'newJuvenileSpraySelectiveLoss':young})
# Source attachment deck on exact current woody key dates, frozen
# individual release and landing targets, original deck creation untouched.
dates=C.wood_frames(a);cor={GAP_GROUP:rows};state_cache={};states={f:C.roots_at(a,f,state_cache) for f in dates};del state_cache
if bee:
 from fast_exact_author import prepare_attachment_data
 from leader_sync import frozen_new_leader_release,stored_point_at
 deck,land=prepare_attachment_data(a,cor,dates,states,lambda x,y:C.ground_grade(slug,x,y));deck=deck[GAP_GROUP]
 anchor,land=frozen_new_leader_release(deck,dates,rows,lambda x,y:C.ground_grade(slug,x,y))
 e0=max(float(np.linalg.norm(stored_point_at(deck,dates,float(np.float32(q['drop'])))[i].astype(np.float32)-anchor[i])) for i,q in enumerate(rows));need(e0==0.,'all new individual Copper release explicitly frozen at actual native quantized source deck')
else:
 from fast_exact_author import prepare_point_decks
 deck=prepare_point_decks(a,cor,dates,states)[GAP_GROUP];raw_anchor=np.asarray([C.settled_release_anchor([p[i] for p in deck],dates,q['drop']) for i,q in enumerate(rows)],dtype=float);anchor=raw_anchor.astype(np.float32)
 # Independent linear arithmetic on exact stored float32 source point
 # deck. The actual old native builder computes the same frozen anchor.
 independent=[]
 for i,q in enumerate(rows):
  f=q['drop'];j=max(0,min(len(dates)-1,int(np.searchsorted(dates,f,side='right')-1)))
  lo=np.asarray(deck[j][i],dtype=np.float32).astype(float)
  if j==len(dates)-1:independent.append(lo)
  else:
   t=(f-dates[j])/(dates[j+1]-dates[j]);hi=np.asarray(deck[j+1][i],dtype=np.float32).astype(float);independent.append(lo+t*(hi-lo))
 e0=float(np.max(np.linalg.norm(raw_anchor-np.asarray(independent),axis=1)))
 need(e0<1e-10,'independent actual stored source point interpolation')
 # Actual grade target does not depend on yaw; actual native resting
 # orientation will be read independently when the native candidate runs.
 land=np.asarray([C.settled_leaf_ground(slug,raw_anchor[i],q,0.)[0] for i,q in enumerate(rows)],dtype=float)
# Actual finite blade ground targets computed from new source frozen anchor.
grade_lift=[]
for i,q in enumerate(rows):
 x,y,z=anchor[i];dx,dy,dz=q['drift']
 if bee:
  actual=land[i];g0=C.ground_grade(slug,float(x)+float(actual[0]),float(y)+float(actual[1]));lift=float(actual[2])-g0
 else:
  actual=land[i];g0=C.ground_grade(slug,float(raw_anchor[i][0])+float(actual[0]),float(raw_anchor[i][1])+float(actual[1]));lift=float(actual[2])-g0
 need(.002<lift<.009,'genuine thin near-ground single leaf target offset')
 grade_lift.append(lift)
stats={'newIndividualRows':len(rows),'uniqueActualLeafHosts':len(by),'actualHostsByLevel':dict(owners),'sourceMaxBirthRadiusM':max_radius,'sourceMinimumPhysicalReachMargin':min_reach,'sourceMinimumSameHostSpacingBetweenNewNodesM':min_spacing,'sourceNormalPerpendicularMaxError':max_perp,'sourceScaleRange':[min(q['scale'] for q in rows),max(q['scale'] for q in rows)],'sourceBirthRange':[min(q['birth'] for q in rows),max(q['birth'] for q in rows)],'sourceLastExit':max(q['end'] for q in rows),'newExactStoredNativePointDeckHashes':{str(f):F(p) for f,p in zip(dates,deck)},'actualFrozenSourceReleaseAnchorFloat32SHA256':F(anchor),'sourceFrozenReleaseMaxErrorM':e0,'sourceNewLandingNearGradeRangeM':[min(grade_lift),max(grade_lift)]}
for f in (105,132,161,190,245,260,267,282,470,583):
 q=next(x for x in by_frame if x['frame']==f);print(slug,f,'old/new attached',q['priorActualAttachedBladeCount'],q['resultingTrueAttachedBladeCount'],'area',round(q['priorNominalOpenBasisAttachedAreaM2'],3),round(q['resultingNominalOpenBasisAttachedAreaM2'],3),'new direct',q['newSupplementalIndividualAttachedLeaves'],'juvenile subset',q['newJuvenileSpraySelectiveLoss'],flush=True)
print(slug,'added',len(rows),'hosts',len(by),'birth radius max',max_radius,'real spacing',min_spacing,flush=True)
out={'kind':'Source exact pre-existing and new direct juvenile node geometry/chronology and source occupancy; no Blender or optical proof','parentSourceManifestSHA256':H(m),'currentExecutionClosureSHA256':H(D/'EXECUTION-PINS.json'),'priorCurrentDensityAuditSHA256':H(audit),'allPreviousOldAndMatureSourceRowsUnchanged':True,'oldSourceStationsPreserved':sum(map(len,old.values())),'allPriorWoodCameraRootMaterialSourceUnchangedExceptNamedAdditiveBuildPaths':True,'newDirectLeafStats':stats,'dates':by_frame,'newSourceNodeRows':rows,'limits':['New bare-phase coverage only on previously existing actual reachable juvenile woody nodes; original stem height progression and emergence of primary branch graph unchanged, so extremely old bare-stem height before first arm cannot be completely cured by leaves without a separate growth/wood review.','Supplemental individual leaves end before f248, preserving old f282 and entirety of mature season. Existing adult donor/worker storage unchanged.','Copper old young-spray variant selection retains original actual leaf-sized mesh subsets as old cohort declines; old separate airborne leaf representatives remain exactly old and not a one-to-one simulation of every removed blade. New direct blades do use individual exact frozen release.','No native author/reopen/optical quality yet.']}
p=D/'proof/JUVENILE-NODE-COVERAGE-SOURCE-CHECK.json'
with p.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write('\n')
print('source proof SHA',H(p),flush=True)
