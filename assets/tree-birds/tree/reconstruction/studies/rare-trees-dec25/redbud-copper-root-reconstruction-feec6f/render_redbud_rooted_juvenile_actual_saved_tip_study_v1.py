#!/usr/bin/env python3
"""Matched rooted three-date source illustration from exact actual saved
wood shape-key brackets & true existing donor mesh coordinates. The old
foliage is reconstructed from the original source roster against measured
wood rings, not exact reopened native actor fields. Ground uses actual native
triangulated grade. Source-only editorial geometry drawing, no native
render/acceptance. Candidate additions are highlighted subtle lime.
"""
import argparse,hashlib,json,math,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need,interp,brackets
from recompute_reconstructed_redbud_leaf_transfer import unpack
from read_reconstructed_redbud_native_leaf_geometry import read_native
from build_root_clear_near_groundcover_source_v3 import read_keys
from study_redbud_juvenile_crown_leaf_roll_v1 import matrix
from redbud_lamina_cordate_age_source_v1 import ease
def poly(q,project):
 p=project(q);return ' '.join('%.2f,%.2f'%(x,y) for x,y in p)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','candidate','host-proof','out','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--host-proof-sha',required=True);a=p.parse_args()
 need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and not a.receipt.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.candidate)=='b67086221e7046829c5622d991bf6f5244103d673ad4666c2a366de4342f6335' and H(a.host_proof)==a.host_proof_sha,'actual exact native/source custody and fresh rooted study')
 st=J(a.stock);can=J(a.candidate);hp=J(a.host_proof);need(hp['actualParentMasterSHA256']==H(a.master) and hp['actualCandidateSourceSHA256']==H(a.candidate),'actual same parent and candidate source local attachment proof')
 dates=(82,116,126);needed=sorted(set(k for f in dates for k in brackets(st['wood']['dates'],f)))
 with tempfile.TemporaryDirectory(prefix='actual-redbud-rooted-study-',dir=a.out.parent) as folder:
  raw=Path(folder)/'actual.raw.blend';rh,rs=unpack(a.master,raw);need(rh==hp['actualReadOnlyDecodedRawSHA256'],'actual unchanged native raw source')
  deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in needed},99506);_,data,_,donors=read_native({}, {}, {},raw,rh)
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';mats=S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';rdir=S/'revision-c3-10-1-aperture-root-crest/src'
 sys.path.insert(0,str(src));sys.path.insert(0,str(mats));sys.path.insert(0,str(rdir));import cambial_wood as cw;from primary_attachment_material import material_seat;from leaf_mass_contact import exact_terrain_grid,ActualPolarGround
 v,ff,rr=exact_terrain_grid();need(np.array_equal(v,data['terrain','position']) and np.array_equal(np.asarray([i for f in ff for i in f],dtype='<i4'),data['terrain','.corner_vert']),'actual exact original native terrain positions and indexed grade topology')
 grade=ActualPolarGround(v,ff,rr);base,fold=donors[hp['actualGenuineNurseryDonorName']];need(F(base)==hp['actualGenuineDonorBasisSHA256'] and F(fold)==hp['actualGenuineDonorFoldSHA256'],'actual exact existing genuine nursery donor geometry')
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);groups=cw.org('rising-sun-redbud',sp,tree);need(hashlib.sha256(json.dumps(groups,sort_keys=True,separators=(',',':')).encode()).hexdigest()==can['actualOriginalAllOrgansSHA256'],'actual original complete old source organ roster exact')
 # Original source actual donor outline boundary (native basis rows).
 outline=np.r_[np.arange(0,176,11),np.arange(175,9,-11)]
 # Real wood root/trunk/primary faces, other axes visualized by their measured
 # current saved ring centers (not old analytic path); no false root cylinder.
 prim={'stem',*[k for k,x in tree.items() if x['root'] or x['level']==1]};M=np.array([q[0] in prim for q in meta],bool);face_ids=[i for i,f in enumerate(faces) if np.all(M[np.asarray(f[:-1],int)])];starts=np.asarray(L.face_start);ends=np.asarray(L.face_end);baseclip=[i for i in face_ids if any(tree[meta[z][0]]['root'] for z in faces[i][:-1])]
 names=('nursery leaf','juvenile leaf','leader juvenile leaf','juvenile node leaf','age-fill leaf','young heart');old=[(g,i,r) for g in names for i,r in enumerate(groups[g]) if r['birth']<127]
 candidates=can['actualCandidateSourceRows'];out=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1365" viewBox="0 0 1000 1365"><rect width="100%" height="100%" fill="#f5f1e4"/><g font-family="sans-serif" fill="#3d392e"><text x="22" y="31" font-size="19">Rising Sun Redbud · measured rooted juvenile source study</text><text x="22" y="52" font-size="12">Same original saved wood and true nursery donor; old source living foliage reconstruction, new seven fixed nodes in lime.</text>'];reports=[]
 for j,f in enumerate(dates):
  x=interp(deck,f);st0=cw.roots_at(tree,f);rootpol=[];woodpol=[];axes=[]
  view=np.array((.25,-.96,.125));view/=np.linalg.norm(view);right=np.cross(view,(0,0,1));right/=np.linalg.norm(right);up=np.cross(right,view);P=np.stack((right,up),1)
  def clip_grade(p):
   d=p[:,2]-grade(p[:,0],p[:,1]);z=[]
   for i,q in enumerate(p):
    k=(i+1)%len(p)
    if d[i]>=0:z.append(q)
    if (d[i]>=0)!=(d[k]>=0):z.append(q+(p[k]-q)*float(d[i]/(d[i]-d[k])))
   return np.asarray(z)
  roots_set=set(baseclip)
  for i in face_ids:
   if not starts[i]<=f<ends[i]:continue
   pp=x[np.asarray(faces[i][:-1],int)].astype(float)
   if i in roots_set:
    pp=clip_grade(pp)
    if len(pp)<3:continue
    rootpol.append(pp)
   else:woodpol.append(pp)
  for k,ax in tree.items():
   if k in prim or cw.birth_switch(ax)>f or st0.reach[k]<.001:continue
   b,n,ts=L[k];ring=x[b:b+n*len(ts)].reshape(len(ts),n,3).astype(float);center=ring.mean(1);rad=np.linalg.norm(ring-center[:,None],axis=2).mean(1);axes.append((center,rad))
  leaves=[];new=[]
  def leaf_row(g,i,r,added):
   if not r['birth']<f<min(r['drop'],r['end']) or cw.reach(tree[r['owner']],f)+1e-9<r['seat']:return
   op,sen=cw.phenology_spans(g,r);s=r['scale']*ease((f-r['birth'])/op)*ease((r['end']-f)/sen)
   if s<.018:return
   a0,_,_,_=material_seat(x,x,tree,L,r,f);mat=matrix(r['axis'],0);coords=a0+s*(base.astype(float)@mat)
   p0=coords[outline];pet=coords[176:191].reshape(3,5,3).mean(1)
   (new if added else leaves).append((p0,pet,r['owner'],i))
  for g,i,r in old:leaf_row(g,i,r,False)
  for i,r in enumerate(candidates):leaf_row('leader juvenile leaf',i,r,True)
  xy=np.concatenate([p for p in rootpol+woodpol]+[a for a,r in axes]+[p for p,_,_,_ in leaves+new]);pv=xy@P;lo=pv.min(0);hi=pv.max(0);span=np.maximum(hi-lo,.15);scale=min(422/span[0],340/span[1]);center=(lo+hi)*.5;head=72+j*425
  out.append(f'<text x="22" y="{head+15}" font-size="13">f{f} · actual wood · {len(leaves)} original source live leaves · {len(new)} new living source leaves</text>')
  for col in (0,1):
   ox=250+col*500;oy=head+217
   def project(q):
    z=(np.asarray(q)@P-center)*scale;z[:,1]*=-1;return z+np.array((ox,oy))
   out.append(f'<rect x="{12+500*col}" y="{head+25}" width="476" height="384" rx="2" fill="#e6e3d6"/>')
   gline=np.linspace(-max(.25,span[0]*.43),max(.25,span[0]*.43),35);q=gline[:,None]*right;q[:,2]=grade(q[:,0],q[:,1]);pp=project(q);floor=np.r_[pp,[[pp[-1,0],head+408],[pp[0,0],head+408]]];out.append('<polygon points="'+ ' '.join('%.2f,%.2f'%(a,b) for a,b in floor)+'" fill="#c9b58d"/>')
   for centerline,rad in axes:
    pp=project(centerline);w=max(.38,min(3,float(rad.mean())*scale*1.6));out.append('<polyline points="'+ ' '.join('%.2f,%.2f'%(a,b) for a,b in pp)+f'" fill="none" stroke="#8d785b" stroke-width="{w:.2f}" stroke-linecap="round"/>')
   for pp in sorted(rootpol+woodpol,key=lambda z:float(np.mean(z@view))):
    n=np.cross(pp[1]-pp[0],pp[2]-pp[0]);n/=max(np.linalg.norm(n),1e-15);illum=.55+.45*abs(float(np.dot(n,np.array((.1,-.64,.76)))));c=tuple(int(k*illum) for k in (149,125,97));out.append(f'<polygon points="{poly(pp,project)}" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
   leafdraw=leaves+(new if col else [])
   for p0,pet,k,i in sorted(leafdraw,key=lambda z:float(z[0].mean(0)@view)):
    added=any(z[0] is p0 for z in new);co='#b9b654' if added else ('#a9aa65','#a3ad60','#a6b464','#b1b360')[(i+sum(map(ord,k)))%4];stroke='#88843d' if added else '#77834b'
    out.append(f'<polygon points="{poly(p0,project)}" fill="{co}" stroke="{stroke}" stroke-width=".38"/><polyline points="{poly(pet,project)}" fill="none" stroke="#89804a" stroke-width=".6"/>')
   out.append(f'<text x="{23+500*col}" y="{head+42}" font-size="11">{"Existing source + proposed nodes" if col else "Original source nodes only"}</text>')
  reports.append({'frame':f,'actualSourceWoodInterpolatedSHA256':F(x),'actualSourceRootGradeClippedPolygons':len(rootpol),'actualSourcePrimaryWoodPolygons':len(woodpol),'actualSourceSecondaryMeasuredAxes':len(axes),'actualOriginalLivingSourceLeaves':len(leaves),'actualCandidateLiveSourceLeaves':len(new)})
 out.append('</g></svg>');a.out.write_text(''.join(out)+'\n')
 rec={'kind':'Matched rooted whole juvenile editorial source drawing from actual saved native wood geometry/true grade and exact existing actual donor; original source actor roster reconstructed on actual rings, not reopened native actor optics or full contact proof','actualParentMasterSHA256':H(a.master),'actualParentStockSHA256':H(a.stock),'actualOriginalCandidateSHA256':H(a.candidate),'actualLocalHostProofSHA256':H(a.host_proof),'actualLocalHostProofPassed':hp['actualSourceLocalHostEndpointGatesPassed'],'actualNativeSourceRootDonorAndGradeExact':True,'actualSourceProjectionDates':reports,'actualSourceSVG_SHA256':H(a.out),'nativeStarted':False,'artAccepted':False}
 a.receipt.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.receipt),H(a.out),flush=True)
if __name__=='__main__':main()
