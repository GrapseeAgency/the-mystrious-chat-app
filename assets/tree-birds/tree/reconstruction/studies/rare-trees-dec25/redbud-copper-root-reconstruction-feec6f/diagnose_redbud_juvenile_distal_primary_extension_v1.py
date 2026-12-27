#!/usr/bin/env python3
"""Actual saved juvenile Redbud distal primary extension feasibility.
Matched rooted source study exposed premature long bare V-shaped leaders.
Read only eight actual stored age blocks and the original source actor/
branch owner roster. Measure actual physical terminal arc beyond all source
material support rings and shared host socket boundaries. Also measure
conditional live+adjacent-interval guard, which is NOT eligible without
paired dormant continuity. No geometry mutation or chronology scan.
"""
import argparse,hashlib,json,math,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from recompute_reconstructed_redbud_leaf_transfer import unpack
from build_root_clear_near_groundcover_source_v3 import read_keys
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need
def ring_bracket(cw,tree,L,k,seat,f):
 b,n,t=L[k];r=max(cw.reach(tree[k],f),.00018);v=cw.mapped(t,r);u=min(float(seat),cw.reach(tree[k],f));j=int(np.clip(np.searchsorted(v,u,side='right')-1,0,len(v)-2));return j
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','rooted-study','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.rooted_study)=='1c7ac3890c1f359442c5d597949efa09fcce7a99e405695c98967ab29947556e','exact actual current saved parent/rooted source study and fresh output')
 st=J(a.stock);dates=(48,58,70,82,90,106,119,125,132);need(set(dates)<=set(st['wood']['dates']),'only original exact stored age samples')
 with tempfile.TemporaryDirectory(prefix='actual-primary-distal-',dir=a.out.parent) as tmp:
  raw=Path(tmp)/'actual.raw.blend';rh,rs=unpack(a.master,raw);need(rh=='0eadb7f5bf2ea730129180346178e433df356bad7f54b9ef69995ab96be6ae75','actual exact saved source raw')
  deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in dates},99506)
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';need(H(src/'cambial_wood.py')=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38','actual original anatomy modules')
 sys.path.insert(0,str(src));import cambial_wood as cw
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree)
 owners=('arm/00','arm/01','arm/02','arm/03')
 actors={k:[(g,i,r) for g,rr in org.items() for i,r in enumerate(rr) if r['owner']==k] for k in owners}
 child={k:[c for c,x in tree.items() if x['host']==k] for k in owners};records=[]
 for f in dates:
  x=deck[f];now=int(st['wood']['dates'].index(f));prev=st['wood']['dates'][max(0,now-1)];nxt=st['wood']['dates'][min(now+1,len(st['wood']['dates'])-1)]
  for k in owners:
   if cw.birth_switch(tree[k])>f or cw.reach(tree[k],f)<.01:continue
   b,n,t0=L[k];R=x[b:b+n*len(t0)].reshape(len(t0),n,3).astype(float);C=R.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
   # Everything currently alive or born/released within the adjacent source
   # shape-key window retains both material support bracket rings plus one
   # axial neighbor. All original shared boundary indices remain protected
   # in strict case, even if their child has not emerged yet.
   guard=2;actor_rows=[]
   for g,i,r in actors[k]:
    if r['birth']<=nxt and min(r['drop'],r['end'])>=prev:
     j=ring_bracket(cw,tree,L,k,r['seat'],f);guard=max(guard,min(len(t0)-1,j+2));actor_rows.append({'group':g,'row':i,'sourceSeat':r['seat'],'actualSupportRing':j})
   child_guard=guard;socket_guard=guard;active_child=[]
   for c in child[k]:
    isactive=cw.birth_switch(tree[c])<=nxt
    j=ring_bracket(cw,tree,L,k,tree[c]['seat'],f)
    if isactive:child_guard=max(child_guard,min(len(t0)-1,j+2));active_child.append(c)
    if c in L.sockets:
     s=L.sockets[c];ix=[(v-b)//n for v in s['boundary'] if b<=v<b+n*len(t0)]
     if ix:
      h=max(ix);socket_guard=max(socket_guard,min(len(t0)-1,h+1))
      if isactive:child_guard=max(child_guard,min(len(t0)-1,h+1))
   strict=max(child_guard,socket_guard);strictfree=float(arc[-1]-arc[strict]);conditionalfree=float(arc[-1]-arc[child_guard]);leaf_live=[j for g,i,r in actors[k] if r['birth']<f<min(r['drop'],r['end']) for j in (ring_bracket(cw,tree,L,k,r['seat'],f),)]
   tipbare=float(arc[-1]-arc[max(leaf_live,default=0)])
   records.append({'frame':f,'owner':k,'originalExactSourceWoodSHA256':F(x),'actualPrimaryRingCount':len(t0),'actualPrimaryPhysicalArcM':float(arc[-1]),'actualTipBeyondLastLivingOriginalActorRingM':tipbare,'actualPreviousNextSourceKeyWindow':[prev,nxt],'actualOriginalAdjacentWindowActorSupportCount':len(actor_rows),'actualActiveOrImminentChildCount':len(active_child),'actualStrictEveryOriginalSocketAndActorProtectedRingIndex':strict,'actualStrictUnoccupiedDistalArcM':strictfree,'actualStrictPotentialSmoothTipShorteningM':.55*strictfree,'actualConditionalActiveImminentOnlyRingIndex':child_guard,'actualConditionalDormantSocketUnoccupiedArcM':conditionalfree,'actualConditionalPotentialTipShorteningM':.55*conditionalfree,'actualStrictAvailableOriginalRingCount':len(t0)-1-strict,'actualConditionalAvailableOriginalRingCount':len(t0)-1-child_guard,'actualConditionalFutureDormantContinuityMustBeProven':conditionalfree>strictfree+1e-8})
 need(records,'actual original juvenile primary branches present')
 rec={'kind':'Actual source rooted V-shape bare-terminal physical extension feasibility on nine selected exact native wood keys. Strict preservation of every existing original actor support and every shared collar boundary measured; conditional dormant branch path is NOT approved. No geometry change, contact or native proof.','actualParentMasterSHA256':H(a.master),'actualParentStockSHA256':H(a.stock),'actualRootedSourceStudySHA256':H(a.rooted_study),'actualSelectedAgeKeys':list(dates),'actualOriginalSourceWoodHashes':{str(f):F(deck[f]) for f in dates},'actualSelectedPrimarySourceRecords':records,'actualOriginalActorSourceRosterSHA256':hashlib.sha256(json.dumps(org,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'actualNoGeometryOrActorMutation':True,'nativeStarted':False,'artAccepted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),len(records),max(x['actualStrictPotentialSmoothTipShorteningM'] for x in records),max(x['actualConditionalPotentialTipShorteningM'] for x in records),flush=True)
if __name__=='__main__':main()
