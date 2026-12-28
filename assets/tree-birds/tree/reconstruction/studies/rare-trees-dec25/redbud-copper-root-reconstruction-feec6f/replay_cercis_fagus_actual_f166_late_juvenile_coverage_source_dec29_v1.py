#!/usr/bin/env python3
"""Actual f166 original source late juvenile coverage: the old original
coverage cutoff150 Cercis/160 Fagus leaves new distal shoots bare until
adult spring. Propose fixed individual leaves ONLY on true already reached
secondary/tertiary source nodes after that cutoff, physical old spacing
and donor size/clock policy, no moved or retimed original organs. Root
source lane required; actual original raw source geometry reused, no
native or whole scene strict contacts.
"""
import argparse,json,math,sys,hashlib
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
HERE=Path(__file__).resolve().parent
SPECS={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity',99506,93591,150,.017,(.12,.115,.105,.095,.09,.09),'126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3'),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves',221272,205257,160,.032,(.14,.13,.105,.095,.09,.09),'7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc')}
class Layout(dict):pass
def Hbytes(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=SPECS);p.add_argument('receipt',type=Path);p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--permit',required=True);a=p.parse_args();rev,nv,nf,cutoff,max_radius,spacing,rh,bh=SPECS[a.species];need(a.permit=='ROOT_COORDINATED_CERCIS_FAGUS_LATE_JUVENILE_COVERAGE_SOURCE_ONLY' and a.out.is_absolute() and not a.out.exists() and H(a.receipt)==rh and H(a.source)==bh,'exact original source and explicit root-only candidate extraction')
 pin=HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(pin)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','exact original source manifest')
 for rel,h in json.loads(pin.read_text())[a.species].items():need(H(HERE.parent/rel)==h,'actual original source pin '+rel)
 sys.path.insert(0,str(HERE.parent/a.species/rev/'src'));import cambial_wood as cw
 from apical_growth import station_frame,unit
 from true_host_seats import TrueHostSeats
 sp,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);need(L.vertex_count==nv and len(faces)==nf,'exact original tree topology');groups=cw.org(a.species,sp,tree);q=json.loads(a.receipt.read_text());existing=q['actualAttachedLeafRows'];oldprior=[(name,i,r) for name,rows in groups.items() if 'leaf' in name for i,r in enumerate(rows) if r['birth']<=166<r['end'] and 166<r['drop']];need(len(oldprior)==len(existing) and all((name,i)==(x['group'],x['index']) and json.dumps(r,sort_keys=True)==json.dumps(x['originalRow'],sort_keys=True) for (name,i,r),x in zip(oldprior,existing)),'actual original all f166 attached leaf rows/clocks byte-equivalent in source')
 with np.load(a.source,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];oldseat=d['actor_seat_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 need(np.array_equal(oldseat,np.asarray([r['physicalSeat'] for r in existing])) and np.array_equal(flat,np.concatenate([np.asarray(faces[i][:-1],int) for i in fids])),'actual original f166 raw active source polygons and stations exact');selected={meta[i][0] for i in ids};ix=np.full(nv,-1,int);ix[ids]=np.arange(len(ids));sub={k:tree[k] for k in tree if k in selected};C=Layout();C.sockets={};C.axis_birth={};C.vertex_count=len(ids)
 for k in sub:
  b,n,t=L[k];v=ix[b:b+n*len(t)];need((v>=0).all() and np.array_equal(v,np.arange(v[0],v[0]+len(v))),'actual selected active shaft compact closure');C[k]=(int(v[0]),n,t);C.axis_birth[k]=L.axis_birth[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];rr=[ix[z] for z in s['transitionRings']];need((bd>=0).all() and all((z>=0).all() for z in rr),'actual selected source aperture closure');C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[z.tolist() for z in rr]}
 G=TrueHostSeats(sub,C,[meta[i] for i in ids]);G.rotations=np.repeat(np.eye(3)[None,:,:],len(sub),axis=0);st=cw.roots_at(tree,166)
 own=np.asarray([G.ord[r['owner']] for _,_,r in oldprior],int);seat=np.asarray([r['seat'] for _,_,r in oldprior]);normal=np.asarray([r['normal'] for _,_,r in oldprior]);need(np.array_equal(G.station_points(raw,st,own,seat,normal),oldseat),'actual old f166 genuine all original source host stations match exactly')
 leafgroup=groups['juvenile node leaf'];oldby={}
 for name,rows in groups.items():
  if 'leaf' in name or 'spray' in name or name=='young heart':
   for r in rows:oldby.setdefault(r['owner'],[]).append(r)
 report=[];candidates=[];newcount=0
 for owner,x in sub.items():
  if x['root'] or x['level']<2 or x['level']>4 or cw.birth_switch(x)>165:continue
  u=np.linspace(0,1,257);xyz=cw.sample(x['path'],u);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xyz,axis=0),axis=1))];along=lambda t:float(np.interp(t,u,arc));seat_at=lambda l:float(np.interp(l,arc,u));oldspan=along(cw.reach(x,cutoff-2));span=along(cw.reach(x,166));sp0=spacing[min(x['level'],5)];sep=.62*sp0
  if span-oldspan<sep:continue
  oldnodes=sorted(along(r['seat']) for r in oldby.get(owner,[]) if 'sourcePhysicalNodeArcM' in r and r['birth']<=cutoff);step=float(np.clip(oldnodes[-1]-oldnodes[-2],.85*sp0,1.17*sp0)) if len(oldnodes)>=2 else sp0;pos=max(.065,oldspan+sep,(oldnodes[-1]+step) if oldnodes else .065);previous=[(along(r['seat']),r['birth'],min(r['drop'],r['end'])) for r in oldby.get(owner,[])];f0=max(1,cw.birth_switch(x));ff0=np.arange(f0,167);reach=np.array([cw.reach(x,int(f)) for f in ff0]);idx=len(oldnodes)
  while pos<span-.02:
   idx+=1;u0=seat_at(pos);k=int(np.searchsorted(reach,u0,side='left'));first=int(ff0[k]);born=first+1+idx%2
   if first<=cutoff or born>=166:pos+=step;continue
   drop=min(207.,born+61.);radius=cw.rad(tree,owner,u0,born)
   if drop-born<25 or radius>max_radius or any(abs(pos-z)<sep and b<drop and e>born for z,b,e in previous):pos+=step;continue
   phase=(idx*2.399963+(sum(map(ord,owner))%47)*.171)%math.tau;t0,n=station_frame(x['path'],u0,phase,cw.tangents);heading=unit(.34*t0+.86*n+np.array((0,0,.12)));scale=min(.80,max(.40,.44+.30*min(1.,born/140.)));r={'owner':owner,'seat':u0,'axis':heading.tolist(),'normal':n.tolist(),'scale':float(scale),'birth':float(born),'drop':float(drop),'flutter':float(phase),'sourcePhysicalNodeArcM':float(pos),'sourceActualSeatFirstFrame':first,'sourceNewNodeBarkRadiusAtBirthM':float(radius),'sourcePhysicalMinimumSpacingM':float(sep)};px,py,pz=cw.organ_point(tree,r,drop);height=max(.025,float(pz-cw.ground_grade(a.species,float(px),float(py))));duration=min(26.,max(6.,4.9+5.*math.sqrt(height)+math.sin(phase)));drift=.11+.10*math.sqrt(height);r['fall']=duration;r['drift']=(drift*math.cos(phase),drift*math.sin(phase),.00425);r['end']=min(247.,drop+duration+10.);need(born<drop<drop+duration<r['end'] and cw.reach(x,born)+1e-9>=u0,'actual new fixed source node birth/fall timing');candidates.append(r);previous.append((pos,born,drop));newcount+=1;need(newcount<=3000,'same original juvenile coverage source candidate cap');pos+=step
  report.append({'owner':owner,'actualOriginalCoverageEndArcM':oldspan,'actualReachedArcF166M':span,'actualOriginalSpacingReferenceM':sp0,'actualNewFixedNodeSpacingM':step})
 if candidates:
  owner=np.asarray([G.ord[r['owner']] for r in candidates],int);seat=np.asarray([r['seat'] for r in candidates]);normal=np.asarray([r['normal'] for r in candidates]);P=G.station_points(raw,st,owner,seat,normal);need(np.isfinite(P).all(),'actual new original physical host station exact')
 else:P=np.empty((0,3))
 rows=[]
 for j,(r,P0) in enumerate(zip(candidates,P)):
  op,ex=cw.phenology_spans('juvenile node leaf',r);e=np.clip((166-r['birth'])/op,0.,1.);v=np.clip((r['end']-166)/ex,0.,1.);rows.append({'group':'juvenile node leaf','newAppendGroupIndex':len(leafgroup)+j,'actualNewFixedSourceRow':r,'actualPhysicalHostSeatF166':P0.tolist(),'actualOwnerReachF166':float(st.reach[r['owner']]),'actualSourceOpenSpan':op,'actualSourceExitSpan':ex,'actualSourceOpeningFractionF166':float(e),'actualSourceSceneScaleF166':float(r['scale']*e*e*(3-2*e)*v*v*(3-2*v))})
 # Actual existing winter bud rows and real same-shoot adult foliage
 # event clocks. No forced next-year opening without an actual existing
 # same-owner leaf event. This is a visual donor handoff, not a claim of
 # individual botanical bud-to-leaf identity; original actor lifetimes exact.
 adult={}
 for name,rr in groups.items():
  if name.startswith(('adult leaf ','adult spray ')):
   for j,r in enumerate(rr):adult.setdefault(r['owner'],[]).append((name,j,r))
 buds=[]
 for name,rr in groups.items():
  if name not in ('dormant bud','next-year bud','leader terminal winter bud','leader lateral winter bud'):continue
  for j,r in enumerate(rr):
   op,ex=cw.phenology_spans(name,r);c=[(n,k,z) for n,k,z in adult.get(r['owner'],[]) if r['birth']+op<=z['birth']<min(r['drop'],r['end'])];handoff=None
   if c:
    n,k,z=min(c,key=lambda p:(abs(p[2]['seat']-r['seat']),p[2]['birth'],p[0],p[1]));lop,lex=cw.phenology_spans(n,z);start=max(r['birth']+op,z['birth']-ex);end=min(r['drop'],r['end'],z['birth']+lop)
    if start<end:
     P=tree[r['owner']]['path'];u=np.linspace(min(r['seat'],z['seat']),max(r['seat'],z['seat']),257);v0=cw.sample(P,u);gap=float(np.linalg.norm(np.diff(v0,axis=0),axis=1).sum());handoff={'actualOriginalSameShootLeafGroup':n,'actualOriginalSameShootLeafIndex':k,'actualOriginalSameShootLeafSeat':z['seat'],'actualOriginalSameShootLeafBirthFull':[z['birth'],z['birth']+lop],'actualSameShootSourcePathArcGapM':gap,'actualMaterialScaleOpeningWindow':[start,end],'noIndividualPollinationOrBudIdentityClaim':True}
   buds.append({'actualOriginalGroup':name,'actualOriginalIndex':j,'actualOriginalOwner':r['owner'],'actualOriginalStation':r['seat'],'actualOriginalBudBirthFullDropEnd':[r['birth'],r['birth']+op,r['drop'],r['end']],'actualOriginalBudExitSpan':ex,'actualSameShootLeafOpeningHandoff':handoff})
 reproductive={}
 for name,rr in groups.items():
  if not (name.startswith('flower cluster ') or name in ('flat pods','male catkins','paired female florets','four-valved nut cupule')) or not rr:continue
  full=[r['birth']+cw.phenology_spans(name,r)[0] for r in rr];x={'actualOriginalCount':len(rr),'actualOriginalBirthRange':[min(r['birth'] for r in rr),max(r['birth'] for r in rr)],'actualOriginalFullRange':[min(full),max(full)],'actualOriginalEndRange':[min(r['end'] for r in rr),max(r['end'] for r in rr)],'actualOriginalFullActorRosterSHA256':Hbytes(rr)}
  if a.species=='copper-beech':x['actualOriginalActorRows']=rr
  reproductive[name]=x
 out={'kind':'Actual original f166 late juvenile fixed node coverage source proposal, original all actor positions/geometry/clock exact, append-only new actual reached twig nodes after old cutoff; strict new leaf contacts pending','species':a.species,'actualOriginalLeafSourceReceiptSHA256':H(a.receipt),'actualOriginalRawWoodSourceSHA256':H(a.source),'actualOriginalCoverageCutoff':cutoff,'actualOriginalAttachedActorCount':len(existing),'actualOriginalAllF166LeafStationsExact':True,'actualOriginalJuvenileGroupCount':len(leafgroup),'actualNewRows':rows,'actualSourceTwigExtentRows':report,'actualOriginalActorRowsAndClocksPreserved':True,'actualOriginalWinterBudClockRows':buds,'actualBudSameShootHandoffCount':sum(r['actualSameShootLeafOpeningHandoff'] is not None for r in buds),'actualOriginalReproductiveSourceGroups':reproductive,'nativeStarted':False,'strictNewFoliageAndContinuousAcrossAgePending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_LATE_JUVENILE_COVERAGE_SOURCE',a.species,H(a.out),len(rows),flush=True)
if __name__=='__main__':main()
