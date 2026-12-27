#!/usr/bin/env python3
"""Conditional source-only matched projection of actual Fagus established
arm00 f117 collar: original V4, rejected prior V12.2 and locally passing
candidate. Same physical source coordinates and local camera, no native."""
import argparse,hashlib,json,sys,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from fagus_arm00_living_saddle_transition_v13_2 import Arm00LivingSaddle
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
from render_copper_fagus_juvenile_source_projection_v1 import panel,unit
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser()
 for n in ('root','raw','proof','out','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args();need(H(a.proof)==a.proof_sha and not a.out.exists() and not a.receipt.exists(),'actual exact local proof and fresh source projection')
 local=J(a.proof);need(not local['held'] and local['actualValidNoNewLocalCandidateCount']>0,'actual passing local ring-only source candidate required')
 age=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-2.json';birth=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-FIVE-ACCEPTED-BIRTH-SUBSET-V11-2.json';prev=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json'
 need(H(age)==local['actualV12_2AgeSourceSHA256']=='3a85234714ff960a41b57447357e7c01b244093947a42d27edee4cd66689f0c9' and H(birth)=='13de166844005d72b6af2de5b23e42833dcfe2ae541ea686227b9abb5552d325' and H(prev)=='1ed141d923598dc6379cde8540203824967d2280def5bf1bcec8d2f450035f65','actual exact original source lineage')
 exp={r['frame']:r for r in J(age)['actualNewAgeSourceKeys']}
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original root source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);shape=FagusJuvenileAge(L,tree,list(base),J(birth),J(prev));old=base[117];need(F(old)==exp[117]['old'] and F(base[111])==exp[111]['old'],'actual original early source key geometry')
 prior111,_,_=shape.apply(base[111],111);prior,_,_=shape.apply(old,117);need(F(prior111)==local['actualPreviousAcceptedFrame111GeometrySHA256'] and F(prior)==local['actualPreviousHeldFrame117GeometrySHA256'],'actual prior source geometry exact')
 B=Arm00LivingSaddle(L,prior111);new,measure=B.apply(prior,local['actualSelected']['parameters']);need(F(new)==local['actualSelected']['actualCandidateFrame117SHA256'],'actual selected source candidate geometry exact')
 T=[];TF=[]
 for i,r in enumerate(faces):
  v=r[:-1]
  for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));TF.append(i)
 T=np.asarray(T,int);TF=np.asarray(TF,int);act=(np.asarray(L.face_start)[TF]<=117)&(np.asarray(L.face_end)[TF]>117)
 b=FagusSurfaceBridge(L,'arm/00',prior);aim=b.Q;N=b.normal;Z=np.array([0.,0.,1.]);view=unit(N*.67+unit(np.cross(Z,N))*.74+Z*.08);right=unit(np.cross(view,Z));up=unit(np.cross(right,view));extent=max(.16,2.4*b.R,float(np.max(np.linalg.norm(b.B-aim,axis=1)))*1.25)
 near=np.unique(np.concatenate([np.flatnonzero(act&((q[T].min(1)-aim<=extent*1.6)&(q[T].max(1)-aim>=-extent*1.6)).all(1)) for q in (old,prior,new)]))
 parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="545" viewBox="0 0 1400 545"><rect width="1400" height="545" fill="#f4f1e8"/><g font-family="sans-serif" fill="#38352f"><text x="24" y="33" font-size="21">Copper Beech — arm00 established juvenile collar, f117</text><text x="24" y="56" font-size="13">Same source local orthographic view. Actual indexed source geometry, not native render or artistic acceptance.</text>']
 rows=[]
 for j,(q,title) in enumerate(((old,'Original V4 growing body'),(prior,'Previously held V12.2'),(new,'Locally passing ring-only candidate'))):
  x=24+j*456;y=93;parts.append(f'<text x="{x}" y="{y-8}" font-size="13">{title}</text><defs><clipPath id="p{j}"><rect x="{x}" y="{y}" width="420" height="420"/></clipPath></defs><rect x="{x}" y="{y}" width="420" height="420" fill="#e0ddd4"/><g clip-path="url(#p{j})">')
  z,n=panel(q,T,near,aim,view,right,up,extent,(x,y));parts.append(z+'</g>');rows.append({'actualGeometrySHA256':F(q),'role':title,'actualTriangleCount':n})
 parts.append('</g></svg>');a.out.write_text(''.join(parts)+'\n');a.receipt.write_text(json.dumps({'kind':'actual matched source geometry projection, no native','actualLocalSourceProofSHA256':H(a.proof),'actualGeometryPanels':rows,'actualCameraAim':aim.tolist(),'actualView':view.tolist(),'actualExtentM':extent,'actualSourceSVGHash':H(a.out),'nativeStarted':False,'artAccepted':False},sort_keys=True,indent=2)+'\n');print(H(a.out),H(a.receipt),flush=True)
if __name__=='__main__':main()
