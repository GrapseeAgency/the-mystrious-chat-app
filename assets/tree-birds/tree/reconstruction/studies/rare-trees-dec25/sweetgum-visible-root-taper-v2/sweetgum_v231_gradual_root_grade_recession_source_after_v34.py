"""Distinct prospective Sweetgum V23 recessing physical root geometry.
Existing welded proximal collars, whole root identity and buried distal
fibrous terminal kept. Broad above-ground root fingers flattened, narrowed
and individually submerged into grade by an asymmetric low crest recession.
No terrain raising or pigment substitution. Native separate."""
import argparse,json,math
from pathlib import Path
import numpy as np
from root_taper_source import setup,transform,ground,digest,sha,need,sm,intersections,grades
from sweetgum_v22_rounded_root_shoulder_source import domains,correct as v22,root_shape
V22='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'
OLD_REJECTED_V2_OPTIC='2d9439dfb7fc110bb26fc1162bb434ccd0a68ce201cb02a8bd51d9898586cd59'
REJECTED_V22_OPTIC='5bc9d2774d56ee4446d64eeed0fedc74800ead261e7869a0fb5ca9217abc4eed'
REJECTED_V34_OPTIC='caba26f25b883256c769d13f60ac1df440429c84d5dcd83230b0141d0fc037bc'
ENDS={1:3.85,2:3.20,3:2.95,4:3.17,5:3.74,6:3.25,7:2.45}
PROX={1:.95,2:.95,3:.96,4:.96,5:.94,6:.95,7:.97}
def recess(V,age,roots):
 W=V.copy();m=float(sm(.30,.92,age))
 if m==0:return W
 for r in roots:
  rid=r['id'];ids=np.asarray(r['ring']);q=V[ids].astype(float);c=q.mean(1);gg=q[:,:,2]-ground(q);crest=gg.max(1);base=crest[0]
  if base<=0:continue
  new=q.copy();end=ENDS[rid];ph=r['phase']
  for i in range(min(7,len(q)-1)):
   # Root lower half remains embedded and distal root exact. Natural
   # low side ridges fade into grade progressively, no pointlike extension.
   h0=gg[i];span=float(h0.max()-h0.min());
   if span<1e-8:continue
   up=np.clip((h0-h0.min())/span,0.,1.)
   t=c[min(i+1,len(q)-1),:2]-c[max(0,i-1),:2];t/=max(np.linalg.norm(t),1e-9);side=np.array([-t[1],t[0]]);rel=q[i,:,:2]-c[i,:2];u=rel@side
   fade=1.-float(sm(4.8,6.5,float(i)));width=(.065+.17*float(sm(.5,3.,float(i))))*m*fade
   new[i,:,:2]=q[i,:,:2]-side[None,:]*(u*width*up**1.23)[:,None]
   new[i,:,:2]+=side*(.0039*m*fade*math.sin(ph+1.8*i))*up[:,None]**1.4
   target=base*PROX[rid]*max(0.,1.-i/end)**1.40-.0061*float(sm(end-.42,end+.47,float(i)))
   # Preserve old fully buried parts exactly; only above-ground/marginal
   # roots recede. No visible crest is raised anywhere.
   target=crest[i]+m*(min(crest[i],target)-crest[i]);h=new[i,:,2]-ground(new[i]);target=max(float(h.min())+.0030,target)
   if h.max()>target+1e-9:
    weights=np.clip((h-h.min())/max(1e-12,h.max()-h.min()),0.,1.)**1.23
    lo=0.;hi=float(h.max()-h.min())*1.6
    for k in range(23):
     mid=(lo+hi)*.5
     if np.max(h-mid*weights)>target:lo=mid
     else:hi=mid
    new[i,:,2]-=hi*weights
  # Existing proximal root collar ring correspondence retained exactly;
  # interpolate only actual first ring change along original two collar lofts.
  a,b=np.asarray(r['collars']);mp=np.asarray(r['collar_map']);delta=new[0,mp]-q[0,mp]
  W[ids]=new.astype(np.float32);W[a]=(V[a].astype(float)+.30*delta).astype(np.float32);W[b]=(V[b].astype(float)+.71*delta).astype(np.float32)
 return W
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','prior-v22-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists() and sha(a.prior_v22_proof)==V22,'exact actual prior rooted shoulder source')
 prior=json.loads(a.prior_v22_proof.read_text());need(not prior['held_new_root_crossings_or_floating'],'actual prior source true rooted geometry')
 roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);tr,trids,rootids=domains(a.cache,roots,used);mask=np.ones(len(keys[0]),bool);mask[rootids]=False;rows=[];held=[];samples=[];old=None
 def chk(age,B,W):
  o=intersections(B,tri,role,fids);n=intersections(W,tri,role,fids);og=grades(B,rings);ng=grades(W,rings);r0=root_shape(B,rings);r1=root_shape(W,rings)
  if n['transverse_triangle_pairs']>o['transverse_triangle_pairs'] or ng['floating']>og['floating'] or any(y['actual_distal_tip_grade_m']!=x['actual_distal_tip_grade_m'] for x,y in zip(r0,r1)):held.append({'age':age,'old':o['transverse_triangle_pairs'],'new':n['transverse_triangle_pairs'],'old_floating':og['floating'],'new_floating':ng['floating'],'witnesses':n['witnesses']})
  samples.append({'age':age,'original_v22_crossing_pairs':o['transverse_triangle_pairs'],'new_crossing_pairs':n['transverse_triangle_pairs'],'original_v22_floating_rings':og['floating'],'new_floating_rings':ng['floating'],'original_v22_root_shape':r0,'new_root_shape':r1})
 for i,(age,V)in enumerate(zip(ages,keys)):
  B=v22(transform(V,age,roots),age,roots,tr,trids);need(digest(B)==prior['source_key_rows'][i]['source_v22_full_sha256'],'exact actual V22 source key');W=recess(B,age,roots);need(np.array_equal(W[mask],B[mask]),'all original nonroot geometry and true basal parent bole unchanged');chk(age,B[used],W[used])
  if old:
   pa,pb,pw=old;chk(.5*(pa+age),.5*(pb+B[used]),.5*(pw+W[used]))
  old=(age,B[used],W[used]);rows.append({'age':age,'source_v22_full_sha256':digest(B),'source_v23_full_sha256':digest(W),'actual_changed_source_root_vertices':int(np.count_nonzero(np.any(W!=B,axis=1))),'actual_max_source_root_delta_m':float(np.linalg.norm(W[rootids]-B[rootids],axis=1).max())});print(age,len(held),flush=True)
 doc={'schema':'anuxeve.sweetgum.v231-actual-gradual-root-grade-recession-source','actual_prior_v22_root_source_proof_sha256':V22,'actual_older_v2_native_rejected_optic_sha256':OLD_REJECTED_V2_OPTIC,'actual_v22_native_rejected_optic_sha256':REJECTED_V22_OPTIC,'actual_v34_integrated_native_rejected_optic_sha256':REJECTED_V34_OPTIC,'actual_original_nonroot_vertices_unchanged':int(mask.sum()),'actual_individual_root_visible_end_ring_target':ENDS,'source_key_rows':rows,'actual_39_source_samples':samples,'held_new_root_crossings_or_floating':held,'scope':'Actual source physical root visible crest recession, individual exposed root fine toe burial, proximal collar interpolated true root first ring, lower root/distal tip and basal bole/source hosts exact. Original V2, V22 and integrated V34 native visuals rejected. New source chart/physical cortex/soil/seasonal/native/optics pending.'};a.out.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(held));need(not held,'actual gradual root recession strict source hold')
if __name__=='__main__':main()
