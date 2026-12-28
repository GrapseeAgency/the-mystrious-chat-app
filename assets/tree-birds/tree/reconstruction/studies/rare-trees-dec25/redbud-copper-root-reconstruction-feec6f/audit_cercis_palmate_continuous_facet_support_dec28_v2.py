#!/usr/bin/env python3
"""Distinct bounded analytic support proof, not redo of timed-out
full sampled radius scan. Replay exact path UV stations; each source
segment must fit one actual explicit material triangle. The continuous
centerline-to-facet bound follows convexity of interpolated endpoint
offset/radius. Any segment crossing untracked face boundary remains held."""
from pathlib import Path
import argparse,ast,inspect,json
import numpy as np
from audit_fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import distance
from audit_copper_f111_actual_juvenile_leaf_actor_lamina_contacts_dec28_v1 import H,F,need
from cercis_juvenile_true_cordate_palmate_rib_surface_dec28_v1 import params,blade,actual_ribs,mesh
import fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 as PM
HERE=Path(__file__).resolve().parent
def triangle_reference(S,Q,V,a,b):
 # Exact same material cell center as candidate source mesh. Select
 # facet by segment midpoint; confirm both endpoints in that facet.
 a=np.clip(a,[S[0],Q[0]],[S[-1],Q[-1]]);b=np.clip(b,[S[0],Q[0]],[S[-1],Q[-1]])
 m=(a+b)*.5;i=min(len(S)-2,max(0,int(np.searchsorted(S,m[0],side='right')-1)));j=min(len(Q)-2,max(0,int(np.searchsorted(Q,m[1],side='right')-1)))
 C=np.asarray([V[i,j],V[i,j+1],V[i+1,j+1],V[i+1,j]],float);mid=C.mean(0).astype('<f4').astype(float)
 uvs=np.array([[S[i],Q[j]],[S[i],Q[j+1]],[S[i+1],Q[j+1]],[S[i+1],Q[j]]]);uvmid=uvs.mean(0);U=(m[0]-S[i])/(S[i+1]-S[i]);W=(m[1]-Q[j])/(Q[j+1]-Q[j])
 if U<=W and U<=1-W:k=0
 elif W>=U and W>=1-U:k=1
 elif U>=W and U>=1-W:k=2
 else:k=3
 uv=np.array([uvs[k],uvs[(k+1)%4],uvmid]);p=np.array([C[k],C[(k+1)%4],mid]);M=np.column_stack((uv[1]-uv[0],uv[2]-uv[0]))
 coeff=np.linalg.solve(M,np.stack([a-uv[0],b-uv[0]],1)).T;weights=np.column_stack((1-coeff.sum(1),coeff));return weights@p,float(weights.min())
def paths():
 # Exact previous production path source, add observation only.
 m=ast.parse(inspect.getsource(PM.path));fn=m.body[0];fn.body.insert(0,ast.parse('UV=[]').body[0]);forloop=next(x for x in fn.body if isinstance(x,ast.For))
 # locate original P.append call, insert UV capture immediately after
 for k in ast.walk(forloop):
  if isinstance(k,ast.For):
   for i,node in enumerate(k.body):
    if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and isinstance(node.value.func.value,ast.Name) and node.value.func.value.id=='P' and node.value.func.attr=='append':
     k.body.insert(i+1,ast.parse('UV.append(z.copy())').body[0]);break
 ret=next(n for n in fn.body if isinstance(n,ast.Return));ret.value.elts.append(ast.parse('np.asarray(UV)',mode='eval').body);ast.fix_missing_locations(m);env=dict(vars(PM));exec(compile(m,PM.__file__,'exec'),env);return env['path']
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();D=HERE/'CERCIS-JUVENILE-TRUE-CORDATE-LAMINA-V1-DEC28.json';S=HERE/'cercis_juvenile_true_cordate_palmate_rib_surface_dec28_v1.py';M=HERE/'fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3.py'
 need(not a.out.exists() and H(D)=='4eec08aaf3c12ef407b942305686e38c8749a282dc2e3aeadae0b23572db1e56' and H(S)=='1aa7a9f3a6a1ac18bc4516015543ae0f277f6b1320b30070e76ed10fe897ce82' and H(M)=='871aad3fb3dfe9b21ba76590a94f40a386d5d047777c7e28b62889ccaf5e6e64','exact existing source pins')
 obs=paths();p0=params(1);L=p0['L'];rows=[];meshes=[]
 routes={'midrib':([(j/8,0.) for j in range(9)],.009)}
 for j in range(3):
  for side in (-1,1):routes[f'palmate-{j+1}-{side}']=([(.003,0.),(.125+.035*j,.14*side),(.27+.086*j,.47*side),(.43+.149*j,.87*side)],.0037)
 for fold in (1.,.51):
  S0,Q,V=blade(p0,fold);W,T=mesh(S0,Q,V);old=json.loads(D.read_text())['actualVariants'][1];need(F(V,'<f4')==old['actualCandidateOpenSHA256' if fold==1 else 'actualCandidateFoldSHA256'] and np.array_equal(W[:V.size//3],V.reshape(-1,3)),'exact original true cordate candidate rows')
  A=W[T].astype(float);n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);area=np.linalg.norm(n,axis=1)/2;dots=n@p0['v']/np.linalg.norm(n,axis=1);need(np.all(area>0) and np.all(dots>0),'actual source explicit geometry positive')
  meshes.append({'fold':fold,'actualExplicitTriangles':len(T),'actualOriginalVertices':V.size//3,'actualVertices':len(W),'actualVerticesSHA256':F(W,'<f4'),'actualTriangleIDsSHA256':F(T,'<i8'),'actualMinAreaM2':float(area.min()),'actualMinOutwardDot':float(dots.min())})
  items={x[0]:x for x in actual_ribs(p0,fold,True)}
  for name,(uv,fac) in routes.items():
   r0=[L*fac*(1-i/len(uv))+.00007 for i in range(len(uv))];P,R,UV=obs(S0,Q,V,uv,r0);_,oldP,oldR,_,_=items[name];need(np.array_equal(P,oldP) and np.array_equal(R,oldR),'exact previous candidate path source preserved')
   bounds=[]
   for i,(a0,b0) in enumerate(zip(UV[:-1],UV[1:])):
    ref,bc=triangle_reference(S0,Q,V,a0,b0);error=np.linalg.norm(P[i:i+2]-ref,axis=1)-R[i:i+2];bound=float(error.max());bounds.append({'span':i,'minEndpointBarycentric':bc,'actualContinuousGapUpperBoundM':bound,'actualFacetMembershipAndRadiusSupport':bc>=-1e-12 and bound<0})
   rows.append({'organ':name,'fold':fold,'actualOriginalRouteStations':uv,'actualPathSegments':len(bounds),'actualHeldSegments':[r for r in bounds if not r['actualFacetMembershipAndRadiusSupport']],'actualWorstBoundM':max(r['actualContinuousGapUpperBoundM'] for r in bounds),'actualWorstBarycentric':min(r['minEndpointBarycentric'] for r in bounds)})
  # Existing unchanged petiole terminal point exact finite closest
  # point, no assertion on root host or full stalk geometry.
  _,P,R,_,_=items['petiole'];gap=distance(P[-1],A)-R[-1]
  rows.append({'organ':'petiole','fold':fold,'actualPathSegments':1,'actualHeldSegments':[] if gap<=0 else [{'actualTipGapM':float(gap)}],'actualWorstBoundM':float(gap)})
 report={'kind':'Exact existing true cordate new candidate explicit lamina and original palmate paths, continuous centerline support facet/radius bounds; no tube polygon/host/native claim','actualMeshRows':meshes,'actualRows':rows,'actualHeldSegmentCount':sum(len(r['actualHeldSegments']) for r in rows),'actualAllPrevious4ActorWoodContactsStillHeld':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_PALMATE_CONTINUOUS',H(a.out),report['actualHeldSegmentCount'],flush=True)
if __name__=='__main__':main()
