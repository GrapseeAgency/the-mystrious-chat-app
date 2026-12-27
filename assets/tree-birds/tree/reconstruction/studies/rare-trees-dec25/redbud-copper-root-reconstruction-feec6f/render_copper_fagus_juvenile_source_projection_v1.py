#!/usr/bin/env python3
"""Deterministic actual source triangle orthographic comparison of juvenile aperture before/after.
SVG technical source geometry preview, not Blender/native optical acceptance."""
import argparse,hashlib,html,json,sys,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(q):return q/max(float(np.linalg.norm(q)),1e-16)
def panel(x,T,local,aim,view,right,up,extent,origin):
 q=x[T[local]].astype(float)-aim;z=q@view;a=q@right;b=q@up;keep=((a.min(1)<=extent)&(a.max(1)>=-extent)&(b.min(1)<=extent)&(b.max(1)>=-extent));q=q[keep];z=z[keep];a=a[keep];b=b[keep]
 n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-16);light=unit(view*.8+up*.6+right*.15);illum=np.clip(abs(n@light),0.,1.);size=420;scale=size/(2*extent);x0,y0=origin;ans=[]
 for j in np.argsort(z.mean(1)):
  p=' '.join('%.3f,%.3f'%(x0+size*.5+a[j,i]*scale,y0+size*.5-b[j,i]*scale) for i in range(3));g=int(100+97*illum[j]);ans.append('<polygon points="%s" fill="#%02x%02x%02x" stroke="#%02x%02x%02x" stroke-width=".16"/>'%(p,g,g-6,g-12,g-12,g-17,g-21))
 return ''.join(ans),len(q)
def main():
 p=argparse.ArgumentParser()
 for n in ('root','raw','proof','out','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args();need(H(a.proof)==a.proof_sha and not a.out.exists() and not a.receipt.exists(),'exact source proof and fresh projection')
 proof=J(a.proof);need(not proof['held'] and all(r['actualSelectedParameters'] is not None for r in proof['actualBirthPoseSearchRows']),'actual locally source accepted juvenile birth candidates')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None))
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==proof['actualV4SourceProofSHA256'],'exact V4 source');q=J(p4);expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect);rows=[]
 N=len(proof['actualBirthPoseSearchRows']);parts=['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="%d" viewBox="0 0 950 %d">'%(N*485+90,N*485+90),'<rect width="100%" height="100%" fill="#f5f2ea"/>','<text x="28" y="32" font-family="sans-serif" font-size="19" fill="#232323">Copper Beech — actual juvenile source triangles, identical orthographic views</text>','<text x="28" y="56" font-family="sans-serif" font-size="13" fill="#444">Technical geometry only, not native Blender or final botanical acceptance.</text>']
 for i,r in enumerate(proof['actualBirthPoseSearchRows']):
  fr=r['frame'];k=r['branch'];old,_=v4.apply(base[fr],fr);need(F(old)==expected[fr],'exact original V4 source pose');B=JuvenileSocket(old,L,tree,k);new,m=B.make(old,r['actualSelectedParameters']);need(F(new)==r['actualSelectedGeometrySHA256'],'actual exact selected candidate source geometry')
  aim=B.B.Q;axis=unit(B.B.child.mean(0));N0=B.B.normal;z0=np.array([0.,0.,1.]);view=unit(N0*.72+unit(np.cross(z0,N0))*.68+z0*.12);right=unit(np.cross(view,z0));up=unit(np.cross(right,view))
  extent=max(.065,float(np.max(B.semiaxes))*1.14);act=(G.start[TF]<=fr)&(G.end[TF]>fr);q0=old[T].astype(float)-aim;near=np.flatnonzero(act&np.all((q0.min(1)<=extent*2)&(q0.max(1)>=-extent*2),axis=1));q1=new[T[near]].astype(float)-aim
  # keep whole visible host region; same triangle roster and camera
  y=80+i*485;parts.append('<text x="28" y="%d" font-family="sans-serif" font-size="16" fill="#222">%s · frame %d · original shoulder %.1f× → source candidate %.2f× shoot radius</text>'%(y,html.escape(k),fr,r['actualOriginalTransitionToFirstShaftRatio'],m['actualTransitionRadiusToShaftRatio']))
  for j,(xyz,title) in enumerate(((old,'Original measured source'),(new,'Small juvenile aperture candidate'))):
   x0=28+j*455;yy=y+26;parts.append('<text x="%d" y="%d" font-family="sans-serif" font-size="12" fill="#555">%s</text>'%(x0,yy-7,title));parts.append('<defs><clipPath id="p%d%d"><rect x="%d" y="%d" width="420" height="420"/></clipPath></defs><rect x="%d" y="%d" width="420" height="420" fill="#e0ddd4"/><g clip-path="url(#p%d%d)">'%(i,j,x0,yy,x0,yy,i,j))
   pic,n=panel(xyz,T,near,aim,view,right,up,extent,(x0,yy));parts.append(pic+'</g>');rows.append({'branch':k,'frame':fr,'role':title,'actualGeometrySHA256':F(xyz),'actualProjectionTriangleCount':n,'actualCameraAimM':aim.tolist(),'actualView':view.tolist(),'actualExtentM':extent})
 parts.append('</svg>');a.out.write_text(''.join(parts));a.receipt.write_text(json.dumps({'kind':'Actual source geometric projection on identical camera; no native or optical art acceptance','actualSourceProofSHA256':H(a.proof),'actualSVGSourceSHA256':H(a.out),'actualPanels':rows,'nativeStarted':False},sort_keys=True,indent=2)+'\n');print(H(a.receipt),H(a.out),len(rows),flush=True)
if __name__=='__main__':main()
