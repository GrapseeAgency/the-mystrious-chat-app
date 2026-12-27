#!/usr/bin/env python3
"""Matched actual rooted juvenile source geometry illustration of substantive
physical primary/descendant co-growth. Exact old saved native source rings,
grade and existing nursery donor; candidate from two-date exact arithmetic
proof. Original source living leaf organ rows/clocks are reconstructed on
old/new actual measured material seats and frames. Not native actor/optical
acceptance, no whole-tree/wind/flight/chronology contact proof."""
import argparse,hashlib,json,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need
from recompute_reconstructed_redbud_leaf_transfer import unpack
from read_reconstructed_redbud_native_leaf_geometry import read_native
from build_root_clear_near_groundcover_source_v3 import read_keys
from redbud_juvenile_primary_co_growth_material_subtree_v1_1_chord import CoGrowth
from study_redbud_juvenile_crown_leaf_roll_v1 import matrix
from redbud_lamina_cordate_age_source_v1 import ease
def poly(q,project):
 return ' '.join('%.2f,%.2f'%(x,y) for x,y in project(q))
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','candidate','out','receipt'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and not a.receipt.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.candidate)=='5b4544f678556ac9e889c1b8680200134ff95f441457ce03a51d4b005e28282c','actual exact old independently reopened native and actual two-date new source candidate')
 st=J(a.stock);can=J(a.candidate);need(not can['held'] and can['actualParentMasterSHA256']==H(a.master),'actual source candidate arithmetic passed, not native or contact')
 dates=(82,106);expected={r['frame']:r for r in can['actualTwoDateSourceArithmetic']}
 with tempfile.TemporaryDirectory(prefix='actual-redbud-cogrowth-rooted-',dir=a.out.parent) as folder:
  raw=Path(folder)/'actual.raw.blend';rh,rs=unpack(a.master,raw);need(rh=='0eadb7f5bf2ea730129180346178e433df356bad7f54b9ef69995ab96be6ae75','actual original exact decoded native source')
  deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in dates},99506);_,data,_,donors=read_native({}, {}, {},raw,rh)
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';mats=S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';rdir=S/'revision-c3-10-1-aperture-root-crest/src'
 sys.path.insert(0,str(src));sys.path.insert(0,str(mats));sys.path.insert(0,str(rdir));import cambial_wood as cw;from primary_attachment_material import material_seat,ring;from leaf_mass_contact import exact_terrain_grid,ActualPolarGround
 v,ff,rr=exact_terrain_grid();need(np.array_equal(v,data['terrain','position']) and np.array_equal(np.asarray([i for f in ff for i in f],dtype='<i4'),data['terrain','.corner_vert']),'actual native grade triangulated positions and indices')
 grade=ActualPolarGround(v,ff,rr);base,fold=donors['Nursery true leaf | anatomical veins and real petiole'];need(F(base)=='ee486ec884fa8ac4897c4cdb91540240d53cae944af0ed629b7b613196d1d263' and F(fold)=='e6956485fe883a93bc6f34f505532afab1a9c058a1ee3d2a0acf60e9b6e661c1','actual exact original native donor')
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);groups=cw.org('rising-sun-redbud',sp,tree);shape=CoGrowth(tree,L,meta,cw,material_seat,ring)
 org_hash=hashlib.sha256(json.dumps(groups,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 pri={'stem',*[k for k,r in tree.items() if r['root'] or r['level']==1]};M=np.array([q[0] in pri for q in meta],bool);face_ids=[i for i,f in enumerate(faces) if np.all(M[np.asarray(f[:-1],int)])];starts=np.asarray(L.face_start);ends=np.asarray(L.face_end);roots=set(i for i in face_ids if any(tree[meta[z][0]]['root'] for z in faces[i][:-1]))
 outline=np.r_[np.arange(0,176,11),np.arange(175,9,-11)]
 names=('nursery leaf','juvenile leaf','leader juvenile leaf','juvenile node leaf','age-fill leaf','young heart');org=[(g,i,r) for g in names for i,r in enumerate(groups[g]) if r['birth']<107]
 view=np.array((.25,-.96,.125));view/=np.linalg.norm(view);right=np.cross(view,(0,0,1));right/=np.linalg.norm(right);up=np.cross(right,view);P=np.stack((right,up),1)
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1050" viewBox="0 0 1000 1050"><rect width="100%" height="100%" fill="#f5f1e4"/><g font-family="sans-serif" fill="#3d392e"><text x="22" y="31" font-size="19">Rising Sun Redbud · actual juvenile growth architecture study</text><text x="22" y="52" font-size="12">Original age keys and leaf clocks; selected physical primary lengths + material child frames co-grow. Source geometry only.</text>'];reports=[]
 def clip_grade(p):
  d=p[:,2]-grade(p[:,0],p[:,1]);z=[]
  for i,q in enumerate(p):
   k=(i+1)%len(p)
   if d[i]>=0:z.append(q)
   if (d[i]>=0)!=(d[k]>=0):z.append(q+(p[k]-q)*float(d[i]/(d[i]-d[k])))
  return np.asarray(z)
 def wood(x,f):
  polys=[];axes=[];st0=cw.roots_at(tree,f)
  for i in face_ids:
   if not starts[i]<=f<ends[i]:continue
   pp=x[np.asarray(faces[i][:-1],int)].astype(float)
   if i in roots:pp=clip_grade(pp)
   if len(pp)>=3:polys.append(pp)
  for k,ax in tree.items():
   if k in pri or cw.birth_switch(ax)>f or st0.reach[k]<.001:continue
   b,n,ts=L[k];rings=x[b:b+n*len(ts)].reshape(len(ts),n,3).astype(float);center=rings.mean(1);rad=np.linalg.norm(rings-center[:,None],axis=2).mean(1);axes.append((center,rad))
  return polys,axes
 for j,f in enumerate(dates):
  x=deck[f];y,rec,_=shape.apply(x,f);need(F(x)==expected[f]['actualOriginalGeometrySHA256'] and F(y)==expected[f]['actualCandidateGeometrySHA256'],'actual exact old and new source key arrays reproduced')
  polys0,axes0=wood(x,f);polys1,axes1=wood(y,f);L0=[];L1=[];seats=[]
  for g,i,r in org:
   if not r['birth']<f<min(r['drop'],r['end']) or cw.reach(tree[r['owner']],f)+1e-9<r['seat']:continue
   op,sen=cw.phenology_spans(g,r);sz=r['scale']*ease((f-r['birth'])/op)*ease((r['end']-f)/sen)
   if sz<.018:continue
   a0,a1,Q,info=material_seat(x,y,tree,L,r,f);mat=matrix(r['axis'],0);z0=a0+sz*(base.astype(float)@mat);z1=a1+sz*(base.astype(float)@mat@Q.T)
   for arr,col in ((z0,L0),(z1,L1)):col.append((arr[outline],arr[176:191].reshape(3,5,3).mean(1),i,r['owner']))
   if info.get('actualPhysicalNewRingInsideRadialMarginM') is not None:seats.append({'group':g,'row':i,'owner':r['owner'],'actualProjectedSourceSeatDeltaM':float(np.linalg.norm(a1-a0)),'actualNewMeasuredRingRadialInsetM':float(info['actualPhysicalNewRingInsideRadialMarginM'])})
  xy=np.concatenate(polys0+polys1+[a for a,r in axes0+axes1]+[p for p,_,_,_ in L0+L1]);pv=xy@P;lo=pv.min(0);hi=pv.max(0);span=np.maximum(hi-lo,.15);scale=min(424/span[0],410/span[1]);center=(lo+hi)*.5;head=76+j*478
  out.append(f'<text x="22" y="{head+14}" font-size="13">f{f} · identical {len(L0)} original source living leaf IDs · original roots and primary birth collars unchanged</text>')
  for col,(polys,axes,leaves) in enumerate(((polys0,axes0,L0),(polys1,axes1,L1))):
   ox=250+col*500;oy=head+245
   def project(q):
    z=(np.asarray(q)@P-center)*scale;z[:,1]*=-1;return z+np.array((ox,oy))
   out.append(f'<rect x="{12+500*col}" y="{head+25}" width="476" height="436" rx="2" fill="#e6e3d6"/>')
   gline=np.linspace(-max(.25,span[0]*.48),max(.25,span[0]*.48),35);q=gline[:,None]*right;q[:,2]=grade(q[:,0],q[:,1]);pp=project(q);floor=np.r_[pp,[[pp[-1,0],head+460],[pp[0,0],head+460]]];out.append('<polygon points="'+ ' '.join('%.2f,%.2f'%(a,b) for a,b in floor)+'" fill="#c9b58d"/>')
   for cent,rad in axes:
    pp=project(cent);w=max(.38,min(3,float(rad.mean())*scale*1.6));out.append('<polyline points="'+ ' '.join('%.2f,%.2f'%(a,b) for a,b in pp)+f'" fill="none" stroke="#8d785b" stroke-width="{w:.2f}" stroke-linecap="round"/>')
   for pp in sorted(polys,key=lambda z:float(np.mean(z@view))):
    n=np.cross(pp[1]-pp[0],pp[2]-pp[0]);n/=max(np.linalg.norm(n),1e-15);illum=.55+.45*abs(float(np.dot(n,np.array((.1,-.64,.76)))));c=tuple(int(k*illum) for k in (149,125,97));out.append(f'<polygon points="{poly(pp,project)}" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
   for p0,pet,i,k in sorted(leaves,key=lambda z:float(z[0].mean(0)@view)):
    co=('#a9aa65','#a3ad60','#a6b464','#b1b360')[(i+sum(map(ord,k)))%4];out.append(f'<polygon points="{poly(p0,project)}" fill="{co}" stroke="#77834b" stroke-width=".38"/><polyline points="{poly(pet,project)}" fill="none" stroke="#89804a" stroke-width=".6"/>')
   out.append(f'<text x="{23+500*col}" y="{head+42}" font-size="11">{"Proposed coordinated primary growth" if col else "Original measured primary growth"}</text>')
  reports.append({'frame':f,'actualOriginalGeometrySHA256':F(x),'actualCandidateGeometrySHA256':F(y),'actualOriginalSameLivingSourceLeafCount':len(L0),'actualCandidateSameLivingSourceLeafCount':len(L1),'actualOriginalAndNewProjectedLeafSeatWitnesses':seats,'actualOriginalSourceProjectedRingMinimumNewRadialInsetM':min((r['actualNewMeasuredRingRadialInsetM'] for r in seats),default=None),'actualOriginalPrimaryArcLengthsM':[(r['owner'],r['actualOriginalPhysicalArcM'],r['actualOriginalPhysicalArcM']-r['actualShorteningM']) for r in rec['actualOriginalPrimaryAgeRemaps']]})
 out.append('</g></svg>');a.out.write_text(''.join(out)+'\n')
 q={'kind':'Matched two-date substantial source crown architecture preview: exact old saved native rooted wood/grade/donor and actual candidate geometry source arithmetic; old/new original source organ seats on actual measured host frame, NOT native actor graph/contact/flight/chronology or optic clearance','actualParentMasterSHA256':H(a.master),'actualOriginalCandidateSourceSHA256':H(a.candidate),'actualOriginalAllSourceOrgansSHA256':org_hash,'actualOriginalSourceNamedOrganRowsAndClocksPreserved':True,'actualProjectionDateRows':reports,'actualSourceSVG_SHA256':H(a.out),'actualAllContactsAndNativeActorProofPending':True,'nativeStarted':False,'artAccepted':False,'wallSeconds':round(time.monotonic()-start,3)}
 a.receipt.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.receipt),H(a.out),flush=True)
if __name__=='__main__':main()
