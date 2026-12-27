#!/usr/bin/env python3
"""A bounded new Cercis upper-leader / four primary shoot node source study.
No old organ, woody geometry, lifecycle or clocks are changed. Place a small
leaf only on a physically emerged fixed source station where the actual
current distal shoot is bare, with original nursery-scale donor and genuine
alternate station bearing. New proposed stations require native material
seat, living-body contact and detached checks before native integration.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from redbud_lamina_cordate_age_source_v1 import donor_parameters
HERE=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda q:json.dumps(q,sort_keys=True,separators=(',',':'))
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh source output')
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
 pins={f.name:H(f) for f in sorted(src.glob('*.py'))};need(pins['cambial_wood.py']=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38','exact existing canonical source geometry')
 sys.path.insert(0,str(src));import cambial_wood as cw;from apical_growth import station_frame,unit
 sp,tree=cw.grow_tree('rising-sun-redbud');groups=cw.org('rising-sun-redbud',sp,tree);original=hashlib.sha256(J(groups).encode()).hexdigest()
 owners=('stem','arm/00','arm/01','arm/02','arm/03');leafnames=[g for g in groups if 'leaf' in g or g=='young heart'];prior={k:[(g,i,r) for g in leafnames for i,r in enumerate(groups[g]) if r['owner']==k and r['birth']<150] for k in owners}
 targets=(48,58,70,82,92,106,116,126,132);candidate=[];checks=[];arcmap={}
 for k in owners:
  x=tree[k];us=np.linspace(0,1,1025);pts=cw.sample(x['path'],us);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];arcmap[k]=(us,arc)
 for f in targets:
  st=cw.roots_at(tree,f)
  for k in owners:
   if cw.birth_switch(tree[k])+8>f:continue
   us,arc=arcmap[k];along=lambda t:float(np.interp(t,us,arc));tip=along(st.reach[k])
   if tip<.055:continue
   old=[(along(r['seat']),r['birth'],min(r['drop'],r['end']),r['normal'],g,i) for g,i,r in prior[k]]
   new=[(r['sourcePhysicalArcM'],r['birth'],min(r['drop'],r['end']),r['normal'],'new',i) for i,r in enumerate(candidate) if r['owner']==k]
   live=lambda roster:[a for a in roster if a[1]+4<=f<a[2] and a[0]<=tip]
   original_gap=tip-max((z[0] for z in live(old)),default=0.)
   occupied_gap=tip-max((z[0] for z in live(old+new)),default=0.)
   # Short new internode below growing tip: never on terminal cap,
   # never on broad mature cuff, and never fill a previously authored node.
   threshold=.048+min(.052,tip*.047);min_sep=.024+min(.030,tip*.027)
   if occupied_gap<threshold:continue
   birth=float(f)-7.;already_emerged=along(cw.reach(tree[k],birth));pos=already_emerged-min(.009,max(.004,already_emerged*.012));seat=float(np.interp(pos,arc,us));
   if pos<tip-occupied_gap+.024:continue
   if pos<.027 or any(abs(z[0]-pos)<min_sep and z[1]<birth+30 and z[2]>birth for z in old+new):continue
   # Lower young radius and actual first physical availability are checked.
   if cw.reach(tree[k],birth)<seat or cw.rad(tree,k,seat,birth)>.016:continue
   last=max((z for z in old+new if z[0]<pos),default=None,key=lambda z:z[0]);t=cw.tangents(tree[k]['path'],seat)
   if last is not None:
    prev=np.asarray(last[3],float);proj=unit(prev-t*np.dot(prev,t));phi=2.399963+(0.08*math.sin(len(candidate)*1.71));normal=unit(math.cos(phi)*proj+math.sin(phi)*np.cross(t,proj))
   else:
    t,normal=station_frame(tree[k]['path'],seat,(sum(map(ord,k))%31)*.27,cw.tangents)
   heading=unit(.34*t+.86*normal+np.array((0.,0.,.14)))
   sc=min(.66,.29+.20*min(1.,tip/.38)+.12*min(1.,f/126));drop=min(178.,birth+31.+6.*(1.+math.sin(len(candidate)*1.13)));fall=10.+4.*min(1.,tip/.7);end=drop+fall+8.
   need(birth<drop<end<=202 and np.linalg.norm(normal)>.999 and abs(float(np.dot(normal,t)))<1e-10,'actual bounded new source leaf and radial support frame')
   row={'owner':k,'seat':seat,'axis':heading.tolist(),'normal':normal.tolist(),'scale':sc,'birth':birth,'drop':drop,'fall':fall,'end':end,'drift':(.034*normal[0],.034*normal[1],.004),'flutter':(len(candidate)*2.399963)%math.tau,'sourcePhysicalArcM':pos,'sourceActualTargetFrame':f,'sourceOriginalTerminalGapAtSelectionM':original_gap,'sourcePriorEffectiveTerminalGapAtSelectionM':occupied_gap,'sourceCandidateTerminalGapAtSelectionM':tip-pos,'sourceMinimumCoexistingStationArcSpacingM':min_sep,'sourceActualNewNodeRadiusAtBirthM':float(cw.rad(tree,k,seat,birth))}
   candidate.append(row)
 # Same original source IDs/clocks; add only this small proposed cohort.
 need(original==hashlib.sha256(J(groups).encode()).hexdigest() and 1<=len(candidate)<=30,'original actor roster exact, bounded genuine distal source candidates')
 for f in (58,70,82,92,106,116,126,132):
  st=cw.roots_at(tree,f)
  for k in owners:
   if cw.birth_switch(tree[k])+3>f:continue
   us,arc=arcmap[k];along=lambda t:float(np.interp(t,us,arc));tip=along(st.reach[k])
   old=[along(r['seat']) for _,_,r in prior[k] if r['birth']<f<min(r['drop'],r['end']) and r['seat']<=st.reach[k]]
   new=[r['sourcePhysicalArcM'] for r in candidate if r['owner']==k and r['birth']+4<=f<r['drop'] and r['seat']<=st.reach[k]]
   if new:
    oldgap=tip-max(old,default=0.);newgap=tip-max(old+new);checks.append({'frame':f,'owner':k,'originalSourceTerminalLeafGapM':oldgap,'candidateTerminalLeafGapM':newgap,'newLiveLeaves':len(new)})
 need(checks and any(r['candidateTerminalLeafGapM']<r['originalSourceTerminalLeafGapM']-.01 for r in checks),'actual physical source leaf gap visibly reduced')
 q={'kind':'Actual original source graph and owner/clock roster; new fixed source distal leaf stations selected only on physically emerged juvenile source branch nodes, actual contact/flight/native optical verification pending','actualOriginalSourceModules':pins,'actualOriginalAllOrgansSHA256':original,'actualNewCandidateGroup':'early distal true single leaf','actualNewCandidateCount':len(candidate),'actualSourceNewLeafDonorSeed':0,'actualSourceOriginalDonorLengthM':donor_parameters(0)[0],'actualCandidateSourceRows':candidate,'actualSameDatePhysicalSourceGapComparisons':checks,'actualOriginalAllOrganFieldsExact':True,'actualNoGeometryOrExistingClocksChanged':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.out),len(candidate),len(checks),flush=True)
if __name__=='__main__':main()
