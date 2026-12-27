#!/usr/bin/env python3
"""Whole-juvenile Cercis source artist study; no Blender, no mesh/date scan.
Original exact source node IDs, phenology, donor size & phyllotaxis. Only
propose a modest individual blade roll around each original local long axis,
not global yaw or changing attachment/geometry clocks. The centerline
projection is an editorial source study, NOT a native geometry/contact proof.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from redbud_lamina_cordate_age_source_v1 import donor_parameters,old_local,cordate_local,ease
H=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda q:json.dumps(q,sort_keys=True,separators=(',',':'))
def unit(x):
 x=np.asarray(x,float);return x/max(1e-15,np.linalg.norm(x))
def roll_value(row,group,i):
 # Real alternate station rhythm remains unchanged: irregular torsion
 # makes emerging laminae less uniformly level, and varies illumination.
 phase=float(row['flutter']);n=(sum(ord(c) for c in row['owner'])%19)*.231
 return math.radians((15.+10.*math.sin(phase*1.7+n+i*.31))*math.sin(phase+n+i*.73))
def matrix(direction,roll):
 y=unit(direction);x=unit(np.cross(y,(0.,0.,1.)));z=unit(np.cross(x,y))
 if np.linalg.norm(x)<.99:raise ValueError('near-vertical leaf axis not justified')
 c,s=math.cos(roll),math.sin(roll)
 return np.stack((c*x+s*z,y,-s*x+c*z),axis=0)
def outline(variant,fn):
 L,W,P,heading=donor_parameters(variant);d=unit(heading);u=unit(np.cross(d,(0,0,1)));v=unit(np.cross(u,d));m=np.stack((u,d,v))
 t=np.clip(np.linspace(0,1,32),.0004,.9996)
 coords=np.array([fn(float(z),q,1,L,W,P,variant) for q,tt in ((-1,t),(1,t[::-1])) for z in tt])
 return coords@m
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--svg',type=Path,required=True);a=p.parse_args()
 if a.out.exists() or a.svg.exists():raise RuntimeError('fresh source outputs')
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
 pins={f.name:H(f) for f in sorted(src.glob('*.py'))}
 if pins['cambial_wood.py']!='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38' or pins['plant_model.py']!='a946771981e1dab924cdad04fc0969a81bce80a3234692e66e3047a4bb2056e3':raise RuntimeError('exact original source graph')
 sys.path.insert(0,str(src));import cambial_wood as cw
 spec,tree=cw.grow_tree('rising-sun-redbud');groups=cw.org('rising-sun-redbud',spec,tree)
 names=('nursery leaf','juvenile leaf','leader juvenile leaf','juvenile node leaf','age-fill leaf','young heart')
 rows=[(g,i,r) for g in names for i,r in enumerate(groups[g]) if r['birth']<=193]
 # Station rows are never altered, duplicate IDs explicitly prohibited.
 assert len({(g,i) for g,i,r in rows})==len(rows)
 originalhash=hashlib.sha256(J(rows).encode()).hexdigest()
 dates=(58,106,161,193);parts=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="1320" viewBox="0 0 900 1320"><rect width="100%" height="100%" fill="#f4f0df"/><g font-family="sans-serif" fill="#302f27"><text x="22" y="26" font-size="17">Rising Sun Redbud · exact original station roster, varied leaf torsion study</text><text x="22" y="46" font-size="12">Source centerlines and original node seat formula, not native rendered optics or contact acceptance.</text>'];records=[];actors={}
 for j,f in enumerate(dates):
  st=cw.roots_at(tree,f);center=[];leaves=[]
  for k,x in tree.items():
   if x['root'] or cw.birth_switch(x)>f or st.reach[k] <= .001:continue
   t=np.linspace(0,st.reach[k],15);q=st[k]+cw.sample(x['path'],t)-x['path'][0];radius=float(cw.radius_from(st,tree,k,float(t[0])))
   center.append((q,radius))
  for g,i,r in rows:
   if not r['birth']<f<min(r['drop'],r['end']) or st.reach[r['owner']]+1e-9<r['seat']:continue
   op,sen=cw.phenology_spans(g,r);sc=r['scale']*ease((f-r['birth'])/op)
   if sc<.015:continue
   root=cw.organ_point_cached(tree,st,r,f);variant=0 if g not in ('young heart','age-fill leaf') else i%4
   old=outline(variant,old_local);new=outline(variant,cordate_local)
   theta=roll_value(r,g,i);m=matrix(r['axis'],0);m1=matrix(r['axis'],theta)
   assert np.array_equal(m[1],m1[1]) and np.max(np.abs(m1@m1.T-np.eye(3)))<1e-12
   xyz0=root+sc*(old@m);xyz1=root+sc*(new@m1)
   leaves.append((g,i,root,xyz0,xyz1,theta,sc))
   actors[(g,i)]={'group':g,'row':i,'owner':r['owner'],'seat':r['seat'],'birth':r['birth'],'drop':r['drop'],'end':r['end'],'actualOriginalSourceScale':r['scale'],'actualOriginalSourceAxis':r['axis'],'candidateRollRadians':theta}
  if not leaves:raise RuntimeError('no actual living leaves')
  allp=np.concatenate([q for q,r in center]+[np.asarray([x[2] for x in leaves])]+[x[3] for x in leaves]+[x[4] for x in leaves]);view=unit((.2,-1.,.04));right=unit(np.cross(view,(0,0,1)));up=unit(np.cross(right,view));pr=np.stack((right,up),axis=1);project=allp@pr
  lo=project.min(0);hi=project.max(0);span=np.maximum(hi-lo,.12);scale=min(402/span[0],260/span[1]);axis=(lo+hi)/2
  y=66+j*310;parts.append(f'<text x="22" y="{y+14}" font-size="13">f{f} · {len(leaves)} living original source leaves · original anatomy / cordate + individual roll</text>')
  stats=[]
  for col in (0,1):
   origin=np.array((225+col*450,y+160));parts.append(f'<rect x="{col*450+9}" y="{y+24}" width="432" height="278" fill="#e9e5d5"/>')
   def xy(q):
    zz=(np.asarray(q)@pr-axis)*scale;zz[:,1]*=-1;return zz+origin
   for q,r in center:
    pp=xy(q);w=max(.45,min(15,r*scale*1.4));coords=' '.join(f'{x:.2f},{z:.2f}' for x,z in pp);parts.append(f'<polyline points="{coords}" fill="none" stroke="#826c50" stroke-width="{w:.2f}" stroke-linecap="round"/>')
   areas=[]
   for g,i,seat,o,n,th,sc in sorted(leaves,key=lambda x:float(x[2]@view)):
    q=o if col==0 else n;pp=xy(q);area=abs(float(np.sum(pp[:,0]*np.roll(pp[:,1],1)-pp[:,1]*np.roll(pp[:,0],1))))/2;areas.append(area)
    co=('a9ae67','aab864','c0b65b','a5a35c')[(i+sum(map(ord,g)))%4]
    poly=' '.join(f'{x:.2f},{z:.2f}' for x,z in pp)
    parts.append(f'<polygon points="{poly}" fill="#{co}" stroke="#768044" stroke-width=".3"/>')
    mid=q[len(q)//2-1];rr=xy(np.array([seat,mid]));parts.append(f'<path d="M {rr[0,0]:.2f},{rr[0,1]:.2f} L {rr[1,0]:.2f},{rr[1,1]:.2f}" stroke="#80814b" stroke-width=".35" opacity=".6"/>')
   stats.append({'actualSummedProjectedBladeAreaM2':sum(areas)/(scale*scale),'actualMedianIndividualProjectedBladeAreaM2':float(np.median(areas))/(scale*scale)})
  records.append({'frame':f,'livingOriginalStationCount':len(leaves),'activeWoodySourceAxes':len(center),'actualOldProjectedBladeSummary':stats[0],'actualCandidateProjectedBladeSummary':stats[1],'candidateMaxAbsRollDeg':max(abs(math.degrees(x[5])) for x in leaves)})
 assert hashlib.sha256(J(rows).encode()).hexdigest()==originalhash
 parts.append('</g></svg>');a.svg.write_text(''.join(parts)+'\n')
 rec={'kind':'Original exact source graph/node roster and existing seeded blade construction whole juvenile editorial centerline projection; proposed cordate silhouette with fixed-seat axial roll, native contact and optical acceptance pending','actualSourceModuleSHA256':pins,'actualOriginalStationRosterSHA256':originalhash,'actualInputYoungLeafRows':len(rows),'actualUniqueProjectedRollCandidateRows':len(actors),'actualProjectedAges':records,'candidateRows':list(actors.values()),'actualStationFieldsUnchanged':True,'actualCandidateRootAndLongitudinalAxisExactInSourceProjection':True,'actualSourceSVG_SHA256':H(a.svg),'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),H(a.svg),len(actors),flush=True)
if __name__=='__main__':main()
